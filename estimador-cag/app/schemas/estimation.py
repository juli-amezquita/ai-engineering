"""Schemas de request y response del endpoint de estimación (paso 5).

La response cumple el contrato del enunciado (`estimation`, `model`, `provider`) y añade lo que
la consultora necesita de cada estimación:
- `estimation` es el informe interno, en Markdown: es confidencial;
- `client_proposal` es la propuesta para el cliente, en un campo aparte para que el informe
  interno no llegue al cliente por error;
- `summary` resume las cifras clave, para no tener que leerlas del Markdown;
- `usage`, `estimated_cost_usd`, `latency_ms` y `created_at` registran lo que costaron las
  llamadas al modelo.

Una estimación se hace en dos pasos. Primero, `POST /api/v1/estimate/questions` recibe la
transcripción, guarda la estimación y devuelve su `estimation_id` con las preguntas para la
consultora (`QuestionsResponse`). Después, `POST /api/v1/estimate` recibe ese `estimation_id` con
las respuestas en `answers`, sin volver a mandar la transcripción: Python escribe las respuestas
como cambios de alcance.

El mismo `estimation_id` une en los logs todas las llamadas de la estimación y es la clave con la
que se guarda. El historial (`HistoryResponse`) y cada estimación guardada (`EstimationDetail`) se
leen con él.

Los dos pasos tienen también una versión en streaming, con el mismo cuerpo y los mismos resultados:
sus eventos están en app/schemas/stream.py.

Estos esquemas son el contrato con los clientes: la interfaz de Streamlit los importa para leer las
respuestas, y no importa nada más de la aplicación.
"""

from datetime import datetime
from enum import Enum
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


EstimationStatus = Literal["revisada", "estimando", "completa", "fallida"]

DEFAULT_PROMPT_VERSION = "v1"


class DetailLevel(str, Enum):
    """Nivel de detalle que pide quien estima para la salida."""

    SUMMARY = "summary"
    MEDIUM = "medium"
    DETAILED = "detailed"


class OutputFormat(str, Enum):
    """Formato de presentación preferido para los resultados de la estimación."""

    PHASES_TABLE = "phases_table"
    LINE_ITEMS = "line_items"
    NARRATIVE = "narrative"


class QuestionsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(
        default=None,
        max_length=200,
        description="Un nombre opcional, para reconocer la estimación en el historial",
        examples=["Canteras: formación MSHA"],
    )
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

    @field_validator("name", "scope_changes")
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


class EstimateRequest(BaseModel):
    estimation_id: UUID = Field(
        description="El que devolvió POST /api/v1/estimate/questions: la transcripción ya está guardada con él",
    )
    answers: list[ScopeAnswerIn] = Field(
        default_factory=list,
        max_length=40,
        description="Respuestas a las preguntas antes de estimar. Python las escribe como cambios de alcance",
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.MEDIUM,
        description="Nivel de detalle de la estimación: summary, medium o detailed",
    )
    output_format: OutputFormat = Field(
        default=OutputFormat.PHASES_TABLE,
        description="Formato de salida preferido: phases_table, line_items o narrative",
    )


class TokenUsage(BaseModel):
    """Suma de las llamadas al modelo: el inventario, la que completa horas si hizo falta, y el plan."""

    input_tokens: int = Field(description="Entrada que no salió de la caché del prompt del proveedor")
    cache_creation_input_tokens: int = Field(description="Entrada escrita en la caché del prompt del proveedor")
    cache_read_input_tokens: int = Field(description="Entrada leída de la caché del prompt del proveedor")
    output_tokens: int = Field(description="Salida, con los tokens de thinking")
    cached_responses: int = Field(
        default=0,
        description=(
            "Llamadas que se respondieron con la caché de respuestas del estimador, sin llamar al modelo "
            "(RESPONSE_CACHE): no suman tokens ni costo"
        ),
    )


# Las dos opciones que Python suma a cada pregunta. «Otra respuesta» pide escribirla, y «Todavía no
# se sabe» no es una respuesta: un cliente no la manda.
OTHER_OPTION = "Otra respuesta"
UNKNOWN_OPTION = "Todavía no se sabe"


