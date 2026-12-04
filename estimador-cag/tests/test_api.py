"""La API completa: arranque, /health, Swagger y POST /api/v1/estimate."""

import httpx2
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.main import app
from app.routers.estimations import get_estimator, get_reviewer
from app.schemas.estimation import EXAMPLE_TRANSCRIPTION
from app.services.estimation_service import ScopeReview, estimate_from_draft
from app.services.inventory_service import InventoryResult
from app.services.llm_service import (
    CallUsage,
    DraftResult,
    EstimationError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.scope_questions import ANSWERS_HEADER, scope_questions

from .conftest import model_response
from .test_inventory import SAMPLE
from .test_plan import PLAN

URL = "/api/v1/estimate"
BODY = {"transcription": EXAMPLE_TRANSCRIPTION}


@pytest.fixture
def client():
    with TestClient(app, raise_server_exceptions=False) as test_client:  # ejecuta el lifespan
        yield test_client
    app.dependency_overrides.clear()


def use_estimator(estimator):
    app.dependency_overrides[get_estimator] = lambda: estimator


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "version": "0.1.0",
        "environment": "development",
        "provider": "anthropic",
        "model": "claude-haiku-5-5",
        "fallback_model": None,  # sin GEMINI_API_KEY no hay respaldo
    }


def test_health_shows_the_fallback_when_it_has_its_key(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-clave-falsa-para-tests")
    get_settings.cache_clear()
    assert client.get("/health").json()["fallback_model"] == "gemini-4-hydrogen"


def test_swagger_and_routes(client):
    assert client.get("/docs").status_code == 200
    root = client.get("/", follow_redirects=False)
    assert root.status_code == 307 and root.headers["location"] == "/docs"
    schema = client.get("/openapi.json").json()
    assert schema["info"]["title"] == "Estimador de proyectos de software (CAG)"
    assert set(schema["paths"]) == {"/api/v1/estimate", "/api/v1/estimate/questions", "/health"}


def test_estimate_returns_both_reports(client):
    draft = ESTIMATION_EXAMPLES[1].draft
    tokens = (1_656, 20_515, 0, 9_759)
    draft_result = DraftResult(draft, "anthropic", (CallUsage("claude-haiku-5-5", *tokens, 44_466),))

    async def estimator(transcription, scope_changes=None):
        return estimate_from_draft(draft_result)

    use_estimator(estimator)
    response = client.post(URL, json=BODY)
    assert response.status_code == 200, response.text
    data = response.json()
    assert {"estimation", "model", "provider", "client_proposal"} <= set(data)
    assert data["estimation"].startswith("# Informe interno:")
    assert data["client_proposal"].startswith("# Propuesta:")
    assert data["summary"]["total_price_usd"] == 309_496
    assert len(data["summary"]["open_scope_questions"]) == 2
    assert data["estimated_cost_usd"] == pytest.approx(0.0076095, abs=1e-6)
    assert data["summary"]["review_hours"] is None  # sin inventario no hay horas del catálogo


def test_real_estimator_with_fake_anthropic(client, fake_anthropic):
    """El estimador del servicio: el inventario y el plan, con un cliente de Anthropic simulado."""
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json())
    )
    response = client.post(URL, json=BODY)
    assert response.status_code == 200, response.text
    assert len(messages.calls) == 2
    data = response.json()
    summary = data["summary"]
    assert summary["base_hours"] == 768  # las horas del catálogo, no las del modelo
    assert summary["review_hours"] == 30
    assert summary["requested_weeks"] == summary["duration_weeks"] == 17  # «en unos cuatro meses»
    assert summary["review_items"] == ["Encuestas a empleados (S): Requisito de encuestas: 30 h"]
    assert summary["open_scope_questions"] == [
        "¿Qué datos del HRIS se pueden leer? Opciones: solo los empleados; también el historial de puestos.",
        "Requisito de lecciones_y_cuestionarios: se mencionó como deseable, sin decidirlo.",
    ]
    assert data["usage"]["output_tokens"] == 2 * 9_000  # la suma de las dos llamadas
    assert "De dónde salen las horas" in data["estimation"]


@pytest.mark.parametrize(
    "body",
    [{}, {"transcription": "Hola"}, {"transcription": " " * 80}, {"transcription": "x" * 200_001}],
)
def test_invalid_body_is_422(client, body):
    assert client.post(URL, json=body).status_code == 422


REQUEST = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (NotASoftwareProjectError("Es una reunión de presupuesto anual."), 422),
        (EstimationError("La estimación se cortó"), 502),
        (InvalidDraftError(["no hay etapas"]), 502),
        (ProviderAuthError("clave rechazada", provider="anthropic", status_code=401), 500),
        (ProviderUnavailableError("saturado (529)", provider="anthropic", status_code=529), 503),
        (ProviderUnavailableError("sin conexión", provider="google"), 503),
        (ProviderTimeoutError("tardó demasiado", provider="anthropic"), 504),
        (ProviderRequestError("petición rechazada", provider="anthropic", status_code=400), 502),
    ],
    ids=lambda value: type(value).__name__ if isinstance(value, Exception) else str(value),
)
def test_errors_map_to_http_codes(client, error, code):
    async def failing(transcription, scope_changes=None):
        raise error

    use_estimator(failing)
    response = client.post(URL, json=BODY)
    assert response.status_code == code
    assert response.json()["detail"] and "sk-" not in response.text


