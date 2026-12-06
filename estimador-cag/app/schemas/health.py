"""Schema de GET /health (paso 6): el estado del servicio, sin datos sensibles."""

from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: Literal["ok"]
    version: str
    environment: str = Field(description="APP_ENV: development, staging o production")
    provider: str = Field(description="Proveedor del modelo principal")
    model: str = Field(description="Modelo principal del LLM")
    fallback_model: str | None = Field(description="Modelo de respaldo, si está activo")
    database: Literal["postgres", "memoria"] = Field(
        description="Dónde se guardan las estimaciones: en PostgreSQL, o en memoria si falta DATABASE_URL"
    )
    retention_days: int = Field(description="Días que se guarda cada estimación antes de borrarse sola")
    response_cache: Literal["apagada", "postgres", "memoria"] = Field(
        description="La caché de respuestas: apagada (por defecto), o encendida en PostgreSQL o en memoria"
    )
    response_cache_ttl_hours: float | None = Field(description="Horas que dura cada respuesta guardada, si está encendida")
