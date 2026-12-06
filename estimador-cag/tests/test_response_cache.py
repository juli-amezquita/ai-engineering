"""La caché de respuestas (app/services/response_cache.py), con la API de Anthropic simulada.

Los tests que usan `open_response_cache` corren dos veces: con la caché en memoria y con
PostgreSQL, que se salta si no hay `TEST_DATABASE_URL` (ver tests/conftest.py). Así se comprueba que
los dos adaptadores se comportan igual.
"""

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import text

from app.adapters.memory_response_cache import InMemoryResponseCache
from app.adapters.pydantic_ai_llm import MAX_TOKENS, build_llm
from app.config import Settings, get_settings
from app.main import app
from app.schemas.inventory import ScopeInventory
from app.services import llm_service, response_cache
from app.services.estimation_runs import EstimationRuns
from app.services.inventory_service import MissingHours
from app.services.llm_port import ResponseCutError
from app.services.llm_service import call_structured
from app.services.planning import InvalidDraftError
from app.services.response_cache import (
    CachedLLM,
    cache_key,
    forget_estimation,
    purge_expired_responses,
    skip_cache,
    use_response_cache,
)
from app.services.response_cache_port import CachedResponse
from evals.consistency import call_once

from .conftest import (
    Clock,
    api_error,
    empty_response_cache,
    gemini_response,
    model_response,
)
from .test_api import BODY, CALL_COST, ESTIMATE, QUESTIONS, from_draft, reviewer
from .test_inventory import SAMPLE
from .test_logging import lines, named
from .test_plan import PLAN

TRANSCRIPTION = "Reunión con Marta Quintero, jefa de EHS, sobre la formación de seguridad en las canteras."
TTL = timedelta(hours=24)


def inventory_response():
    return model_response(text=SAMPLE.model_dump_json())


def with_cache(open_response_cache, scenario):
    """Corre `scenario(repository, cache)` con los dos vacíos y la caché encendida; al terminar la apaga."""
    async def main():
        repository, cache = await open_response_cache()
        use_response_cache(cache, TTL)
        try:
            return await scenario(repository, cache)
        finally:
            use_response_cache(None)
            await repository.close()

    return asyncio.run(main())


async def ask_inventory(message: str = "mensaje", **kwargs):
    return await call_structured("system", message, ScopeInventory, "Inventario", **kwargs)


# ---------------------------------------------------------------------------
# Qué se guarda y qué se devuelve
# ---------------------------------------------------------------------------


def test_the_same_call_is_answered_without_calling_the_model(open_response_cache, fake_anthropic):
    messages = fake_anthropic(inventory_response())
    texts: list[str] = []

    async def scenario(repository, cache):
        first = await ask_inventory()
        second = await ask_inventory(on_text=texts.append)
        return first, second

    (inventory, call), (cached, hit) = with_cache(open_response_cache, scenario)
    assert len(messages.calls) == 1
    assert cached == inventory
    assert hit.from_cache and not call.from_cache
    assert (hit.model, hit.provider, hit.label) == (call.model, "anthropic", "Inventario")
    assert hit.total_input_tokens == hit.output_tokens == 0 and hit.estimated_cost_usd == 0
    assert hit.prompt_hash == call.prompt_hash
    assert texts == [inventory.model_dump_json()]  # el avance recibe la respuesta entera, de una vez


def test_everything_that_changes_the_answer_changes_the_key():
    identity = {"provider": "anthropic", "model": "claude-haiku-5-5", "settings": {"max_tokens": 32_000}}
    key = cache_key("system", "mensaje", ScopeInventory, identity)
    others = {
        cache_key("system con otras referencias", "mensaje", ScopeInventory, identity),
        cache_key("system", "mensaje ", ScopeInventory, identity),  # un espacio de más en la reunión
        cache_key("system", "mensaje", MissingHours, identity),  # otro esquema
        cache_key("system", "mensaje", ScopeInventory, {**identity, "model": "claude-sonnet-5-5"}),
        cache_key("system", "mensaje", ScopeInventory, {**identity, "settings": {"max_tokens": 16_000}}),
        cache_key(
            "system", "mensaje", ScopeInventory,
            {**identity, "settings": {"max_tokens": 32_000, "anthropic_effort": "low"}},  # el razonamiento
        ),
    }
    assert key not in others and len(others) == 6
    assert len(key) == 64  # SHA-256: la clave no guarda el texto
    assert cache_key("system", "mensaje", ScopeInventory, dict(reversed(identity.items()))) == key


