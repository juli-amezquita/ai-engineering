"""El puerto del LLM: lo único que los servicios saben del modelo que les responde.

Los servicios del inventario y del plan piden una respuesta estructurada con `StructuredLLM.call` y
reciben el objeto ya validado, con el registro de la llamada (`CallUsage`). No saben qué proveedor
respondió ni qué librería hizo la llamada: eso vive en el adaptador
(app/adapters/pydantic_ai_llm.py), el único módulo que importa PydanticAI y los SDK de Anthropic y
de Google. Así se puede cambiar de proveedor, o de librería, sin tocar los servicios.

Los errores también son nuestros, para que el router los traduzca sin conocer al proveedor:

| Error | Qué pasó | Código HTTP |
|---|---|---|
| `ProviderUnavailableError` | El proveedor está saturado, limita las peticiones, falla o no hay conexión | 503 |
| `ProviderTimeoutError` | El proveedor tardó demasiado | 504 |
| `ProviderAuthError` | La API key no es válida o no tiene permisos | 500 |
| `ProviderRequestError` | El proveedor rechazó la petición, por ejemplo un 400 | 502 |
| `EstimationError` | El modelo respondió, pero la respuesta no sirve | 502 |

`EstimationError` tiene tres casos: el modelo se negó (`ModelRefusedError`), la respuesta se cortó
(`ResponseCutError`) o no cumple el esquema (`InvalidOutputError`).

Los precios también viven aquí, porque `CallUsage` calcula el costo de cada llamada. Son los
públicos de cada proveedor y son la cifra oficial del estimador. PydanticAI trae su propia tabla
(genai-prices): el 2026-12-04 daba las mismas cifras para los dos modelos.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

# Recibe el texto que el modelo lleva escrito, cada vez que llega un fragmento. Un texto vacío
# quiere decir que la llamada vuelve a empezar: un reintento o el respaldo.
TextCallback = Callable[[str], None]


# ---------------------------------------------------------------------------
# Errores
# ---------------------------------------------------------------------------


class LLMError(RuntimeError):
    """Un fallo de la llamada al modelo. Guarda el proveedor y el código HTTP, si los hay."""

    def __init__(self, message: str, *, provider: str | None = None, status_code: int | None = None):
        super().__init__(message)
        self.provider = provider
        self.status_code = status_code
        # Lo que costaron las respuestas que llegaron y se descartaron antes de fallar, como una
        # respuesta cortada: el proveedor las cobra aunque la llamada falle.
        self.cost_usd = 0.0


class ProviderUnavailableError(LLMError):
    """El proveedor está saturado, limita las peticiones, falla o no se pudo conectar con él."""


class ProviderTimeoutError(LLMError):
    """El proveedor pasó demasiado tiempo sin enviar datos."""


class ProviderAuthError(LLMError):
    """El proveedor rechazó la API key o no le da permiso para usar el modelo."""


class ProviderRequestError(LLMError):
    """El proveedor rechazó la petición: volver a enviarla igual no serviría."""


class EstimationError(LLMError):
    """El modelo respondió, pero su respuesta no sirve como estimación."""


class ModelRefusedError(EstimationError):
    """El modelo se negó a responder."""


class ResponseCutError(EstimationError):
    """La respuesta se cortó al llegar al máximo de tokens de salida."""


class InvalidOutputError(EstimationError):
    """La respuesta está vacía o no cumple el esquema."""


# ---------------------------------------------------------------------------
# Precios y registro de cada llamada
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModelPrice:
    """El precio público de un modelo, por millón de tokens."""

    input_usd: float
    output_usd: float  # incluye los tokens de razonamiento
    cache_write_multiplier: float  # cuánto cuesta escribir en la caché, sobre el precio de entrada
    cache_read_multiplier: float  # cuánto cuesta leerla
    # Desde cuántos tokens de prompt cambia el precio, y los precios de entrada y salida desde ahí.
    long_prompt: tuple[int, float, float] | None = None


MODEL_PRICES: dict[str, ModelPrice] = {
    # Anthropic cobra 1.25 veces la entrada por escribir en la caché y una décima parte por leerla.
    "claude-haiku-5-5": ModelPrice(0.10, 0.50, 1.25, 0.10, long_prompt=(100_000, 0.50, 2.50)),
    # Gemini cachea solo (caché implícita): no cobra por escribir y la lectura cuesta el 5 %.
    "gemini-4-hydrogen": ModelPrice(1.50, 7.50, 1.0, 0.05),
}


def model_price(model: str) -> ModelPrice | None:
    """El precio del modelo. Acepta el nombre con versión, como `gemini-4-hydrogen-001`."""
    if model in MODEL_PRICES:
        return MODEL_PRICES[model]
    matches = [name for name in MODEL_PRICES if model.startswith(name + "-")]
    return MODEL_PRICES[max(matches, key=len)] if matches else None


def estimate_cost_usd(
    model: str,
    input_tokens: int,
    cache_creation_input_tokens: int,
    cache_read_input_tokens: int,
    output_tokens: int,
) -> float | None:
    """Costo de una llamada según el precio público del modelo; None si no se conoce."""
    price = model_price(model)
    if price is None:
        return None
    input_price, output_price = price.input_usd, price.output_usd
    prompt_tokens = input_tokens + cache_creation_input_tokens + cache_read_input_tokens
    if price.long_prompt is not None and prompt_tokens > price.long_prompt[0]:
        input_price, output_price = price.long_prompt[1], price.long_prompt[2]
    cost = (
        input_tokens * input_price
        + cache_creation_input_tokens * input_price * price.cache_write_multiplier
        + cache_read_input_tokens * input_price * price.cache_read_multiplier
        + output_tokens * output_price
    ) / 1_000_000
    return round(cost, 6)


@dataclass(frozen=True)
class CallUsage:
    """Los datos de una llamada al modelo que conviene registrar."""

    model: str  # el modelo que respondió, como lo devuelve el proveedor
    input_tokens: int  # entrada que no salió de la caché
    cache_creation_input_tokens: int  # entrada escrita en la caché en esta llamada
    cache_read_input_tokens: int  # entrada leída de la caché
    output_tokens: int  # incluye los tokens de razonamiento
    latency_ms: int  # con la espera de los intentos que fallaron
    # Veces que se repitió en el mismo proveedor, porque falló o la respuesta dejó de llegar. Un
    # intento que se corta no devuelve el uso de tokens, así que su costo no entra en estas cifras.
    retries: int = 0
    label: str = ""  # qué llamada es: "Inventario", "Horas que faltaban", "Plan" o "Borrador"
    provider: str = ""  # el proveedor que respondió: "anthropic" o "google"
    requested_model: str = ""  # el modelo que se le pidió a ese proveedor
    fallback_reason: str | None = None  # por qué respondió el respaldo, si respondió
    # Lo que costaron las respuestas que llegaron completas y se descartaron antes de pasar al
    # respaldo, como una negativa o una respuesta cortada: el proveedor las cobra igual.
    discarded_cost_usd: float = 0.0
    stop_reason: str = ""  # por qué terminó la respuesta, como lo dio el proveedor: "end_turn" o "STOP"
    # La versión del system prompt, que se sube a mano cuando cambian sus instrucciones, y su huella
    # (app/services/tracing.fingerprint), que cambia sola si cambia cualquier parte del texto, como
    # el catálogo o las estimaciones de referencia.
    prompt_version: str = ""
    prompt_hash: str = ""
    # La respuesta salió de la caché de respuestas del estimador (app/services/response_cache.py),
    # sin llamar al modelo: no tiene tokens ni costo. No es la caché del prompt del proveedor, la de
    # `cache_read_input_tokens`, que abarata una llamada pero no la evita.
    from_cache: bool = False

    @property
    def total_input_tokens(self) -> int:
        """Toda la entrada: la nueva, la que se escribió en la caché y la que se leyó de ella."""
        return self.input_tokens + self.cache_creation_input_tokens + self.cache_read_input_tokens

    @property
    def redirected(self) -> bool:
        """Si respondió otro modelo que el pedido, por ejemplo porque el proveedor retiró el pedido."""
        if not self.requested_model:
            return False
        return self.model != self.requested_model and not self.model.startswith(self.requested_model + "-")

    @property
    def estimated_cost_usd(self) -> float | None:
        cost = estimate_cost_usd(
            self.model,
            self.input_tokens,
            self.cache_creation_input_tokens,
            self.cache_read_input_tokens,
            self.output_tokens,
        )
        return None if cost is None else round(cost + self.discarded_cost_usd, 6)


# ---------------------------------------------------------------------------
# El puerto
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ChatTurn:
    """Un mensaje previo del historial conversacional (agnóstico del SDK del proveedor)."""

    role: Literal["user", "assistant"]
    content: str


class StructuredLLM(Protocol):
    """Una llamada al modelo con respuesta estructurada: lo único que necesitan los servicios."""

    @property
    def identity(self) -> Mapping[str, object]:
        """El modelo principal y sus parámetros, como `max_tokens` o el nivel de razonamiento si se
        envía: lo que, además del prompt y del esquema, cambia la respuesta. La caché de respuestas
        lo pone en su clave."""
        ...

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        schema: type[T],
        *,
        label: str,
        on_text: TextCallback | None = None,
        prompt_version: str = "",
        history: Sequence[ChatTurn] = (),
    ) -> tuple[T, CallUsage]:
        """Pide la respuesta con el esquema `schema` y la devuelve validada, con su registro.

        `label` nombra la llamada en el log y en las métricas, `prompt_version` dice qué versión
        del system prompt se usó y `history` aporta los turnos previos en sesiones multi-turno.
        Con `on_text`, va pasando el texto acumulado a medida que llega, y un texto vacío si la
        llamada vuelve a empezar.
        """
        ...
