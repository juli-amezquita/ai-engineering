"""Servicio del LLM: la llamada estructurada que usan los servicios y el borrador en una sola llamada.

Los servicios piden la respuesta con `call_structured`, que la delega en el puerto del LLM
(app/services/llm_port.py). El adaptador que lo implementa (app/adapters/pydantic_ai_llm.py) se
crea aquí una sola vez, con la configuración: Claude responde primero y Gemini es el respaldo.
Este módulo no importa ningún SDK, así que el router, el evaluador y los tests pueden importarlo sin
una API key.

La llamada es single-turn, el modo transaccional del ejercicio:
- [system]    instrucciones + estimaciones de referencia (va en caché en el proveedor);
- [user]      la transcripción de la reunión;
- [assistant] la respuesta del modelo: un JSON con el esquema que se pida.

`generate_draft` es la estimación en una sola llamada, con el esquema de app/schemas/draft.py. Se
mantiene como línea base del evaluador de consistencia; el estimador usa el inventario y el plan
(app/services/plan_service.py).

Si la caché de respuestas está encendida (app/services/response_cache.py), `call_structured` la
pone delante del adaptador: una llamada que ya se hizo se responde sin llamar al modelo.

Los errores, los precios y el registro de cada llamada se definen en el puerto y se exponen aquí
también, porque el router y el evaluador los importan desde este módulo.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache

from app.adapters.pydantic_ai_llm import build_llm
from app.config import get_settings
from app.schemas.draft import EstimationDraft
from app.schemas.inventory import ScopeInventory
from app.services.llm_port import (
    CallUsage,
    ChatTurn,
    EstimationError,
    LLMError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    StructuredLLM,
    T,
    TextCallback,
    estimate_cost_usd,
)
from app.services.prompt_builder import DRAFT_PROMPT_VERSION, build_system_prompt, build_user_message
from app.services.response_cache import with_response_cache

__all__ = [
    "CallUsage",
    "ChatTurn",
    "DraftResult",
    "EstimationError",
    "LLMError",
    "ProviderAuthError",
    "ProviderRequestError",
    "ProviderTimeoutError",
    "ProviderUnavailableError",
    "answered_by",
    "call_structured",
    "estimate_cost_usd",
    "generate_draft",
    "get_llm",
    "get_system_prompt",
    "model_warnings",
]


@dataclass(frozen=True)
class DraftResult:
    """El borrador de la estimación y las llamadas al modelo que hicieron falta para obtenerlo.

    Con una sola llamada, `calls` tiene el borrador. Con el inventario, tiene el inventario de
    alcance, la llamada que completa horas si hizo falta y el plan (app/services/plan_service.py).
    Los tokens, la latencia y el costo son la suma de todas.
    """

    draft: EstimationDraft
    provider: str  # quién respondió: "anthropic", "google" o los dos, si respondió el respaldo
    calls: tuple[CallUsage, ...]
    scope_changes: str | None = None  # cambios de alcance que indicó la consultora
    inventory: ScopeInventory | None = None  # el inventario, si la estimación partió de él

    @property
    def model(self) -> str:
        return self.calls[-1].model

    @property
    def input_tokens(self) -> int:
        return sum(call.input_tokens for call in self.calls)

    @property
    def cache_creation_input_tokens(self) -> int:
        return sum(call.cache_creation_input_tokens for call in self.calls)

    @property
    def cache_read_input_tokens(self) -> int:
        return sum(call.cache_read_input_tokens for call in self.calls)

    @property
    def output_tokens(self) -> int:
        return sum(call.output_tokens for call in self.calls)

    @property
    def latency_ms(self) -> int:
        """Las llamadas van una detrás de otra, así que la latencia es la suma."""
        return sum(call.latency_ms for call in self.calls)

    @property
    def estimated_cost_usd(self) -> float | None:
        """Suma del costo de cada llamada; None si no se conoce el precio de alguna."""
        costs = [call.estimated_cost_usd for call in self.calls]
        return None if None in costs else round(sum(costs), 6)


@lru_cache
def get_llm() -> StructuredLLM:
    """Un solo adaptador por proceso, con los modelos de la configuración."""
    return build_llm(get_settings())


@lru_cache
def get_system_prompt() -> str:
    """Los ejemplos son estáticos: el system prompt se construye una sola vez."""
    return build_system_prompt()


async def call_structured(
    system_prompt: str,
    user_message: str,
    schema: type[T],
    label: str,
    on_text: TextCallback | None = None,
    *,
    prompt_version: str = "",
    history: Sequence[ChatTurn] = (),
) -> tuple[T, CallUsage]:
    """Una llamada con respuesta estructurada: el system prompt va en caché y la respuesta se valida.

    La usan el borrador, el inventario, las horas que faltan, el plan y las sesiones multi-turno.
    `label` nombra la llamada en el log y en las métricas, `prompt_version` dice qué versión del
    system prompt usa y `history` aporta los turnos en ventana de una sesión conversacional.
    """
    return await with_response_cache(get_llm()).call(
        system_prompt,
        user_message,
        schema,
        label=label,
        on_text=on_text,
        prompt_version=prompt_version,
        history=history,
    )


def answered_by(calls: Sequence[CallUsage]) -> str:
    """Los proveedores que respondieron, en orden y sin repetir: "anthropic" o "anthropic, google"."""
    providers = [call.provider for call in calls if call.provider]
    return ", ".join(dict.fromkeys(providers)) or get_settings().provider


def model_warnings(calls: Sequence[CallUsage]) -> list[str]:
    """Las alertas del informe interno sobre quién respondió: el respaldo, otro modelo o la caché."""
    warnings = []
    fallbacks = [call for call in calls if call.fallback_reason]
    if fallbacks:
        labels_by_reason: dict[str, list[str]] = {}
        for call in fallbacks:
            labels_by_reason.setdefault(call.fallback_reason, []).append(call.label or "una llamada")
        detail = "; ".join(f"{', '.join(labels)} ({reason})" for reason, labels in labels_by_reason.items())
        models = ", ".join(dict.fromkeys(call.model for call in fallbacks))
        warnings.append(
            f"Respondió el modelo de respaldo, {models}, en: {detail}. Sus estimaciones pueden variar "
            "más que las del modelo principal: revisa las horas y las etapas antes de enviar la propuesta."
        )
    redirected = [call for call in calls if call.redirected]
    if redirected:
        detail = "; ".join(f"se pidió {call.requested_model} y respondió {call.model}" for call in redirected)
        warnings.append(f"El proveedor respondió con otro modelo: {detail}. Revisa la configuración.")
    cached = [call.label or "una llamada" for call in calls if call.from_cache]
    if cached:
        warnings.append(
            f"Salió de la caché de respuestas, sin llamar al modelo: {', '.join(cached)}. Es la respuesta "
            "que dio el modelo la primera vez que recibió lo mismo, no una nueva: la misma reunión puede "
            "dar otra estimación. Para pedir una nueva, apaga RESPONSE_CACHE o espera a que venza."
        )
    return warnings


async def generate_draft(transcription: str, scope_changes: str | None = None) -> DraftResult:
    """Pide al modelo el borrador de la estimación, con los cambios de alcance si los hay."""
    draft, call = await call_structured(
        get_system_prompt(),
        build_user_message(transcription, scope_changes),
        EstimationDraft,
        "Borrador",
        prompt_version=DRAFT_PROMPT_VERSION,
    )
    return DraftResult(draft, answered_by((call,)), (call,), scope_changes)
