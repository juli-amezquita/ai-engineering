"""Schemas de request y response del endpoint de estimación (paso 5).

La response cumple el contrato del enunciado (`estimation`, `model`, `provider`) y añade lo que
la consultora necesita de cada estimación:
- `estimation` es el informe interno, en Markdown: es confidencial;
- `client_proposal` es la propuesta para el cliente, en un campo aparte para que el informe
  interno no llegue al cliente por error;
- `summary` resume las cifras clave, para no tener que leerlas del Markdown;
- `usage`, `estimated_cost_usd`, `latency_ms` y `created_at` registran lo que costaron las
  llamadas al modelo.

Antes de estimar se pueden pedir las preguntas para la consultora (`QuestionsResponse`) y mandar
sus respuestas en `answers`: Python las escribe como cambios de alcance.

Las dos responses traen `estimation_id`, el identificador que une en los logs las llamadas de una
estimación. Si la estimación manda el que devolvieron las preguntas, las dos quedan unidas.
"""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

EXAMPLE_TRANSCRIPTION = (
    "Reunión con la directora de RR. HH. y el gerente de seguridad de un productor de áridos "
    "de California con 350 personas en nueve canteras. Contratan unas 120 personas al año y "
    "casi un tercio se va antes de los 90 días. Quieren una app para tablet, que funcione sin "
    "conexión y en inglés y español, para la formación MSHA de la Parte 46: módulos con videos "
    "y cuestionarios, firma del supervisor en la tablet, el certificado 5000-23 generado solo "
    "y avisos del reciclaje anual. También un panel por cantera para EHS y un piloto en dos "
    "canteras antes de la temporada, en unos cuatro meses."
)


class QuestionsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    transcription: str = Field(
        min_length=50,
        max_length=200_000,
        description="Transcripción de la reunión con el cliente, en texto plano",
        examples=[EXAMPLE_TRANSCRIPTION],
    )
    scope_changes: str | None = Field(
        default=None,
        max_length=20_000,
        description=(
            "Cambios o aclaraciones de alcance que decide la consultora. Mandan sobre la "
            "transcripción: el modelo no puede cambiar el alcance por su cuenta"
        ),
        examples=["Incluir la producción de los contenidos de la Parte 46 en inglés y español."],
    )

    @field_validator("scope_changes")
    @classmethod
    def empty_means_none(cls, value: str | None) -> str | None:
        return value or None


class ScopeAnswerIn(BaseModel):
    """La respuesta de la consultora a una pregunta de `POST /api/v1/estimate/questions`."""

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(max_length=1_000, description="La pregunta, tal como llegó")
    answer: str = Field(
        max_length=2_000,
        description='Una de sus opciones o el texto de "Otra respuesta". "Todavía no se sabe" la deja por confirmar',
    )


class EstimateRequest(QuestionsRequest):
    answers: list[ScopeAnswerIn] = Field(
        default_factory=list,
        max_length=40,
        description="Respuestas a las preguntas antes de estimar. Python las escribe como cambios de alcance",
    )
    estimation_id: UUID | None = Field(
        default=None,
        description=(
            "El que devolvió POST /api/v1/estimate/questions, para que las preguntas y la estimación "
            "queden unidas en los logs. Sin él, la estimación lleva uno nuevo"
        ),
    )


class TokenUsage(BaseModel):
    """Suma de las llamadas al modelo: el inventario, la que completa horas si hizo falta, y el plan."""

    input_tokens: int = Field(description="Entrada que no salió de la caché")
    cache_creation_input_tokens: int = Field(description="Entrada escrita en la caché")
    cache_read_input_tokens: int = Field(description="Entrada leída de la caché")
    output_tokens: int = Field(description="Salida, con los tokens de thinking")


class ScopeQuestionOut(BaseModel):
    """Lo que hay que preguntarle a la consultora antes de estimar."""

    id: str = Field(description='"pregunta-N" si la dejó abierta la reunión; el identificador de la lista si es un dato que falta')
    kind: Literal["reunion", "dato"] = Field(
        description=(
            "reunion: la reunión la dejó abierta, y lo que depende de ella no se estima sin respuesta; "
            "dato: un dato de la lista que la reunión no dio, y sin respuesta no saca nada de la estimación"
        )
    )
    question: str
    options: list[str] = Field(description='Las opciones, más "Otra respuesta" y "Todavía no se sabe"')
    not_estimated_until_answered: list[str] = Field(
        description="Los requisitos que no se estiman mientras no se responda"
    )


class QuestionsResponse(BaseModel):
    estimation_id: str = Field(description="El identificador de la estimación: une en los logs todas sus llamadas al modelo. Mándalo en POST /api/v1/estimate")
    questions: list[ScopeQuestionOut] = Field(description="Vacía si la reunión responde todo lo que hace falta")
    model: str
    provider: str
    usage: TokenUsage
    estimated_cost_usd: float | None = Field(
        description="Costo estimado de las llamadas al modelo; null si no se conoce su precio"
    )
    latency_ms: int = Field(description="Duración de las llamadas al modelo")


class EstimateSummary(BaseModel):
    """Las cifras clave de la estimación, todas calculadas en Python."""

    project_name: str
    project_type: str
    duration_weeks: int
    requested_weeks: int | None = Field(
        default=None,
        description="El plazo que pidió el cliente, en semanas; vacío si la reunión no fija ninguno",
    )
    phases: int
    base_hours: int = Field(description="Horas base, sin imprevistos")
    total_hours: float = Field(description="Horas con el 10 % de imprevistos")
    fees_usd: int
    expenses_usd: int = Field(description="Gastos reembolsables, a coste")
    total_price_usd: int
    blended_rate_usd: float = Field(description="Honorarios ÷ horas con imprevistos")
    net_margin: float = Field(description="Utilidad neta después de impuestos ÷ precio")
    max_cash_needed_usd: int = Field(description="Caja máxima que la consultora adelanta")
    schedule_adjustments: list[str] = Field(
        description=(
            "Semanas que Python movió entre etapas para cumplir el plazo, y etapas que alargó, para "
            "que nadie pase del 100 % de dedicación"
        )
    )
    open_scope_questions: list[str] = Field(
        description="Puntos del alcance que la reunión dejó sin decidir: no están estimados"
    )
    warnings: list[str] = Field(description="Alertas del informe interno")
    review_hours: int | None = Field(
        description=(
            "Horas base que puso el modelo porque el catálogo no tiene referencia; null si la "
            "estimación no partió del inventario de alcance"
        )
    )
    review_items: list[str] = Field(
        description="Partidas con horas del modelo, que hay que revisar antes de enviar la propuesta"
    )


class EstimateResponse(BaseModel):
    estimation_id: str = Field(description="El identificador de la estimación: une en los logs todas sus llamadas al modelo")
    estimation: str = Field(
        description="Informe interno en Markdown. Confidencial: no se envía al cliente"
    )
    client_proposal: str = Field(
        description="Propuesta de valor y de negocio para el cliente, en Markdown"
    )
    model: str
    provider: str
    summary: EstimateSummary
    usage: TokenUsage
    estimated_cost_usd: float | None = Field(
        description="Costo estimado de las llamadas al modelo; null si no se conoce su precio"
    )
    latency_ms: int = Field(description="Duración de las llamadas al modelo, una detrás de otra")
    created_at: datetime


class ErrorResponse(BaseModel):
    detail: str
