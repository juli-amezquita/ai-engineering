"""Los endpoints en streaming (SSE), el contexto CAG y las llamadas de cada respuesta.

Los eventos se leen con el mismo lector del cliente (api_client.read_events). La revisión y el
estimador son falsos, salvo donde se usa la API de Anthropic simulada.
"""

import json
import logging

import pytest
from fastapi.testclient import TestClient

from api_client import read_events
from app.context.examples import ESTIMATION_EXAMPLES
from app.main import app
from app.services.documents import UNEXPECTED_ERROR
from app.services.inventory_prompt import HOURS_PROMPT_VERSION, INVENTORY_PROMPT_VERSION
from app.services.inventory_service import get_hours_prompt, get_inventory_prompt
from app.services.llm_service import (
    EstimationError,
    ProviderAuthError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.plan_prompt import PLAN_PROMPT_VERSION, format_plan_example
from app.services.plan_service import get_plan_prompt
from app.services.planning import NotASoftwareProjectError
from app.services.progress import Requirement, RequirementsSoFar, StepDone, StepStarted
from app.services.tracing import fingerprint

from .conftest import model_response
from .test_api import (
    BODY,
    CALL_COST,
    ask,
    from_draft,
    reviewer,
    use_estimator,
    use_reviewer,
)
from .test_inventory import SAMPLE
from .test_logging import named
from .test_plan import PLAN

QUESTIONS_STREAM = "/api/v1/estimate/questions/stream"
ESTIMATE_STREAM = "/api/v1/estimate/stream"


@pytest.fixture
def client():
    with TestClient(app) as test_client:  # ejecuta el lifespan: el historial empieza vacío
        yield test_client
    app.dependency_overrides.clear()


def events(client, path: str, body: dict) -> list[tuple[str, dict]]:
    with client.stream("POST", path, json=body) as response:
        assert response.status_code == 200, response.read()
        assert response.headers["content-type"].startswith("text/event-stream")
        return [(name, json.loads(data)) for name, data in read_events(response.iter_lines())]


async def talking_reviewer(transcription, scope_changes=None, on_event=None):
    """La revisión falsa, con el avance que mandaría la real mientras el modelo escribe."""
    on_event(StepStarted("inventario"))
    on_event(RequirementsSoFar((Requirement("Registro de inspecc", None),)))
    on_event(RequirementsSoFar((Requirement("Registro de inspecciones", "acordado"),)))
    on_event(StepDone("inventario", "1 requisito: 1 se estima"))
    return await reviewer(transcription, scope_changes)


def test_the_questions_stream_sends_the_progress_and_then_the_saved_result(client):
    use_reviewer(talking_reviewer)
    received = events(client, QUESTIONS_STREAM, {**BODY, "name": "Canteras"})

    assert [name for name, _ in received] == ["step_started", "requirements", "requirements", "step_done", "result"]
    assert received[0][1] == {"step": "inventario"}
    assert received[2][1] == {"requirements": [{"description": "Registro de inspecciones", "status": "acordado"}]}
    assert received[3][1] == {"step": "inventario", "summary": "1 requisito: 1 se estima"}
    result = received[-1][1]
    saved = client.get(f"/api/v1/estimates/{result['estimation_id']}").json()
    assert saved["status"] == "revisada" and saved["name"] == "Canteras"
    assert saved["questions"] == result  # lo mismo que devuelve la versión normal


def test_the_estimate_stream_ends_with_the_same_result_that_is_saved(client, fake_anthropic):
    """Con el servicio de verdad: los avisos salen del JSON que escribe el modelo."""
    fake_anthropic(model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json()))
    questions = events(client, QUESTIONS_STREAM, BODY)
    estimation_id = questions[-1][1]["estimation_id"]
    received = events(client, ESTIMATE_STREAM, {"estimation_id": estimation_id})

    names = [name for name, _ in received]
    assert names[-1] == "result" and "proposal" in names
    steps = [data["step"] for name, data in received if name == "step_done"]
    assert steps == ["horas", "plan", "precio"]
    result = received[-1][1]
    assert [call["label"] for call in result["calls"]] == ["Inventario", "Plan"]
    assert result["calls"][1]["estimated_cost_usd"] == pytest.approx(CALL_COST, abs=1e-6)
    assert client.get(f"/api/v1/estimates/{estimation_id}").json()["result"] == result


