"""El historial de estimaciones: guarda cada una y la retoma donde quedó.

Es lo que llama el router. Une el servicio de estimación (app/services/estimation_service.py), que
llama al modelo y calcula, con el repositorio (app/services/repository_port.py), que guarda:
- `ask` hace la revisión del alcance y guarda la estimación como `revisada`, con la transcripción,
  el inventario y las preguntas. Su identificador es el mismo que une sus llamadas en el log.
- `estimate` toma la estimación con el bloqueo del repositorio, estima con las respuestas y guarda
  el resultado. Si falla, la deja `fallida`, con el error y lo que alcanzó a hacer. Son dos pasos,
  `claim` y `run`, que el endpoint en streaming llama por separado: así responde 404 o 409 antes
  de abrir el stream.
- `retry` vuelve a estimar una que falló, con las mismas respuestas. No vuelve a leer la reunión:
  usa el inventario guardado y, si las respuestas ya lo habían cambiado, también ese. Si falló el
  plan, solo se repite el plan.
- `history`, `get` y `delete` leen y borran.

`ask`, `estimate` y `run` aceptan `on_event`, que recibe el avance mientras el modelo escribe
(app/services/progress.py). Lo usa el endpoint en streaming; la estimación es la misma sin él.

Decisiones:
- El bloqueo se toma y se guarda antes de llamar al modelo, para que dos clics, o dos pestañas, no
  paguen dos veces la misma estimación. Si la petición que la tomó se cae a la mitad, la estimación
  queda `estimando`, y a los 30 minutos otra petición puede tomarla.
- El resultado se guarda tal como lo devolvió la API (app/services/responses.py): leer una
  estimación del historial devuelve lo mismo que devolvió al estimarla.
- La transcripción trae datos de empleados, así que cada estimación se borra a los
  `RETENTION_DAYS` días de creada (90 por defecto). El borrado corre al arrancar el servidor, al
  crear una estimación y al abrir el historial; también se puede borrar una a mano.
- El texto de la transcripción y de los informes vive solo aquí: el log lleva datos de control.
- Si la caché de respuestas está encendida (app/services/response_cache.py), una estimación que
  falla o se borra se lleva sus respuestas de la caché: el reintento vuelve a llamar al modelo, y
  lo que el modelo respondió sobre esa reunión no se queda guardado aparte. Las respuestas
  vencidas se borran con las estimaciones viejas.
"""

import logging
from collections.abc import Awaitable, Callable, Collection, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from app.logging_config import log_event
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    DetailLevel,
    EstimateResponse,
    EstimationDetail,
    EstimationOverview,
    OutputFormat,
    QuestionsResponse,
)
from app.services.documents import (
    SCHEMA_VERSION,
    answer_document,
    answer_from,
    call_document,
    calls_cost,
    error_document,
    inventory_document,
    inventory_from,
    question_document,
    review_from,
)
from app.services.estimation_service import EstimationResult, ScopeReview, estimate, review_scope
from app.services.guardrails import (
    DEFAULT_PII_MODE,
    PiiGuardrailMode,
    guard_input,
    guard_optional_input,
)
from app.services.inventory_service import InventoryResult
from app.services.progress import EventCallback
from app.services.repository_port import EstimationRecord, EstimationRepository, Status
from app.services.response_cache import forget_estimation, purge_expired_responses
from app.services.responses import detail, estimate_response, overview, questions_response
from app.services.scope_questions import ScopeAnswer
from app.services.tracing import estimation_scope, new_estimation_id

logger = logging.getLogger(__name__)

DEFAULT_RETENTION_DAYS = 90
STALE_AFTER = timedelta(minutes=30)  # una estimación tarda unos minutos; si sigue tomada, se cayó

Reviewer = Callable[..., Awaitable[ScopeReview]]
Estimator = Callable[..., Awaitable[EstimationResult]]


class EstimationNotFoundError(LookupError):
    def __init__(self, estimation_id: str):
        super().__init__(f"No existe la estimación {estimation_id}. Puede que se haya borrado.")


class EstimationConflictError(RuntimeError):
    """La estimación está en un estado que no permite lo que se pidió."""


