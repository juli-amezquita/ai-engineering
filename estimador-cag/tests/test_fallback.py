"""La política de respaldo del adaptador: una prueba por cada fila de la tabla de
app/adapters/pydantic_ai_llm.py, con las APIs de Anthropic y de Gemini simuladas por HTTP."""

import asyncio

import pytest
from pydantic import ValidationError

from app.config import Settings, get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.draft import EstimationDraft
from app.services.estimation_service import estimate
from app.services.llm_port import (
    InvalidOutputError,
    ModelRefusedError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    ResponseCutError,
    estimate_cost_usd,
)
from app.services.llm_service import call_structured, generate_draft, model_warnings

from .conftest import api_error, gemini_response, model_response, stopped_arriving
from .test_inventory import SAMPLE
from .test_plan import PLAN

DRAFT = ESTIMATION_EXAMPLES[1].draft


def draft():
    return asyncio.run(generate_draft("Transcripción de prueba"))


# ---------------------------------------------------------------------------
# Saturado: pasa al respaldo sin reintentar
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("status", [429, 529])
def test_a_saturated_provider_goes_straight_to_the_fallback(fake_anthropic, fake_gemini, status):
    claude, gemini = fake_anthropic(api_error(status)), fake_gemini()
    result = draft()
    assert len(claude.calls) == 1 and len(gemini.calls) == 1  # sin reintentar en hora punta
    (call,) = result.calls
    assert (call.provider, call.model, call.retries) == ("google", "gemini-4-hydrogen", 0)
    assert call.fallback_reason == f"claude-haiku-5-5: saturado ({status})"
    assert result.draft == DRAFT and result.provider == "google"


def test_without_fallback_a_saturated_provider_waits_and_retries_once(fake_anthropic, fake_apis):
    claude = fake_anthropic(api_error(429, retry_after=3), model_response())
    result = draft()
    assert len(claude.calls) == 2 and result.calls[0].retries == 1
    assert fake_apis.waits == [3.0]  # la espera que pidió el proveedor


def test_without_fallback_a_provider_saturated_twice_is_unavailable(fake_anthropic, fake_apis):
    claude = fake_anthropic(api_error(529))
    with pytest.raises(ProviderUnavailableError, match="saturado"):
        draft()
    assert len(claude.calls) == 2 and fake_apis.waits == [2.0]


# ---------------------------------------------------------------------------
# Errores pasajeros: un reintento en el mismo proveedor, después el respaldo
# ---------------------------------------------------------------------------


def test_a_server_error_is_retried_once_on_the_same_provider(fake_anthropic, fake_gemini):
    claude, gemini = fake_anthropic(api_error(500), model_response()), fake_gemini()
    result = draft()
    assert len(claude.calls) == 2 and gemini.calls == []  # el reintento conserva la caché de Claude
    assert (result.calls[0].provider, result.calls[0].retries, result.calls[0].fallback_reason) == ("anthropic", 1, None)


@pytest.mark.parametrize("failure", [api_error(500), api_error(503), stopped_arriving()], ids=["500", "503", "colgada"])
def test_a_second_transient_failure_goes_to_the_fallback(fake_anthropic, fake_gemini, failure):
    claude, gemini = fake_anthropic(failure), fake_gemini()
    result = draft()
    assert len(claude.calls) == 2 and len(gemini.calls) == 1
    assert result.calls[0].provider == "google" and result.calls[0].fallback_reason.startswith("claude-haiku-5-5: ")


