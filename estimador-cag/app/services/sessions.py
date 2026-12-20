"""Estado de sesiones conversacionales multi-turno: historial con ventana deslizante y memoria.

Separa deliberadamente dos responsabilidades que en producción escalan y cambian por separado:
1. `ConversationHistory`: secuencia cronológica de pares `(usuario, asistente)` recortada con una
   ventana deslizante (`MAX_TURNS = 6` por defecto). El system prompt nunca vive dentro de esta
   lista: se regenera en cada llamada como invariante con el `ProjectMetadata` actual.
2. `ProjectMetadata`: hechos destilados del proyecto (`app/schemas/sessions.py`) que sobreviven
   cuando los turnos más antiguos salen de la ventana deslizante.

Persistencia voluntariamente en memoria en esta fase:
`SessionStore` guarda las sesiones en un diccionario en memoria del proceso FastAPI. Es una
decisión deliberada para esta etapa del máster (arquitectura CAG y memoria conversacional):
- No sobrevive a reinicios del servidor ni se comparte entre múltiples réplicas horizontales.
- En producción se sustituiría únicamente la implementación de `SessionStore` por Redis (acceso
  rápido con TTL nativo) y/o PostgreSQL (auditoría), manteniendo intactos `Session`,
  `ConversationHistory` y `ProjectMetadata` porque ya se serializan de forma independiente.

Políticas de olvido implementadas en el ciclo de vida de la sesión:
- Política 2 (TTL por inactividad): una sesión inactiva más de `ttl` (24 horas por defecto) expira
  y deja de aceptarse para evitar retomar una conversación con contexto obsoleto.
- Política 3 (reset explícito): `create()` genera siempre una sesión nueva con UUID4 y estado
  limpio, dejando la anterior fuera del flujo activo.
(La Política 1, revisión explícita y opciones rechazadas, vive en `app/services/metadata_updater.py`.)
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.schemas.sessions import ProjectMetadata, SessionAttachmentSummary

DEFAULT_MAX_TURNS = 6
DEFAULT_SESSION_TTL = timedelta(hours=24)

Clock = Callable[[], datetime]


def _utc_now() -> datetime:
    return datetime.now(UTC)


class SessionNotFoundError(LookupError):
    """El `session_id` solicitado no existe en el almacén activo."""


class SessionExpiredError(LookupError):
    """La sesión superó su tiempo de inactividad (TTL) y ya no puede retomarse directamente."""


@dataclass(frozen=True)
class StoredTurn:
    """Un turno completo (entrada de usuario + respuesta compacta del asistente) dentro de la ventana."""

    turn_number: int
    user_content: str
    assistant_content: str
    user_summary: str
    assistant_summary: str
    attachments: tuple[SessionAttachmentSummary, ...] = ()
    created_at: datetime = field(default_factory=_utc_now)


class ConversationHistory:
    """Historial conversacional con ventana deslizante que preserva el system prompt como invariante.

    Cada turno corresponde a un par `(user, assistant)`. Al superar `max_turns`, se descartan los
    pares más antiguos sin tocar jamás el system prompt, que se inyecta fresco en
    `to_messages_list(system_prompt)` con el `ProjectMetadata` vigente.
    """

    def __init__(self, *, max_turns: int = DEFAULT_MAX_TURNS) -> None:
        if max_turns < 1:
            raise ValueError("max_turns debe ser al menos 1")
        self.max_turns = max_turns
        self._turns: list[StoredTurn] = []

    def __len__(self) -> int:
        return len(self._turns)

    @property
    def turns(self) -> tuple[StoredTurn, ...]:
        return tuple(self._turns)

    def add_turn(
        self,
        *,
        turn_number: int,
        user_content: str,
        assistant_content: str,
        user_summary: str | None = None,
        assistant_summary: str | None = None,
        attachments: tuple[SessionAttachmentSummary, ...] = (),
        created_at: datetime | None = None,
    ) -> StoredTurn:
        """Registra un nuevo par `(user, assistant)` y recorta el más antiguo si se supera `max_turns`."""
        turn = StoredTurn(
            turn_number=turn_number,
            user_content=user_content,
            assistant_content=assistant_content,
            user_summary=user_summary if user_summary is not None else _preview(user_content),
            assistant_summary=(
                assistant_summary if assistant_summary is not None else _preview(assistant_content)
            ),
            attachments=attachments,
            created_at=created_at or _utc_now(),
        )
        self._turns.append(turn)
        if len(self._turns) > self.max_turns:
            overflow = len(self._turns) - self.max_turns
            del self._turns[:overflow]
        return turn

    def to_messages_list(self, system_prompt: str) -> list[dict[str, str]]:
        """Devuelve la secuencia `system` + pares `(user, assistant)` en la ventana actual."""
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for turn in self._turns:
            messages.append({"role": "user", "content": turn.user_content})
            messages.append({"role": "assistant", "content": turn.assistant_content})
        return messages

    def clear(self) -> None:
        self._turns.clear()


@dataclass
class Session:
    """Una sesión conversacional de estimación con historial y memoria separados."""

    session_id: str
    history: ConversationHistory
    project_metadata: ProjectMetadata = field(default_factory=ProjectMetadata)
    created_at: datetime = field(default_factory=_utc_now)
    updated_at: datetime = field(default_factory=_utc_now)
    total_turns: int = 0

    def expires_at(self, ttl: timedelta) -> datetime:
        return self.updated_at + ttl

    def is_expired(self, ttl: timedelta, *, now: datetime | None = None) -> bool:
        current = now or _utc_now()
        return current > self.expires_at(ttl)


class SessionStore:
    """Almacén en memoria del proceso para sesiones conversacionales con TTL por inactividad.

    Las sesiones viven en un diccionario Python (`dict[str, Session]`) por simplicidad en la fase
    CAG del proyecto: se pierden al reiniciar el proceso y no se federan entre réplicas. Cuando el
    servicio requiera persistencia o escalado horizontal, este almacén puede reemplazarse por un
    adaptador sobre Redis o PostgreSQL serializando `history` y `project_metadata` por separado.
    """

    def __init__(
        self,
        *,
        max_turns: int = DEFAULT_MAX_TURNS,
        ttl: timedelta = DEFAULT_SESSION_TTL,
        clock: Clock = _utc_now,
    ) -> None:
        if max_turns < 1:
            raise ValueError("max_turns debe ser al menos 1")
        if ttl <= timedelta(0):
            raise ValueError("ttl debe ser positivo")
        self.max_turns = max_turns
        self.ttl = ttl
        self._clock = clock
        self._sessions: dict[str, Session] = {}

    @property
    def count(self) -> int:
        return len(self._sessions)

    def create(self) -> Session:
        """Crea y registra una sesión limpia con UUID4 (soporta reset explícito, Política 3)."""
        now = self._clock()
        session = Session(
            session_id=str(uuid4()),
            history=ConversationHistory(max_turns=self.max_turns),
            project_metadata=ProjectMetadata(),
            created_at=now,
            updated_at=now,
        )
        self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str) -> Session:
        """Devuelve la sesión activa o falla si no existe o expiró por inactividad (Política 2)."""
        session = self._sessions.get(session_id)
        if session is None:
            raise SessionNotFoundError(f"No existe la sesión '{session_id}'.")
        if session.is_expired(self.ttl, now=self._clock()):
            del self._sessions[session_id]
            raise SessionExpiredError(
                f"La sesión '{session_id}' expiró por inactividad. Crea una nueva con POST /sessions."
            )
        return session

    def touch(self, session: Session) -> None:
        """Actualiza la marca de actividad de la sesión tras procesar un turno."""
        session.updated_at = self._clock()

    def purge_expired(self) -> int:
        """Elimina del diccionario en memoria las sesiones que ya superaron el TTL."""
        now = self._clock()
        expired_ids = [
            session_id
            for session_id, session in self._sessions.items()
            if session.is_expired(self.ttl, now=now)
        ]
        for session_id in expired_ids:
            del self._sessions[session_id]
        return len(expired_ids)

    def clear(self) -> None:
        self._sessions.clear()


def _preview(text: str, limit: int = 180) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip() + "…"
