"""Las respuestas de la API, armadas a partir de los resultados del servicio y de lo guardado.

Viven aquí y no en el router porque el historial (app/services/estimation_runs.py) guarda la
respuesta de cada estimación tal como la devolvió la API. Así, leer una estimación guardada
devuelve lo mismo que devolvió `POST /api/v1/estimate`.

También están aquí los avisos de avance convertidos en los eventos del stream
(app/schemas/stream.py) y el contexto CAG de `GET /api/v1/context`.
"""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.context import ContextResponse, ExampleOut, PromptOut
from app.schemas.estimation import (
    CallOut,
    EstimateResponse,
    EstimateSummary,
    EstimationDetail,
    EstimationFailure,
    EstimationOverview,
    QuestionsResponse,
    ScopeAnswerIn,
    ScopeQuestionOut,
    TokenUsage,
)
from app.schemas.stream import (
    ProgressEventOut,
    ProposalEvent,
    ProposalSection,
    RequirementLine,
    RequirementsEvent,
    StepDoneEvent,
    StepStartedEvent,
)
from app.services.catalog_hours import REVIEW
from app.services.documents import review_from, spent_usd
from app.services.estimation_service import EstimationResult, ScopeReview
from app.services.inventory_prompt import HOURS_PROMPT_VERSION, INVENTORY_PROMPT_VERSION
from app.services.inventory_service import get_hours_prompt, get_inventory_prompt
from app.services.llm_service import CallUsage, answered_by
from app.services.plan_prompt import PLAN_PROMPT_VERSION, format_plan_example
from app.services.plan_service import get_plan_prompt
from app.services.pricing import WARNING
from app.services.progress import (
    ProgressEvent,
    ProposalSoFar,
    RequirementsSoFar,
    StepDone,
    StepStarted,
)
from app.services.repository_port import EstimationRecord
from app.services.tracing import fingerprint


def usage(calls: Sequence[CallUsage]) -> TokenUsage:
    return TokenUsage(
        input_tokens=sum(call.input_tokens for call in calls),
        cache_creation_input_tokens=sum(call.cache_creation_input_tokens for call in calls),
        cache_read_input_tokens=sum(call.cache_read_input_tokens for call in calls),
        output_tokens=sum(call.output_tokens for call in calls),
        cached_responses=sum(call.from_cache for call in calls),
    )


def calls_out(calls: Sequence[CallUsage]) -> list[CallOut]:
    return [
        CallOut(
            label=call.label,
            model=call.model,
            provider=call.provider,
            input_tokens=call.input_tokens,
            cache_creation_input_tokens=call.cache_creation_input_tokens,
            cache_read_input_tokens=call.cache_read_input_tokens,
            output_tokens=call.output_tokens,
            latency_ms=call.latency_ms,
            retries=call.retries,
            fallback_reason=call.fallback_reason,
            from_cache=call.from_cache,
            estimated_cost_usd=call.estimated_cost_usd,
        )
        for call in calls
    ]


def questions_response(review: ScopeReview, estimation_id: str, name: str | None = None) -> QuestionsResponse:
    calls = review.inventory.calls
    return QuestionsResponse(
        estimation_id=estimation_id,
        name=name,
        questions=[
            ScopeQuestionOut(
                id=question.id,
                kind=question.kind,
                question=question.question,
                options=list(question.choices),
                not_estimated_until_answered=list(question.not_estimated),
            )
            for question in review.questions
        ],
        model=calls[0].model,
        provider=answered_by(calls),
        usage=usage(calls),
        estimated_cost_usd=review.inventory.estimated_cost_usd,
        latency_ms=sum(call.latency_ms for call in calls),
        calls=calls_out(calls),
    )