def test_a_response_that_stops_arriving_twice_is_504(client, fake_anthropic):
    messages = fake_anthropic(httpx2.ReadTimeout("", request=REQUEST))
    response = client.post(URL, json=BODY)
    assert response.status_code == 504
    assert len(messages.calls) == 2  # el inventario, con su reintento; el plan ya no se pide
    assert response.json()["detail"] == "El proveedor del LLM tardó demasiado en responder"


@pytest.mark.parametrize(("model", "key"), [("claude-haiku-5-5", "ANTHROPIC_API_KEY"), ("gemini-4-hydrogen", "GEMINI_API_KEY")])
def test_server_does_not_start_without_the_key_of_the_main_model(monkeypatch, model, key):
    monkeypatch.setenv("LLM_MODEL", model)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    get_settings.cache_clear()
    with pytest.raises(ValidationError, match=key):
        with TestClient(app):
            pass


@pytest.mark.parametrize(("scope_changes", "expected"), [
    ("Incluir la conexión con el despacho.", "Incluir la conexión con el despacho."),
    ("   ", None),
    (None, None),
])
def test_scope_changes_reach_the_estimator(client, scope_changes, expected):
    received = {}
    draft = ESTIMATION_EXAMPLES[0].draft

    async def estimator(transcription, scope_changes=None):
        received["scope_changes"] = scope_changes
        llm = DraftResult(draft, "anthropic", (CallUsage("claude-haiku-5-5", 1, 0, 0, 1, 1),), scope_changes)
        return estimate_from_draft(llm)

    use_estimator(estimator)
    response = client.post(URL, json={**BODY, "scope_changes": scope_changes})
    assert response.status_code == 200, response.text
    assert received["scope_changes"] == expected
    if expected:
        assert "Cambios de alcance indicados por la consultora" in response.json()["estimation"]


def test_questions_come_before_the_estimate(client):
    """La revisión devuelve lo que la reunión dejó abierto y los datos que faltan, con sus opciones."""
    with_missing = SAMPLE.model_copy(update={"missing_data": ["contenidos"]})
    calls = (CallUsage("claude-haiku-5-5", 1_656, 0, 7_938, 9_013, 38_136, label="Inventario"),)
    received = {}

    async def reviewer(transcription, scope_changes=None):
        received["transcription"] = transcription
        inventory = InventoryResult(with_missing, calls)
        return ScopeReview(inventory, tuple(scope_questions(with_missing)))

    app.dependency_overrides[get_reviewer] = lambda: reviewer
    response = client.post("/api/v1/estimate/questions", json=BODY)
    assert response.status_code == 200, response.text
    data = response.json()
    assert received["transcription"] == EXAMPLE_TRANSCRIPTION
    meeting, missing = data["questions"]
    assert meeting["id"] == "pregunta-1" and meeting["kind"] == "reunion"
    assert meeting["options"] == ["Solo los empleados", "También el historial de puestos", "Otra respuesta",
                                  "Todavía no se sabe"]
    assert missing["id"] == "contenidos" and missing["kind"] == "dato"
    assert missing["not_estimated_until_answered"] == []
    assert data["usage"]["cache_read_input_tokens"] == 7_938 and data["latency_ms"] == 38_136
    assert data["model"] == "claude-haiku-5-5" and data["provider"] == "anthropic"


def test_questions_endpoint_maps_errors(client):
    async def not_software(transcription, scope_changes=None):
        raise NotASoftwareProjectError("Es una reunión de presupuesto anual.")

    app.dependency_overrides[get_reviewer] = lambda: not_software
    response = client.post("/api/v1/estimate/questions", json=BODY)
    assert response.status_code == 422 and "presupuesto anual" in response.json()["detail"]


def test_answers_become_scope_changes(client):
    """Python escribe las respuestas como cambios de alcance; «todavía no se sabe» no cuenta."""
    received = {}
    draft = ESTIMATION_EXAMPLES[0].draft

    async def estimator(transcription, scope_changes=None):
        received["scope_changes"] = scope_changes
        llm = DraftResult(draft, "anthropic", (CallUsage("claude-haiku-5-5", 1, 0, 0, 1, 1),), scope_changes)
        return estimate_from_draft(llm)

    use_estimator(estimator)
    answers = [
        {"question": "¿Quién prepara los contenidos?", "answer": "El cliente ya los tiene"},
        {"question": "¿Cómo entran los usuarios?", "answer": "Todavía no se sabe"},
    ]
    body = {**BODY, "scope_changes": "Sin la conexión con el despacho.", "answers": answers}
    response = client.post(URL, json=body)
    assert response.status_code == 200, response.text
    assert received["scope_changes"] == (
        f"Sin la conexión con el despacho.\n\n{ANSWERS_HEADER}\n"
        "- ¿Quién prepara los contenidos? Respuesta: El cliente ya los tiene."
    )