def test_the_key_has_the_main_model_and_everything_it_receives():
    assert build_llm(get_settings()).identity == {
        "provider": "anthropic",
        "model": "claude-haiku-5-5",
        "settings": {"max_tokens": MAX_TOKENS, "anthropic_cache_instructions": True},
    }


def test_an_answer_expires_after_its_hours(open_response_cache, fake_anthropic):
    messages = fake_anthropic(inventory_response())
    clock = Clock()

    async def scenario(repository, cache):
        llm = CachedLLM(llm_service.get_llm(), cache, TTL, clock)
        await llm.call("system", "mensaje", ScopeInventory, label="Inventario")
        clock.advance(hours=23)
        assert (await llm.call("system", "mensaje", ScopeInventory, label="Inventario"))[1].from_cache
        clock.advance(hours=2)  # ya pasaron 25 horas: vuelve a llamar al modelo y la guarda otra vez
        assert not (await llm.call("system", "mensaje", ScopeInventory, label="Inventario"))[1].from_cache
        clock.advance(hours=25)
        return await cache.delete_expired(clock())

    assert with_cache(open_response_cache, scenario) == 1
    assert len(messages.calls) == 2


def test_only_the_answers_of_the_main_model_are_saved(open_response_cache, fake_anthropic, fake_gemini):
    """Si Claude está saturado y responde Gemini, la siguiente vez se vuelve a intentar con Claude."""
    anthropic = fake_anthropic(api_error(529))
    google = fake_gemini(gemini_response(text=SAMPLE.model_dump_json()))

    async def scenario(repository, cache):
        return [(await ask_inventory())[1] for _ in range(2)]

    calls = with_cache(open_response_cache, scenario)
    assert len(anthropic.calls) == len(google.calls) == 2
    assert all(call.fallback_reason and not call.from_cache for call in calls)


def test_a_failed_call_is_not_saved(open_response_cache, fake_anthropic):
    messages = fake_anthropic(model_response(stop_reason="max_tokens"), inventory_response())

    async def scenario(repository, cache):
        with pytest.raises(ResponseCutError):
            await ask_inventory()
        return [(await ask_inventory())[1].from_cache for _ in range(2)]

    assert with_cache(open_response_cache, scenario) == [False, True]
    assert len(messages.calls) == 2


def test_saving_the_same_key_again_replaces_it(open_response_cache):
    async def scenario(repository, cache):
        now = datetime.now(UTC)
        first = CachedResponse("clave", {"version": 1}, {"model": "a"}, now, now + TTL)
        await cache.put(first)
        await cache.put(CachedResponse("clave", {"version": 2}, {"model": "b"}, now, now + TTL))  # dos peticiones a la vez
        return await cache.get("clave", now=now)

    saved = with_cache(open_response_cache, scenario)
    assert (saved.response, saved.call) == ({"version": 2}, {"model": "b"})


# ---------------------------------------------------------------------------
# Cuándo no se usa
# ---------------------------------------------------------------------------


def test_the_cache_is_off_by_default():
    settings = Settings()
    assert settings.RESPONSE_CACHE is False and settings.response_cache_ttl == TTL
    llm = llm_service.get_llm()
    assert response_cache.with_response_cache(llm) is llm  # sin caché delante


def test_the_cache_cannot_last_longer_than_the_estimations(monkeypatch):
    monkeypatch.setenv("RETENTION_DAYS", "1")
    monkeypatch.setenv("RESPONSE_CACHE_TTL_HOURS", "25")
    with pytest.raises(ValidationError, match="RESPONSE_CACHE_TTL_HOURS no puede pasar de RETENTION_DAYS"):
        Settings()


