"""El historial (app/services/estimation_runs.py) con los dos repositorios.

Cada test corre dos veces: con el repositorio en memoria y con PostgreSQL. El de PostgreSQL se
salta si no hay `TEST_DATABASE_URL` (ver tests/conftest.py). Así se comprueba que los dos
adaptadores se comportan igual.
"""

import asyncio

import pytest

from app.services.documents import (
    UNEXPECTED_ERROR,
    inventory_document,
    inventory_from,
    question_document,
    question_from,
    review_from,
)
from app.services.estimation_runs import EstimationConflictError, EstimationNotFoundError, EstimationRuns
from app.services.inventory_service import InventoryResult
from app.services.llm_port import ResponseCutError, estimate_cost_usd
from app.services.repository_port import Status
from app.services.scope_questions import ScopeAnswer, scope_questions

from .conftest import Clock, model_response, with_repository
from .test_api import REVIEW_CALL, from_draft, reviewer
from .test_inventory import HRIS_QUESTION, SAMPLE
from .test_plan import PLAN

TRANSCRIPTION = "Reunión con Marta Quintero, jefa de EHS, sobre la formación de seguridad en las canteras."
CALL_COST = estimate_cost_usd("claude-haiku-5-5", 1_656, 0, 20_639, 9_000)


def runs(repository, estimator=None, clock=None) -> EstimationRuns:
    return EstimationRuns(repository, reviewer, estimator or from_draft(), clock=clock or Clock())


def test_two_requests_at_the_same_time_pay_for_one_estimation(open_repository):
    """El bloqueo: dos clics sobre la misma estimación llaman al modelo una sola vez."""
    calls = []
    estimator = from_draft()

    async def slow(*args, **kwargs):
        calls.append(1)
        await asyncio.sleep(0.2)  # el modelo tarda; mientras tanto llega la segunda petición
        return await estimator(*args, **kwargs)

    async def scenario(repository):
        history = runs(repository, slow)
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        return await asyncio.gather(
            history.estimate(estimation_id), history.estimate(estimation_id), return_exceptions=True
        )

    outcomes = with_repository(open_repository, scenario)
    assert len(calls) == 1
    conflicts = [outcome for outcome in outcomes if isinstance(outcome, EstimationConflictError)]
    assert len(conflicts) == 1 and "está en curso" in str(conflicts[0])


def test_a_stuck_estimation_can_be_taken_again_after_30_minutes(open_repository):
    """Si la petición que la tomó se cayó, la estimación no queda bloqueada para siempre."""
    clock = Clock()

    async def scenario(repository):
        history = runs(repository, clock=clock)
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        claimed = await repository.claim(
            estimation_id, statuses=(Status.REVIEWED,), stale_before=clock(), now=clock()
        )  # la toma una petición que después se cae
        assert claimed is not None and claimed.status == Status.ESTIMATING
        with pytest.raises(EstimationConflictError):
            await history.estimate(estimation_id)
        clock.advance(minutes=31)
        return await history.estimate(estimation_id)

    assert with_repository(open_repository, scenario).summary.total_price_usd == 309_496


def test_each_estimation_is_deleted_after_the_retention_days(open_repository):
    clock = Clock()

    async def scenario(repository):
        history = runs(repository, clock=clock)
        old = (await history.ask(TRANSCRIPTION)).estimation_id
        clock.advance(days=89)
        new = (await history.ask(TRANSCRIPTION)).estimation_id
        assert [item.estimation_id for item in await history.history(10)] == [new, old]
        clock.advance(days=2)  # la primera ya tiene 91 días
        assert [item.estimation_id for item in await history.history(10)] == [new]
        with pytest.raises(EstimationNotFoundError):
            await history.get(old)
        clock.advance(days=89)
        assert await history.purge() == 1  # al arrancar el servidor también se borran

    with_repository(open_repository, scenario)


