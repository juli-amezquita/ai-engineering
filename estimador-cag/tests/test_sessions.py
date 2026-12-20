"""Tests unitarios de sesiones conversacionales, `ProjectMetadata` y ventana deslizante (Parte 1)."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.schemas.sessions import ProjectMetadata, SessionAttachmentSummary
from app.services.sessions import (
    DEFAULT_MAX_TURNS,
    ConversationHistory,
    SessionExpiredError,
    SessionNotFoundError,
    SessionStore,
)


class MutableClock:
    """Reloj determinista para probar TTL sin pausas reales."""

    def __init__(self, start: datetime) -> None:
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, delta: timedelta) -> None:
        self.current += delta


# ---------------------------------------------------------------------------
# ProjectMetadata
# ---------------------------------------------------------------------------


def test_project_metadata_starts_empty_without_facts():
    metadata = ProjectMetadata()
    assert metadata.project_name is None
    assert metadata.assumed_team_size is None
    assert metadata.mentioned_technologies == []
    assert metadata.agreed_scope == []
    assert metadata.explicit_constraints == []
    assert metadata.rejected_options == []
    assert metadata.has_facts is False


def test_project_metadata_cleans_deduplicates_and_detects_facts():
    metadata = ProjectMetadata(
        project_name="  Portal   MSHA  ",
        assumed_team_size=5,
        mentioned_technologies=["FastAPI", "fastapi", "  PostgreSQL  ", ""],
        agreed_scope=["App offline", "app offline", "Panel EHS"],
        explicit_constraints=["Plazo de 16 semanas"],
        rejected_options=["Firebase", "firebase"],
    )
    assert metadata.project_name == "Portal MSHA"
    assert metadata.assumed_team_size == 5
    assert metadata.mentioned_technologies == ["FastAPI", "PostgreSQL"]
    assert metadata.agreed_scope == ["App offline", "Panel EHS"]
    assert metadata.rejected_options == ["Firebase"]
    assert metadata.has_facts is True


def test_project_metadata_treats_blank_name_as_none():
    metadata = ProjectMetadata(project_name="   ")
    assert metadata.project_name is None
    assert metadata.has_facts is False


@pytest.mark.parametrize("bad_size", [0, -3, 201])
def test_project_metadata_rejects_implausible_team_size(bad_size: int):
    with pytest.raises(ValidationError):
        ProjectMetadata(assumed_team_size=bad_size)


# ---------------------------------------------------------------------------
# ConversationHistory y ventana deslizante
# ---------------------------------------------------------------------------


def test_conversation_history_defaults_to_six_turns_and_preserves_system_prompt():
    history = ConversationHistory()
    assert history.max_turns == DEFAULT_MAX_TURNS == 6

    messages = history.to_messages_list("SYSTEM_PROMPT_V1")
    assert messages == [{"role": "system", "content": "SYSTEM_PROMPT_V1"}]


def test_conversation_history_trims_oldest_pairs_beyond_max_turns():
    history = ConversationHistory(max_turns=6)

    for index in range(1, 9):
        history.add_turn(
            turn_number=index,
            user_content=f"Turno usuario {index}",
            assistant_content=f"Respuesta asistente {index}",
        )

    assert len(history) == 6
    assert [turn.turn_number for turn in history.turns] == [3, 4, 5, 6, 7, 8]

    messages = history.to_messages_list("SYSTEM_CON_METADATA_ACTUAL")
    assert messages[0] == {"role": "system", "content": "SYSTEM_CON_METADATA_ACTUAL"}
    # 1 system + 6 pares (user + assistant) = 13 mensajes
    assert len(messages) == 1 + 6 * 2
    assert messages[1] == {"role": "user", "content": "Turno usuario 3"}
    assert messages[2] == {"role": "assistant", "content": "Respuesta asistente 3"}
    assert messages[-2] == {"role": "user", "content": "Turno usuario 8"}
    assert messages[-1] == {"role": "assistant", "content": "Respuesta asistente 8"}


def test_conversation_history_regenerates_system_prompt_dynamically_each_call():
    history = ConversationHistory(max_turns=2)
    history.add_turn(turn_number=1, user_content="u1", assistant_content="a1")

    first = history.to_messages_list("SYSTEM_TURNO_1")
    second = history.to_messages_list("SYSTEM_TURNO_2_ACTUALIZADO")

    assert first[0]["content"] == "SYSTEM_TURNO_1"
    assert second[0]["content"] == "SYSTEM_TURNO_2_ACTUALIZADO"
    assert len(second) == 3


def test_conversation_history_rejects_non_positive_max_turns():
    with pytest.raises(ValueError):
        ConversationHistory(max_turns=0)


def test_conversation_history_stores_attachment_summaries():
    history = ConversationHistory()
    attachment = SessionAttachmentSummary(
        filename="alcance.pdf",
        media_type="application/pdf",
        chars_extracted=1_200,
        truncated=False,
    )
    stored = history.add_turn(
        turn_number=1,
        user_content="Transcripción inicial",
        assistant_content="Estimación inicial",
        attachments=(attachment,),
    )
    assert stored.attachments == (attachment,)


# ---------------------------------------------------------------------------
# SessionStore (UUID4, TTL de 24 h y reset explícito)
# ---------------------------------------------------------------------------


def test_session_store_creates_valid_uuid4_and_retrieves_session():
    clock = MutableClock(datetime(2026, 12, 19, 15, 0, tzinfo=UTC))
    store = SessionStore(max_turns=6, ttl=timedelta(hours=24), clock=clock)

    session = store.create()
    parsed = UUID(session.session_id)
    assert parsed.version == 4
    assert store.count == 1
    assert store.get(session.session_id) is session
    assert session.expires_at(store.ttl) == datetime(2026, 12, 20, 15, 0, tzinfo=UTC)


def test_session_store_raises_not_found_for_unknown_id():
    store = SessionStore()
    with pytest.raises(SessionNotFoundError):
        store.get("00000000-0000-4000-8000-000000000000")


def test_session_store_expires_inactive_session_after_ttl():
    clock = MutableClock(datetime(2026, 12, 19, 15, 0, tzinfo=UTC))
    store = SessionStore(ttl=timedelta(hours=24), clock=clock)
    session = store.create()

    clock.advance(timedelta(hours=23, minutes=59))
    assert store.get(session.session_id) is session

    # Actividad renueva el TTL
    store.touch(session)
    clock.advance(timedelta(hours=20))
    assert store.get(session.session_id) is session

    # Tras 24 horas completas sin actividad, expira
    clock.advance(timedelta(hours=4, seconds=1))
    with pytest.raises(SessionExpiredError):
        store.get(session.session_id)
    assert store.count == 0


def test_session_store_purge_expired_removes_only_expired_sessions():
    clock = MutableClock(datetime(2026, 12, 19, 15, 0, tzinfo=UTC))
    store = SessionStore(ttl=timedelta(hours=24), clock=clock)
    old_session = store.create()

    clock.advance(timedelta(hours=12))
    fresh_session = store.create()

    clock.advance(timedelta(hours=13))  # old = 25h (expirada), fresh = 13h (vigente)
    purged = store.purge_expired()
    assert purged == 1
    assert store.count == 1
    assert store.get(fresh_session.session_id) is fresh_session
    with pytest.raises(SessionNotFoundError):
        store.get(old_session.session_id)


def test_session_store_explicit_reset_creates_clean_independent_session():
    store = SessionStore()
    first = store.create()
    first.project_metadata = ProjectMetadata(project_name="Proyecto Viejo")
    first.history.add_turn(turn_number=1, user_content="u1", assistant_content="a1")

    second = store.create()
    assert second.session_id != first.session_id
    assert second.project_metadata.has_facts is False
    assert len(second.history) == 0
    assert first.project_metadata.project_name == "Proyecto Viejo"
