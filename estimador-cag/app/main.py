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
- La caché de respuestas solo se abre con `RESPONSE_CACHE=true`, en el mismo lugar que las
  estimaciones: en PostgreSQL, con la misma conexión, o en memoria. Se enciende para todo el
  proceso al arrancar y se apaga al cerrar (app/services/response_cache.py).
- GET / redirige a /docs, para que abrir el servidor en el navegador lleve a la documentación.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.adapters.memory_repository import InMemoryEstimationRepository
from app.adapters.memory_response_cache import InMemoryResponseCache
from app.adapters.postgres_repository import PostgresEstimationRepository
from app.adapters.postgres_response_cache import PostgresResponseCache
from app.config import Settings, get_settings
from app.logging_config import configure_logging, log_event
from app.routers import estimations, sessions
from app.schemas.health import HealthResponse
from app.services.estimation_runs import EstimationRuns
from app.services.repository_port import EstimationRepository
from app.services.response_cache import use_response_cache
from app.services.response_cache_port import ResponseCache
from app.services.sessions import SessionStore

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

**En streaming**

`POST /api/v1/estimate/questions/stream` y `POST /api/v1/estimate/stream` reciben lo mismo que \
sus versiones normales y responden con Server-Sent Events: el avance mientras el modelo escribe y, \
al final, el mismo resultado. Es lo que usa la interfaz de Streamlit.
"""

TAGS = [
    {"name": "Estimaciones", "description": "Estimación, valoración y presupuesto de un proyecto"},
    {"name": "Sesiones", "description": "Sesiones conversacionales multi-turno con memoria y adjuntos"},
    {"name": "Contexto", "description": "Lo que recibe el modelo en cada estimación"},
    {"name": "Salud", "description": "Estado del servicio"},
]

logger = logging.getLogger(__name__)


async def open_repository(settings: Settings) -> EstimationRepository:
    """PostgreSQL si hay DATABASE_URL; si no, memoria."""
    if settings.database_url is None:
        return InMemoryEstimationRepository()
    return await PostgresEstimationRepository.connect(settings.database_url)


async def open_response_cache(settings: Settings, repository: EstimationRepository) -> ResponseCache | None:
    """Con RESPONSE_CACHE=true, la caché en el mismo lugar que las estimaciones; si no, ninguna."""
    if not settings.RESPONSE_CACHE:
        return None
    if isinstance(repository, PostgresEstimationRepository):
        return await PostgresResponseCache.connect(repository.engine)
    return InMemoryResponseCache()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()  # si falta la API key, el arranque se detiene aquí
    configure_logging(settings.LOG_LEVEL)
    repository = await open_repository(settings)  # si PostgreSQL no responde, también
    app.state.repository = repository
    app.state.session_store = SessionStore(
        max_turns=settings.SESSION_MAX_TURNS,
        ttl=settings.session_ttl,
    )
    use_response_cache(await open_response_cache(settings, repository), settings.response_cache_ttl)
    log_event(
        logger, "app.started", environment=settings.APP_ENV, provider=settings.provider,
        model=settings.LLM_MODEL, fallback_model=settings.fallback_model,
        database=database_kind(settings), retention_days=settings.RETENTION_DAYS,
        response_cache=response_cache_kind(settings), response_cache_ttl_hours=response_cache_ttl_hours(settings),
    )
    if settings.fallback_model is None:
        log_event(logger, "app.without_fallback", logging.WARNING, model=settings.LLM_MODEL)
    if settings.database_url is None:
        log_event(logger, "app.without_database", logging.WARNING)
    await EstimationRuns(repository, retention_days=settings.RETENTION_DAYS).purge()
    try:
        yield
    finally:
        use_response_cache(None)
        await repository.close()


def database_kind(settings: Settings) -> str:
    return "memoria" if settings.database_url is None else "postgres"


def response_cache_kind(settings: Settings) -> str:
    return database_kind(settings) if settings.RESPONSE_CACHE else "apagada"


def response_cache_ttl_hours(settings: Settings) -> float | None:
    return settings.RESPONSE_CACHE_TTL_HOURS if settings.RESPONSE_CACHE else None


app = FastAPI(
    title="Estimador de proyectos de software (CAG)",
    description=DESCRIPTION,
    version=APP_VERSION,
    openapi_tags=TAGS,
    lifespan=lifespan,
)
app.include_router(estimations.router, prefix="/api/v1")
app.include_router(sessions.router)
app.include_router(sessions.router, prefix="/api/v1", include_in_schema=False)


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
        response_cache=response_cache_kind(settings),
        response_cache_ttl_hours=response_cache_ttl_hours(settings),
    )


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
