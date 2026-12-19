"""Endpoints de estimación: las preguntas, la estimación y el historial.

- `POST /api/v1/estimate/questions` hace solo el inventario, guarda la estimación y devuelve su
  `estimation_id` con lo que hay que preguntarle a la consultora: lo que la reunión dejó abierto y
  los datos que faltan.
- `POST /api/v1/estimate` recibe ese `estimation_id` con las respuestas y devuelve la estimación,
  sin volver a recibir la transcripción. Python escribe las respuestas como cambios de alcance, así
  que la consultora nunca redacta instrucciones para el modelo.
- `GET /api/v1/estimates` es el historial, y `GET /api/v1/estimates/{id}` una estimación completa.
- `POST /api/v1/estimates/{id}/retry` reintenta una que falló, desde donde falló.
- `DELETE /api/v1/estimates/{id}` la borra, con su transcripción.
- `POST /api/v1/estimate/questions/stream` y `POST /api/v1/estimate/stream` hacen lo mismo que sus
  versiones normales, pero responden con Server-Sent Events: el avance mientras el modelo escribe
  y, al final, el mismo resultado (app/schemas/stream.py). Es lo que usa la interfaz.
- `GET /api/v1/context` devuelve el contexto CAG que recibe el modelo, de solo lectura.

El router solo hace de capa HTTP: valida el request, llama al historial
(app/services/estimation_runs.py) y traduce cada fallo a un código HTTP. El prefijo /api/v1 lo pone
main.py.

El estimador y la revisión se inyectan con `Depends`, así los tests los sustituyen con
`app.dependency_overrides` y prueban los endpoints sin llamar al modelo ni tener una API key. El
repositorio es el que abrió main.py al arrancar.

| Situación | Código |
|---|---|
| El body no es válido, por ejemplo una transcripción vacía o un identificador que no es UUID (FastAPI) | 422 |
| La transcripción no describe un proyecto de software | 422 |
| No existe la estimación, o ya se borró | 404 |
| La estimación está en curso, ya está completa, o no se puede reintentar porque no falló | 409 |
| El modelo devolvió algo que no sirve como estimación | 502 |
| El proveedor está saturado, limita las peticiones o no responde, y el respaldo tampoco | 503 |
| El proveedor tardó demasiado | 504 |
| El proveedor rechazó la petición | 502 |
| La API key no es válida o no tiene permisos | 500, sin dar detalles |

Los errores son los del puerto del LLM (app/services/llm_port.py), no los de un SDK: el router no
sabe qué proveedor respondió.

En streaming, la respuesta ya salió con 200 cuando empieza el stream, y ese código no se puede
cambiar. Por eso lo que se puede comprobar antes se comprueba antes de abrirlo: el cuerpo (422) y,
en la estimación, que exista y se pueda tomar (404 y 409). Lo que falla después llega como un
evento `error` con el código que tendría la versión normal. La estimación corre en una tarea
aparte: si el cliente se va a la mitad, termina igual y queda guardada en el historial, porque las
llamadas al modelo ya se están pagando. FastAPI manda un comentario `: ping` cada 15 segundos sin
eventos, así que los silencios mientras el modelo piensa no dejan la conexión muda.
"""

import asyncio
import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel

