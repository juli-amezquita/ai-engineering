"""La API completa: arranque, /health, Swagger, las preguntas, la estimación y el historial.

Sin `DATABASE_URL`, el servidor guarda en memoria, así que cada test arranca con el historial vacío.
"""

from datetime import datetime, timedelta
from uuid import uuid4

import httpx2
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.main import app
from app.routers.estimations import get_estimator, get_reviewer
from app.schemas.estimation import (
    EXAMPLE_TRANSCRIPTION,
    DetailLevel,
    EstimateRequest,
    EstimateResponse,
    OutputFormat,
)
from app.services.estimation_service import ScopeReview, estimate_from_draft
from app.services.inventory_service import InventoryResult
from app.services.llm_port import estimate_cost_usd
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
from app.services.scope_questions import ANSWERS_HEADER, scope_questions, with_answers

from .conftest import model_response, user_text
from .test_inventory import HRIS_QUESTION, SAMPLE
from .test_plan import PLAN

QUESTIONS = "/api/v1/estimate/questions"
ESTIMATE = "/api/v1/estimate"
HISTORY = "/api/v1/estimates"
BODY = {"transcription": EXAMPLE_TRANSCRIPTION}
REVIEW_CALL = CallUsage("claude-haiku-5-5", 1_656, 0, 7_938, 9_013, 38_136, label="Inventario")
# Lo que cuesta cada respuesta de `model_response`, con su uso de tokens
CALL_COST = estimate_cost_usd("claude-haiku-5-5", 1_656, 0, 20_639, 9_000)


@pytest.fixture
def client():
    with TestClient(app, raise_server_exceptions=False) as test_client:  # ejecuta el lifespan
        yield test_client
    app.dependency_overrides.clear()


def use_estimator(estimator):
    app.dependency_overrides[get_estimator] = lambda: estimator


def use_reviewer(reviewer):
    app.dependency_overrides[get_reviewer] = lambda: reviewer


async def reviewer(transcription, scope_changes=None, on_event=None):
    """Una revisión que no llama al modelo: el inventario de ejemplo, con su pregunta del HRIS."""
    inventory = InventoryResult(SAMPLE, (REVIEW_CALL,), scope_changes)
    return ScopeReview(inventory, tuple(scope_questions(SAMPLE)), scope_changes)


def from_draft(draft=ESTIMATION_EXAMPLES[1].draft, received: dict | None = None):
    """Un estimador que no llama al modelo: el borrador de un ejemplo, con los cambios de alcance."""

    async def estimator(
        transcription,
        scope_changes=None,
        *,
        answers=(),
        detail_level=DetailLevel.MEDIUM,
        output_format=OutputFormat.PHASES_TABLE,
        prompt_version="v1",
        **_,
    ):
        changes = with_answers(scope_changes, answers)
        if received is not None:
            received.update(
                transcription=transcription,
                scope_changes=changes,
                detail_level=detail_level,
                output_format=output_format,
                prompt_version=prompt_version,
            )
        call = CallUsage("claude-haiku-5-5", 1_656, 20_515, 0, 9_759, 44_466, label="Plan")
        return estimate_from_draft(
            DraftResult(draft, "anthropic", (call,), changes),
            detail_level=detail_level,
            output_format=output_format,
            prompt_version=prompt_version,
        )

    return estimator


def ask(client, **body) -> str:
    """Pide las preguntas y devuelve el identificador de la estimación guardada."""
    response = client.post(QUESTIONS, json={**BODY, **body})
    assert response.status_code == 200, response.text
    return response.json()["estimation_id"]


# ---------------------------------------------------------------------------
# El servidor
# ---------------------------------------------------------------------------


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
        "database": "memoria",  # sin DATABASE_URL
        "retention_days": 90,
        "response_cache": "apagada",  # por defecto
        "response_cache_ttl_hours": None,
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
    assert set(schema["paths"]) == {
        "/api/v1/estimate", "/api/v1/estimate/questions", "/api/v1/estimates",
        "/api/v1/estimates/{estimation_id}", "/api/v1/estimates/{estimation_id}/retry", "/health",
        "/api/v1/estimate/questions/stream", "/api/v1/estimate/stream", "/api/v1/context",
        "/sessions", "/sessions/{session_id}", "/sessions/{session_id}/estimate",
    }


