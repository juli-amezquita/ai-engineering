"""El adaptador del puerto del LLM con PydanticAI: Claude responde primero y Gemini es el respaldo.

Es el único módulo de la aplicación que importa PydanticAI y los SDK de Anthropic y de Google
(tests/test_structure.py lo comprueba). Implementa `StructuredLLM` (app/services/llm_port.py): manda
el system prompt y el mensaje, pide la respuesta con el esquema, la valida y devuelve su registro.

Lo que se comprobó antes de escribirlo (Paso 0, PydanticAI 2.78.0, 2026-12-04, con transportes
HTTP simulados, sin llamadas reales):
- A Anthropic le llega lo mismo que antes: el system prompt con `cache_control` (5 minutos), el
  esquema estricto en `output_config.format`, 32,000 tokens de salida y streaming. El esquema es
  idéntico al de `transform_schema` del SDK, salvo que no lleva el `title` de cada campo. No se
  envía `thinking`, así que `claude-haiku-5-5` sigue razonando con su modo adaptativo.
- A Gemini le llega el esquema como salida JSON nativa (`responseJsonSchema`), con 64,000 tokens
  de salida en lugar de 32,000, porque razona más que Claude. Gemini cachea solo
  lo que se repite al comienzo del prompt, sin marcarlo.
- PydanticAI traduce los errores de los dos proveedores a la misma familia de excepciones
  (`ModelRateLimitError`, `ModelOverloadedError`, `ModelServerError`, `ModelTimeoutError`...), con
  el código HTTP. Una respuesta que deja de llegar a mitad también llega como `ModelTimeoutError`.
- Se usa la llamada directa (`pydantic_ai.direct.model_request_stream`) y no un `Agent`: es una
  pregunta con una respuesta, sin herramientas ni historial, y así la validación sigue siendo la de
  siempre, con el esquema de Pydantic.
- La política de respaldo es nuestra, no `ModelFallback` ni `FallbackModel`. Los dos aceptan sin
  pasar al respaldo una respuesta en streaming que el modelo rechazó o que se cortó, porque eso solo
  se sabe al terminar, y no reintentan en el mismo proveedor. Aquí se decide al terminar.
- PydanticAI tiene una lista fija de los modelos de Claude con salida estructurada. Con un nombre
  que no está en ella, falla antes de enviar la petición (`ModelFeatureUnsupportedError`), en lugar
  del 404 de Anthropic. Se trata igual que el 404. Si se cambia `LLM_MODEL` por un Claude nuevo,
  hay que actualizar PydanticAI. Lo descubrió la prueba real del respaldo forzado, el 2026-12-04.
- Los reintentos automáticos de los SDK están apagados: Anthropic con `max_retries=0`, y Google no
  reintenta si no se le pide. Con respaldo, esperar a que el SDK reintente un 429 solo retrasa.

La política:

| Qué pasó | Qué se hace |
|---|---|
| 429 o 529: el proveedor está saturado, o se acabó el crédito | Pasa al respaldo, sin reintentar. Sin respaldo, un reintento tras la espera que pida el proveedor (no con el crédito) |
| Error del servidor (5xx), conexión caída o la respuesta deja de llegar | Un reintento en el mismo proveedor, que conserva su caché; después, el respaldo |
| 404: el modelo no existe, o PydanticAI no sabe que admita salida estructurada | Pasa al respaldo |
| Negativa, respuesta cortada, sin texto o fuera del esquema | Pasa al respaldo, sin reintentar |
| 401, 403 o 400 | Error, sin respaldo: cambiar de proveedor no arregla la clave ni la petición |
| Responde otro modelo que el pedido | No es error: queda en el log y en `CallUsage.redirected` |

En el log no entran ni la transcripción ni el texto de las respuestas: solo los datos de control.
"""

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

