"""Orquestación de una estimación: modelo → planificación → precio → informes.

Es lo que llama el router. Cada capa hace una sola cosa:
- plan_service: el modelo hace el inventario de alcance, Python calcula las horas con el catálogo
  y el modelo organiza las etapas y redacta la propuesta; el resultado es un borrador en JSON;
- planning: Python valida el borrador y arma un cronograma en el que nadie pasa del 100 %;
- pricing: Python calcula costos, precio, márgenes, caja y controles;
- report_builder: Python escribe el informe interno y la propuesta al cliente.

La estimación en una sola llamada (llm_service.generate_draft) se mantiene como línea base del
evaluador de consistencia: el resto del recorrido es el mismo.

La interfaz pasa `on_event` para mostrar el avance mientras el modelo escribe
(app/services/progress.py). El endpoint no lo pasa, y la estimación es la misma.

Antes de estimar, `review_scope` hace solo el inventario y arma las preguntas para la consultora
(app/services/scope_questions.py). Después, `estimate` recibe esa revisión y las respuestas. Si no
hay respuestas, usa el mismo inventario y no hay otra llamada; si las hay, Python las escribe como
cambios de alcance y el inventario se repite una vez con ellas.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from app.services.catalog_hours import InventoryHours, inventory_hours
from app.services.formatting import number
from app.services.inventory_service import InventoryResult, generate_inventory
from app.services.llm_service import DraftResult, model_warnings
from app.services.plan_service import ensure_software, generate_draft_from_inventory
from app.services.planning import build_plan
from app.services.pricing import ProjectPricing, price_project
from app.services.progress import EventCallback, StepDone, StepStarted, plural
from app.services.report_builder import build_client_proposal, build_internal_report
from app.services.scope_questions import (
    ScopeAnswer,
    ScopeQuestion,
    scope_questions,
    with_answers,
)
from app.services.scope_rules import scope_warnings


@dataclass(frozen=True)
class EstimationResult:
    internal_report: str  # confidencial: costos, márgenes y tarifas internas
    client_proposal: str  # lo que se envía al cliente
    pricing: ProjectPricing
    llm: DraftResult
    hours: InventoryHours | None = None  # de dónde sale cada hora, si hubo inventario


@dataclass(frozen=True)
class ScopeReview:
    """El inventario de una transcripción y lo que hay que preguntarle a la consultora."""

    inventory: InventoryResult
    questions: tuple[ScopeQuestion, ...]
    scope_changes: str | None = None  # los cambios de alcance con los que se hizo el inventario


async def review_scope(
    transcription: str, scope_changes: str | None = None, on_event: EventCallback | None = None
) -> ScopeReview:
    """Solo el inventario, para preguntar antes de estimar. Si no es software, se detiene aquí."""
    inventory_result = await generate_inventory(transcription, scope_changes, on_event)
    ensure_software(inventory_result.inventory)
    return ScopeReview(inventory_result, tuple(scope_questions(inventory_result.inventory)), scope_changes)


def estimate_from_draft(llm: DraftResult) -> EstimationResult:
    """La parte determinista: se puede probar sin llamar al modelo."""
    deadline = llm.inventory.deadline_weeks if llm.inventory is not None else None
    hours = inventory_hours(llm.inventory) if llm.inventory is not None else None
    warnings = scope_warnings(llm.inventory, llm.draft.phases) if llm.inventory is not None else []
    warnings = [*warnings, *model_warnings(llm.calls)]  # si respondió el respaldo u otro modelo
    pricing = price_project(build_plan(llm.draft, deadline_weeks=deadline), breakdown=hours, scope_warnings=warnings)
    return EstimationResult(
        internal_report=build_internal_report(
            pricing, scope_changes=llm.scope_changes, inventory=llm.inventory, breakdown=hours
        ),
        client_proposal=build_client_proposal(pricing),
        pricing=pricing,
        llm=llm,
        hours=hours,
    )


async def estimate(
    transcription: str,
    scope_changes: str | None = None,
    on_event: EventCallback | None = None,
    *,
    review: ScopeReview | None = None,
    answers: Sequence[ScopeAnswer] = (),
) -> EstimationResult:
    """La estimación completa. `scope_changes` son los cambios de alcance de la consultora.

    Con `review`, parte de esa revisión: si las respuestas no cambian nada, usa su inventario; si
    cambian algo, lo repite con ellas, y las llamadas de la revisión cuentan en el costo.
    """
    changes = with_answers(scope_changes, answers)
    if review is not None and changes == review.scope_changes:
        llm = await generate_draft_from_inventory(
            transcription, changes, on_event, inventory_result=review.inventory
        )
    elif review is not None:
        llm = await generate_draft_from_inventory(
            transcription, changes, on_event,
            earlier_calls=review.inventory.calls, inventory_label="Inventario con las respuestas",
        )
    else:
        llm = await generate_draft_from_inventory(transcription, changes, on_event)
    if on_event is None:
        return estimate_from_draft(llm)
    on_event(StepStarted("precio"))
    result = estimate_from_draft(llm)
    weeks = result.pricing.plan.duration_weeks
    on_event(StepDone("precio", (
        f"Cronograma de {plural(weeks, 'semana', 'semanas')} y precio de "
        f"{number(result.pricing.statement.price)} USD"
    )))
    return result