def test_a_failed_plan_is_retried_from_the_saved_inventory(open_repository, fake_anthropic):
    """Con el servicio de verdad: el reintento no vuelve a leer la reunión ni repite el inventario."""
    inventory = model_response(text=SAMPLE.model_dump_json())
    messages = fake_anthropic(
        inventory, inventory, model_response(stop_reason="max_tokens"), model_response(text=PLAN.model_dump_json())
    )
    answers = [ScopeAnswer(HRIS_QUESTION.question, "Solo los empleados")]

    async def scenario(repository):
        history = EstimationRuns(repository, clock=Clock())
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        with pytest.raises(ResponseCutError):
            await history.estimate(estimation_id, answers)
        failed = await repository.get(estimation_id)
        assert failed.status == Status.FAILED and failed.error["type"] == "ResponseCutError"
        assert inventory_from(failed.inventory).scope_changes.endswith("Respuesta: Solo los empleados.")
        assert failed.discarded_cost_usd == pytest.approx(CALL_COST)  # el plan cortado
        response = await history.retry(estimation_id)
        return response, await history.get(estimation_id)

    response, done = with_repository(open_repository, scenario)
    assert len(messages.calls) == 4  # la revisión, el inventario con las respuestas, el plan cortado y el plan
    assert response.usage.output_tokens == 3 * 9_000
    assert done.status == "completa" and done.result == response
    assert done.cost_usd == pytest.approx(4 * CALL_COST, abs=1e-6)


def test_other_answers_redo_the_inventory_and_the_old_one_still_counts(open_repository, fake_anthropic):
    """Si una estimación fallida se vuelve a estimar con otras respuestas, el inventario guardado ya no
    sirve: se rehace, y lo que costó el anterior queda en lo descartado."""
    inventory = model_response(text=SAMPLE.model_dump_json())
    plan = model_response(text=PLAN.model_dump_json())
    messages = fake_anthropic(inventory, inventory, model_response(stop_reason="max_tokens"), inventory, plan)

    async def scenario(repository):
        history = EstimationRuns(repository, clock=Clock())
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        with pytest.raises(ResponseCutError):
            await history.estimate(estimation_id, [ScopeAnswer(HRIS_QUESTION.question, "Solo los empleados")])
        other = [ScopeAnswer(HRIS_QUESTION.question, "También el historial de puestos")]
        await history.estimate(estimation_id, other)
        return await history.get(estimation_id)

    done = with_repository(open_repository, scenario)
    assert len(messages.calls) == 5
    assert done.answers[0].answer == "También el historial de puestos"
    assert done.cost_usd == pytest.approx(5 * CALL_COST, abs=1e-6)  # las cinco llamadas, todas cobradas


def test_an_unexpected_error_is_saved_without_its_message(open_repository):
    async def broken(*args, **kwargs):
        raise RuntimeError(TRANSCRIPTION)  # un error ajeno podría citar cualquier cosa

    async def scenario(repository):
        history = runs(repository, broken)
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        with pytest.raises(RuntimeError):
            await history.estimate(estimation_id)
        return await history.get(estimation_id)

    failed = with_repository(open_repository, scenario)
    assert failed.status == "fallida"
    assert (failed.error.type, failed.error.message) == ("RuntimeError", UNEXPECTED_ERROR)


def test_deleting_while_estimating_does_not_bring_it_back(open_repository):
    async def scenario(repository):
        estimator = from_draft()

        async def deleting(*args, **kwargs):
            await repository.delete(estimation_id)  # la borran a mano mientras se estima
            return await estimator(*args, **kwargs)

        history = runs(repository, deleting)
        estimation_id = (await history.ask(TRANSCRIPTION)).estimation_id
        await history.estimate(estimation_id)
        return await repository.get(estimation_id)

    assert with_repository(open_repository, scenario) is None


def test_the_saved_review_is_the_one_that_was_made(open_repository):
    async def scenario(repository):
        history = runs(repository)
        questions = await history.ask(TRANSCRIPTION, "Sin la conexión con el despacho.", "Canteras")
        return questions, await repository.get(questions.estimation_id)

    questions, record = with_repository(open_repository, scenario)
    review = review_from(record)
    assert review.inventory == InventoryResult(SAMPLE, (REVIEW_CALL,), "Sin la conexión con el despacho.")
    assert review.questions == tuple(scope_questions(SAMPLE))
    assert review.estimation_id == record.id == questions.estimation_id
    assert (record.name, record.status, record.transcription) == ("Canteras", Status.REVIEWED, TRANSCRIPTION)


def test_documents_survive_the_round_trip():
    result = InventoryResult(SAMPLE, (REVIEW_CALL,), "Cambios", ("Requisito de encuestas",))
    assert inventory_from(inventory_document(result)) == result
    for question in scope_questions(SAMPLE):
        assert question_from(question_document(question)) == question
