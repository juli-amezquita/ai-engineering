"""La caché de respuestas en PostgreSQL: cada respuesta guardada es una fila de `llm_response_cache`.

Vive en la misma base que las estimaciones y usa la misma conexión (el `engine` del repositorio,
app/adapters/postgres_repository.py), que el repositorio abre al arrancar y cierra al apagar. Junto
con ese módulo, es lo único que importa SQLAlchemy (tests/test_structure.py lo comprueba).

Decisiones:
- La clave primaria es la huella SHA-256 de la llamada. La fila no guarda la transcripción ni el
  prompt, pero sí la respuesta del modelo, que puede citar frases de la reunión. Por eso vence
  (`expires_at`) y se borra con la estimación que la pidió (`estimation_id`).
- Guardar es un `INSERT ... ON CONFLICT DO UPDATE`: si dos peticiones iguales llegan a la vez, las
  dos llaman al modelo y la segunda reemplaza a la primera, sin error.
- Un índice por `expires_at`, para borrar las vencidas, y otro por `estimation_id`.
- `estimation_id` no es una clave foránea de `estimation_runs`: la revisión del alcance guarda su
  respuesta antes de que exista la fila de la estimación.
"""

import uuid
from datetime import datetime
from typing import Any, Self

from sqlalchemy import DateTime, Index, Text, delete, select
from sqlalchemy.dialects.postgresql import JSONB, UUID, insert
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.adapters.postgres_repository import uuid_or_none
from app.services.response_cache_port import CachedResponse


class Base(DeclarativeBase):
    pass


class ResponseCacheRow(Base):
    __tablename__ = "llm_response_cache"
    __table_args__ = (
        Index("llm_response_cache_expires_at_idx", "expires_at"),
        Index("llm_response_cache_estimation_id_idx", "estimation_id"),
    )

    key: Mapped[str] = mapped_column(Text, primary_key=True)
    response: Mapped[dict[str, Any]] = mapped_column(JSONB)
    call: Mapped[dict[str, Any]] = mapped_column(JSONB)
    estimation_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


def _entry(row: ResponseCacheRow) -> CachedResponse:
    return CachedResponse(
        key=row.key,
        response=row.response,
        call=row.call,
        created_at=row.created_at,
        expires_at=row.expires_at,
        estimation_id=str(row.estimation_id) if row.estimation_id is not None else None,
    )


class PostgresResponseCache:
    def __init__(self, engine: AsyncEngine) -> None:
        self._sessions = async_sessionmaker(engine, expire_on_commit=False)

    @classmethod
    async def connect(cls, engine: AsyncEngine) -> Self:
        """Usa la conexión del repositorio y crea la tabla si no existe."""
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        return cls(engine)

    async def get(self, key: str, *, now: datetime) -> CachedResponse | None:
        query = select(ResponseCacheRow).where(ResponseCacheRow.key == key, ResponseCacheRow.expires_at > now)
        async with self._sessions() as session:
            row = (await session.scalars(query)).one_or_none()
            return _entry(row) if row is not None else None

    async def put(self, entry: CachedResponse) -> None:
        values = {
            "response": entry.response,
            "call": entry.call,
            "estimation_id": uuid_or_none(entry.estimation_id) if entry.estimation_id else None,
            "created_at": entry.created_at,
            "expires_at": entry.expires_at,
        }
        statement = (
            insert(ResponseCacheRow)
            .values(key=entry.key, **values)
            .on_conflict_do_update(index_elements=[ResponseCacheRow.key], set_=values)
        )
        async with self._sessions() as session:
            await session.execute(statement)
            await session.commit()

    async def delete_estimation(self, estimation_id: str) -> int:
        key = uuid_or_none(estimation_id)
        if key is None:
            return 0
        return await self._delete(ResponseCacheRow.estimation_id == key)

    async def delete_expired(self, now: datetime) -> int:
        return await self._delete(ResponseCacheRow.expires_at <= now)

    async def _delete(self, condition) -> int:
        statement = delete(ResponseCacheRow).where(condition).returning(ResponseCacheRow.key)
        async with self._sessions() as session:
            deleted = (await session.scalars(statement)).all()
            await session.commit()
            return len(deleted)
