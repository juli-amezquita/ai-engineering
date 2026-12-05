"""El puerto del repositorio: lo único que el servicio sabe de dónde se guardan las estimaciones.

El historial (app/services/estimation_runs.py) guarda y lee cada estimación con
`EstimationRepository`, sin saber si vive en PostgreSQL o en memoria. Los adaptadores están en
app/adapters/: `postgres_repository.py`, el único módulo que importa SQLAlchemy, y
`memory_repository.py`, para los tests y para correr sin base de datos.

Cada estimación es una fila con sus datos de control y varios documentos JSON: la revisión del
alcance, las preguntas, las respuestas, el inventario con las respuestas, el resultado y las
llamadas al modelo. El repositorio los guarda tal como los recibe; cómo se arman y cómo se leen
está en app/services/documents.py.

Los estados siguen el recorrido de una estimación:

| Estado | Qué quiere decir |
|---|---|
| `revisada` | Tiene el inventario y las preguntas; falta estimar |
| `estimando` | Una petición la tomó y está llamando al modelo |
| `completa` | Tiene su resultado |
| `fallida` | La estimación falló: guarda el error y lo que alcanzó a hacer, para reintentarla |

Las horas las pone el servicio (`now`), no la base de datos: así el adaptador en memoria y el de
PostgreSQL se comportan igual, y los tests pueden mover el reloj.
"""

from collections.abc import Collection
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any, Protocol

Document = dict[str, Any]  # un documento JSON


class RepositoryUnavailableError(RuntimeError):
    """No se pudo abrir el repositorio, por ejemplo porque PostgreSQL no está corriendo."""


class Status(StrEnum):
    REVIEWED = "revisada"
    ESTIMATING = "estimando"
    COMPLETE = "completa"
    FAILED = "fallida"


@dataclass(frozen=True)
class EstimationRecord:
    """Una estimación guardada."""

    id: str  # el mismo identificador que une sus llamadas en el log
    status: Status
    transcription: str  # trae datos de empleados: por eso se borra a los RETENTION_DAYS días
    review: Document  # el inventario de la revisión del alcance, con sus llamadas
    created_at: datetime
    updated_at: datetime
    schema_version: int  # la versión de los documentos (app/services/documents.py)
    name: str | None = None  # un nombre opcional, para reconocerla en el historial
    scope_changes: str | None = None  # los cambios de alcance que mandó la consultora
    questions: list[Document] = field(default_factory=list)
    answers: list[Document] = field(default_factory=list)
    inventory: Document | None = None  # el inventario con las respuestas, si las respuestas lo cambiaron
    result: Document | None = None  # la respuesta de POST /api/v1/estimate, tal como se devolvió
    # Las llamadas al modelo de las que salió la estimación: las de la revisión hasta que se
    # completa, y después todas las del resultado.
    calls: list[Document] = field(default_factory=list)
    # Lo que costaron las llamadas que no quedaron en la estimación: respuestas que se descartaron
    # al fallar e inventarios que se rehicieron con otras respuestas. El proveedor las cobra igual.
    discarded_cost_usd: float = 0.0
    error: Document | None = None  # el último error, si falló


class EstimationRepository(Protocol):
    """Dónde se guardan las estimaciones."""

    async def add(self, record: EstimationRecord) -> None:
        """Guarda una estimación nueva."""
        ...

    async def get(self, estimation_id: str) -> EstimationRecord | None:
        """La estimación, o None si no existe."""
        ...

    async def recent(self, limit: int) -> list[EstimationRecord]:
        """Las últimas `limit` estimaciones, de la más reciente a la más antigua."""
        ...

    async def claim(
        self,
        estimation_id: str,
        *,
        statuses: Collection[Status],
        stale_before: datetime,
        now: datetime,
        answers: list[Document] | None = None,
    ) -> EstimationRecord | None:
        """El bloqueo: pasa la estimación a `estimando` si está en uno de `statuses`, o si está en
        `estimando` desde antes de `stale_before`, porque la petición que la tomó se cayó.

        Es una sola operación atómica: de dos peticiones al mismo tiempo, solo una la toma, y queda
        guardada antes de llamar al modelo. Con `answers`, también guarda las respuestas. Devuelve
        la estimación tomada, o None si no existe o está en otro estado.
        """
        ...

    async def save_inventory(self, estimation_id: str, inventory: Document, *, now: datetime) -> None:
        """Guarda el inventario con las respuestas, para que un reintento no lo repita."""
        ...

    async def complete(
        self, estimation_id: str, result: Document, calls: list[Document], *, discarded_cost_usd: float, now: datetime
    ) -> None:
        """Guarda el resultado y sus llamadas, y suma `discarded_cost_usd` a lo descartado."""
        ...

    async def fail(self, estimation_id: str, error: Document, *, discarded_cost_usd: float, now: datetime) -> None:
        """La deja `fallida` con el error, y suma `discarded_cost_usd` a lo descartado."""
        ...

    async def delete(self, estimation_id: str) -> bool:
        """Borra la estimación. Devuelve False si no existía."""
        ...

    async def delete_created_before(self, cutoff: datetime) -> int:
        """Borra las estimaciones creadas antes de `cutoff`, por la retención. Devuelve cuántas."""
        ...

    async def close(self) -> None:
        """Cierra las conexiones, al apagar el servidor."""
        ...
