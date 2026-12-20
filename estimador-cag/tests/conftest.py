"""Configuración común de los tests: nunca usan una clave real ni llaman a la API de un proveedor.

- Las variables de entorno se fijan con una clave falsa y el `.env` no se lee, así que los tests
  dan lo mismo en local y en CI, donde no hay `.env`. Sin la clave de Gemini, no hay respaldo.
- `fake_anthropic` y `fake_gemini` simulan las APIs por HTTP: el adaptador, PydanticAI y los SDK
  funcionan como en producción, pero cada petición llega a una función que la guarda y responde lo
  que se le dé, en orden. Las respuestas llegan en streaming, en fragmentos, como las reales.
  `fake_gemini` además pone una clave falsa de Gemini, así que activa el respaldo.
- `open_repository` prueba el historial con los dos repositorios: en memoria siempre, y en
  PostgreSQL si hay `TEST_DATABASE_URL` (en el entorno o en el `.env`, lo único que se lee de él).
  Esos tests van marcados como `integration` y vacían la tabla, así que la base tiene que terminar
  en `_test`. `open_response_cache` hace lo mismo con la caché de respuestas.
- La caché de respuestas está apagada en cada test, y se vuelve a apagar al terminar, aunque el
  test la haya encendido.
"""

import asyncio
import json
import os
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import httpx2
import pytest
from anthropic import AsyncAnthropic
from pydantic import BaseModel
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.anthropic import AnthropicProvider

from dotenv import dotenv_values
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.adapters.memory_repository import InMemoryEstimationRepository
from app.adapters.memory_response_cache import InMemoryResponseCache
from app.adapters.postgres_repository import PostgresEstimationRepository, asyncpg_url
from app.adapters.postgres_response_cache import PostgresResponseCache
from app.adapters.pydantic_ai_llm import build_llm, sent_schema
from app.config import ENV_FILE, Settings, get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.services import llm_service
from app.services.response_cache import use_response_cache

FAKE_KEY = "sk-ant-clave-falsa-para-tests"
FAKE_GEMINI_KEY = "gemini-clave-falsa-para-tests"
REQUEST = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
REAL_GET_LLM = llm_service.get_llm  # `fake_apis` lo sustituye durante algunos tests


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    monkeypatch.setenv("LLM_MODEL", "claude-haiku-5-5")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    for name in ("GEMINI_API_KEY", "LLM_FALLBACK_MODEL", "USE_VERTEX_AI", "GCP_PROJECT_ID", "GCP_LOCATION",
                 "DATABASE_URL", "RETENTION_DAYS", "RESPONSE_CACHE", "RESPONSE_CACHE_TTL_HOURS",
                 "PII_GUARDRAIL_MODE", "SESSION_MAX_TURNS", "SESSION_TTL_HOURS"):
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    REAL_GET_LLM.cache_clear()
    use_response_cache(None)
    yield
    use_response_cache(None)
    get_settings.cache_clear()
    REAL_GET_LLM.cache_clear()


# ---------------------------------------------------------------------------
# Respuestas
# ---------------------------------------------------------------------------


def model_response(text: str | None = None, stop_reason: str = "end_turn", blocks=None):
    """Una respuesta de Anthropic: un bloque de thinking y el JSON en un bloque de texto."""
    if text is None:
        text = ESTIMATION_EXAMPLES[1].draft.model_dump_json()
    if blocks is None:
        blocks = [
            SimpleNamespace(type="thinking", thinking="", signature="firma"),
            SimpleNamespace(type="text", text=text),
        ]
    usage = SimpleNamespace(
        input_tokens=1_656,
        cache_creation_input_tokens=0,
        cache_read_input_tokens=20_639,
        output_tokens=9_000,
    )
    return SimpleNamespace(
        content=blocks, stop_reason=stop_reason, usage=usage, model="claude-haiku-5-5"
    )