from app.config import get_settings
from app.logging_config import log_event
from app.prompts.loader import UnknownPromptVersionError, ensure_prompt_version
from app.schemas.context import ContextResponse
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    DetailLevel,
    ErrorResponse,
    EstimateRequest,
    EstimateResponse,
    EstimationDetail,
    HistoryResponse,
    OutputFormat,
    QuestionsRequest,
    QuestionsResponse,
)
from app.schemas.stream import StreamErrorEvent
from app.services.documents import UNEXPECTED_ERROR
from app.services.estimation_runs import (
    EstimationConflictError,
    EstimationNotFoundError,
    EstimationRuns,
    Estimator,
    Reviewer,
)
from app.services.estimation_service import estimate, review_scope
from app.services.guardrails import GuardrailViolation, guard_input, guard_optional_input
from app.services.llm_service import (
    EstimationError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.progress import EventCallback, ProgressEvent
from app.services.repository_port import EstimationRecord
from app.services.responses import context_response, progress_event
from app.services.scope_questions import ScopeAnswer

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Estimaciones"])

T = TypeVar("T")


def get_estimator() -> Estimator:
    """El estimador real. Los tests lo sustituyen por uno que no llama al modelo."""
    return estimate


def get_reviewer() -> Reviewer:
    """La revisión del alcance real. Los tests la sustituyen por una que no llama al modelo."""
    return review_scope


def get_runs(
    request: Request,
    reviewer: Annotated[Reviewer, Depends(get_reviewer)],
    estimator: Annotated[Estimator, Depends(get_estimator)],
) -> EstimationRuns:
    """El historial, con el repositorio que abrió main.py al arrancar."""
    settings = get_settings()
    return EstimationRuns(
        request.app.state.repository,
        reviewer,
        estimator,
        retention_days=settings.RETENTION_DAYS,
        pii_mode=settings.PII_GUARDRAIL_MODE,
    )


Runs = Annotated[EstimationRuns, Depends(get_runs)]


def _error(status_code: int, detail: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail=detail)


NOT_FOUND = {404: {"model": ErrorResponse, "description": "No existe la estimación, o ya se borró"}}
CONFLICT = {409: {"model": ErrorResponse, "description": "La estimación no está en un estado que lo permita"}}
RESPONSES: dict[int | str, dict] = {
    400: {"model": ErrorResponse, "description": "Entrada bloqueada por guardrail (inyección o PII)"},
    422: {"model": ErrorResponse, "description": "Transcripción inválida, versión desconocida o no es software"},
    500: {"model": ErrorResponse, "description": "Error de configuración del servidor"},
    502: {"model": ErrorResponse, "description": "El modelo devolvió algo que no sirve"},
    503: {"model": ErrorResponse, "description": "El proveedor del LLM no está disponible"},
    504: {"model": ErrorResponse, "description": "El proveedor del LLM tardó demasiado"},
}


PromptVersionQuery = Annotated[
    str,
    Query(description="Versión de la plantilla del prompt de estimación (por ejemplo `v1` o `v2`)"),
]


@router.post(
    "/estimate",
    response_model=EstimateResponse,
    summary="Estima un proyecto ya revisado, con las respuestas a sus preguntas",
    description=(
        "Recibe el `estimation_id` que devolvió POST /api/v1/estimate/questions y las respuestas. "
        "Si las respuestas cambian el alcance, el modelo repite el inventario con ellas; si no, usa "
        "el que ya está guardado. Después, con las estimaciones de referencia (CAG), el modelo "
        "reparte las horas del catálogo en etapas y redacta la propuesta. Python calcula el "
        "cronograma, los costos, el precio y los márgenes, y escribe el informe interno y la "
        "propuesta para el cliente. La estimación queda guardada, completa o fallida."
    ),
    responses={**RESPONSES, **NOT_FOUND, **CONFLICT},
)
async def create_estimate(
    request: EstimateRequest,
    runs: Runs,
    prompt_version: PromptVersionQuery = DEFAULT_PROMPT_VERSION,
) -> EstimateResponse:
    try:
        ensure_prompt_version("estimation", prompt_version)
    except UnknownPromptVersionError as error:
        raise _error(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error
    answers = [ScopeAnswer(answer.question, answer.answer) for answer in request.answers]
    return await _run(
        runs.estimate(
            str(request.estimation_id),
            answers,
            detail_level=request.detail_level,
            output_format=request.output_format,
            prompt_version=prompt_version,
        )
    )


@router.post(
    "/estimate/questions",
    response_model=QuestionsResponse,
    summary="Guarda la transcripción y devuelve lo que hay que preguntar antes de estimar",
    description=(
        "Una llamada al LLM: el inventario de alcance. Guarda la estimación y devuelve su "
        "`estimation_id`, con lo que la reunión dejó abierto (sus opciones y lo que no se estima "
        "sin respuesta) y los datos de la lista que la reunión no dio. Las respuestas van después "
        "en `answers` de POST /api/v1/estimate, con el mismo `estimation_id`."
    ),
    responses=RESPONSES,
)
async def create_questions(request: QuestionsRequest, runs: Runs) -> QuestionsResponse:
    return await _run(runs.ask(request.transcription, request.scope_changes, request.name))


@router.get(
    "/estimates",
    response_model=HistoryResponse,
    summary="El historial de estimaciones",
    description=(
        "De la más reciente a la más antigua, sin la transcripción ni los informes. Cada una se "
        "borra sola a los RETENTION_DAYS días de creada."
    ),
)
async def list_estimates(
    runs: Runs, limit: Annotated[int, Query(ge=1, le=200, description="Cuántas devolver")] = 50
) -> HistoryResponse:
    return HistoryResponse(estimations=await runs.history(limit))


@router.get(
    "/estimates/{estimation_id}",
    response_model=EstimationDetail,
    summary="Una estimación guardada, completa",
    description="La transcripción, las preguntas, las respuestas y, si está completa, el resultado.",
    responses=NOT_FOUND,
)
async def get_estimate(estimation_id: UUID, runs: Runs) -> EstimationDetail:
    return await _run(runs.get(str(estimation_id)))


@router.post(
    "/estimates/{estimation_id}/retry",
    response_model=EstimateResponse,
    summary="Reintenta una estimación que falló, desde donde falló",
    description=(
        "Con las mismas respuestas. No vuelve a leer la reunión: usa el inventario guardado y, si "
        "las respuestas ya lo habían cambiado, también ese. Si falló el plan, solo se repite el plan."
    ),
    responses={**RESPONSES, **NOT_FOUND, **CONFLICT},
)
async def retry_estimate(estimation_id: UUID, runs: Runs) -> EstimateResponse:
    return await _run(runs.retry(str(estimation_id)))


@router.delete(
    "/estimates/{estimation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Borra una estimación, con su transcripción",
    responses=NOT_FOUND,
)
async def delete_estimate(estimation_id: UUID, runs: Runs) -> Response:
    await _run(runs.delete(str(estimation_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


async def _run(call: Awaitable[T]) -> T:
    """Espera al servicio y traduce cada fallo a un código HTTP."""
    try:
        return await call
    except Exception as error:
        http_error = _http_error(error)
        if http_error is None:
            raise
        raise http_error from error


def _http_error(error: Exception) -> HTTPException | None:
    """El código HTTP y el mensaje de un fallo del servicio; None si es inesperado."""
    if isinstance(error, GuardrailViolation):
        return _error(status.HTTP_400_BAD_REQUEST, f"[{error.reason}] {error.message}")
    if isinstance(error, EstimationNotFoundError):
        return _error(status.HTTP_404_NOT_FOUND, str(error))
    if isinstance(error, EstimationConflictError):
        return _error(status.HTTP_409_CONFLICT, str(error))
    if isinstance(error, (NotASoftwareProjectError, UnknownPromptVersionError)):
        detail = (
            str(error)
            if isinstance(error, UnknownPromptVersionError)
            else f"La transcripción no describe un proyecto de software: {error}"
        )
        return _error(status.HTTP_422_UNPROCESSABLE_CONTENT, detail)
    if isinstance(error, (EstimationError, InvalidDraftError)):
        logger.warning("Respuesta del modelo inservible: %s", error)
        return _error(status.HTTP_502_BAD_GATEWAY, str(error))
    if isinstance(error, ProviderAuthError):
        logger.error("El proveedor %s rechazó la API key (%s)", error.provider, error.status_code)
        detail = "Error de configuración del servidor con el proveedor del LLM"
        return _error(status.HTTP_500_INTERNAL_SERVER_ERROR, detail)
    if isinstance(error, ProviderUnavailableError):
        logger.warning("Proveedor no disponible: %s", error)
        detail = "El proveedor del LLM no está disponible. Inténtalo de nuevo en unos minutos"
        return _error(status.HTTP_503_SERVICE_UNAVAILABLE, detail)
    if isinstance(error, ProviderTimeoutError):
        detail = "El proveedor del LLM tardó demasiado en responder"
        return _error(status.HTTP_504_GATEWAY_TIMEOUT, detail)
    if isinstance(error, ProviderRequestError):
        logger.error("El proveedor %s rechazó la petición (%s)", error.provider, error.status_code)
        code = f" ({error.status_code})" if error.status_code else ""
        detail = f"El proveedor del LLM rechazó la petición{code}"
        return _error(status.HTTP_502_BAD_GATEWAY, detail)
    return None


# ---------------------------------------------------------------------------
# Streaming
# ---------------------------------------------------------------------------

# Las estimaciones que corren detrás de un stream. Guardarlas evita que Python las recoja si el
# cliente se va antes de que terminen.
_running: set[asyncio.Task] = set()


async def _stream(work: Callable[[EventCallback], Awaitable[BaseModel]]) -> AsyncIterator[ServerSentEvent]:
    """Corre `work` en una tarea aparte y manda su avance, y después su resultado o su error."""
    queue: asyncio.Queue[ServerSentEvent | None] = asyncio.Queue()

    def on_event(event: ProgressEvent) -> None:
        name, data = progress_event(event)
        queue.put_nowait(ServerSentEvent(event=name, data=data))

    async def run() -> None:
        try:
            result = await work(on_event)
        except Exception as error:  # noqa: BLE001 - todo fallo llega al cliente como evento
            queue.put_nowait(_error_event(error))
        else:
            queue.put_nowait(ServerSentEvent(event="result", data=result))
        finally:
            queue.put_nowait(None)

    task = asyncio.create_task(run())
    _running.add(task)
    task.add_done_callback(_running.discard)
    while (event := await queue.get()) is not None:
        yield event


def _error_event(error: Exception) -> ServerSentEvent:
    http_error = _http_error(error)
    if http_error is None:  # de lo inesperado, solo el tipo: su mensaje podría citar la reunión
        log_event(logger, "api.stream.failed", logging.ERROR, error=type(error).__name__)
        data = StreamErrorEvent(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=UNEXPECTED_ERROR)
    else:
        data = StreamErrorEvent(status_code=http_error.status_code, detail=http_error.detail)
    return ServerSentEvent(event="error", data=data)


STREAM_DESCRIPTION = (
    " Responde con Server-Sent Events: `step_started`, `step_done`, `requirements` y `proposal` "
    "mientras el modelo escribe, y al final `result`, con lo mismo que la versión normal, o `error`, "
    "con el código que tendría la versión normal (ver app/schemas/stream.py)."
)


def guarded_questions(request: QuestionsRequest, runs: Runs) -> tuple[str, str | None, str | None]:
    """Ejecuta los guardrails de entrada antes de abrir el stream, devolviendo 400 HTTP si bloquea."""
    try:
        transcription = guard_input(request.transcription, field="transcription", pii_mode=runs.pii_mode)
        scope_changes = guard_optional_input(request.scope_changes, field="scope_changes", pii_mode=runs.pii_mode)
    except GuardrailViolation as error:
        raise _error(status.HTTP_400_BAD_REQUEST, f"[{error.reason}] {error.message}") from error
    return transcription, scope_changes, request.name


@router.post(
    "/estimate/questions/stream",
    response_class=EventSourceResponse,
    summary="Las preguntas antes de estimar, con el avance en streaming",
    description="Lo mismo que POST /api/v1/estimate/questions." + STREAM_DESCRIPTION,
    responses={400: RESPONSES[400], 422: RESPONSES[422]},
)
async def stream_questions(
    clean: Annotated[tuple[str, str | None, str | None], Depends(guarded_questions)], runs: Runs
) -> AsyncIterator[ServerSentEvent]:
    transcription, scope_changes, name = clean

    async def work(on_event: EventCallback) -> QuestionsResponse:
        return await runs.ask(transcription, scope_changes, name, on_event)

    async for event in _stream(work):
        yield event


async def claimed(
    request: EstimateRequest,
    runs: Runs,
    prompt_version: PromptVersionQuery = DEFAULT_PROMPT_VERSION,
) -> tuple[EstimationRecord, DetailLevel, OutputFormat, str]:
    """Valida la versión y toma la estimación antes de abrir el stream (422, 404 o 409 HTTP)."""
    try:
        ensure_prompt_version("estimation", prompt_version)
    except UnknownPromptVersionError as error:
        raise _error(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error
    answers = [ScopeAnswer(answer.question, answer.answer) for answer in request.answers]
    record = await _run(runs.claim(str(request.estimation_id), answers))
    return record, request.detail_level, request.output_format, prompt_version


@router.post(
    "/estimate/stream",
    response_class=EventSourceResponse,
    summary="Estima un proyecto ya revisado, con el avance en streaming",
    description="Lo mismo que POST /api/v1/estimate." + STREAM_DESCRIPTION,
    responses={422: RESPONSES[422], **NOT_FOUND, **CONFLICT},
)
async def stream_estimate(
    taken: Annotated[tuple[EstimationRecord, DetailLevel, OutputFormat, str], Depends(claimed)], runs: Runs
) -> AsyncIterator[ServerSentEvent]:
    record, detail_level, output_format, prompt_version = taken

    async def work(on_event: EventCallback) -> EstimateResponse:
        return await runs.run(
            record,
            on_event,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )

    async for event in _stream(work):
        yield event


@router.get(
    "/context",
    response_model=ContextResponse,
    tags=["Contexto"],
    summary="El contexto CAG que recibe el modelo",
    description=(
        "Los tres system prompts tal como se envían, con su versión y su huella, y las tres "
        "estimaciones de referencia tal como entran al del plan. De solo lectura y sin dinero."
    ),
)
async def get_context() -> ContextResponse:
    return context_response()