def test_skip_cache_neither_reads_nor_saves(fake_anthropic):
    messages = fake_anthropic(inventory_response())

    async def scenario():
        use_response_cache(InMemoryResponseCache(), TTL)
        with skip_cache():
            skipped = (await ask_inventory())[1]  # no se guarda
        saved = (await ask_inventory())[1]
        with skip_cache():
            fresh = (await ask_inventory())[1]  # no lee la que ya está guardada
        return skipped, saved, fresh, (await ask_inventory())[1]

    calls = asyncio.run(scenario())
    assert [call.from_cache for call in calls] == [False, False, False, True]
    assert len(messages.calls) == 3


def test_the_evaluator_always_skips_the_cache(fake_anthropic, tmp_path):
    """Mide cuánto varía el modelo: con la caché, solo la primera llamada llegaría al modelo."""
    messages = fake_anthropic(inventory_response())

    async def generate(transcription, scope_changes):
        return await ask_inventory(transcription)

    def serialize(result) -> dict:
        _, call = result
        return {"latency_ms": call.latency_ms, "from_cache": call.from_cache}

    async def scenario():
        use_response_cache(InMemoryResponseCache(), TTL)
        return [await call_once(run, TRANSCRIPTION, None, generate, tmp_path, serialize) for run in (1, 2, 3)]

    records = asyncio.run(scenario())
    assert len(messages.calls) == 3
    assert [record["from_cache"] for record in records] == [False, False, False]


class BrokenCache:
    """Una caché que no responde, como una PostgreSQL caída."""

    async def get(self, key, *, now):
        raise ConnectionRefusedError

    async def put(self, entry):
        raise ConnectionRefusedError

    async def delete_estimation(self, estimation_id):
        raise ConnectionRefusedError

    async def delete_expired(self, now):
        raise ConnectionRefusedError


def test_a_cache_that_fails_never_stops_an_estimation(fake_anthropic, caplog):
    caplog.set_level(logging.INFO, logger="app")
    messages = fake_anthropic(inventory_response())

    async def scenario():
        use_response_cache(BrokenCache(), TTL)
        inventory, call = await ask_inventory()
        await forget_estimation("8a1c0b52-3f7e-4c6b-9a0e-2f4d5b6c7d8e", "borrada")
        await purge_expired_responses(datetime.now(UTC))
        return inventory, call

    inventory, call = asyncio.run(scenario())
    assert inventory == SAMPLE and not call.from_cache and len(messages.calls) == 1
    failures = named(caplog, "llm.cache.unavailable")
    assert [line["operation"] for line in failures] == ["get", "put", "delete", "purge"]
    assert {line["error"] for line in failures} == {"ConnectionRefusedError"}


# ---------------------------------------------------------------------------
# Con el historial
# ---------------------------------------------------------------------------


def test_a_failed_estimation_takes_its_answers_out_of_the_cache(open_response_cache, fake_anthropic):
    """El modelo respondió, pero Python rechazó el plan: el reintento tiene que volver a preguntarle,
    no repetir la respuesta que no sirvió."""
    messages = fake_anthropic(inventory_response())

    async def rejecting(*args, **kwargs):
        await call_structured("plan", "mensaje del plan", ScopeInventory, "Plan")
        raise InvalidDraftError(["Una etapa no tiene tareas"])

    async def scenario(repository, cache):
        history = EstimationRuns(repository, reviewer, rejecting, clock=Clock())
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        for attempt in (history.estimate, history.retry):
            with pytest.raises(InvalidDraftError):
                await attempt(estimation_id)

    with_cache(open_response_cache, scenario)
    assert len(messages.calls) == 2


def test_deleting_an_estimation_deletes_its_answers(open_response_cache, fake_anthropic):
    messages = fake_anthropic(inventory_response())

    async def reviewing(transcription, scope_changes=None, on_event=None):
        await call_structured("revisión", transcription, ScopeInventory, "Inventario")
        return await reviewer(transcription, scope_changes)

    async def scenario(repository, cache):
        history = EstimationRuns(repository, reviewing, from_draft(), clock=Clock())
        first = (await history.ask(TRANSCRIPTION)).estimation_id
        await history.ask(TRANSCRIPTION)  # la misma reunión: sale de la caché
        await history.delete(first)
        await history.ask(TRANSCRIPTION)  # la respuesta se fue con la estimación que la pidió

    with_cache(open_response_cache, scenario)
    assert len(messages.calls) == 2


