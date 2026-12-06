"""El repositorio en PostgreSQL: cada estimación es una fila de la tabla `estimation_runs`.

Con la caché de respuestas (app/adapters/postgres_response_cache.py), que usa su misma conexión,
es lo único que importa SQLAlchemy (lo comprueba tests/test_structure.py). Usa SQLAlchemy
con asyncio y el driver asyncpg, así que ninguna consulta bloquea al servidor mientras espera.

Decisiones:
- Una sola tabla. El `id` es un UUID nativo, las fechas son TIMESTAMPTZ (con zona horaria) y los
  documentos (la revisión, las preguntas, las respuestas, el inventario, el resultado, las llamadas
  y el error) son JSONB, el JSON binario de PostgreSQL, que se puede consultar por dentro.
- El bloqueo es un solo `UPDATE ... WHERE status IN (...) RETURNING`, con su commit antes de llamar
  al modelo. PostgreSQL bloquea la fila mientras la cambia, así que de dos peticiones al mismo
  tiempo solo una la encuentra en un estado que se puede tomar; la otra no cambia nada.
- La tabla se crea al arrancar si no existe (`create_all`). No hay migraciones todavía: cuando
  cambie la forma de la tabla, aquí entraría Alembic (`alembic upgrade head`) en lugar de
  `create_all`, que no modifica una tabla que ya existe.
- Un índice por `created_at`, para el historial y para borrar las que pasan la retención.
- `pool_pre_ping` prueba cada conexión antes de usarla, por si PostgreSQL se reinició.
"""

import uuid
from collections.abc import Collection
from datetime import datetime
from typing import Any, Self

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Double,
    Index,
    SmallInteger,
    Text,
    and_,
    delete,
    or_,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.services.repository_port import Document, EstimationRecord, RepositoryUnavailableError, Status

STATUSES = ", ".join(f"'{status.value}'" for status in Status)


class Base(DeclarativeBase):
    pass