@pytest.mark.parametrize(("model", "key"), [("claude-haiku-5-5", "ANTHROPIC_API_KEY"), ("gemini-4-hydrogen", "GEMINI_API_KEY")])
def test_server_does_not_start_without_the_key_of_the_main_model(monkeypatch, model, key):
    monkeypatch.setenv("LLM_MODEL", model)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    get_settings.cache_clear()
    with pytest.raises(ValidationError, match=key):
        with TestClient(app):
            pass


def test_production_needs_a_database(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    get_settings.cache_clear()
    with pytest.raises(ValidationError, match="DATABASE_URL"):
        with TestClient(app):
            pass


# ---------------------------------------------------------------------------
# Las preguntas y la estimación
# ---------------------------------------------------------------------------


def test_estimate_returns_both_reports(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    estimation_id = ask(client)
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["estimation_id"] == estimation_id
    assert {"estimation", "model", "provider", "client_proposal"} <= set(data)
    assert data["estimation"].startswith("# Informe interno:")
    assert data["client_proposal"].startswith("# Propuesta:")
    assert data["summary"]["total_price_usd"] == 309_496
    assert len(data["summary"]["open_scope_questions"]) == 2
    assert data["estimated_cost_usd"] == pytest.approx(0.0076095, abs=1e-6)
    assert data["summary"]["review_hours"] is None  # sin inventario no hay horas del catálogo


def test_real_estimator_with_fake_anthropic(client, fake_anthropic):
    """El servicio de verdad, con Anthropic simulado: el inventario en las preguntas y el plan después."""
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json())
    )
    estimation_id = ask(client)
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id})
    assert response.status_code == 200, response.text
    assert len(messages.calls) == 2  # sin respuestas, el inventario guardado sirve tal cual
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
    [{}, {"transcription": "Hola"}, {"transcription": " " * 80}, {"transcription": "x" * 200_001},
     {**BODY, "name": "x" * 201}],
)
def test_invalid_questions_body_is_422(client, body):
    assert client.post(QUESTIONS, json=body).status_code == 422


@pytest.mark.parametrize("body", [{}, {"estimation_id": "no-es-un-uuid"}, BODY])
def test_the_estimate_needs_the_id_of_its_questions(client, body):
    """La transcripción ya no se manda dos veces: la estimación la toma de lo guardado."""
    assert client.post(ESTIMATE, json=body).status_code == 422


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
def test_errors_map_to_http_codes_and_the_estimation_stays_failed(client, error, code):
    async def failing(transcription, scope_changes=None, **_):
        raise error

    use_reviewer(reviewer)
    use_estimator(failing)
    estimation_id = ask(client)
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id})
    assert response.status_code == code
    assert response.json()["detail"] and "sk-" not in response.text
    saved = client.get(f"{HISTORY}/{estimation_id}").json()
    assert saved["status"] == "fallida"
    assert saved["error"] == {"type": type(error).__name__, "message": str(error)}


def test_a_response_that_stops_arriving_twice_is_504_and_nothing_is_saved(client, fake_anthropic):
    messages = fake_anthropic(httpx2.ReadTimeout("", request=httpx2.Request("POST", "https://api.anthropic.com")))
    response = client.post(QUESTIONS, json=BODY)
    assert response.status_code == 504
    assert len(messages.calls) == 2  # el inventario, con su reintento
    assert response.json()["detail"] == "El proveedor del LLM tardó demasiado en responder"
    assert client.get(HISTORY).json()["estimations"] == []


@pytest.mark.parametrize(("scope_changes", "expected"), [
    ("Incluir la conexión con el despacho.", "Incluir la conexión con el despacho."),
    ("   ", None),
    (None, None),
])
def test_scope_changes_reach_the_review_and_the_estimate(client, scope_changes, expected):
    received, reviewed = {}, {}

    async def reviewing(transcription, scope_changes=None, on_event=None):
        reviewed["scope_changes"] = scope_changes
        return await reviewer(transcription, scope_changes)

    use_reviewer(reviewing)
    use_estimator(from_draft(ESTIMATION_EXAMPLES[0].draft, received))
    estimation_id = ask(client, scope_changes=scope_changes)
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id})
    assert response.status_code == 200, response.text
    assert reviewed["scope_changes"] == received["scope_changes"] == expected
    assert received["transcription"] == EXAMPLE_TRANSCRIPTION  # la que se guardó con las preguntas
    if expected:
        assert "Cambios de alcance indicados por la consultora" in response.json()["estimation"]