def gemini_response(text: str | None = None, finish_reason: str = "STOP", model: str = "gemini-4-hydrogen"):
    """Una respuesta de Gemini: el JSON, con 20,000 tokens leídos de su caché implícita."""
    if text is None:
        text = ESTIMATION_EXAMPLES[1].draft.model_dump_json()
    usage = SimpleNamespace(prompt=22_295, cached=20_000, candidates=6_000, thoughts=3_000)
    return SimpleNamespace(text=text, finish_reason=finish_reason, usage=usage, model=model)


def api_error(status: int, retry_after: float | None = None) -> SimpleNamespace:
    """Un error HTTP del proveedor, como 429, 529 o 500."""
    return SimpleNamespace(status=status, retry_after=retry_after)


def stopped_arriving() -> httpx2.ReadTimeout:
    """La respuesta empieza a llegar y deja de hacerlo, hasta que se agota el tiempo de espera."""
    return httpx2.ReadTimeout("", request=REQUEST)


def user_text(body: dict) -> str:
    """El mensaje del usuario de una petición a Anthropic."""
    content = body["messages"][0]["content"]
    return content if isinstance(content, str) else "".join(block["text"] for block in content)


def claude_schema(schema: type[BaseModel]) -> dict:
    """El esquema tal como se le envía a Claude, sin hacer ninguna llamada."""
    model = AnthropicModel(
        "claude-haiku-5-5", provider=AnthropicProvider(anthropic_client=AsyncAnthropic(api_key=FAKE_KEY))
    )
    return sent_schema(model, schema)


# ---------------------------------------------------------------------------
# Las APIs simuladas
# ---------------------------------------------------------------------------

ANTHROPIC_ERRORS = {
    400: "invalid_request_error", 401: "authentication_error", 403: "permission_error",
    404: "not_found_error", 429: "rate_limit_error", 500: "api_error", 503: "api_error",
    529: "overloaded_error",
}
GOOGLE_STATUSES = {
    400: "INVALID_ARGUMENT", 401: "UNAUTHENTICATED", 403: "PERMISSION_DENIED", 404: "NOT_FOUND",
    429: "RESOURCE_EXHAUSTED", 500: "INTERNAL", 503: "UNAVAILABLE",
}


class BrokenStream(httpx2.AsyncByteStream):
    """Entrega el comienzo de la respuesta y después lanza el error, como una conexión que se cuelga."""

    def __init__(self, start: bytes, error: Exception):
        self.start, self.error = start, error

    async def __aiter__(self):
        yield self.start
        raise self.error


def _sse(events: list[dict]) -> str:
    return "".join(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events)


def _chunks(text: str, size: int = 40) -> list[str]:
    return [text[start:start + size] for start in range(0, len(text), size)] or [""]


def _anthropic_start(usage) -> dict:
    return {
        "type": "message_start",
        "message": {
            "id": "msg_prueba", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
            "content": [], "stop_reason": None, "stop_sequence": None,
            "usage": {
                "input_tokens": usage.input_tokens,
                "cache_creation_input_tokens": usage.cache_creation_input_tokens,
                "cache_read_input_tokens": usage.cache_read_input_tokens,
                "output_tokens": 1,
            },
        },
    }