class CallOut(BaseModel):
    """Una llamada al modelo: quién respondió, cuánto tardó y cuánto costó."""

    label: str = Field(description='Qué llamada es: "Inventario", "Inventario con las respuestas", "Horas que faltaban" o "Plan"')
    model: str = Field(description="El modelo que respondió")
    provider: str = Field(description="El proveedor que respondió")
    input_tokens: int = Field(description="Entrada que no salió de la caché del prompt del proveedor")
    cache_creation_input_tokens: int = Field(description="Entrada escrita en la caché del prompt del proveedor")
    cache_read_input_tokens: int = Field(description="Entrada leída de la caché del prompt del proveedor")
    output_tokens: int = Field(description="Salida, con los tokens de thinking")
    latency_ms: int
    retries: int = Field(description="Veces que se repitió en el mismo proveedor")
    fallback_reason: str | None = Field(description="Por qué respondió el respaldo, si respondió")
    from_cache: bool = Field(description="Si salió de la caché de respuestas, sin llamar al modelo")
    estimated_cost_usd: float | None = Field(description="Su costo, con lo que se descartó; null si no se conoce el precio")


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
    options: list[str] = Field(
        description=f'Las opciones, más "{OTHER_OPTION}", que pide escribir la respuesta, y "{UNKNOWN_OPTION}", que no se manda'
    )
    not_estimated_until_answered: list[str] = Field(
        description="Los requisitos que no se estiman mientras no se responda"
    )


class QuestionsResponse(BaseModel):
    estimation_id: str = Field(description="El identificador de la estimación: la clave con la que se guarda y la que une en los logs todas sus llamadas al modelo. Mándalo en POST /api/v1/estimate")
    name: str | None = Field(default=None, description="El nombre que se le dio, si se le dio uno")
    questions: list[ScopeQuestionOut] = Field(description="Vacía si la reunión responde todo lo que hace falta")
    model: str
    provider: str
    usage: TokenUsage
    estimated_cost_usd: float | None = Field(
        description="Costo estimado de las llamadas al modelo; null si no se conoce su precio"
    )
    latency_ms: int = Field(description="Duración de las llamadas al modelo")
    calls: list[CallOut] = Field(default_factory=list, description="Cada llamada al modelo, en orden")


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
    prompt_version: str = Field(
        default=DEFAULT_PROMPT_VERSION,
        description="Versión de las plantillas de prompts con la que se generó la estimación",
    )
    detail_level: DetailLevel = Field(
        default=DetailLevel.MEDIUM,
        description="Nivel de detalle con el que se pidió la estimación",
    )
    output_format: OutputFormat = Field(
        default=OutputFormat.PHASES_TABLE,
        description="Formato de salida con el que se pidió la estimación",
    )
    summary: EstimateSummary
    usage: TokenUsage
    estimated_cost_usd: float | None = Field(
        description="Costo estimado de las llamadas al modelo; null si no se conoce su precio"
    )
    latency_ms: int = Field(description="Duración de las llamadas al modelo, una detrás de otra")
    created_at: datetime
    calls: list[CallOut] = Field(
        default_factory=list,
        description="Cada llamada al modelo, en orden, con las de las preguntas. Vacía en las guardadas por versiones anteriores de la API",
    )


class EstimationFailure(BaseModel):
    type: str = Field(description="El tipo de error, como ProviderUnavailableError")
    message: str


class EstimationOverview(BaseModel):
    """Una estimación del historial, sin la transcripción ni los informes."""

    estimation_id: str
    name: str | None
    status: EstimationStatus = Field(
        description=(
            "revisada: tiene las preguntas y falta estimar; estimando: está llamando al modelo; "
            "completa: tiene su resultado; fallida: falló y se puede reintentar"
        )
    )
    project_name: str | None = Field(description="El del resultado; vacío hasta que esté completa")
    total_price_usd: int | None = Field(description="El precio del resultado; vacío hasta que esté completa")
    error: EstimationFailure | None = Field(description="Por qué falló, si falló")
    cost_usd: float | None = Field(
        description=(
            "Lo que costaron sus llamadas al modelo, con las que se descartaron y los intentos que "
            "fallaron; null si alguna es de un modelo sin precio conocido"
        )
    )
    created_at: datetime
    updated_at: datetime
    expires_at: datetime = Field(description="Cuándo se borra sola, por la retención de RETENTION_DAYS días")


class HistoryResponse(BaseModel):
    estimations: list[EstimationOverview] = Field(description="De la más reciente a la más antigua")


class EstimationDetail(EstimationOverview):
    """Una estimación guardada, completa: lo que se mandó, lo que preguntó y lo que devolvió."""

    transcription: str
    scope_changes: str | None
    questions: QuestionsResponse = Field(description="Lo que devolvió POST /api/v1/estimate/questions")
    answers: list[ScopeAnswerIn] = Field(description="Las respuestas con las que se estimó, o se va a reintentar")
    result: EstimateResponse | None = Field(
        description="Lo que devolvió POST /api/v1/estimate; vacío hasta que esté completa"
    )


class ErrorResponse(BaseModel):
    detail: str