import httpx2
from anthropic import AsyncAnthropic, AsyncAnthropicVertex
from pydantic import BaseModel, ValidationError
from pydantic_ai import ModelRequest, SystemPromptPart, UserPromptPart
from pydantic_ai.direct import model_request_stream
from pydantic_ai.exceptions import (
    ModelAPIError,
    ModelAuthenticationError,
    ModelConnectionError,
    ModelFeatureUnsupportedError,
    ModelHTTPError,
    ModelNotFoundError,
    ModelOverloadedError,
    ModelQuotaExceededError,
    ModelRateLimitError,
    ModelRequestRejectedError,
    ModelServerError,
    ModelTimeoutError,
    ModelUnavailableError,
)
from pydantic_ai.messages import (
    ModelMessage,
    ModelResponse,
    ModelResponseStreamEvent,
    PartDeltaEvent,
    PartStartEvent,
    TextPart,
    TextPartDelta,
)
from pydantic_ai.models import Model, ModelRequestParameters
from pydantic_ai.models.anthropic import AnthropicModel, AnthropicModelSettings
from pydantic_ai.models.google import GoogleModel, GoogleModelSettings
from pydantic_ai.output import OutputObjectDefinition
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.providers.google_cloud import GoogleCloudProvider
from pydantic_ai.settings import ModelSettings

from app.config import Provider, Settings, provider_of
from app.services.llm_port import (
    CallUsage,
    EstimationError,
    InvalidOutputError,
    LLMError,
    ModelRefusedError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    ResponseCutError,
    T,
    TextCallback,
    estimate_cost_usd,
)

logger = logging.getLogger(__name__)

# `max_tokens` de 32,000: el JSON de una estimación ocupa unos 5,000 tokens, pero el razonamiento
# adaptativo de `claude-haiku-5-5` puede pasar de 10,000. Con 16,000 una estimación real se cortó.
MAX_TOKENS = 32_000
# Gemini razona más: en el evaluador del 2026-12-04, su plan usó de 11,900 a 31,300 tokens de salida
# y una de diez estimaciones se cortó en 32,000. Hydrogen admite mucho más, y solo se paga lo que se
# genera, así que el máximo más alto no encarece las respuestas normales: evita perder las largas.
GEMINI_MAX_TOKENS = 64_000
CONNECT_TIMEOUT_SECONDS = 5.0  # para abrir la conexión, 5 segundos bastan
SAME_PROVIDER_RETRIES = 1  # veces que se repite una llamada en el mismo proveedor
DEFAULT_RETRY_WAIT_SECONDS = 2.0  # espera ante un 429 sin respaldo, si el proveedor no pide otra
MAX_RETRY_WAIT_SECONDS = 30.0

Decision = Literal["retry", "fallback", "raise"]
Sleep = Callable[[float], Awaitable[None]]


@dataclass(frozen=True)
class Candidate:
    """Un modelo de la cadena: el principal o el respaldo."""

    provider: Provider
    model_name: str
    model: Model
    settings: ModelSettings


# ---------------------------------------------------------------------------
# La política
# ---------------------------------------------------------------------------


def decide(error: ModelAPIError, *, has_fallback: bool, retried: bool) -> Decision:
    """Qué hacer con un error del proveedor: reintentar, pasar al respaldo o fallar."""
    if isinstance(error, ModelAuthenticationError):
        return "raise"
    if isinstance(error, (ModelNotFoundError, ModelFeatureUnsupportedError)):
        return "fallback" if has_fallback else "raise"
    if isinstance(error, ModelRequestRejectedError):
        return "raise"
    if isinstance(error, (ModelRateLimitError, ModelOverloadedError, ModelQuotaExceededError)):
        if has_fallback:
            return "fallback"
        retry = not retried and not isinstance(error, ModelQuotaExceededError)
        return "retry" if retry else "raise"
    if _transient(error):
        if not retried:
            return "retry"
        return "fallback" if has_fallback else "raise"
    return "raise"


