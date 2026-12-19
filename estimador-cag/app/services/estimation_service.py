"""Orquestación de una estimación: modelo → planificación → precio → informes.

Lo llama el historial (app/services/estimation_runs.py), que usa el router, y el evaluador. Cada
capa hace una sola cosa:
- plan_service: el modelo hace el inventario de alcance, Python calcula las horas con el catálogo
  y el modelo organiza las etapas y redacta la propuesta; el resultado es un borrador en JSON;
- planning: Python valida el borrador y arma un cronograma en el que nadie pasa del 100 %;
- pricing: Python calcula costos, precio, márgenes, caja y controles;
- report_builder: Python escribe el informe interno y la propuesta al cliente.

La estimación en una sola llamada (llm_service.generate_draft) se mantiene como línea base del
evaluador de consistencia: el resto del recorrido es el mismo.

Los endpoints en streaming pasan `on_event` para mandar el avance mientras el modelo escribe
(app/services/progress.py). Los normales no lo pasan, y la estimación es la misma.

Antes de estimar, `review_scope` hace solo el inventario y arma las preguntas para la consultora
(app/services/scope_questions.py). Después, `estimate` recibe esa revisión y las respuestas. Si no
hay respuestas, usa el mismo inventario y no hay otra llamada; si las hay, Python las escribe como
cambios de alcance y el inventario se repite una vez con ellas.

Cada estimación lleva un identificador (app/services/tracing.py) que une en el log todas sus
llamadas al modelo, desde las preguntas hasta el informe. `review_scope` lo crea, y `estimate` usa
el de la revisión, el que reciba o el que esté en curso. Al terminar, el log registra un resumen
de la estimación, sin el texto de la transcripción ni de los informes.

Para el historial (app/services/estimation_runs.py), `estimate` avisa con `on_inventory` cuando
termina el inventario con las respuestas, antes del plan, para que quede guardado. Si después el
plan falla, el reintento lo devuelve en `inventory` y solo se repite el plan.
"""

import logging
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass

from app.logging_config import log_event
from app.schemas.estimation import DEFAULT_PROMPT_VERSION, DetailLevel, OutputFormat

from app.services.catalog_hours import InventoryHours, inventory_hours
from app.services.formatting import number
from app.services.guardrails import (
    DEFAULT_PII_MODE,
    PiiGuardrailMode,
    filter_output_pii,
    guard_input,
    guard_optional_input,
)
from app.services.inventory_service import InventoryResult, generate_inventory
from app.services.llm_service import DraftResult, model_warnings
from app.services.plan_service import ensure_software, generate_draft_from_inventory
from app.services.planning import build_plan
from app.services.pricing import WARNING, ProjectPricing, price_project
from app.services.progress import EventCallback, StepDone, StepStarted, plural
from app.services.report_builder import build_client_proposal, build_internal_report
from app.services.scope_questions import (
    ScopeAnswer,
    ScopeQuestion,
    scope_questions,
    with_answers,
)
from app.services.scope_rules import scope_warnings
from app.services.tracing import current_estimation_id, estimation_scope

logger = logging.getLogger(__name__)

ANSWERED_INVENTORY = "Inventario con las respuestas"

# Recibe el inventario con las respuestas en cuanto termina, antes del plan.
InventoryCallback = Callable[[InventoryResult], Awaitable[None]]


@dataclass(frozen=True)
class EstimationResult:
    internal_report: str  # confidencial: costos, márgenes y tarifas internas
    client_proposal: str  # lo que se envía al cliente
    pricing: ProjectPricing
    llm: DraftResult
    hours: InventoryHours | None = None  # de dónde sale cada hora, si hubo inventario
    estimation_id: str = ""  # el que une sus llamadas en el log
    detail_level: DetailLevel = DetailLevel.MEDIUM
    output_format: OutputFormat = OutputFormat.PHASES_TABLE
    prompt_version: str = DEFAULT_PROMPT_VERSION


@dataclass(frozen=True)
class ScopeReview:
    """El inventario de una transcripción y lo que hay que preguntarle a la consultora."""

    inventory: InventoryResult
    questions: tuple[ScopeQuestion, ...]
    scope_changes: str | None = None  # los cambios de alcance con los que se hizo el inventario
    estimation_id: str = ""  # la estimación que sigue a esta revisión lo reutiliza


