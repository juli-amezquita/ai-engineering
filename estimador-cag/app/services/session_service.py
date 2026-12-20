"""Orquestación de turnos conversacionales multi-turno con memoria y adjuntos (Sesión 5).

Cada llamada a `run_session_turn`:
1. Aplica los guardrails locales de entrada a `transcript` y extrae/sanitiza los adjuntos
   (Camino B con `pypdf` + `python-docx` + `guard_input`).
2. Recupera el historial acotado por la ventana deslizante (`ConversationHistory.to_messages_list`,
   máximo `MAX_TURNS = 6` pares previos) y el `ProjectMetadata` vigente de la sesión.
3. Ejecuta el pipeline de estimación (`inventory` → `catalog_hours` → `plan` → `pricing` →
   `reports`) inyectando `<project_metadata>` al final del system prompt y `<attached_documents>`
   en el mensaje del turno.
4. Actualiza `ProjectMetadata` con el actualizador híbrido de tres capas (base determinista del
   pipeline + extractor LLM ligero + validador/reconciliador con Política 1 de olvido).
5. Registra una versión compacta del turno en `ConversationHistory` (evitando arrastrar el texto
   íntegro de documentos largos en turnos futuros) y devuelve `SessionEstimateResponse`.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from app.logging_config import log_event
from app.prompts.loader import ensure_prompt_version
from app.schemas.estimation import DEFAULT_PROMPT_VERSION, DetailLevel, OutputFormat
from app.schemas.sessions import (
    SessionDetailResponse,
    SessionEstimateResponse,
    SessionTurnOut,
)
from app.services import llm_service
from app.services.attachments import ExtractedAttachment, RawAttachment, extract_attachments
from app.services.estimation_service import estimate_from_draft
from app.services.guardrails import DEFAULT_PII_MODE, PiiGuardrailMode, guard_input
from app.services.llm_port import ChatTurn, StructuredLLM
from app.services.llm_service import DraftResult, answered_by
from app.services.metadata_updater import update_project_metadata
from app.services.plan_service import generate_draft_from_inventory
from app.services.responses import estimate_response
from app.services.sessions import Session, SessionStore
from app.services.tracing import estimation_scope

logger = logging.getLogger(__name__)

MIN_TRANSCRIPT_CHARS = 10
MAX_TRANSCRIPT_CHARS = 200_000
_HISTORY_DOC_PREVIEW_CHARS = 400
_METADATA_DOC_EXCERPT_CHARS = 2_000


class InvalidTranscriptError(ValueError):
    """La transcripción o mensaje del turno está vacía o fuera de los límites admitidos."""


def _validate_transcript(raw_transcript: str) -> str:
    cleaned = (raw_transcript or "").strip()
    if len(cleaned) < MIN_TRANSCRIPT_CHARS:
        raise InvalidTranscriptError(
            f"La transcripción o mensaje del turno debe tener al menos {MIN_TRANSCRIPT_CHARS} caracteres."
        )
    if len(cleaned) > MAX_TRANSCRIPT_CHARS:
        raise InvalidTranscriptError(
            f"La transcripción supera el máximo de {MAX_TRANSCRIPT_CHARS:,} caracteres."
        )
    return cleaned


def build_chat_history(session: Session) -> tuple[ChatTurn, ...]:
    """Obtiene los turnos previos dentro de la ventana deslizante desde `to_messages_list`."""
    messages = session.history.to_messages_list("__system__")[1:]
    return tuple(
        ChatTurn(role=msg["role"], content=msg["content"])  # type: ignore[arg-type]
        for msg in messages
    )


def _compact_user_turn(transcript: str, attachments: Sequence[ExtractedAttachment]) -> str:
    """Representación compacta del turno de usuario para el historial (sin reenviar PDFs enteros)."""
    if not attachments:
        return transcript
    notes = []
    for doc in attachments:
        excerpt = " ".join(doc.text.split())
        if len(excerpt) > _HISTORY_DOC_PREVIEW_CHARS:
            excerpt = excerpt[: _HISTORY_DOC_PREVIEW_CHARS - 1].rstrip() + "…"
        notes.append(f"[Adjunto {doc.filename}: {excerpt}]")
    return f"{transcript}\n" + "\n".join(notes)


def _metadata_user_input(transcript: str, attachments: Sequence[ExtractedAttachment]) -> str:
    """Texto que recibe el actualizador de `ProjectMetadata` (incluye extracto de adjuntos)."""
    if not attachments:
        return transcript
    blocks = [transcript]
    for doc in attachments:
        excerpt = doc.text[:_METADATA_DOC_EXCERPT_CHARS].strip()
        blocks.append(f"--- attachment: {doc.filename} ---\n{excerpt}")
    return "\n\n".join(blocks)


def _compact_assistant_summary(
    project_name: str,
    project_type: str,
    duration_weeks: int,
    total_hours: float,
    total_price_usd: int,
    phase_names: Sequence[str],
    summary: str,
) -> str:
    """Resumen breve y libre de PII de la estimación para el historial y el extractor de memoria."""
    phases_text = ", ".join(phase_names) if phase_names else "sin etapas"
    return (
        f"Proyecto: {project_name} ({project_type}). "
        f"Duración: {duration_weeks} semanas; horas totales: {round(total_hours, 1)}; "
        f"precio estimado: {total_price_usd:,} USD. "
        f"Etapas: {phases_text}. Resumen: {summary}"
    )


def session_detail_response(session: Session, store: SessionStore) -> SessionDetailResponse:
    """Construye la vista de inspección de una sesión para `GET /sessions/{session_id}`."""
    return SessionDetailResponse(
        session_id=session.session_id,
        created_at=session.created_at,
        updated_at=session.updated_at,
        expires_at=session.expires_at(store.ttl),
        turn_count=session.total_turns,
        window_turns=len(session.history),
        max_turns=session.history.max_turns,
        project_metadata=session.project_metadata,
        recent_turns=[
            SessionTurnOut(
                turn_number=turn.turn_number,
                user_summary=turn.user_summary,
                assistant_summary=turn.assistant_summary,
                attachments=list(turn.attachments),
                created_at=turn.created_at,
            )
            for turn in session.history.turns
        ],
    )


async def run_session_turn(
    session: Session,
    *,
    transcript: str,
    attachments: Sequence[RawAttachment] = (),
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    prompt_version: str = DEFAULT_PROMPT_VERSION,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
    store: SessionStore | None = None,
    llm: StructuredLLM | None = None,
) -> SessionEstimateResponse:
    """Ejecuta un turno completo de estimación dentro de una sesión multi-turno."""
    ensure_prompt_version("estimation", prompt_version)
    cleaned_transcript = _validate_transcript(transcript)

    with estimation_scope() as estimation_id:
        safe_transcript = guard_input(cleaned_transcript, field="transcript", pii_mode=pii_mode)
        extracted_docs = extract_attachments(attachments, pii_mode=pii_mode)
        chat_history = build_chat_history(session)
        history_turns_sent = len(chat_history) // 2

        log_event(
            logger,
            "session.turn.started",
            session_id=session.session_id,
            turn_number=session.total_turns + 1,
            history_turns_sent=history_turns_sent,
            attachments_count=len(extracted_docs),
            has_project_metadata=session.project_metadata.has_facts,
        )

        draft_result = await generate_draft_from_inventory(
            safe_transcript,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
            project_metadata=session.project_metadata,
            attached_documents=extracted_docs,
            history=chat_history,
        )
        estimation = estimate_from_draft(
            draft_result,
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
            pii_mode=pii_mode,
        )

        assistant_summary = _compact_assistant_summary(
            project_name=draft_result.draft.project_name,
            project_type=draft_result.draft.project_type,
            duration_weeks=estimation.pricing.plan.duration_weeks,
            total_hours=estimation.pricing.total_hours,
            total_price_usd=estimation.pricing.statement.price,
            phase_names=[phase.name for phase in estimation.pricing.plan.phases],
            summary=draft_result.draft.project_summary,
        )

        metadata_result = await update_project_metadata(
            session.project_metadata,
            user_turn=_metadata_user_input(safe_transcript, extracted_docs),
            assistant_summary=assistant_summary,
            inventory=draft_result.inventory,
            draft=draft_result.draft,
            llm=llm if llm is not None else llm_service.get_llm(),
        )

        # Incluir la llamada del extractor de memoria en el registro de llamadas y costo del turno.
        if metadata_result.call is not None:
            all_calls = (*draft_result.calls, metadata_result.call)
            updated_draft = DraftResult(
                draft=draft_result.draft,
                provider=answered_by(all_calls),
                calls=all_calls,
                scope_changes=draft_result.scope_changes,
                inventory=draft_result.inventory,
            )
            estimation = estimate_from_draft(
                updated_draft,
                detail_level=detail_level,
                output_format=output_format,
                prompt_version=prompt_version,
                pii_mode=pii_mode,
            )

        session.project_metadata = metadata_result.metadata
        session.total_turns += 1
        attachment_summaries = tuple(doc.to_summary() for doc in extracted_docs)
        session.history.add_turn(
            turn_number=session.total_turns,
            user_content=_compact_user_turn(safe_transcript, extracted_docs),
            assistant_content=assistant_summary,
            user_summary=safe_transcript[:180],
            assistant_summary=assistant_summary[:220],
            attachments=attachment_summaries,
        )
        if store is not None:
            store.touch(session)

        response_payload = estimate_response(estimation)
        log_event(
            logger,
            "session.turn.finished",
            session_id=session.session_id,
            estimation_id=estimation_id,
            turn_number=session.total_turns,
            history_turns_sent=history_turns_sent,
            window_turns=len(session.history),
            attachments_count=len(attachment_summaries),
            metadata_used_llm=metadata_result.used_llm,
            cost_usd=response_payload.estimated_cost_usd,
            latency_ms=response_payload.latency_ms,
        )

        return SessionEstimateResponse(
            session_id=session.session_id,
            turn_number=session.total_turns,
            history_turns_sent=history_turns_sent,
            max_turns=session.history.max_turns,
            attachments_processed=list(attachment_summaries),
            project_metadata=session.project_metadata,
            result=response_payload,
        )