def _transient(error: ModelAPIError) -> bool:
    if isinstance(error, (ModelUnavailableError, ModelServerError, ModelConnectionError)):
        return True
    return isinstance(error, ModelHTTPError) and error.status_code >= 500


def reason(error: ModelAPIError) -> str:
    """El motivo de un error en pocas palabras, para el log y el informe, como "saturado (529)"."""
    status = getattr(error, "status_code", None)
    code = f" ({status})" if status else ""
    if isinstance(error, (ModelRateLimitError, ModelOverloadedError)):
        return f"saturado{code}"
    if isinstance(error, ModelQuotaExceededError):
        return f"sin crédito{code}"
    if isinstance(error, ModelNotFoundError):
        return f"el modelo no existe{code}"
    if isinstance(error, ModelFeatureUnsupportedError):
        return "PydanticAI no sabe que el modelo admita salida estructurada"
    if isinstance(error, ModelTimeoutError):
        return "dejó de enviar datos"
    if isinstance(error, ModelConnectionError):
        return "sin conexión"
    if _transient(error):
        return f"error del servidor{code}"
    return f"petición rechazada{code}"


def to_port_error(error: ModelAPIError, provider: str) -> LLMError:
    """El error de PydanticAI convertido en uno del puerto, sin el detalle del proveedor."""
    status = getattr(error, "status_code", None)
    if isinstance(error, ModelAuthenticationError):
        return ProviderAuthError("El proveedor rechazó la API key o sus permisos", provider=provider, status_code=status)
    if isinstance(error, ModelTimeoutError):
        return ProviderTimeoutError("El proveedor tardó demasiado en responder", provider=provider)
    if isinstance(error, (ModelRateLimitError, ModelQuotaExceededError)) or _transient(error):
        message = f"El proveedor del LLM no está disponible: {reason(error)}"
        return ProviderUnavailableError(message, provider=provider, status_code=status)
    if isinstance(error, ModelFeatureUnsupportedError):
        message = f"{reason(error)}: revisa LLM_MODEL o actualiza PydanticAI"
        return ProviderRequestError(message, provider=provider)
    return ProviderRequestError(f"El proveedor rechazó la petición: {reason(error)}", provider=provider, status_code=status)


def parse(response: ModelResponse, schema: type[T], max_tokens: int = MAX_TOKENS) -> T:
    """Valida la respuesta con el esquema, después de comprobar por qué terminó."""
    if response.finish_reason == "length":
        raise ResponseCutError(f"La respuesta se cortó al llegar a max_tokens ({max_tokens})")
    if response.finish_reason == "content_filter":
        raise ModelRefusedError("El modelo se negó a responder")
    text = "".join(part.content for part in response.parts if isinstance(part, TextPart)).strip()
    if not text:
        raise InvalidOutputError("El modelo no devolvió texto")
    try:
        return schema.model_validate_json(text)
    except ValidationError as error:
        detail = f"La respuesta del modelo no cumple el esquema: {error.error_count()} errores"
        raise InvalidOutputError(detail) from error


# ---------------------------------------------------------------------------
# El adaptador
# ---------------------------------------------------------------------------


def request_parameters(schema: type[BaseModel]) -> ModelRequestParameters:
    """La salida nativa con el esquema estricto: el proveedor garantiza que la respuesta lo cumple."""
    definition = OutputObjectDefinition(json_schema=schema.model_json_schema(), name=schema.__name__, strict=True)
    return ModelRequestParameters(output_mode="native", output_object=definition, allow_text_output=False)


def sent_schema(model: Model, schema: type[BaseModel]) -> dict:
    """El esquema tal como se le envía a `model`, ya adaptado a lo que acepta su API."""
    output = model.customize_request_parameters(request_parameters(schema)).output_object
    assert output is not None
    return output.json_schema


def _text_delta(event: ModelResponseStreamEvent) -> str:
    if isinstance(event, PartStartEvent) and isinstance(event.part, TextPart):
        return event.part.content
    if isinstance(event, PartDeltaEvent) and isinstance(event.delta, TextPartDelta):
        return event.delta.content_delta or ""
    return ""


