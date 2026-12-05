"""Punto de entrada: crea la app, registra los routers y expone /health (paso 6).

Arranque: `uv run uvicorn app.main:app --reload`, con Swagger en /docs y ReDoc en /redoc.

Decisiones:
- La configuración se carga al arrancar (lifespan), no en la primera petición: si falta la API
  key del modelo principal, el servidor no arranca, como promete config.py. Sin la del respaldo,
  arranca sin respaldo y lo avisa en el log.
- Importar este módulo no carga la configuración, así que los tests pueden crear la app sin
  API key mientras no la arranquen.
- Los logs salen en JSON, una línea por evento (app/logging_config.py). LOG_LEVEL se aplica a
  los de la aplicación (`app.*`); las librerías solo muestran advertencias, para que en DEBUG el
  SDK del proveedor no vuelque las transcripciones al log.
- Aquí se elige dónde se guardan las estimaciones: PostgreSQL si hay `DATABASE_URL`, o memoria si
  no la hay, con un aviso en el log. El repositorio se abre al arrancar (y crea la tabla si no
  existe), borra las estimaciones que pasaron la retención y se cierra al apagar. Si PostgreSQL no
  responde, el servidor no arranca.
- GET / redirige a /docs, para que abrir el servidor en el navegador lleve a la documentación.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.adapters.memory_repository import InMemoryEstimationRepository
from app.adapters.postgres_repository import PostgresEstimationRepository
from app.config import Settings, get_settings
from app.logging_config import configure_logging, log_event
from app.routers import estimations
from app.schemas.health import HealthResponse
from app.services.estimation_runs import EstimationRuns
from app.services.repository_port import EstimationRepository

APP_VERSION = "0.1.0"  # la de pyproject.toml

DESCRIPTION = """\
Estima proyectos de software a partir de la transcripción de una reunión con el cliente, con \
arquitectura **CAG** (*Cache-Augmented Generation*): las estimaciones de referencia viajan en el \
system prompt de cada llamada al LLM.

**Cómo funciona**

1. El modelo lee la transcripción con las referencias y devuelve un borrador estructurado: \
etapas, tareas con las horas de cada perfil, gastos y los textos de la propuesta. No calcula \
ninguna cifra de dinero.
2. Python comprueba que nadie pasa del 100 % de dedicación, calcula los costos, el precio y los \
márgenes, y escribe dos informes.

**La respuesta de `POST /api/v1/estimate`**

- `estimation`: el informe interno de la consultora, con costos y márgenes. Es confidencial.
- `client_proposal`: la propuesta de valor y de negocio para el cliente.
"""

TAGS = [
    {"name": "Estimaciones", "description": "Estimación, valoración y presupuesto de un proyecto"},
    {"name": "Salud", "description": "Estado del servicio"},
]

logger = logging.getLogger(__name__)


async def open_repository(settings: Settings) -> EstimationRepository:
    """PostgreSQL si hay DATABASE_URL; si no, memoria."""
    if settings.database_url is None:
        return InMemoryEstimationRepository()
    return await PostgresEstimationRepository.connect(settings.database_url)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()  # si falta la API key, el arranque se detiene aquí
    configure_logging(settings.LOG_LEVEL)
    repository = await open_repository(settings)  # si PostgreSQL no responde, también
    app.state.repository = repository
    log_event(
        logger, "app.started", environment=settings.APP_ENV, provider=settings.provider,
        model=settings.LLM_MODEL, fallback_model=settings.fallback_model,
        database=database_kind(settings), retention_days=settings.RETENTION_DAYS,
    )
    if settings.fallback_model is None:
        log_event(logger, "app.without_fallback", logging.WARNING, model=settings.LLM_MODEL)
    if settings.database_url is None:
        log_event(logger, "app.without_database", logging.WARNING)
    await EstimationRuns(repository, retention_days=settings.RETENTION_DAYS).purge()
    try:
        yield
    finally:
        await repository.close()


def database_kind(settings: Settings) -> str:
    return "memoria" if settings.database_url is None else "postgres"


app = FastAPI(
    title="Estimador de proyectos de software (CAG)",
    description=DESCRIPTION,
    version=APP_VERSION,
    openapi_tags=TAGS,
    lifespan=lifespan,
)
app.include_router(estimations.router, prefix="/api/v1")


@app.get("/health", response_model=HealthResponse, tags=["Salud"], summary="Estado del servicio")
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        version=APP_VERSION,
        environment=settings.APP_ENV,
        provider=settings.provider,
        model=settings.LLM_MODEL,
        fallback_model=settings.fallback_model,
        database=database_kind(settings),
        retention_days=settings.RETENTION_DAYS,
    )


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