def anthropic_http(response) -> httpx2.Response:
    """Convierte una respuesta de prueba en lo que devolvería la API de Anthropic."""
    headers = {"content-type": "text/event-stream"}
    if isinstance(response, httpx2.TimeoutException):
        events = [
            _anthropic_start(model_response().usage),
            {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
            {"type": "content_block_delta", "index": 0,
             "delta": {"type": "text_delta", "text": '{"project_name": "Formación de segu'}},
        ]
        return httpx2.Response(200, headers=headers, stream=BrokenStream(_sse(events).encode(), response))
    if hasattr(response, "status"):
        body = {"type": "error", "error": {"type": ANTHROPIC_ERRORS[response.status], "message": "error de prueba"}}
        extra = {"retry-after": str(response.retry_after)} if response.retry_after else {}
        return httpx2.Response(response.status, json=body, headers=extra)
    events = [_anthropic_start(response.usage)]
    for index, block in enumerate(response.content):
        if block.type == "thinking":
            events += [
                {"type": "content_block_start", "index": index,
                 "content_block": {"type": "thinking", "thinking": "", "signature": ""}},
                {"type": "content_block_delta", "index": index,
                 "delta": {"type": "signature_delta", "signature": block.signature}},
            ]
        else:
            events.append({"type": "content_block_start", "index": index, "content_block": {"type": "text", "text": ""}})
            events += [
                {"type": "content_block_delta", "index": index, "delta": {"type": "text_delta", "text": chunk}}
                for chunk in _chunks(block.text)
            ]
        events.append({"type": "content_block_stop", "index": index})
    events += [
        {"type": "message_delta", "delta": {"stop_reason": response.stop_reason, "stop_sequence": None},
         "usage": {"output_tokens": response.usage.output_tokens}},
        {"type": "message_stop"},
    ]
    return httpx2.Response(200, headers=headers, text=_sse(events))


def gemini_http(response) -> httpx2.Response:
    """Convierte una respuesta de prueba en lo que devolvería la API de Gemini."""
    if isinstance(response, httpx2.TimeoutException):
        start = {"candidates": [{"content": {"role": "model", "parts": [{"text": '{"project_name": "Form'}]}}]}
        stream = BrokenStream(f"data: {json.dumps(start)}\n\n".encode(), response)
        return httpx2.Response(200, headers={"content-type": "text/event-stream"}, stream=stream)
    if hasattr(response, "status"):
        error = {"code": response.status, "message": "error de prueba", "status": GOOGLE_STATUSES[response.status]}
        return httpx2.Response(response.status, json={"error": error})
    chunks = _chunks(response.text, 400)
    body = ""
    for number, chunk in enumerate(chunks, start=1):
        candidate = {"content": {"role": "model", "parts": [{"text": chunk}]}}
        if number == len(chunks):
            candidate["finishReason"] = response.finish_reason
        usage = response.usage
        data = {
            "candidates": [candidate],
            "modelVersion": response.model,
            "usageMetadata": {
                "promptTokenCount": usage.prompt, "cachedContentTokenCount": usage.cached,
                "candidatesTokenCount": usage.candidates, "thoughtsTokenCount": usage.thoughts,
                "totalTokenCount": usage.prompt + usage.candidates + usage.thoughts,
            },
        }
        body += f"data: {json.dumps(data)}\n\n"
    return httpx2.Response(200, headers={"content-type": "text/event-stream"}, text=body)


class FakeAPI:
    """La API de un proveedor: guarda el cuerpo de cada petición y responde en orden. Cuando se
    acaban las respuestas, repite la última."""

    def __init__(self, responses, encode):
        self.responses = list(responses)
        self.encode = encode
        self.calls: list[dict] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.calls.append(json.loads(request.content))
        return self.encode(self.responses[min(len(self.calls), len(self.responses)) - 1])


@pytest.fixture
def fake_apis(monkeypatch):
    """Las APIs simuladas que use el test. Un proveedor sin API simulada hace fallar el test."""
    apis: dict[str, FakeAPI] = {}
    waits: list[float] = []

    def client(provider: str) -> httpx2.AsyncClient:
        def handle(request: httpx2.Request) -> httpx2.Response:
            assert provider in apis, f"el test no esperaba una llamada a {provider}"
            return apis[provider](request)

        return httpx2.AsyncClient(transport=httpx2.MockTransport(handle), timeout=httpx2.Timeout(180, connect=5))

    async def no_wait(seconds: float) -> None:
        waits.append(seconds)

    def llm():
        clients = {"anthropic": client("anthropic"), "google": client("google")}
        return build_llm(get_settings(), http_clients=clients, sleep=no_wait)

    monkeypatch.setattr(llm_service, "get_llm", llm)
    return SimpleNamespace(apis=apis, waits=waits)


@pytest.fixture
def fake_anthropic(fake_apis):
    """Sustituye la API de Anthropic. Devuelve una función para fijar las respuestas, en orden."""

    def use(*responses) -> FakeAPI:
        fake_apis.apis["anthropic"] = FakeAPI(responses or [model_response()], anthropic_http)
        return fake_apis.apis["anthropic"]

    return use


@pytest.fixture
def fake_gemini(fake_apis, monkeypatch):
    """Sustituye la API de Gemini y pone su clave, así que el respaldo queda activo."""
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_GEMINI_KEY)
    get_settings.cache_clear()

    def use(*responses) -> FakeAPI:
        fake_apis.apis["google"] = FakeAPI(responses or [gemini_response()], gemini_http)
        return fake_apis.apis["google"]

    return use