def test_when_the_fallback_also_fails_the_error_is_the_fallbacks(fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    gemini = fake_gemini(api_error(503))
    with pytest.raises(ProviderUnavailableError) as raised:
        draft()
    assert raised.value.provider == "google" and len(gemini.calls) == 2


def test_a_response_that_stops_arriving_twice_on_the_fallback_is_a_timeout(fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    gemini = fake_gemini(stopped_arriving())
    with pytest.raises(ProviderTimeoutError) as raised:
        draft()
    assert raised.value.provider == "google" and len(gemini.calls) == 2


# ---------------------------------------------------------------------------
# El modelo no existe, o respondió algo que no sirve: el respaldo, sin reintentar
# ---------------------------------------------------------------------------


def test_a_model_that_does_not_exist_goes_to_the_fallback(fake_anthropic, fake_gemini):
    claude, gemini = fake_anthropic(api_error(404)), fake_gemini()
    result = draft()
    assert len(claude.calls) == 1 and len(gemini.calls) == 1
    assert result.calls[0].fallback_reason == "claude-haiku-5-5: el modelo no existe (404)"


def test_a_model_pydantic_ai_does_not_know_goes_to_the_fallback_without_calling_anthropic(
    monkeypatch, fake_anthropic, fake_gemini
):
    """PydanticAI no manda la petición: no sabe que ese nombre admita salida estructurada."""
    monkeypatch.setenv("LLM_MODEL", "claude-modelo-que-no-existe")
    get_settings.cache_clear()
    claude, gemini = fake_anthropic(), fake_gemini()
    result = draft()
    assert claude.calls == [] and len(gemini.calls) == 1
    assert "no sabe que el modelo admita salida estructurada" in result.calls[0].fallback_reason


def test_without_fallback_an_unknown_model_says_what_to_check(monkeypatch, fake_anthropic):
    monkeypatch.setenv("LLM_MODEL", "claude-modelo-que-no-existe")
    get_settings.cache_clear()
    fake_anthropic()
    with pytest.raises(ProviderRequestError, match="revisa LLM_MODEL o actualiza PydanticAI"):
        draft()


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        (model_response(stop_reason="refusal"), "se negó"),
        (model_response(stop_reason="max_tokens"), "se cortó"),
        (model_response(text='{"project_name": "a medias"}'), "no cumple el esquema"),
    ],
    ids=["negativa", "cortada", "fuera del esquema"],
)
def test_an_unusable_answer_goes_to_the_fallback_and_its_cost_counts(fake_anthropic, fake_gemini, response, reason):
    claude, gemini = fake_anthropic(response), fake_gemini()
    result = draft()
    assert len(claude.calls) == 1 and len(gemini.calls) == 1
    (call,) = result.calls
    assert reason in call.fallback_reason and call.provider == "google"
    # la respuesta descartada se cobra igual: entra en el costo de la llamada
    claude_cost = estimate_cost_usd("claude-haiku-5-5", 1_656, 0, 20_639, 9_000)
    assert call.discarded_cost_usd == pytest.approx(claude_cost)
    gemini_cost = estimate_cost_usd(call.model, 2_295, 0, 20_000, 9_000)
    assert call.estimated_cost_usd == pytest.approx(claude_cost + gemini_cost)


@pytest.mark.parametrize(
    ("response", "error"),
    [
        (gemini_response(finish_reason="SAFETY"), ModelRefusedError),
        (gemini_response(text="{}"), InvalidOutputError),
        (gemini_response(finish_reason="MAX_TOKENS"), ResponseCutError),
    ],
    ids=["negativa", "fuera del esquema", "cortada"],
)
def test_an_unusable_answer_from_the_fallback_is_an_error(fake_anthropic, fake_gemini, response, error):
    fake_anthropic(api_error(529))
    fake_gemini(response)
    with pytest.raises(error) as raised:
        draft()
    assert raised.value.provider == "google"
    if error is ResponseCutError:
        assert "64000" in str(raised.value)  # el máximo de Gemini, no el de Claude


# ---------------------------------------------------------------------------
# La clave o la petición: error, sin respaldo
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("status", "error"),
    [(401, ProviderAuthError), (403, ProviderAuthError), (400, ProviderRequestError)],
)
def test_a_rejected_key_or_request_does_not_go_to_the_fallback(fake_anthropic, fake_gemini, status, error):
    claude, gemini = fake_anthropic(api_error(status)), fake_gemini()
    with pytest.raises(error) as raised:
        draft()
    assert len(claude.calls) == 1 and gemini.calls == []
    assert (raised.value.provider, raised.value.status_code) == ("anthropic", status)


def test_a_timeout_without_fallback_is_a_timeout(fake_anthropic):
    fake_anthropic(stopped_arriving())
    with pytest.raises(ProviderTimeoutError):
        draft()


# ---------------------------------------------------------------------------
# Quién respondió: el registro, el costo y las alertas del informe
# ---------------------------------------------------------------------------


