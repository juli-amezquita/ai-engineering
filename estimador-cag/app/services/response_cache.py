"""La caché de respuestas: si llega otra vez la misma llamada al modelo, devuelve la que ya respondió.

`CachedLLM` envuelve al puerto del LLM (app/services/llm_port.py) y también lo implementa, así que ni
los servicios ni el adaptador saben que existe. Antes de cada llamada busca la respuesta por su
clave; si no la encuentra, llama al modelo y la guarda. Dónde se guarda lo decide el puerto de la
caché (app/services/response_cache_port.py): PostgreSQL o memoria.

Decisiones (bloque 4 del plan, dudas 2 y 3 de la S3):
- Se guarda cada llamada al modelo y no la estimación completa. Python vuelve a calcular las horas,
  el cronograma y el precio cada vez, así que un cambio en ese código se ve de inmediato y no
  cuando vence la caché.
- La clave es la huella SHA-256 de todo lo que cambia la respuesta: el system prompt (con el
  catálogo o las estimaciones de referencia), el mensaje (la transcripción, el inventario y los
  cambios de alcance), el esquema de la respuesta, el modelo y sus parámetros (`max_tokens` y el
  razonamiento, si se envía). Si cambian las referencias, cambia la clave del plan y la del
  inventario sigue valiendo.
- Solo se guarda lo que respondió el modelo principal. Una respuesta del respaldo es la segunda
  opción, y guardarla la repetiría aunque Claude ya esté disponible.
- Cada respuesta vence a las `RESPONSE_CACHE_TTL_HOURS` horas (24 por defecto, lo que propone la
  lectura 6), que no pueden pasar de la retención de las estimaciones: la respuesta puede citar
  frases de la reunión.
- Está apagada por defecto (`RESPONSE_CACHE=false`). La misma transcripción da estimaciones
  distintas de una llamada a otra, y con la caché se repetiría siempre la primera. El docente
  añadió que en el estimador casi no sirve, porque un presupuesto se procesa una sola vez.
- El evaluador de consistencia se la salta siempre (`skip_cache`): mide cuánto varía el modelo, y
  con la caché mediría la caché.
- Si una estimación falla o se borra, sus respuestas salen de la caché (`forget_estimation`). Así
  un reintento no repite una respuesta que no sirvió, y borrar una estimación borra también lo que
  el modelo respondió sobre ella.
- Si la caché falla, por ejemplo porque PostgreSQL no responde, la llamada sigue al modelo y el
  fallo queda en el log: la caché nunca tumba una estimación.
- Un acierto devuelve la respuesta con un registro sin tokens y sin costo, marcado `from_cache`.
  El log `llm.cache.hit` dice cuánto costó la respuesta original, que es lo que se ahorró.

La enciende el arranque de la API (app/main.py) con `use_response_cache`. El evaluador no pasa
por ese arranque, así que nunca la usa. Streamlit la usa porque llama a la API.
"""

import hashlib
import json
import logging
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta

from pydantic import ValidationError

from app.logging_config import log_event
from app.services.llm_port import CallUsage, ChatTurn, StructuredLLM, T, TextCallback
from app.services.response_cache_port import CachedResponse, ResponseCache
from app.services.tracing import current_estimation_id, fingerprint

logger = logging.getLogger(__name__)

# Se sube si cambia la forma de la clave o de lo que se guarda: las respuestas viejas dejan de encontrarse.
CACHE_KEY_VERSION = 1

_skip: ContextVar[bool] = ContextVar("skip_response_cache", default=False)


def _now() -> datetime:
    return datetime.now(UTC)


@contextmanager
def skip_cache() -> Iterator[None]:
    """Dentro del bloque, las llamadas van al modelo sin buscar ni guardar en la caché."""
    token = _skip.set(True)
    try:
        yield
    finally:
        _skip.reset(token)


def cache_key(system_prompt: str, user_message: str, schema: type, identity: Mapping[str, object]) -> str:
    """La huella de todo lo que cambia la respuesta. Lleva el texto completo, así que un espacio de
    más en la transcripción ya es otra clave."""
    payload = {
        "version": CACHE_KEY_VERSION,
        "system_prompt": system_prompt,
        "user_message": user_message,
        "schema": schema.model_json_schema(),
        "model": identity,
    }
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