class PydanticAILLM:
    """`StructuredLLM` con una cadena de modelos: el principal y, si lo hay, el respaldo."""

    def __init__(self, candidates: Sequence[Candidate], *, sleep: Sleep = asyncio.sleep):
        if not candidates:
            raise ValueError("Hace falta al menos un modelo")
        self.candidates = tuple(candidates)
        self.sleep = sleep

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        schema: type[T],
        *,
        label: str,
        on_text: TextCallback | None = None,
    ) -> tuple[T, CallUsage]:
        start = time.perf_counter()
        messages: list[ModelMessage] = [
            ModelRequest(parts=[SystemPromptPart(system_prompt), UserPromptPart(user_message)])
        ]
        parameters = request_parameters(schema)
        fallback_reason: str | None = None
        discarded_cost = 0.0
        attempts = 0
        for index, candidate in enumerate(self.candidates):
            has_fallback = index + 1 < len(self.candidates)
            retries = 0
            while True:
                if on_text is not None and attempts:
                    on_text("")  # vuelve a empezar: el texto anterior ya no vale
                attempts += 1
                try:
                    response = await self._stream(candidate, messages, parameters, on_text)
                except ModelAPIError as error:
                    decision = decide(error, has_fallback=has_fallback, retried=retries >= SAME_PROVIDER_RETRIES)
                    logger.warning(
                        "%s: %s con %s (intento %d); se decide %s",
                        label, reason(error), candidate.model_name, attempts, decision,
                    )
                    if decision == "retry":
                        await self.sleep(self._wait(error))
                        retries += 1
                        continue
                    if decision == "fallback":
                        fallback_reason = f"{candidate.model_name}: {reason(error)}"
                        break
                    raise to_port_error(error, candidate.provider) from error
                try:
                    parsed = parse(response, schema, candidate.settings.get("max_tokens", MAX_TOKENS))
                except EstimationError as error:
                    error.provider = candidate.provider
                    discarded_cost += self._cost(response)
                    if not has_fallback:
                        raise
                    logger.warning("%s: %s con %s; pasa al respaldo", label, error, candidate.model_name)
                    fallback_reason = f"{candidate.model_name}: {error}"
                    break
                usage = self._usage(response, candidate, label, start, retries, fallback_reason, discarded_cost)
                self._log(usage)
                return parsed, usage
        raise AssertionError("la cadena siempre termina en una respuesta o un error")

    async def _stream(
        self,
        candidate: Candidate,
        messages: list[ModelMessage],
        parameters: ModelRequestParameters,
        on_text: TextCallback | None,
    ) -> ModelResponse:
        """Un intento, con streaming. Con `on_text`, pasa el texto acumulado a medida que llega."""
        text = ""
        async with model_request_stream(
            candidate.model,
            messages,
            model_settings=candidate.settings,
            model_request_parameters=parameters,
            instrument=False,
        ) as stream:
            async for event in stream:
                delta = _text_delta(event)
                if delta and on_text is not None:
                    text += delta
                    on_text(text)
            return stream.get()

    def _wait(self, error: ModelAPIError) -> float:
        """Sin respaldo, un 429 espera lo que pida el proveedor; el resto se repite enseguida."""
        if isinstance(error, (ModelRateLimitError, ModelOverloadedError)):
            return min(error.retry_after or DEFAULT_RETRY_WAIT_SECONDS, MAX_RETRY_WAIT_SECONDS)
        return 0.0

    @staticmethod
    def _cost(response: ModelResponse) -> float:
        usage = response.usage
        fresh = usage.input_tokens - usage.cache_write_tokens - usage.cache_read_tokens
        cost = estimate_cost_usd(
            response.model_name or "", fresh, usage.cache_write_tokens, usage.cache_read_tokens, usage.output_tokens
        )
        return cost or 0.0

    @staticmethod
    def _usage(
        response: ModelResponse,
        candidate: Candidate,
        label: str,
        start: float,
        retries: int,
        fallback_reason: str | None,
        discarded_cost: float,
    ) -> CallUsage:
        usage = response.usage
        return CallUsage(
            model=response.model_name or candidate.model_name,
            # PydanticAI cuenta en la entrada lo que se escribió y lo que se leyó de la caché.
            input_tokens=usage.input_tokens - usage.cache_write_tokens - usage.cache_read_tokens,
            cache_creation_input_tokens=usage.cache_write_tokens,
            cache_read_input_tokens=usage.cache_read_tokens,
            output_tokens=usage.output_tokens,
            latency_ms=round((time.perf_counter() - start) * 1000),
            retries=retries,
            label=label,
            provider=candidate.provider,
            requested_model=candidate.model_name,
            fallback_reason=fallback_reason,
            discarded_cost_usd=round(discarded_cost, 6),
        )

    @staticmethod
    def _log(call: CallUsage) -> None:
        logger.info(
            "%s generado: proveedor=%s modelo=%s entrada=%d caché escrita=%d caché leída=%d salida=%d "
            "latencia=%d ms reintentos=%d respaldo=%s",
            call.label, call.provider, call.model, call.input_tokens, call.cache_creation_input_tokens,
            call.cache_read_input_tokens, call.output_tokens, call.latency_ms, call.retries,
            call.fallback_reason or "no",
        )
        if call.redirected:
            logger.warning("%s: se pidió %s y respondió %s", call.label, call.requested_model, call.model)