def test_what_can_be_checked_before_the_stream_is_an_http_code(client):
    use_reviewer(reviewer)
    use_estimator(from_draft())
    assert client.post(QUESTIONS_STREAM, json={"transcription": "Hola"}).status_code == 422
    missing = client.post(ESTIMATE_STREAM, json={"estimation_id": "8a1c0b52-3f7e-4c6b-9a0e-2f4d5b6c7d8e"})
    assert missing.status_code == 404 and missing.headers["content-type"] == "application/json"
    estimation_id = ask(client)
    assert events(client, ESTIMATE_STREAM, {"estimation_id": estimation_id})[-1][0] == "result"
    again = client.post(ESTIMATE_STREAM, json={"estimation_id": estimation_id})
    assert again.status_code == 409 and "ya está completa" in again.json()["detail"]


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (NotASoftwareProjectError("es una reunión de presupuesto"), 422),
        (EstimationError("La respuesta se cortó"), 502),
        (ProviderUnavailableError("saturado"), 503),
        (ProviderTimeoutError("lento"), 504),
        (ProviderAuthError("clave", provider="anthropic", status_code=401), 500),
    ],
)
def test_a_failure_after_the_stream_opens_is_an_error_event_with_its_code(client, error, code):
    async def failing(transcription, scope_changes=None, **_):
        raise error

    use_reviewer(reviewer)
    use_estimator(failing)
    estimation_id = ask(client)
    (event,) = events(client, ESTIMATE_STREAM, {"estimation_id": estimation_id})

    assert event[0] == "error" and event[1]["status_code"] == code
    normal = client.post(f"/api/v1/estimates/{estimation_id}/retry")  # la versión normal, con el mismo error
    assert normal.status_code == code and normal.json()["detail"] == event[1]["detail"]
    assert client.get(f"/api/v1/estimates/{estimation_id}").json()["status"] == "fallida"


def test_an_unexpected_failure_is_a_500_event_without_its_message(client, caplog):
    caplog.set_level(logging.INFO, logger="app")

    async def broken(transcription, scope_changes=None, **_):
        raise RuntimeError("Marta Quintero dijo que...")  # un error ajeno podría citar la reunión

    use_reviewer(broken)
    (event,) = events(client, QUESTIONS_STREAM, BODY)

    assert event == ("error", {"status_code": 500, "detail": UNEXPECTED_ERROR})
    (logged,) = named(caplog, "api.stream.failed")
    assert logged["error"] == "RuntimeError" and "Marta" not in json.dumps(logged)


def test_the_questions_response_has_each_call(client, fake_anthropic):
    fake_anthropic(model_response(text=SAMPLE.model_dump_json()))
    estimation_id = ask(client)
    (call,) = client.get(f"/api/v1/estimates/{estimation_id}").json()["questions"]["calls"]

    assert call == {
        "label": "Inventario", "model": "claude-haiku-5-5", "provider": "anthropic",
        "input_tokens": 1_656, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 20_639,
        "output_tokens": 9_000, "latency_ms": call["latency_ms"], "retries": 0, "fallback_reason": None,
        "from_cache": False, "estimated_cost_usd": pytest.approx(CALL_COST, abs=1e-6),
    }


def test_the_context_is_what_the_model_receives(client):
    context = client.get("/api/v1/context").json()

    prompts = [(prompt["name"], prompt["version"], prompt["text"]) for prompt in context["prompts"]]
    assert prompts == [
        ("inventario", INVENTORY_PROMPT_VERSION, get_inventory_prompt()),
        ("plan", PLAN_PROMPT_VERSION, get_plan_prompt()),
        ("horas", HOURS_PROMPT_VERSION, get_hours_prompt()),
    ]
    assert all(prompt["fingerprint"] == fingerprint(prompt["text"]) for prompt in context["prompts"])
    assert [example["text"] for example in context["examples"]] == [
        format_plan_example(n, example) for n, example in enumerate(ESTIMATION_EXAMPLES, start=1)
    ]
    assert all(example["text"] in get_plan_prompt() for example in context["examples"])