CONFLICTS = {
    Status.ESTIMATING: "La estimación {id} está en curso. Espera a que termine.",
    Status.COMPLETE: "La estimación {id} ya está completa. Para estimar otra vez, pide las preguntas de nuevo.",
    Status.REVIEWED: "La estimación {id} todavía no se ha estimado: usa POST /api/v1/estimate.",
    Status.FAILED: "La estimación {id} falló: usa POST /api/v1/estimates/{id}/retry.",
}


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass
class EstimationRuns:
    repository: EstimationRepository
    reviewer: Reviewer = review_scope
    estimator: Estimator = estimate
    retention_days: int = DEFAULT_RETENTION_DAYS
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE
    clock: Callable[[], datetime] = field(default=_now)

    async def ask(
        self,
        transcription: str,
        scope_changes: str | None = None,
        name: str | None = None,
        on_event: EventCallback | None = None,
    ) -> QuestionsResponse:
        """La revisión del alcance, guardada como una estimación `revisada`."""
        transcription = guard_input(transcription, field="transcription", pii_mode=self.pii_mode)
        scope_changes = guard_optional_input(scope_changes, field="scope_changes", pii_mode=self.pii_mode)
        await self.purge()
        with estimation_scope(new_estimation_id()) as estimation_id:
            try:
                review = await self.reviewer(transcription, scope_changes, on_event=on_event)
            except Exception:
                await forget_estimation(estimation_id, "fallida")
                raise
            now = self.clock()
            await self.repository.add(EstimationRecord(
                id=estimation_id,
                status=Status.REVIEWED,
                transcription=transcription,
                review=inventory_document(review.inventory),
                created_at=now,
                updated_at=now,
                schema_version=SCHEMA_VERSION,
                name=name,
                scope_changes=scope_changes,
                questions=[question_document(question) for question in review.questions],
                calls=[call_document(call) for call in review.inventory.calls],
            ))
            log_event(logger, "estimation.saved", status=Status.REVIEWED.value)
            return questions_response(review, estimation_id, name)

    async def estimate(
        self,
        estimation_id: str,
        answers: Sequence[ScopeAnswer] = (),
        on_event: EventCallback | None = None,
        *,
        detail_level: DetailLevel = DetailLevel.MEDIUM,
        output_format: OutputFormat = OutputFormat.PHASES_TABLE,
        prompt_version: str = DEFAULT_PROMPT_VERSION,
    ) -> EstimateResponse:
        """Estima con las respuestas. Sirve para una `revisada` y también para una `fallida`."""
        record = await self.claim(estimation_id, answers)
        return await self.run(
            record,
            on_event,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )

    async def claim(self, estimation_id: str, answers: Sequence[ScopeAnswer] = ()) -> EstimationRecord:
        """Toma una estimación `revisada` o `fallida` para estimarla con estas respuestas."""
        clean_answers = [
            ScopeAnswer(
                guard_input(answer.question, field="answer_question", pii_mode=self.pii_mode),
                guard_input(answer.answer, field="answer", pii_mode=self.pii_mode),
            )
            for answer in answers
        ]
        documents = [answer_document(answer) for answer in clean_answers]
        return await self._claim(estimation_id, (Status.REVIEWED, Status.FAILED), answers=documents)

    async def retry(self, estimation_id: str) -> EstimateResponse:
        """Vuelve a estimar una que falló, con las respuestas que tenía."""
        record = await self._claim(estimation_id, (Status.FAILED,))
        return await self.run(record)

    async def history(self, limit: int) -> list[EstimationOverview]:
        await self.purge()
        return [overview(record, self.retention_days) for record in await self.repository.recent(limit)]

    async def get(self, estimation_id: str) -> EstimationDetail:
        record = await self.repository.get(estimation_id)
        if record is None:
            raise EstimationNotFoundError(estimation_id)
        return detail(record, self.retention_days)

    async def delete(self, estimation_id: str) -> None:
        if not await self.repository.delete(estimation_id):
            raise EstimationNotFoundError(estimation_id)
        with estimation_scope(estimation_id):
            await forget_estimation(estimation_id, "borrada")
            log_event(logger, "estimation.deleted")

    async def purge(self) -> int:
        """Borra las que pasaron los días de retención, y las respuestas vencidas de la caché.
        Devuelve cuántas estimaciones borró."""
        now = self.clock()
        await purge_expired_responses(now)
        deleted = await self.repository.delete_created_before(now - timedelta(days=self.retention_days))
        if deleted:
            log_event(logger, "estimations.purged", deleted=deleted, retention_days=self.retention_days)
        return deleted

    async def _claim(
        self, estimation_id: str, statuses: Collection[Status], answers: list | None = None
    ) -> EstimationRecord:
        now = self.clock()
        record = await self.repository.claim(
            estimation_id, statuses=statuses, stale_before=now - STALE_AFTER, now=now, answers=answers
        )
        if record is not None:
            return record
        current = await self.repository.get(estimation_id)
        if current is None:
            raise EstimationNotFoundError(estimation_id)
        with estimation_scope(estimation_id):
            log_event(logger, "estimation.conflict", logging.WARNING, status=current.status.value)
        raise EstimationConflictError(CONFLICTS[current.status].format(id=estimation_id))

    async def run(
        self,
        record: EstimationRecord,
        on_event: EventCallback | None = None,
        *,
        detail_level: DetailLevel = DetailLevel.MEDIUM,
        output_format: OutputFormat = OutputFormat.PHASES_TABLE,
        prompt_version: str = DEFAULT_PROMPT_VERSION,
    ) -> EstimateResponse:
        """Estima una estimación ya tomada con `claim` y guarda lo que pase."""
        saved = inventory_from(record.inventory) if record.inventory is not None else None
        replaced_cost = 0.0  # lo que costó un inventario guardado que se rehízo con otras respuestas

        async def keep_inventory(inventory: InventoryResult) -> None:
            nonlocal replaced_cost
            if saved is not None:
                replaced_cost += calls_cost(saved.calls) or 0.0
            await self.repository.save_inventory(record.id, inventory_document(inventory), now=self.clock())

        with estimation_scope(record.id):
            try:
                result = await self.estimator(
                    record.transcription,
                    record.scope_changes,
                    review=review_from(record),
                    answers=[answer_from(answer) for answer in record.answers],
                    inventory=saved,
                    on_inventory=keep_inventory,
                    on_event=on_event,
                    detail_level=detail_level,
                    output_format=output_format,
                    prompt_version=prompt_version,
                )
            except Exception as error:
                # Lo que cobró el proveedor por respuestas que llegaron y no sirvieron (llm_port.LLMError)
                discarded = replaced_cost + getattr(error, "cost_usd", 0.0)
                await self.repository.fail(
                    record.id, error_document(error), discarded_cost_usd=discarded, now=self.clock()
                )
                await forget_estimation(record.id, "fallida")
                log_event(logger, "estimation.saved", status=Status.FAILED.value, error=type(error).__name__)
                raise
            response = estimate_response(result)
            await self.repository.complete(
                record.id,
                response.model_dump(mode="json"),
                [call_document(call) for call in result.llm.calls],
                discarded_cost_usd=replaced_cost,
                now=self.clock(),
            )
            log_event(logger, "estimation.saved", status=Status.COMPLETE.value)
            return response
