"""El repositorio en memoria: las estimaciones viven en un diccionario y se pierden al apagar.

Sirve para los tests, que así prueban el historial sin Docker, y para correr el servidor sin
PostgreSQL: sin `DATABASE_URL`, main.py usa este y avisa en el log.

Se comporta como el de PostgreSQL. Cada operación copia los documentos al guardar y al leer, como
una base de datos, para que nadie cambie una estimación guardada sin pasar por el repositorio. El
bloqueo (`claim`) no necesita un lock: entre leer el estado y cambiarlo no hay ningún `await`, así
que con asyncio nadie puede meterse en medio.
"""

import copy
from collections.abc import Collection
from dataclasses import replace
from datetime import datetime

from app.services.repository_port import Document, EstimationRecord, Status


class InMemoryEstimationRepository:
    def __init__(self) -> None:
        self._records: dict[str, EstimationRecord] = {}

    async def add(self, record: EstimationRecord) -> None:
        if record.id in self._records:
            raise ValueError(f"Ya existe la estimación {record.id}")
        self._records[record.id] = copy.deepcopy(record)

    async def get(self, estimation_id: str) -> EstimationRecord | None:
        return copy.deepcopy(self._records.get(estimation_id))

    async def recent(self, limit: int) -> list[EstimationRecord]:
        records = sorted(self._records.values(), key=lambda record: record.created_at, reverse=True)
        return copy.deepcopy(records[:limit])

    async def claim(
        self,
        estimation_id: str,
        *,
        statuses: Collection[Status],
        stale_before: datetime,
        now: datetime,
        answers: list[Document] | None = None,
    ) -> EstimationRecord | None:
        record = self._records.get(estimation_id)
        if record is None:
            return None
        stale = record.status == Status.ESTIMATING and record.updated_at < stale_before
        if record.status not in statuses and not stale:
            return None
        changes = {"status": Status.ESTIMATING, "updated_at": now, "error": None}
        if answers is not None:
            changes["answers"] = copy.deepcopy(answers)
        self._records[estimation_id] = replace(record, **changes)
        return copy.deepcopy(self._records[estimation_id])

    async def save_inventory(self, estimation_id: str, inventory: Document, *, now: datetime) -> None:
        self._update(estimation_id, inventory=copy.deepcopy(inventory), updated_at=now)

    async def complete(
        self, estimation_id: str, result: Document, calls: list[Document], *, discarded_cost_usd: float, now: datetime
    ) -> None:
        record = self._records.get(estimation_id)
        if record is not None:
            self._update(
                estimation_id, status=Status.COMPLETE, result=copy.deepcopy(result), calls=copy.deepcopy(calls),
                error=None, discarded_cost_usd=record.discarded_cost_usd + discarded_cost_usd, updated_at=now,
            )

    async def fail(self, estimation_id: str, error: Document, *, discarded_cost_usd: float, now: datetime) -> None:
        record = self._records.get(estimation_id)
        if record is not None:
            self._update(
                estimation_id, status=Status.FAILED, error=copy.deepcopy(error),
                discarded_cost_usd=record.discarded_cost_usd + discarded_cost_usd, updated_at=now,
            )

    async def delete(self, estimation_id: str) -> bool:
        return self._records.pop(estimation_id, None) is not None

    async def delete_created_before(self, cutoff: datetime) -> int:
        expired = [key for key, record in self._records.items() if record.created_at < cutoff]
        for key in expired:
            del self._records[key]
        return len(expired)

    async def close(self) -> None:
        pass

    def _update(self, estimation_id: str, **changes) -> None:
        """Si la estimación se borró mientras se estimaba, no hace nada, como un UPDATE sin filas."""
        record = self._records.get(estimation_id)
        if record is not None:
            self._records[estimation_id] = replace(record, **changes)