def test_gemini_gets_the_same_request_with_its_own_format(fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    gemini = fake_gemini()
    result = draft()
    body = gemini.calls[0]
    config = body["generationConfig"]
    assert config["maxOutputTokens"] == 64_000 and config["responseMimeType"] == "application/json"
    assert config["responseJsonSchema"]["properties"].keys() == EstimationDraft.model_json_schema()["properties"].keys()
    assert body["systemInstruction"]["parts"][0]["text"].startswith("# Rol")
    assert "Transcripción de prueba" in body["contents"][0]["parts"][0]["text"]
    # PydanticAI cuenta la caché dentro de la entrada; el registro la separa, como con Claude
    (call,) = result.calls
    assert (call.input_tokens, call.cache_read_input_tokens, call.output_tokens) == (2_295, 20_000, 9_000)
    expected = (2_295 * 1.50 + 20_000 * 1.50 * 0.05 + 9_000 * 7.50) / 1_000_000
    assert call.estimated_cost_usd == pytest.approx(expected, abs=1e-6)


def test_another_model_answering_is_logged_but_not_an_error(fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    fake_gemini(gemini_response(model="gemini-4-helium"))
    (call,) = draft().calls
    assert call.redirected and call.requested_model == "gemini-4-hydrogen"
    assert any("respondió con otro modelo" in warning for warning in model_warnings([call]))
    assert call.estimated_cost_usd is None  # su precio no está en la tabla


def test_a_versioned_name_is_the_same_model(fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    fake_gemini(gemini_response(model="gemini-4-hydrogen-001"))
    (call,) = draft().calls
    assert not call.redirected and call.estimated_cost_usd is not None


def test_the_text_starts_over_when_the_fallback_answers(fake_anthropic, fake_gemini):
    fake_anthropic(model_response(stop_reason="refusal"))
    fake_gemini()
    seen = []
    asyncio.run(call_structured("Instrucciones", "Transcripción", EstimationDraft, "Borrador", on_text=seen.append))
    restart = seen.index("")
    assert restart > 0 and seen[-1] == DRAFT.model_dump_json()


def test_the_internal_report_says_when_the_fallback_answered(fake_anthropic, fake_gemini):
    fake_anthropic(model_response(text=SAMPLE.model_dump_json()), api_error(529))
    fake_gemini(gemini_response(text=PLAN.model_dump_json()))
    result = asyncio.run(estimate("Transcripción de prueba"))
    assert [(call.label, call.provider) for call in result.llm.calls] == [("Inventario", "anthropic"), ("Plan", "google")]
    assert result.llm.provider == "anthropic, google"
    assert "Respondió el modelo de respaldo, gemini-4-hydrogen, en: Plan (claude-haiku-5-5: saturado (529))" in result.internal_report


# ---------------------------------------------------------------------------
# La configuración del respaldo
# ---------------------------------------------------------------------------


def test_the_fallback_needs_its_key(monkeypatch):
    assert get_settings().fallback_model is None
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-clave-falsa-para-tests")
    assert Settings().fallback_model == "gemini-4-hydrogen"


@pytest.mark.parametrize("value", ["none", "NONE", "claude-haiku-5-5"])
def test_the_fallback_can_be_turned_off(monkeypatch, value):
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-clave-falsa-para-tests")
    monkeypatch.setenv("LLM_FALLBACK_MODEL", value)
    assert Settings().fallback_model is None


def test_gemini_can_be_the_main_model(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "gemini-4-hydrogen")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-clave-falsa-para-tests")
    settings = Settings()
    # para medir Hydrogen solo con el evaluador: el respaldo es el mismo modelo, así que no hay
    assert (settings.provider, settings.fallback_model) == ("google", None)


def test_vertex_needs_a_project_and_a_location(monkeypatch):
    monkeypatch.setenv("USE_VERTEX_AI", "true")
    with pytest.raises(ValidationError, match="GCP_PROJECT_ID"):
        Settings()
    monkeypatch.setenv("GCP_PROJECT_ID", "proyecto-de-prueba")
    monkeypatch.setenv("GCP_LOCATION", "us-east5")
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    settings = Settings()  # con Vertex no hacen falta las API keys
    assert settings.fallback_model == "gemini-4-hydrogen"
