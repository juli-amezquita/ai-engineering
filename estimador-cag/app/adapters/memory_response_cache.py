"""La caché de respuestas en memoria: vive en un diccionario y se pierde al apagar el servidor.

La usa main.py cuando la caché está encendida y no hay `DATABASE_URL`, y la usan los tests. Se
comporta como la de PostgreSQL: copia lo que guarda y lo que devuelve, como una base de datos.
"""

import copy
from datetime import datetime

from app.services.response_cache_port import CachedResponse


class InMemoryResponseCache:
    def __init__(self) -> None:
        self._entries: dict[str, CachedResponse] = {}

    async def get(self, key: str, *, now: datetime) -> CachedResponse | None:
        entry = self._entries.get(key)
        if entry is None or entry.expires_at <= now:
            return None
        return copy.deepcopy(entry)

    async def put(self, entry: CachedResponse) -> None:
        self._entries[entry.key] = copy.deepcopy(entry)

    async def delete_estimation(self, estimation_id: str) -> int:
        return self._delete(lambda entry: entry.estimation_id == estimation_id)

    async def delete_expired(self, now: datetime) -> int:
        return self._delete(lambda entry: entry.expires_at <= now)

    def _delete(self, matches) -> int:
        keys = [key for key, entry in self._entries.items() if matches(entry)]
        for key in keys:
            del self._entries[key]
        return len(keys)
