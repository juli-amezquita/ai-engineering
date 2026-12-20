"""Endpoints de sesiones conversacionales multi-turno y adjuntos (`multipart/form-data`).

- `POST /sessions`: crea una sesión vacía con UUID4 y devuelve `{"session_id": "..."}`.
- `GET /sessions/{session_id}`: devuelve el estado actual (`project_metadata` y turnos en ventana).
- `POST /sessions/{session_id}/estimate`: recibe `multipart/form-data` con `transcript` y
  `attachments` opcionales (PDF, DOCX, TXT, MD), aplica extracción local (Camino B) + guardrails,
  ejecuta la estimación usando el historial con ventana deslizante y actualiza `project_metadata`.
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status

from app.config import get_settings
from app.logging_config import log_event
from app.prompts.loader import UnknownPromptVersionError
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    DetailLevel,
    ErrorResponse,
    OutputFormat,
)
from app.schemas.sessions import (
    SessionCreateResponse,
    SessionDetailResponse,
    SessionEstimateResponse,
)
from app.services.attachments import AttachmentError, RawAttachment
from app.services.guardrails import GuardrailViolation
from app.services.llm_service import (
    EstimationError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.session_service import (
    InvalidTranscriptError,
    run_session_turn,
    session_detail_response,
)
from app.services.sessions import (
    SessionExpiredError,
    SessionNotFoundError,
    SessionStore,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sessions", tags=["Sesiones"])


def get_session_store(request: Request) -> SessionStore:
    """Devuelve el `SessionStore` de `app.state` (con creación perezosa si no corrió lifespan)."""
    store = getattr(request.app.state, "session_store", None)
    if store is None:
        settings = get_settings()
        store = SessionStore(max_turns=settings.SESSION_MAX_TURNS, ttl=settings.session_ttl)
        request.app.state.session_store = store
    return store


def _translate_error(error: Exception) -> HTTPException:
    if isinstance(error, SessionNotFoundError):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    if isinstance(error, SessionExpiredError):
        return HTTPException(status_code=status.HTTP_410_GONE, detail=str(error))
    if isinstance(error, AttachmentError):
        return HTTPException(status_code=error.status_code, detail=error.message)
    if isinstance(error, GuardrailViolation):
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error.message)
    if isinstance(error, UnknownPromptVersionError):
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    if isinstance(error, (InvalidTranscriptError, NotASoftwareProjectError)):
        return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error))
    if isinstance(error, (EstimationError, InvalidDraftError, ProviderRequestError)):
        return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(error))
    if isinstance(error, ProviderUnavailableError):
        return HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error))
    if isinstance(error, ProviderTimeoutError):
        return HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(error))
    if isinstance(error, ProviderAuthError):
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error de configuración del servicio IA.",
        )
    raise error


@router.post(
    "",
    response_model=SessionCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear una nueva sesión conversacional",
)
async def create_session(
    store: Annotated[SessionStore, Depends(get_session_store)],
) -> SessionCreateResponse:
    store.purge_expired()
    session = store.create()
    log_event(logger, "session.created", session_id=session.session_id, max_turns=store.max_turns)
    return SessionCreateResponse(session_id=session.session_id)


@router.get(
    "/{session_id}",
    response_model=SessionDetailResponse,
    responses={404: {"model": ErrorResponse}, 410: {"model": ErrorResponse}},
    summary="Consultar el estado y la memoria de una sesión",
)
async def get_session(
    session_id: str,
    store: Annotated[SessionStore, Depends(get_session_store)],
) -> SessionDetailResponse:
    try:
        session = store.get(session_id)
    except (SessionNotFoundError, SessionExpiredError) as error:
        raise _translate_error(error) from error
    return session_detail_response(session, store)


@router.post(
    "/{session_id}/estimate",
    response_model=SessionEstimateResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        410: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
    summary="Estimar un turno dentro de la sesión con adjuntos opcionales",
)
async def estimate_in_session(
    session_id: str,
    store: Annotated[SessionStore, Depends(get_session_store)],
    transcript: Annotated[str, Form(description="Transcripción o mensaje de seguimiento del turno")],
    attachments: Annotated[
        list[UploadFile] | None,
        File(description="Documentos complementarios opcionales (PDF, DOCX, TXT, MD)"),
    ] = None,
    detail_level: Annotated[DetailLevel, Form()] = DetailLevel.MEDIUM,
    output_format: Annotated[OutputFormat, Form()] = OutputFormat.PHASES_TABLE,
    prompt_version: Annotated[str, Form()] = DEFAULT_PROMPT_VERSION,
) -> SessionEstimateResponse:
    try:
        session = store.get(session_id)
        raw_attachments: list[RawAttachment] = []
        for upload in attachments or ():
            data = await upload.read()
            raw_attachments.append(
                RawAttachment(
                    filename=upload.filename or "documento",
                    content=data,
                    content_type=upload.content_type,
                )
            )
        settings = get_settings()
        return await run_session_turn(
            session,
            transcript=transcript,
            attachments=raw_attachments,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
            pii_mode=settings.PII_GUARDRAIL_MODE,
            store=store,
        )
    except (
        SessionNotFoundError,
        SessionExpiredError,
        AttachmentError,
        GuardrailViolation,
        UnknownPromptVersionError,
        InvalidTranscriptError,
        NotASoftwareProjectError,
        EstimationError,
        InvalidDraftError,
        ProviderRequestError,
        ProviderUnavailableError,
        ProviderTimeoutError,
        ProviderAuthError,
    ) as error:
        raise _translate_error(error) from error
