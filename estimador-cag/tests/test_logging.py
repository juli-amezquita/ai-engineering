"""Los logs en JSON y el identificador que une las llamadas de una estimación, con las APIs simuladas."""

import asyncio
import json
import logging

import pytest
from fastapi.testclient import TestClient

from app.logging_config import JsonFormatter, configure_logging, log_event
from app.main import app
from app.services.estimation_service import estimate, review_scope
from app.services.inventory_prompt import INVENTORY_PROMPT_VERSION
from app.services.inventory_service import get_inventory_prompt
from app.services.llm_port import ResponseCutError, estimate_cost_usd
from app.services.llm_service import generate_draft
from app.services.plan_prompt import PLAN_PROMPT_VERSION
from app.services.plan_service import get_plan_prompt
from app.services.scope_questions import ScopeAnswer
from app.services.tracing import current_estimation_id, estimation_scope, fingerprint
from evals.consistency import load_summary, run_many

from .conftest import api_error, model_response
from .test_consistency import CALL, FakeGenerator
from .test_inventory import HRIS_QUESTION, SAMPLE
from .test_plan import PLAN

# Una transcripción con un nombre propio: no puede aparecer en ningún log.
TRANSCRIPTION = "Reunión con Marta Quintero, jefa de EHS, sobre la formación de seguridad en las canteras."
logger = logging.getLogger("app.prueba")


def lines(caplog) -> list[dict]:
    """Los registros de la aplicación, tal como los escribe el formateador JSON."""
    formatter = JsonFormatter()
    return [json.loads(formatter.format(record)) for record in caplog.records if record.name.startswith("app")]


def named(caplog, event: str) -> list[dict]:
    return [line for line in lines(caplog) if line["event"] == event]


@pytest.fixture(autouse=True)
def app_logs_at_info(caplog):
    caplog.set_level(logging.INFO, logger="app")


# ---------------------------------------------------------------------------
# El formato
# ---------------------------------------------------------------------------


def test_each_event_is_one_json_line_with_the_estimation_id(caplog):
    with estimation_scope("estimacion-de-prueba"):
        log_event(logger, "prueba.evento", tokens=120, cost_usd=0.01)
    (line,) = lines(caplog)
    assert line["event"] == "prueba.evento" and line["level"] == "INFO" and line["logger"] == "app.prueba"
    assert (line["estimation_id"], line["tokens"], line["cost_usd"]) == ("estimacion-de-prueba", 120, 0.01)
    assert line["ts"].endswith("+00:00")


def test_an_exception_is_logged_without_its_message(caplog):
    try:
        raise ValueError(TRANSCRIPTION)  # un error de validación puede citar la respuesta del modelo
    except ValueError:
        logger.exception("prueba.error")
    (line,) = lines(caplog)
    assert line["exception"] == "ValueError" and "Marta" not in json.dumps(line)


def test_configure_logging_adds_one_handler_and_keeps_libraries_quiet():
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    try:
        configure_logging("DEBUG")
        configure_logging("DEBUG")  # Streamlit lo llama en cada recarga
        json_handlers = [handler for handler in root.handlers if isinstance(handler.formatter, JsonFormatter)]
        assert len(json_handlers) == 1
        assert root.level == logging.WARNING and logging.getLogger("app").level == logging.DEBUG
    finally:
        root.handlers[:] = handlers
        root.setLevel(level)


def test_the_scope_reuses_the_current_id_and_restores_it():
    assert current_estimation_id() is None
    with estimation_scope() as outer:
        with estimation_scope() as inner:
            assert inner == outer
        with estimation_scope("otro") as other:
            assert other == "otro"
        assert current_estimation_id() == outer
    assert current_estimation_id() is None


# ---------------------------------------------------------------------------
# Una estimación completa
# ---------------------------------------------------------------------------


def test_every_call_of_an_estimate_shares_one_id_and_no_text_reaches_the_log(caplog, fake_anthropic):
    fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=PLAN.model_dump_json()),
    )
    review = asyncio.run(review_scope(TRANSCRIPTION))
    answers = [ScopeAnswer(HRIS_QUESTION.question, "Solo los empleados")]
    result = asyncio.run(estimate(TRANSCRIPTION, review=review, answers=answers))

    assert review.estimation_id and result.estimation_id == review.estimation_id
    logged = lines(caplog)
    assert {line["estimation_id"] for line in logged} == {review.estimation_id}
    # nada de la transcripción, de las respuestas del modelo ni de los informes
    text = json.dumps(logged, ensure_ascii=False)
    for secret in ("Marta", "Quintero", "Solo los empleados", SAMPLE.requirements[0].evidence, PLAN.project_summary):
        assert secret not in text

    started, finished = named(caplog, "llm.call.started"), named(caplog, "llm.call.finished")
    assert [line["label"] for line in finished] == ["Inventario", "Inventario con las respuestas", "Plan"]
    assert [line["call_id"] for line in started] == [line["call_id"] for line in finished]
    inventory, _, plan = finished
    assert (inventory["prompt_version"], inventory["prompt_hash"]) == (INVENTORY_PROMPT_VERSION, fingerprint(get_inventory_prompt()))
    assert (plan["prompt_version"], plan["prompt_hash"]) == (PLAN_PROMPT_VERSION, fingerprint(get_plan_prompt()))
    assert (plan["provider"], plan["model"], plan["stop_reason"], plan["finish_reason"]) == (
        "anthropic", "claude-haiku-5-5", "end_turn", "stop"
    )
    assert (plan["cache_read_tokens"], plan["output_tokens"], plan["attempts"]) == (20_639, 9_000, 1)
    assert plan["cost_usd"] == result.llm.calls[-1].estimated_cost_usd and plan["latency_ms"] >= 0
    assert result.llm.calls[-1].prompt_hash == plan["prompt_hash"]

    (summary,) = named(caplog, "estimation.finished")
    assert summary["calls"] == 3 and summary["cost_usd"] == result.llm.estimated_cost_usd
    assert summary["base_hours"] == result.pricing.base_hours and summary["providers"] == "anthropic"
    assert named(caplog, "estimation.review.finished")[0]["questions"] == len(review.questions)


