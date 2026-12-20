"""Schemas de sesión conversacional multi-turno y memoria del proyecto (`ProjectMetadata`).

Separa los dos contratos de estado que necesita una conversación de estimación:
- `ProjectMetadata`: hechos destilados y tipados del proyecto en curso que sobreviven al recorte de
  la ventana deslizante del historial y se inyectan de forma condicional en el system prompt.
- Los esquemas HTTP de `/sessions` y `/sessions/{session_id}/estimate`, que consumen tanto la API
  como `api_client.py` y `streamlit_app.py` (sin importar servicios internos).
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.estimation import EstimateResponse

MAX_ITEM_LENGTH = 300


def _dedupe_clean(items: list[str]) -> list[str]:
    """Limpia espacios, descarta vacíos y deduplica sin distinguir mayúsculas preservando el orden."""
    seen: set[str] = set()
    cleaned: list[str] = []
    for raw in items:
        text = " ".join(raw.split()).strip()
        if not text:
            continue
        if len(text) > MAX_ITEM_LENGTH:
            text = text[: MAX_ITEM_LENGTH - 1].rstrip() + "…"
        key = text.casefold()
        if key not in seen:
            seen.add(key)
            cleaned.append(text)
    return cleaned


class ProjectMetadata(BaseModel):
    """Memoria estructurada de hechos del proyecto en curso, independiente del historial crudo."""

    model_config = ConfigDict(str_strip_whitespace=True)

    project_name: str | None = Field(
        default=None,
        max_length=160,
        description="Nombre acordado o de trabajo del proyecto, si ya surgió en la conversación",
    )
    assumed_team_size: int | None = Field(
        default=None,
        ge=1,
        le=200,
        description="Tamaño de equipo asumido o fijado explícitamente por el usuario",
    )
    mentioned_technologies: list[str] = Field(
        default_factory=list,
        max_length=50,
        description="Tecnologías, plataformas o servicios mencionados como parte activa del stack",
    )
    agreed_scope: list[str] = Field(
        default_factory=list,
        max_length=60,
        description="Requisitos, módulos o entregables ya acordados dentro del alcance",
    )
    explicit_constraints: list[str] = Field(
        default_factory=list,
        max_length=40,
        description="Restricciones explícitas de plazo, presupuesto, cumplimiento, plataforma u operación",
    )
    rejected_options: list[str] = Field(
        default_factory=list,
        max_length=40,
        description="Opciones, tecnologías o alcances que el usuario descartó explícitamente",
    )

    @field_validator("project_name")
    @classmethod
    def _empty_name_is_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = " ".join(value.split()).strip()
        return normalized or None

    @field_validator(
        "mentioned_technologies",
        "agreed_scope",
        "explicit_constraints",
        "rejected_options",
    )
    @classmethod
    def _clean_list_items(cls, value: list[str]) -> list[str]:
        return _dedupe_clean(value)

    @property
    def has_facts(self) -> bool:
        """Indica si ya existe al menos un hecho establecido para inyectar en el system prompt."""
        return bool(
            self.project_name is not None
            or self.assumed_team_size is not None
            or self.mentioned_technologies
            or self.agreed_scope
            or self.explicit_constraints
            or self.rejected_options
        )


class SessionCreateResponse(BaseModel):
    """Respuesta de `POST /sessions`: el identificador único de la nueva conversación."""

    session_id: str = Field(description="Identificador UUID4 de la sesión conversacional")


class SessionAttachmentSummary(BaseModel):
    """Metadatos seguros de un documento adjunto procesado en un turno (sin volcar su texto completo)."""

    filename: str
    media_type: str
    chars_extracted: int = Field(ge=0)
    truncated: bool = False


class SessionTurnOut(BaseModel):
    """Vista resumida de un turno guardado en la ventana deslizante de la sesión."""

    turn_number: int = Field(ge=1)
    user_summary: str
    assistant_summary: str
    attachments: list[SessionAttachmentSummary] = Field(default_factory=list)
    created_at: datetime


class SessionDetailResponse(BaseModel):
    """Estado actual de una sesión conversacional, para inspección en API o panel lateral de UI."""

    session_id: str
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    turn_count: int = Field(ge=0, description="Total de turnos procesados desde que se creó la sesión")
    window_turns: int = Field(ge=0, description="Turnos actualmente retenidos en la ventana deslizante")
    max_turns: int = Field(ge=1, description="Capacidad máxima de la ventana deslizante")
    project_metadata: ProjectMetadata
    recent_turns: list[SessionTurnOut] = Field(default_factory=list)


class SessionEstimateResponse(BaseModel):
    """Respuesta de `POST /sessions/{session_id}/estimate`: estimación + memoria actualizada."""

    session_id: str
    turn_number: int = Field(ge=1)
    history_turns_sent: int = Field(
        ge=0,
        description="Cantidad de turnos previos enviados efectivamente al modelo tras aplicar la ventana deslizante",
    )
    max_turns: int = Field(ge=1)
    attachments_processed: list[SessionAttachmentSummary] = Field(default_factory=list)
    project_metadata: ProjectMetadata
    result: EstimateResponse