@dataclass
class CachedLLM:
    """`StructuredLLM` con la caché delante: busca antes de llamar y guarda después."""

    llm: StructuredLLM
    cache: ResponseCache
    ttl: timedelta
    clock: Callable[[], datetime] = field(default=_now)

    @property
    def identity(self) -> Mapping[str, object]:
        return self.llm.identity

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
        if _skip.get() or history:
            return await self.llm.call(
                system_prompt,
                user_message,
                schema,
                label=label,
                on_text=on_text,
                prompt_version=prompt_version,
                history=history,
            )
        start = time.perf_counter()
        key = cache_key(system_prompt, user_message, schema, self.llm.identity)
        trace = {
            "label": label, "prompt_version": prompt_version, "prompt_hash": fingerprint(system_prompt),
            "cache_key": key[:12],
        }
        hit = await self._lookup(key, schema, trace, start)
        if hit is not None:
            parsed, usage = hit
            if on_text is not None:
                on_text(parsed.model_dump_json())  # el avance la recibe entera, de una vez
            return parsed, usage
        parsed, usage = await self.llm.call(
            system_prompt, user_message, schema, label=label, on_text=on_text, prompt_version=prompt_version
        )
        await self._store(key, parsed, usage, trace)
        return parsed, usage

    async def _lookup(
        self, key: str, schema: type[T], trace: dict[str, str], start: float
    ) -> tuple[T, CallUsage] | None:
        now = self.clock()
        try:
            entry = await self.cache.get(key, now=now)
        except Exception as error:  # noqa: BLE001 - sin caché, la llamada sigue al modelo
            log_event(logger, "llm.cache.unavailable", logging.WARNING, **trace, operation="get", error=type(error).__name__)
            return None
        if entry is not None:
            try:
                parsed = schema.model_validate(entry.response)
                original = CallUsage(**entry.call)
            except (ValidationError, TypeError) as error:  # guardada con otra versión del código
                log_event(logger, "llm.cache.unreadable", logging.WARNING, **trace, error=type(error).__name__)
                entry = None
        if entry is None:
            log_event(logger, "llm.cache.miss", **trace)
            return None
        usage = CallUsage(
            model=original.model,
            input_tokens=0,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            output_tokens=0,
            latency_ms=round((time.perf_counter() - start) * 1000),
            label=trace["label"],
            provider=original.provider,
            requested_model=original.requested_model,
            stop_reason=original.stop_reason,
            prompt_version=trace["prompt_version"],
            prompt_hash=trace["prompt_hash"],
            from_cache=True,
        )
        log_event(
            logger, "llm.cache.hit", **trace, provider=usage.provider, model=usage.model,
            age_s=round((now - entry.created_at).total_seconds()), saved_cost_usd=original.estimated_cost_usd,
            latency_ms=usage.latency_ms,
        )
        return parsed, usage

    async def _store(self, key: str, parsed: T, usage: CallUsage, trace: dict[str, str]) -> None:
        if usage.fallback_reason is not None:
            log_event(logger, "llm.cache.skipped", **trace, reason="respondió el respaldo")
            return
        now = self.clock()
        entry = CachedResponse(
            key=key,
            response=parsed.model_dump(mode="json"),
            call=asdict(usage),
            created_at=now,
            expires_at=now + self.ttl,
            estimation_id=current_estimation_id(),
        )
        try:
            await self.cache.put(entry)
        except Exception as error:  # noqa: BLE001 - la respuesta ya llegó: se devuelve aunque no se guarde
            log_event(logger, "llm.cache.unavailable", logging.WARNING, **trace, operation="put", error=type(error).__name__)
            return
        log_event(logger, "llm.cache.saved", **trace, ttl_hours=round(self.ttl.total_seconds() / 3600, 2))


# ---------------------------------------------------------------------------
# La caché del proceso
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Active:
    cache: ResponseCache
    ttl: timedelta


_active: _Active | None = None


def use_response_cache(cache: ResponseCache | None, ttl: timedelta = timedelta(hours=24)) -> None:
    """Enciende la caché para todo el proceso, o la apaga con None. La llama el arranque de la API."""
    global _active
    _active = _Active(cache, ttl) if cache is not None else None


def with_response_cache(llm: StructuredLLM) -> StructuredLLM:
    """El LLM con la caché delante, si está encendida; si no, el mismo LLM."""
    if _active is None:
        return llm
    return CachedLLM(llm, _active.cache, _active.ttl)


async def forget_estimation(estimation_id: str, reason: str) -> int:
    """Borra de la caché las respuestas que pidió una estimación que falló o se borró."""
    if _active is None:
        return 0
    try:
        deleted = await _active.cache.delete_estimation(estimation_id)
    except Exception as error:  # noqa: BLE001
        log_event(logger, "llm.cache.unavailable", logging.WARNING, operation="delete", error=type(error).__name__)
        return 0
    if deleted:
        log_event(logger, "llm.cache.forgotten", deleted=deleted, reason=reason)
    return deleted


async def purge_expired_responses(now: datetime) -> int:
    """Borra las respuestas vencidas. Corre con el borrado de las estimaciones viejas."""
    if _active is None:
        return 0
    try:
        deleted = await _active.cache.delete_expired(now)
    except Exception as error:  # noqa: BLE001
        log_event(logger, "llm.cache.unavailable", logging.WARNING, operation="purge", error=type(error).__name__)
        return 0
    if deleted:
        log_event(logger, "llm.cache.purged", deleted=deleted)
    return deleted