def test_two_estimates_in_parallel_keep_their_own_ids(caplog, fake_anthropic):
    fake_anthropic()

    async def one() -> str:
        with estimation_scope() as estimation_id:
            await generate_draft(TRANSCRIPTION)
            return estimation_id

    async def both():
        return await asyncio.gather(one(), one())

    first, second = asyncio.run(both())
    assert first != second
    by_call: dict[str, set] = {}
    for line in named(caplog, "llm.call.started") + named(caplog, "llm.call.finished"):
        by_call.setdefault(line["call_id"], set()).add(line["estimation_id"])
    assert sorted(ids.pop() for ids in by_call.values()) == sorted([first, second])


def test_an_attempt_that_goes_to_the_fallback_is_logged(caplog, fake_anthropic, fake_gemini):
    fake_anthropic(api_error(529))
    fake_gemini()
    asyncio.run(generate_draft(TRANSCRIPTION))
    (failed,) = named(caplog, "llm.attempt.failed")
    assert (failed["provider"], failed["status_code"], failed["decision"], failed["attempt"]) == ("anthropic", 529, "fallback", 1)
    assert failed["level"] == "WARNING" and failed["reason"] == "saturado (529)"
    (finished,) = named(caplog, "llm.call.finished")
    assert (finished["provider"], finished["attempts"]) == ("google", 2)
    assert finished["fallback_reason"] == "claude-haiku-5-5: saturado (529)" and finished["stop_reason"] == "STOP"
    assert finished["call_id"] == failed["call_id"]


def test_a_call_that_fails_logs_what_its_discarded_answer_cost(caplog, fake_anthropic):
    fake_anthropic(model_response(stop_reason="max_tokens"))
    with pytest.raises(ResponseCutError) as raised:
        asyncio.run(generate_draft(TRANSCRIPTION))
    cost = estimate_cost_usd("claude-haiku-5-5", 1_656, 0, 20_639, 9_000)
    assert raised.value.cost_usd == pytest.approx(cost)  # el proveedor la cobra aunque se descarte
    (attempt,) = named(caplog, "llm.attempt.failed")
    assert (attempt["stop_reason"], attempt["finish_reason"], attempt["decision"]) == ("max_tokens", "length", "raise")
    (failed,) = named(caplog, "llm.call.failed")
    assert failed["level"] == "ERROR" and failed["error"] == "ResponseCutError"
    assert failed["discarded_cost_usd"] == pytest.approx(cost)


# ---------------------------------------------------------------------------
# La API y el evaluador
# ---------------------------------------------------------------------------


def test_the_api_links_the_estimate_to_its_questions(caplog, fake_anthropic):
    fake_anthropic(model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json()))
    with TestClient(app) as client:
        questions = client.post("/api/v1/estimate/questions", json={"transcription": TRANSCRIPTION * 2}).json()
        estimation_id = questions["estimation_id"]
        response = client.post("/api/v1/estimate", json={"estimation_id": estimation_id})
        assert response.status_code == 200 and response.json()["estimation_id"] == estimation_id
    inventory, plan = named(caplog, "llm.call.finished")
    assert (inventory["label"], plan["label"]) == ("Inventario", "Plan")
    assert inventory["estimation_id"] == plan["estimation_id"] == estimation_id
    saved = [line for line in named(caplog, "estimation.saved") if line["estimation_id"] == estimation_id]
    assert [line["status"] for line in saved] == ["revisada", "completa"]
    assert "Marta" not in json.dumps(lines(caplog), ensure_ascii=False)  # el texto vive en la base, no en el log


def test_the_evaluator_keeps_the_id_and_counts_what_a_failed_call_cost(tmp_path):
    error = ResponseCutError("La respuesta se cortó")
    error.cost_usd = 0.25
    asyncio.run(run_many(
        "Transcripción de prueba", runs=4, folder=tmp_path, generate=FakeGenerator(fail_on=3, error=error)
    ))
    records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(tmp_path.glob("llamada_*.json"))]
    assert all(record["estimation_id"] for record in records)
    assert len({record["estimation_id"] for record in records}) == 4
    assert records[2]["ok"] is False and records[2]["estimated_cost_usd"] == 0.25
    summary = load_summary(tmp_path)
    assert summary.total_cost_usd == pytest.approx(3 * CALL.estimated_cost_usd + 0.25, abs=1e-4)


def test_the_draft_call_has_its_own_prompt_version(fake_anthropic):
    fake_anthropic()
    (call,) = asyncio.run(generate_draft(TRANSCRIPTION)).calls
    assert call.prompt_version == "borrador-v1" and len(call.prompt_hash) == 12
