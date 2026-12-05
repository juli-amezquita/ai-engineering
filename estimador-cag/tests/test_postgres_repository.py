"""Lo propio de PostgreSQL: los tipos nativos de la tabla y la API guardando en la base real.

Los que usan la base van marcados como `integration` y se saltan sin `TEST_DATABASE_URL` (ver
tests/conftest.py). El comportamiento del repositorio, igual en memoria y en PostgreSQL, se prueba
en tests/test_estimation_runs.py.
"""

import asyncio
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.adapters.postgres_repository import PostgresEstimationRepository
from app.config import get_settings
from app.main import app
from app.services.repository_port import EstimationRecord, RepositoryUnavailableError, Status

from .conftest import empty_postgres
from .test_api import BODY, from_draft, reviewer, use_estimator, use_reviewer


def record(**changes) -> EstimationRecord:
    now = datetime(2026, 12, 4, 12, 0, 0, 123_456, tzinfo=UTC)
    fields = {
        "id": "8a1c0b52-3f7e-4c6b-9a0e-2f4d5b6c7d8e", "status": Status.REVIEWED, "transcription": "Reunión",
        "review": {"inventory": {"a": 1}, "calls": [], "scope_changes": None, "completed": []},
        "created_at": now, "updated_at": now, "schema_version": 1, "questions": [{"id": "pregunta-1"}],
        "calls": [{"model": "claude-haiku-5-5", "discarded_cost_usd": 0.004872}],
    }
    return EstimationRecord(**{**fields, **changes})


@pytest.mark.integration
def test_the_table_uses_native_types_and_sql_nulls(postgres_url):
    async def scenario():
        repository = await empty_postgres(postgres_url)
        try:
            await repository.add(record())
            async with repository.engine.connect() as connection:
                types = dict((await connection.execute(text(
                    "SELECT column_name, data_type FROM information_schema.columns "
                    "WHERE table_name = 'estimation_runs'"
                ))).all())
                nulls = (await connection.execute(text(
                    "SELECT inventory IS NULL, result IS NULL, error IS NULL FROM estimation_runs"
                ))).one()
            return types, tuple(nulls), await repository.get(record().id)
        finally:
            await repository.close()

    types, nulls, saved = asyncio.run(scenario())
    assert types["id"] == "uuid"
    assert types["created_at"] == types["updated_at"] == "timestamp with time zone"
    assert {types[name] for name in ("review", "questions", "answers", "inventory", "result", "calls", "error")} == {"jsonb"}
    assert nulls == (True, True, True)  # un None es NULL de SQL, no el JSON null
    assert saved == record()  # vuelve igual, con los microsegundos y la zona horaria


def test_a_database_that_does_not_answer_stops_the_start():
    async def scenario():
        await PostgresEstimationRepository.connect("postgresql://estimator:secreta@127.0.0.1:1/estimations")

    with pytest.raises(RepositoryUnavailableError) as raised:
        asyncio.run(scenario())
    assert "docker compose up -d" in str(raised.value) and "secreta" not in str(raised.value)


@pytest.mark.integration
def test_the_api_saves_in_postgres(postgres_url, monkeypatch):
    asyncio.run(_empty(postgres_url))
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    get_settings.cache_clear()
    use_reviewer(reviewer)
    use_estimator(from_draft())
    try:
        with TestClient(app) as client:
            assert client.get("/health").json()["database"] == "postgres"
            estimation_id = client.post("/api/v1/estimate/questions", json=BODY).json()["estimation_id"]
            estimated = client.post("/api/v1/estimate", json={"estimation_id": estimation_id}).json()
        with TestClient(app) as client:  # otro arranque: lo guardado sigue ahí
            saved = client.get(f"/api/v1/estimates/{estimation_id}").json()
    finally:
        app.dependency_overrides.clear()
    assert saved["status"] == "completa" and saved["result"] == estimated


async def _empty(url: str) -> None:
    repository = await empty_postgres(url)
    await repository.close()