def test_questions_come_before_the_estimate(client):
    """La revisión devuelve lo que la reunión dejó abierto y los datos que faltan, con sus opciones."""
    with_missing = SAMPLE.model_copy(update={"missing_data": ["contenidos"]})
    received = {}

    async def reviewing(transcription, scope_changes=None, on_event=None):
        received["transcription"] = transcription
        return ScopeReview(InventoryResult(with_missing, (REVIEW_CALL,)), tuple(scope_questions(with_missing)))

    use_reviewer(reviewing)
    response = client.post(QUESTIONS, json={**BODY, "name": "  Canteras  "})
    assert response.status_code == 200, response.text
    data = response.json()
    assert received["transcription"] == EXAMPLE_TRANSCRIPTION
    assert data["estimation_id"] and data["name"] == "Canteras"
    meeting, missing = data["questions"]
    assert meeting["id"] == "pregunta-1" and meeting["kind"] == "reunion"
    assert meeting["options"] == ["Solo los empleados", "También el historial de puestos", "Otra respuesta",
                                  "Todavía no se sabe"]
    assert missing["id"] == "contenidos" and missing["kind"] == "dato"
    assert missing["not_estimated_until_answered"] == []
    assert data["usage"]["cache_read_input_tokens"] == 7_938 and data["latency_ms"] == 38_136
    assert data["model"] == "claude-haiku-5-5" and data["provider"] == "anthropic"


def test_questions_endpoint_maps_errors(client):
    async def not_software(transcription, scope_changes=None, on_event=None):
        raise NotASoftwareProjectError("Es una reunión de presupuesto anual.")

    use_reviewer(not_software)
    response = client.post(QUESTIONS, json=BODY)
    assert response.status_code == 422 and "presupuesto anual" in response.json()["detail"]
    assert client.get(HISTORY).json()["estimations"] == []  # una revisión que falla no se guarda


def test_answers_become_scope_changes(client, fake_anthropic):
    """Python escribe las respuestas como cambios de alcance y el inventario se repite con ellas.
    «Todavía no se sabe» no cuenta."""
    inventory = model_response(text=SAMPLE.model_dump_json())
    messages = fake_anthropic(inventory, inventory, model_response(text=PLAN.model_dump_json()))
    estimation_id = ask(client, scope_changes="Sin la conexión con el despacho.")
    answers = [
        {"question": HRIS_QUESTION.question, "answer": "Solo los empleados"},
        {"question": "¿Cómo entran los usuarios?", "answer": "Todavía no se sabe"},
    ]
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id, "answers": answers})
    assert response.status_code == 200, response.text
    assert len(messages.calls) == 3  # el inventario, el inventario con las respuestas y el plan
    repeated = user_text(messages.calls[1])
    assert (
        f"Sin la conexión con el despacho.\n\n{ANSWERS_HEADER}\n"
        f"- {HRIS_QUESTION.question} Respuesta: Solo los empleados."
    ) in repeated
    assert "¿Cómo entran los usuarios?" not in repeated
    assert response.json()["usage"]["output_tokens"] == 3 * 9_000  # la revisión cuenta en el costo


# ---------------------------------------------------------------------------
# El historial
# ---------------------------------------------------------------------------


