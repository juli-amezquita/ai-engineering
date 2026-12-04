"""El servicio del LLM y el system prompt, con la API de Anthropic simulada."""

import asyncio
import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.adapters.pydantic_ai_llm import MAX_TOKENS, build_llm
from app.config import Settings, get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.draft import EstimationDraft
from app.services.llm_service import (
    CallUsage,
    DraftResult,
    EstimationError,
    ProviderTimeoutError,
    generate_draft,
    get_system_prompt,
)

from .conftest import claude_schema, model_response, stopped_arriving, user_text

THINKING_ONLY = SimpleNamespace(type="thinking", thinking="", signature="s")


def test_call_shape(fake_anthropic):
    messages = fake_anthropic()
    result = asyncio.run(generate_draft("Transcripción de prueba"))
    call = messages.calls[0]
    # lo mismo que antes de PydanticAI, con streaming y sin `thinking`: Haiku razona a su manera
    assert set(call) == {"model", "max_tokens", "system", "messages", "output_config", "stream"}
    assert call["model"] == "claude-haiku-5-5" and call["max_tokens"] == MAX_TOKENS == 32_000
    assert call["stream"] is True
    assert call["system"] == [
        {"type": "text", "text": get_system_prompt(), "cache_control": {"type": "ephemeral", "ttl": "5m"}}
    ]
    assert len(call["messages"]) == 1 and call["messages"][0]["role"] == "user"
    assert user_text(call) == "Transcripción de prueba"
    assert call["output_config"] == {"format": {"type": "json_schema", "schema": claude_schema(EstimationDraft)}}
    assert result.draft == ESTIMATION_EXAMPLES[1].draft
    assert (result.provider, result.cache_read_input_tokens, result.input_tokens) == ("anthropic", 20_639, 1_656)
    assert result.calls[0].requested_model == "claude-haiku-5-5" and not result.calls[0].redirected


def test_schema_is_strict_and_lists_the_roles():
    schema = claude_schema(EstimationDraft)

    def objects(node):
        if isinstance(node, dict):
            if node.get("type") == "object":
                yield node
            for value in node.values():
                yield from objects(value)
        elif isinstance(node, list):
            for value in node:
                yield from objects(value)

    assert all(node.get("additionalProperties") is False for node in objects(schema))
    text = json.dumps(schema, ensure_ascii=False)
    assert "Gestión de proyecto" in text and "QA" in text


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (model_response(stop_reason="max_tokens"), "se cortó"),
        (model_response(stop_reason="refusal"), "se negó"),
        (model_response(blocks=[THINKING_ONLY]), "no devolvió texto"),
        (model_response(text='{"project_name": "a medias"}'), "no cumple el esquema"),
    ],
)
def test_unusable_responses_raise(fake_anthropic, response, message):
    fake_anthropic(response)
    with pytest.raises(EstimationError, match=message):
        asyncio.run(generate_draft("Transcripción de prueba"))


def test_the_client_gives_up_after_three_minutes_without_data(monkeypatch):
    client = build_llm(get_settings()).candidates[0].model.client
    assert (client.timeout.connect, client.timeout.read) == (5.0, 180)
    assert client.max_retries == 0  # los reintentos los decide el adaptador, no el SDK
    monkeypatch.setenv("LLM_TIMEOUT_SECONDS", "30")
    get_settings.cache_clear()
    assert build_llm(get_settings()).candidates[0].model.client.timeout.read == 30


def test_a_response_that_stops_arriving_is_retried_once(fake_anthropic):
    messages = fake_anthropic(stopped_arriving(), model_response())
    result = asyncio.run(generate_draft("Transcripción de prueba"))
    assert len(messages.calls) == 2 and messages.calls[0] == messages.calls[1]
    assert result.calls[0].retries == 1


def test_a_response_that_stops_arriving_twice_is_a_timeout(fake_anthropic):
    messages = fake_anthropic(stopped_arriving())  # la repite en cada intento
    with pytest.raises(ProviderTimeoutError):
        asyncio.run(generate_draft("Transcripción de prueba"))
    assert len(messages.calls) == 2


@pytest.mark.parametrize("model", ["gpt-6", "llama-5"])
def test_an_unknown_model_does_not_start(monkeypatch, model):
    monkeypatch.setenv("LLM_MODEL", model)
    with pytest.raises(ValidationError, match="No sé qué proveedor"):
        Settings()


def test_system_prompt_order_and_no_money():
    prompt = get_system_prompt()
    headings = ["# Rol", "# Tarea", "# Qué devolver", "===== ESTIMACIÓN DE REFERENCIA 1",
                "===== FIN DE LAS ESTIMACIONES", "# Alcance", "# Reglas de estimación",
                "# Restricciones"]
    positions = [prompt.index(heading) for heading in headings]
    assert positions == sorted(positions)
    for word in ["USD/h", "146.79", "366,797", "margen", "Latinoamérica", "Los Ángeles"]:
        assert word not in prompt, f"el prompt no debería contener {word!r}"


def test_estimated_cost():
    draft = ESTIMATION_EXAMPLES[0].draft
    call = CallUsage("claude-haiku-5-5", 1_656, 20_515, 0, 9_759, 44_466)
    real_call = DraftResult(draft, "anthropic", (call,))
    assert real_call.estimated_cost_usd == pytest.approx(0.0076095, abs=1e-6)
    # Con dos llamadas, cada costo se calcula aparte y se suma; la latencia también se suma.
    two_calls = DraftResult(draft, "anthropic", (call, call))
    assert two_calls.estimated_cost_usd == pytest.approx(2 * 0.0076095, abs=1e-6)
    assert two_calls.latency_ms == 2 * 44_466 and two_calls.output_tokens == 2 * 9_759
    unknown = DraftResult(draft, "anthropic", (call, CallUsage("otro-modelo", 1, 0, 0, 1, 1)))
    assert unknown.estimated_cost_usd is None


def test_scope_changes_go_in_the_user_message(fake_anthropic):
    messages = fake_anthropic()
    result = asyncio.run(generate_draft("Transcripción", "Incluir la producción de contenidos."))
    content = user_text(messages.calls[0])
    assert content.startswith("<transcripcion>\nTranscripción\n</transcripcion>")
    changes = "<cambios_de_alcance>\nIncluir la producción de contenidos.\n</cambios_de_alcance>"
    assert changes in content
    assert result.scope_changes == "Incluir la producción de contenidos."