# ---------------------------------------------------------------------------
# La cadena, desde la configuración
# ---------------------------------------------------------------------------


def build_llm(
    settings: Settings,
    *,
    http_clients: Mapping[Provider, httpx2.AsyncClient] | None = None,
    sleep: Sleep = asyncio.sleep,
) -> PydanticAILLM:
    """El modelo principal y, si está activo, el respaldo. `http_clients` solo lo usan los tests."""
    names = [settings.LLM_MODEL]
    if settings.fallback_model is not None:
        names.append(settings.fallback_model)
    clients = http_clients or {}
    candidates = []
    for name in names:
        provider = provider_of(name)
        candidates.append(_candidate(name, provider, settings, clients.get(provider)))
    return PydanticAILLM(candidates, sleep=sleep)


def _candidate(
    name: str, provider: Provider, settings: Settings, http_client: httpx2.AsyncClient | None
) -> Candidate:
    timeout = httpx2.Timeout(settings.LLM_TIMEOUT_SECONDS, connect=CONNECT_TIMEOUT_SECONDS)
    if provider == "anthropic":
        if settings.USE_VERTEX_AI:
            client = AsyncAnthropicVertex(
                project_id=settings.GCP_PROJECT_ID,
                region=settings.GCP_LOCATION,
                timeout=timeout,
                max_retries=0,
                http_client=http_client,
            )
        else:
            client = AsyncAnthropic(
                api_key=settings.ANTHROPIC_API_KEY.get_secret_value(),
                timeout=timeout,
                max_retries=0,
                http_client=http_client,
            )
        model = AnthropicModel(name, provider=AnthropicProvider(anthropic_client=client))
        return Candidate(
            provider, name, model, AnthropicModelSettings(max_tokens=MAX_TOKENS, anthropic_cache_instructions=True)
        )
    http = http_client or httpx2.AsyncClient(timeout=timeout)
    if settings.USE_VERTEX_AI:
        google = GoogleCloudProvider(project=settings.GCP_PROJECT_ID, location=settings.GCP_LOCATION, http_client=http)
    else:
        google = GoogleProvider(api_key=settings.GEMINI_API_KEY.get_secret_value(), http_client=http)
    return Candidate(provider, name, GoogleModel(name, provider=google), GoogleModelSettings(max_tokens=GEMINI_MAX_TOKENS))