def estimate_response(result: EstimationResult) -> EstimateResponse:
    pricing, llm = result.pricing, result.llm
    statement = pricing.statement
    review = [line for line in result.hours.lines if line.kind == REVIEW] if result.hours else []
    return EstimateResponse(
        estimation_id=result.estimation_id,
        estimation=result.internal_report,
        client_proposal=result.client_proposal,
        model=llm.model,
        provider=llm.provider,
        prompt_version=result.prompt_version,
        detail_level=result.detail_level,
        output_format=result.output_format,
        summary=EstimateSummary(
            project_name=llm.draft.project_name,
            project_type=llm.draft.project_type,
            duration_weeks=pricing.plan.duration_weeks,
            requested_weeks=pricing.plan.deadline_weeks,
            phases=len(pricing.plan.phases),
            base_hours=pricing.base_hours,
            total_hours=round(pricing.total_hours, 1),
            fees_usd=statement.fees,
            expenses_usd=statement.expenses,
            total_price_usd=statement.price,
            blended_rate_usd=pricing.rate,
            net_margin=round(statement.net_margin, 4),
            max_cash_needed_usd=pricing.max_cash_needed,
            schedule_adjustments=list(pricing.plan.schedule_changes),
            open_scope_questions=list(llm.draft.open_scope_questions),
            warnings=[check.text for check in pricing.checks if check.status == WARNING],
            review_hours=result.hours.hours_of(REVIEW) if result.hours else None,
            review_items=[f"{line.name}: {line.total} h" for line in review],
        ),
        usage=usage(llm.calls),
        estimated_cost_usd=llm.estimated_cost_usd,
        latency_ms=llm.latency_ms,
        created_at=datetime.now(UTC),
        calls=calls_out(llm.calls),
    )


def overview(record: EstimationRecord, retention_days: int) -> EstimationOverview:
    result = EstimateResponse.model_validate(record.result) if record.result is not None else None
    return EstimationOverview(
        estimation_id=record.id,
        name=record.name,
        status=record.status.value,
        project_name=result.summary.project_name if result else None,
        total_price_usd=result.summary.total_price_usd if result else None,
        error=EstimationFailure.model_validate(record.error) if record.error else None,
        cost_usd=spent_usd(record),
        created_at=record.created_at,
        updated_at=record.updated_at,
        expires_at=record.created_at + timedelta(days=retention_days),
    )


def detail(record: EstimationRecord, retention_days: int) -> EstimationDetail:
    summary = overview(record, retention_days)
    return EstimationDetail(
        **summary.model_dump(),
        transcription=record.transcription,
        scope_changes=record.scope_changes,
        questions=questions_response(review_from(record), record.id, record.name),
        answers=[ScopeAnswerIn.model_validate(answer) for answer in record.answers],
        result=record.result,
    )


def progress_event(event: ProgressEvent) -> tuple[str, ProgressEventOut]:
    """Un aviso de avance del servicio, como evento del stream: su nombre y sus datos."""
    if isinstance(event, StepStarted):
        return "step_started", StepStartedEvent(step=event.step)
    if isinstance(event, StepDone):
        return "step_done", StepDoneEvent(step=event.step, summary=event.summary)
    if isinstance(event, RequirementsSoFar):
        lines = [RequirementLine(description=line.description, status=line.status) for line in event.requirements]
        return "requirements", RequirementsEvent(requirements=lines)
    if isinstance(event, ProposalSoFar):
        sections = [ProposalSection(title=title, text=text) for title, text in event.sections]
        return "proposal", ProposalEvent(sections=sections)
    raise TypeError(f"Aviso desconocido: {type(event).__name__}")


def context_response() -> ContextResponse:
    """Los system prompts tal como se envían y las referencias tal como entran al del plan."""
    prompts = (
        ("inventario", INVENTORY_PROMPT_VERSION, get_inventory_prompt()),
        ("plan", PLAN_PROMPT_VERSION, get_plan_prompt()),
        ("horas", HOURS_PROMPT_VERSION, get_hours_prompt()),
    )
    return ContextResponse(
        prompts=[
            PromptOut(name=name, version=version, fingerprint=fingerprint(text), text=text)
            for name, version, text in prompts
        ],
        examples=[
            ExampleOut(title=example.plan.project_name, text=format_plan_example(n, example))
            for n, example in enumerate(ESTIMATION_EXAMPLES, start=1)
        ],
    )