# ---------------------------------------------------------------------------
# El repositorio
# ---------------------------------------------------------------------------


def integration_database_url() -> str | None:
    """La base de los tests contra PostgreSQL, del entorno o del .env; None si no hay."""
    return os.environ.get("TEST_DATABASE_URL") or dotenv_values(ENV_FILE).get("TEST_DATABASE_URL") or None


@pytest.fixture
def postgres_url() -> str:
    url = integration_database_url()
    if url is None:
        pytest.skip("Sin TEST_DATABASE_URL: los tests contra PostgreSQL se saltan")
    if not (make_url(asyncpg_url(url)).database or "").endswith("_test"):
        pytest.skip("TEST_DATABASE_URL tiene que ser una base que termine en _test, porque los tests vacían la tabla")
    return url


async def empty_postgres(url: str) -> PostgresEstimationRepository:
    """Se conecta, crea la tabla si no existe y la vacía."""
    repository = await PostgresEstimationRepository.connect(url)
    async with repository.engine.begin() as connection:
        await connection.execute(text("TRUNCATE estimation_runs"))
    return repository


@pytest.fixture(params=["memoria", pytest.param("postgres", marks=pytest.mark.integration)])
def open_repository(request):
    """Abre un repositorio vacío. Va dentro de cada `asyncio.run`, porque las conexiones de
    asyncpg viven en el bucle de eventos que las creó."""
    if request.param == "memoria":
        async def memory() -> InMemoryEstimationRepository:
            return InMemoryEstimationRepository()
        return memory
    url = request.getfixturevalue("postgres_url")
    return lambda: empty_postgres(url)


async def empty_response_cache(url: str) -> tuple[PostgresEstimationRepository, PostgresResponseCache]:
    """El repositorio vacío y la caché vacía, con la misma conexión, como en main.py."""
    repository = await empty_postgres(url)
    cache = await PostgresResponseCache.connect(repository.engine)
    async with repository.engine.begin() as connection:
        await connection.execute(text("TRUNCATE llm_response_cache"))
    return repository, cache


@pytest.fixture(params=["memoria", pytest.param("postgres", marks=pytest.mark.integration)])
def open_response_cache(request):
    """Abre un repositorio y una caché vacíos, en el mismo lugar, como main.py."""
    if request.param == "memoria":
        async def memory():
            return InMemoryEstimationRepository(), InMemoryResponseCache()
        return memory
    url = request.getfixturevalue("postgres_url")
    return lambda: empty_response_cache(url)


def with_repository(open_repository, scenario):
    """Corre `scenario(repository)` con un repositorio vacío, y lo cierra al terminar."""
    async def main():
        repository = await open_repository()
        try:
            return await scenario(repository)
        finally:
            await repository.close()

    return asyncio.run(main())


class Clock:
    """Un reloj que el test mueve a mano, para la retención y el bloqueo que se queda colgado."""

    def __init__(self) -> None:
        self.now = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **delta: float) -> None:
        self.now += timedelta(**delta)