def test_the_history_keeps_each_estimation(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    first = ask(client, name="Canteras")
    second = ask(client)
    estimated = client.post(ESTIMATE, json={"estimation_id": first}).json()

    history = client.get(HISTORY).json()["estimations"]
    assert [item["estimation_id"] for item in history] == [second, first]  # la más reciente primero
    newer, older = history
    assert (newer["status"], newer["project_name"], newer["total_price_usd"]) == ("revisada", None, None)
    assert newer["cost_usd"] == pytest.approx(REVIEW_CALL.estimated_cost_usd)
    assert (older["status"], older["name"]) == ("completa", "Canteras")
    assert older["project_name"] == estimated["summary"]["project_name"]
    assert older["total_price_usd"] == estimated["summary"]["total_price_usd"]
    created, expires = datetime.fromisoformat(older["created_at"]), datetime.fromisoformat(older["expires_at"])
    assert expires - created == timedelta(days=90)
    assert "transcription" not in older and "result" not in older

    detail = client.get(f"{HISTORY}/{first}").json()
    assert detail["transcription"] == EXAMPLE_TRANSCRIPTION
    assert detail["result"] == estimated  # lo mismo que devolvió al estimarla
    assert detail["questions"]["questions"][0]["question"] == HRIS_QUESTION.question
    assert detail["answers"] == [] and detail["error"] is None
    assert client.get(HISTORY, params={"limit": 1}).json()["estimations"][0]["estimation_id"] == second


def test_an_estimation_is_estimated_once(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    estimation_id = ask(client)
    assert client.post(ESTIMATE, json={"estimation_id": estimation_id}).status_code == 200
    again = client.post(ESTIMATE, json={"estimation_id": estimation_id})
    assert again.status_code == 409 and "ya está completa" in again.json()["detail"]
    assert client.post(f"{HISTORY}/{estimation_id}/retry").status_code == 409


def test_only_a_failed_estimation_can_be_retried(client):
    use_reviewer(reviewer)
    estimation_id = ask(client)
    response = client.post(f"{HISTORY}/{estimation_id}/retry")
    assert response.status_code == 409 and "todavía no se ha estimado" in response.json()["detail"]


def test_a_deleted_estimation_is_gone(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    estimation_id = ask(client)
    assert client.delete(f"{HISTORY}/{estimation_id}").status_code == 204
    assert client.get(HISTORY).json()["estimations"] == []
    assert client.get(f"{HISTORY}/{estimation_id}").status_code == 404
    assert client.delete(f"{HISTORY}/{estimation_id}").status_code == 404
    assert client.post(f"{HISTORY}/{estimation_id}/retry").status_code == 404
    assert client.post(ESTIMATE, json={"estimation_id": estimation_id}).status_code == 404
    assert client.get(f"{HISTORY}/{uuid4()}").status_code == 404
    assert client.get(f"{HISTORY}/no-es-un-uuid").status_code == 422


def test_a_failed_plan_is_retried_without_reading_the_meeting_again(client, fake_anthropic):
    """Falla el plan: la estimación queda fallida con el inventario con las respuestas, y el reintento
    solo pide el plan."""
    inventory = model_response(text=SAMPLE.model_dump_json())
    messages = fake_anthropic(
        inventory, inventory, model_response(stop_reason="max_tokens"), model_response(text=PLAN.model_dump_json())
    )
    estimation_id = ask(client)
    answers = [{"question": HRIS_QUESTION.question, "answer": "Solo los empleados"}]
    failed = client.post(ESTIMATE, json={"estimation_id": estimation_id, "answers": answers})
    assert failed.status_code == 502 and len(messages.calls) == 3

    saved = client.get(f"{HISTORY}/{estimation_id}").json()
    assert saved["status"] == "fallida" and saved["error"]["type"] == "ResponseCutError"
    assert saved["answers"] == answers
    # la revisión, el inventario con las respuestas y el plan cortado, que el proveedor cobra igual
    assert saved["cost_usd"] == pytest.approx(3 * CALL_COST, abs=1e-6)

    retried = client.post(f"{HISTORY}/{estimation_id}/retry")
    assert retried.status_code == 200, retried.text
    assert len(messages.calls) == 4  # solo el plan: si repitiera el inventario, recibiría el plan y fallaría
    assert retried.json()["usage"]["output_tokens"] == 3 * 9_000
    done = client.get(f"{HISTORY}/{estimation_id}").json()
    assert done["status"] == "completa" and done["error"] is None
    assert done["cost_usd"] == pytest.approx(4 * CALL_COST, abs=1e-6)


def test_estimate_request_validates_and_serializes_typed_preferences(client):
    received: dict = {}
    use_reviewer(reviewer)
    use_estimator(from_draft(received=received))
    estimation_id = ask(client)

    parsed = EstimateRequest(
        estimation_id=estimation_id,
        detail_level=DetailLevel.DETAILED,
        output_format=OutputFormat.NARRATIVE,
    )
    dumped = parsed.model_dump(mode="json")
    assert dumped["detail_level"] == "detailed" and dumped["output_format"] == "narrative"

    response = client.post(
        ESTIMATE,
        json={"estimation_id": estimation_id, "detail_level": "detailed", "output_format": "narrative"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert received["detail_level"] is DetailLevel.DETAILED
    assert received["output_format"] is OutputFormat.NARRATIVE
    assert data["detail_level"] == "detailed"
    assert data["output_format"] == "narrative"
    assert data["prompt_version"] == "v1"


@pytest.mark.parametrize(
    "extra",
    [
        {"detail_level": "ultra"},
        {"output_format": "pdf"},
    ],
)
def test_estimate_rejects_invalid_enum_preferences(client, extra):
    use_reviewer(reviewer)
    estimation_id = ask(client)
    response = client.post(ESTIMATE, json={"estimation_id": estimation_id, **extra})
    assert response.status_code == 422


def test_estimate_response_keeps_backwards_compatibility_with_saved_records(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    estimation_id = ask(client)
    payload = client.post(ESTIMATE, json={"estimation_id": estimation_id}).json()
    for field in ("prompt_version", "detail_level", "output_format"):
        payload.pop(field)
    restored = EstimateResponse.model_validate(payload)
    assert restored.prompt_version == "v1"
    assert restored.detail_level is DetailLevel.MEDIUM
    assert restored.output_format is OutputFormat.PHASES_TABLE


def test_estimate_endpoint_renders_jinja_prompts_with_preferences_and_logs_without_pii(
    client, fake_anthropic, caplog
):
    """De punta a punta sin API real: el endpoint renderiza (system, user) con loader.py, pasa las
    preferencias al modelo, emite prompt.rendered sin datos personales y devuelve prompt_version."""
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=PLAN.model_dump_json()),
    )
    caplog.set_level("INFO")
    secret_transcription = (
        EXAMPLE_TRANSCRIPTION + " Contacto interno: Marta Quintero (marta@canteras.example)."
    )
    estimation_id = ask(client, transcription=secret_transcription)
    response = client.post(
        ESTIMATE,
        json={
            "estimation_id": estimation_id,
            "detail_level": "detailed",
            "output_format": "narrative",
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["prompt_version"] == "v1"
    assert data["detail_level"] == "detailed"
    assert data["output_format"] == "narrative"

    plan_call = messages.calls[-1]
    system_text = plan_call["system"][0]["text"]
    user_message = user_text(plan_call)
    assert "<output_preferences>" in system_text
    assert "Formato preferido (`narrative`)" in system_text
    assert "Formato preferido (`phases_table`)" not in system_text
    assert "Nivel detallado: en `assumptions` lista explícitamente las asunciones aplicables por etapa" in system_text
    expected_transcription = secret_transcription.replace("marta@canteras.example", "[EMAIL_REDACTADO]")
    assert "marta@canteras.example" not in user_message
    assert f"<transcripcion>\n{expected_transcription}\n</transcripcion>" in user_message

    rendered_logs = [
        getattr(record, "fields", {})
        for record in caplog.records
        if record.getMessage() == "prompt.rendered"
    ]
    assert any(
        fields.get("prompt") == "estimation"
        and fields.get("version") == "v1"
        and fields.get("detail_level") == "detailed"
        and fields.get("output_format") == "narrative"
        for fields in rendered_logs
    )
    assert all(
        "Marta Quintero" not in str(fields) and "marta@canteras.example" not in str(fields)
        for fields in rendered_logs
    )


def test_estimate_supports_prompt_version_v2_and_rejects_unknown_version(client, fake_anthropic):
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=PLAN.model_dump_json()),
    )
    estimation_id = ask(client)

    bad = client.post(f"{ESTIMATE}?prompt_version=v99", json={"estimation_id": estimation_id})
    assert bad.status_code == 422
    assert "v99" in bad.json()["detail"]

    bad_stream = client.post(f"{ESTIMATE}/stream?prompt_version=v99", json={"estimation_id": estimation_id})
    assert bad_stream.status_code == 422

    ok = client.post(
        f"{ESTIMATE}?prompt_version=v2",
        json={"estimation_id": estimation_id, "detail_level": "summary", "output_format": "line_items"},
    )
    assert ok.status_code == 200, ok.text
    data = ok.json()
    assert data["prompt_version"] == "v2"
    system_text = messages.calls[-1]["system"][0]["text"]
    assert "<scope>" in system_text
    assert "Formato preferido (`line_items`)" in system_text
