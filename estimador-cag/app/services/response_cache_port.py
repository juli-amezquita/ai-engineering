"""El puerto de la caché de respuestas: lo único que la caché sabe del lugar donde se guarda.

La caché (app/services/response_cache.py) guarda la respuesta validada de cada llamada al modelo,
con una clave que es la huella de todo lo que cambia esa respuesta. Dónde se guarda lo decide el
adaptador: PostgreSQL (app/adapters/postgres_response_cache.py) si hay `DATABASE_URL`, o memoria
(app/adapters/memory_response_cache.py) si no la hay, igual que las estimaciones.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.services.repository_port import Document


@dataclass(frozen=True)
class CachedResponse:
    """Una respuesta guardada. No lleva la transcripción ni el prompt: solo su huella."""

    key: str  # la huella SHA-256 de lo que cambia la respuesta (response_cache.cache_key)
    response: Document  # la respuesta del modelo, ya validada con su esquema
    call: Document  # el registro de la llamada que la produjo (llm_port.CallUsage)
    created_at: datetime
    expires_at: datetime
    # La estimación que la pidió: si esa estimación falla o se borra, la respuesta se borra con ella.
    estimation_id: str | None = None


class ResponseCache(Protocol):
    """Guarda y devuelve respuestas por su clave, hasta que vencen."""

    async def get(self, key: str, *, now: datetime) -> CachedResponse | None:
        """La respuesta guardada con esa clave, si todavía no ha vencido."""
        ...

    async def put(self, entry: CachedResponse) -> None:
        """La guarda. Si ya había una con la misma clave, la reemplaza."""
        ...

    async def delete_estimation(self, estimation_id: str) -> int:
        """Borra las que pidió esa estimación y devuelve cuántas borró."""
        ...

    async def delete_expired(self, now: datetime) -> int:
        """Borra las que ya vencieron y devuelve cuántas borró."""
        ...