class EstimationRun(Base):
    __tablename__ = "estimation_runs"
    __table_args__ = (
        CheckConstraint(f"status IN ({STATUSES})", name="estimation_runs_status_valid"),
        Index("estimation_runs_created_at_idx", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    name: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
    schema_version: Mapped[int] = mapped_column(SmallInteger)
    transcription: Mapped[str] = mapped_column(Text)
    scope_changes: Mapped[str | None] = mapped_column(Text)
    review: Mapped[dict[str, Any]] = mapped_column(JSONB)
    questions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    answers: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    # none_as_null: un None de Python se guarda como NULL de SQL y no como el JSON `null`
    inventory: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    calls: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    discarded_cost_usd: Mapped[float] = mapped_column(Double)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def asyncpg_url(url: str) -> str:
    """Acepta también `postgresql://` y `postgres://`, y les pone el driver asyncpg."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+asyncpg://" + url.removeprefix(prefix)
    return url


def uuid_or_none(estimation_id: str) -> uuid.UUID | None:
    try:
        return uuid.UUID(estimation_id)
    except ValueError:
        return None  # un identificador que no es UUID no puede estar en la tabla


def _record(row: EstimationRun) -> EstimationRecord:
    return EstimationRecord(
        id=str(row.id),
        status=Status(row.status),
        transcription=row.transcription,
        review=row.review,
        created_at=row.created_at,
        updated_at=row.updated_at,
        schema_version=row.schema_version,
        name=row.name,
        scope_changes=row.scope_changes,
        questions=row.questions,
        answers=row.answers,
        inventory=row.inventory,
        result=row.result,
        calls=row.calls,
        discarded_cost_usd=row.discarded_cost_usd,
        error=row.error,
    )


class PostgresEstimationRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine
        self._sessions = async_sessionmaker(engine, expire_on_commit=False)

    @classmethod
    async def connect(cls, url: str) -> Self:
        """Se conecta y crea la tabla si no existe. Si PostgreSQL no responde, falla con un mensaje claro."""
        url = asyncpg_url(url)
        engine = create_async_engine(url, pool_pre_ping=True)
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
        except (OSError, TimeoutError, SQLAlchemyError) as error:
            await engine.dispose()
            where = make_url(url).render_as_string(hide_password=True)
            raise RepositoryUnavailableError(
                f"No se pudo conectar con PostgreSQL en {where} ({type(error).__name__}). "
                "¿Está corriendo? Con Docker: docker compose up -d"
            ) from error
        return cls(engine)

    async def add(self, record: EstimationRecord) -> None:
        async with self._sessions() as session:
            session.add(EstimationRun(
                id=uuid.UUID(record.id),
                name=record.name,
                status=record.status.value,
                schema_version=record.schema_version,
                transcription=record.transcription,
                scope_changes=record.scope_changes,
                review=record.review,
                questions=record.questions,
                answers=record.answers,
                inventory=record.inventory,
                result=record.result,
                calls=record.calls,
                discarded_cost_usd=record.discarded_cost_usd,
                error=record.error,
                created_at=record.created_at,
                updated_at=record.updated_at,
            ))
            await session.commit()

    async def get(self, estimation_id: str) -> EstimationRecord | None:
        key = uuid_or_none(estimation_id)
        if key is None:
            return None
        async with self._sessions() as session:
            row = await session.get(EstimationRun, key)
            return _record(row) if row is not None else None

    async def recent(self, limit: int) -> list[EstimationRecord]:
        query = select(EstimationRun).order_by(EstimationRun.created_at.desc()).limit(limit)
        async with self._sessions() as session:
            return [_record(row) for row in await session.scalars(query)]

    async def claim(
        self,
        estimation_id: str,
        *,
        statuses: Collection[Status],
        stale_before: datetime,
        now: datetime,
        answers: list[Document] | None = None,
    ) -> EstimationRecord | None:
        key = uuid_or_none(estimation_id)
        if key is None:
            return None
        claimable = or_(
            EstimationRun.status.in_([status.value for status in statuses]),
            and_(EstimationRun.status == Status.ESTIMATING.value, EstimationRun.updated_at < stale_before),
        )
        values: dict[str, Any] = {"status": Status.ESTIMATING.value, "updated_at": now, "error": None}
        if answers is not None:
            values["answers"] = answers
        statement = update(EstimationRun).where(EstimationRun.id == key, claimable).values(**values).returning(EstimationRun)
        async with self._sessions() as session:
            row = (await session.scalars(statement)).one_or_none()
            await session.commit()  # el bloqueo queda guardado antes de llamar al modelo
            return _record(row) if row is not None else None

    async def save_inventory(self, estimation_id: str, inventory: Document, *, now: datetime) -> None:
        await self._update(estimation_id, inventory=inventory, updated_at=now)

    async def complete(
        self, estimation_id: str, result: Document, calls: list[Document], *, discarded_cost_usd: float, now: datetime
    ) -> None:
        await self._update(
            estimation_id, status=Status.COMPLETE.value, result=result, calls=calls, error=None,
            discarded_cost_usd=EstimationRun.discarded_cost_usd + discarded_cost_usd, updated_at=now,
        )

    async def fail(self, estimation_id: str, error: Document, *, discarded_cost_usd: float, now: datetime) -> None:
        await self._update(
            estimation_id, status=Status.FAILED.value, error=error,
            discarded_cost_usd=EstimationRun.discarded_cost_usd + discarded_cost_usd, updated_at=now,
        )

    async def delete(self, estimation_id: str) -> bool:
        key = uuid_or_none(estimation_id)
        if key is None:
            return False
        statement = delete(EstimationRun).where(EstimationRun.id == key).returning(EstimationRun.id)
        async with self._sessions() as session:
            deleted = (await session.scalars(statement)).all()
            await session.commit()
            return bool(deleted)

    async def delete_created_before(self, cutoff: datetime) -> int:
        statement = delete(EstimationRun).where(EstimationRun.created_at < cutoff).returning(EstimationRun.id)
        async with self._sessions() as session:
            deleted = (await session.scalars(statement)).all()
            await session.commit()
            return len(deleted)

    async def close(self) -> None:
        await self.engine.dispose()

    async def _update(self, estimation_id: str, **values: Any) -> None:
        """Si la estimación se borró mientras se estimaba, el UPDATE no encuentra filas y no pasa nada."""
        key = uuid_or_none(estimation_id)
        if key is None:
            return
        statement = (
            update(EstimationRun)
            .where(EstimationRun.id == key)
            .values(**values)
            .execution_options(synchronize_session=False)
        )
        async with self._sessions() as session:
            await session.execute(statement)
            await session.commit()