async def review_scope(
    transcription: str,
    scope_changes: str | None = None,
    on_event: EventCallback | None = None,
    *,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> ScopeReview:
    """Solo el inventario, para preguntar antes de estimar. Si no es software, se detiene aquí."""
    with estimation_scope() as estimation_id:
        log_event(logger, "estimation.review.started")
        try:
            transcription = guard_input(transcription, field="transcription", pii_mode=pii_mode)
            scope_changes = guard_optional_input(scope_changes, field="scope_changes", pii_mode=pii_mode)
            inventory_result = await generate_inventory(transcription, scope_changes, on_event)
            ensure_software(inventory_result.inventory)
        except Exception as error:
            log_event(logger, "estimation.review.failed", logging.WARNING, error=type(error).__name__)
            raise
        questions = tuple(scope_questions(inventory_result.inventory))
        calls = inventory_result.calls
        log_event(
            logger, "estimation.review.finished", questions=len(questions), calls=len(calls),
            cost_usd=inventory_result.estimated_cost_usd, latency_ms=sum(call.latency_ms for call in calls),
        )
        return ScopeReview(inventory_result, questions, scope_changes, estimation_id)


def estimate_from_draft(
    llm: DraftResult,
    *,
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    prompt_version: str = DEFAULT_PROMPT_VERSION,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> EstimationResult:
    """La parte determinista: se puede probar sin llamar al modelo."""
    deadline = llm.inventory.deadline_weeks if llm.inventory is not None else None
    hours = inventory_hours(llm.inventory) if llm.inventory is not None else None
    warnings = scope_warnings(llm.inventory, llm.draft.phases) if llm.inventory is not None else []
    warnings = [*warnings, *model_warnings(llm.calls)]  # si respondió el respaldo u otro modelo
    pricing = price_project(build_plan(llm.draft, deadline_weeks=deadline), breakdown=hours, scope_warnings=warnings)
    return EstimationResult(
        internal_report=filter_output_pii(
            build_internal_report(
                pricing, scope_changes=llm.scope_changes, inventory=llm.inventory, breakdown=hours
            ),
            document="internal_report",
        ),
        client_proposal=filter_output_pii(build_client_proposal(pricing), document="client_proposal"),
        pricing=pricing,
        llm=llm,
        hours=hours,
        estimation_id=current_estimation_id() or "",
        detail_level=detail_level,
        output_format=output_format,
        prompt_version=prompt_version,
    )


async def estimate(
    transcription: str,
    scope_changes: str | None = None,
    on_event: EventCallback | None = None,
    *,
    review: ScopeReview | None = None,
    answers: Sequence[ScopeAnswer] = (),
    estimation_id: str | None = None,
    inventory: InventoryResult | None = None,
    on_inventory: InventoryCallback | None = None,
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    prompt_version: str = DEFAULT_PROMPT_VERSION,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> EstimationResult:
    """La estimación completa. `scope_changes` son los cambios de alcance de la consultora.

    Con `review`, parte de esa revisión: si las respuestas no cambian nada, usa su inventario; si
    cambian algo, lo repite con ellas, y las llamadas de la revisión cuentan en el costo. El
    identificador es `estimation_id`, el de la revisión o el que esté en curso, en ese orden.

    `inventory` es un inventario con las respuestas que ya se hizo, en un intento que falló: si
    se hizo con los mismos cambios de alcance, se usa en lugar de repetirlo. `on_inventory` recibe
    el inventario con las respuestas en cuanto termina, antes del plan.
    """
    with estimation_scope(estimation_id or (review.estimation_id if review else None)):
        log_event(
            logger,
            "estimation.started",
            from_review=review is not None,
            answers=len(answers),
            detail_level=detail_level.value,
            output_format=output_format.value,
            prompt_version=prompt_version,
        )
        try:
            transcription = guard_input(transcription, field="transcription", pii_mode=pii_mode)
            scope_changes = guard_optional_input(scope_changes, field="scope_changes", pii_mode=pii_mode)
            clean_answers = tuple(
                ScopeAnswer(
                    guard_input(answer.question, field="answer_question", pii_mode=pii_mode),
                    guard_input(answer.answer, field="answer", pii_mode=pii_mode),
                )
                for answer in answers
            )
            result = await _estimate(
                transcription,
                scope_changes,
                on_event,
                review,
                clean_answers,
                inventory,
                on_inventory,
                detail_level,
                output_format,
                prompt_version,
            )
        except Exception as error:
            log_event(logger, "estimation.failed", logging.WARNING, error=type(error).__name__)
            raise
        llm, pricing = result.llm, result.pricing
        log_event(
            logger, "estimation.finished", calls=len(llm.calls), providers=llm.provider,
            cost_usd=llm.estimated_cost_usd, latency_ms=llm.latency_ms, base_hours=pricing.base_hours,
            weeks=pricing.plan.duration_weeks, price_usd=pricing.statement.price,
            warnings=sum(1 for check in pricing.checks if check.status == WARNING),
        )
        return result


async def _estimate(
    transcription: str,
    scope_changes: str | None,
    on_event: EventCallback | None,
    review: ScopeReview | None,
    answers: Sequence[ScopeAnswer],
    inventory: InventoryResult | None,
    on_inventory: InventoryCallback | None,
    detail_level: DetailLevel,
    output_format: OutputFormat,
    prompt_version: str,
) -> EstimationResult:
    changes = with_answers(scope_changes, answers)
    if review is None:
        llm = await generate_draft_from_inventory(
            transcription,
            changes,
            on_event,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )
    elif changes == review.scope_changes:
        llm = await generate_draft_from_inventory(
            transcription,
            changes,
            on_event,
            inventory_result=review.inventory,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )
    else:
        if inventory is None or inventory.scope_changes != changes:
            inventory = await generate_inventory(
                transcription, changes, on_event, ANSWERED_INVENTORY, prompt_version=DEFAULT_PROMPT_VERSION
            )
            if on_inventory is not None:
                await on_inventory(inventory)
        llm = await generate_draft_from_inventory(
            transcription,
            changes,
            on_event,
            inventory_result=inventory,
            earlier_calls=review.inventory.calls,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )
    if on_event is None:
        return estimate_from_draft(
            llm,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )
    on_event(StepStarted("precio"))
    result = estimate_from_draft(
        llm,
        detail_level=detail_level,
        output_format=output_format,
        prompt_version=prompt_version,
    )
    weeks = result.pricing.plan.duration_weeks
    on_event(StepDone("precio", (
        f"Cronograma de {plural(weeks, 'semana', 'semanas')} y precio de "
        f"{number(result.pricing.statement.price)} USD"
    )))
    return result