def test_with_its_variable_the_api_repeats_an_estimation_without_calling_the_model(
    monkeypatch, fake_anthropic, caplog
):
    caplog.set_level(logging.INFO, logger="app")
    monkeypatch.setenv("RESPONSE_CACHE", "true")
    get_settings.cache_clear()
    messages = fake_anthropic(inventory_response(), model_response(text=PLAN.model_dump_json()))
    with TestClient(app) as client:
        health = client.get("/health").json()
        asked = [client.post(QUESTIONS, json=BODY).json() for _ in range(2)]
        estimated = [client.post(ESTIMATE, json={"estimation_id": item["estimation_id"]}).json() for item in asked]
        history = client.get("/api/v1/estimates").json()["estimations"]
    assert response_cache._active is None  # se apaga al cerrar el servidor
    assert (health["response_cache"], health["response_cache_ttl_hours"]) == ("memoria", 24)
    assert len(messages.calls) == 2  # el inventario y el plan, una sola vez
    assert asked[1]["usage"]["cached_responses"] == 1 and asked[1]["estimated_cost_usd"] == 0
    first, second = estimated
    assert second["usage"]["cached_responses"] == 2 and second["estimated_cost_usd"] == 0
    assert second["summary"]["total_price_usd"] == first["summary"]["total_price_usd"]
    assert any(warning.startswith("Salió de la caché de respuestas") for warning in second["summary"]["warnings"])
    assert not any("caché de respuestas" in warning for warning in first["summary"]["warnings"])
    assert [item["cost_usd"] for item in history] == [0, pytest.approx(2 * CALL_COST, abs=1e-6)]
    hits = named(caplog, "llm.cache.hit")
    assert [hit["label"] for hit in hits] == ["Inventario", "Plan"]
    assert all(hit["saved_cost_usd"] == pytest.approx(CALL_COST, abs=1e-6) for hit in hits)
    assert BODY["transcription"][:60] not in json.dumps(lines(caplog), ensure_ascii=False)


# ---------------------------------------------------------------------------
# Lo propio de PostgreSQL
# ---------------------------------------------------------------------------


@pytest.mark.integration
def test_the_cache_table_uses_native_types(postgres_url):
    async def scenario():
        repository, cache = await empty_response_cache(postgres_url)
        try:
            now = datetime.now(UTC)
            entry = CachedResponse("a" * 64, {"a": 1}, {"model": "claude-haiku-5-5"}, now, now + TTL)
            await cache.put(entry)
            async with repository.engine.connect() as connection:
                types = dict((await connection.execute(text(
                    "SELECT column_name, data_type FROM information_schema.columns "
                    "WHERE table_name = 'llm_response_cache'"
                ))).all())
            return types, entry, await cache.get(entry.key, now=now)
        finally:
            await repository.close()

    types, entry, saved = asyncio.run(scenario())
    assert types == {
        "key": "text", "response": "jsonb", "call": "jsonb", "estimation_id": "uuid",
        "created_at": "timestamp with time zone", "expires_at": "timestamp with time zone",
    }
    assert saved == entry


@pytest.mark.integration
def test_the_cache_in_postgres_survives_a_restart(postgres_url, monkeypatch, fake_anthropic):
    async def empty():
        repository, _ = await empty_response_cache(postgres_url)
        await repository.close()

    asyncio.run(empty())
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    monkeypatch.setenv("RESPONSE_CACHE", "true")
    get_settings.cache_clear()
    messages = fake_anthropic(inventory_response())
    with TestClient(app) as client:
        assert client.get("/health").json()["response_cache"] == "postgres"
        client.post(QUESTIONS, json=BODY)
    with TestClient(app) as client:  # otro arranque: la respuesta sigue guardada
        again = client.post(QUESTIONS, json=BODY).json()
    assert len(messages.calls) == 1 and again["usage"]["cached_responses"] == 1
