"""Configuración centralizada: carga y valida las variables de entorno desde .env.

Las variables de entorno del sistema tienen prioridad sobre las del archivo .env.
Si falta la API key del modelo principal, la aplicación falla al arrancar.

El proveedor sale del nombre del modelo: `claude-*` es Anthropic y `gemini-*` es Google. El
respaldo (`LLM_FALLBACK_MODEL`) responde cuando el principal falla, y solo se activa si tiene su API
key. Sin ella, el estimador funciona con el modelo principal, sin respaldo. Con `none`, el respaldo
se apaga aunque haya clave, por ejemplo para medir un modelo solo con el evaluador.

Con `USE_VERTEX_AI=true`, los dos modelos se piden a través de Vertex AI, con las credenciales de
Google Cloud de la máquina (Application Default Credentials) en lugar de las API keys.

Las estimaciones se guardan en la PostgreSQL de `DATABASE_URL`. Sin ella, se guardan en memoria y
se pierden al apagar el servidor, así que en producción es obligatoria. Cada estimación se borra a
los `RETENTION_DAYS` días, porque la transcripción trae datos de empleados.

La caché de respuestas (app/services/response_cache.py) está apagada por defecto. Con
`RESPONSE_CACHE=true`, una llamada al modelo que ya se hizo se responde con lo guardado durante
`RESPONSE_CACHE_TTL_HOURS` horas, en la misma base que las estimaciones. Ese tiempo no puede pasar
de la retención, porque las respuestas pueden citar frases de la reunión.
"""

from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Ruta absoluta a estimador-cag/.env, para que funcione se ejecute desde donde se ejecute.
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

Provider = Literal["anthropic", "google"]
PiiGuardrailMode = Literal["redact", "log_only", "block"]
PROVIDER_PREFIXES: dict[str, Provider] = {"claude-": "anthropic", "gemini-": "google"}
KEY_NAMES: dict[Provider, str] = {"anthropic": "ANTHROPIC_API_KEY", "google": "GEMINI_API_KEY"}
NO_FALLBACK = "none"


def provider_of(model: str) -> Provider:
    """El proveedor de un modelo, por el comienzo de su nombre."""
    for prefix, provider in PROVIDER_PREFIXES.items():
        if model.startswith(prefix):
            return provider
    known = ", ".join(f"{prefix}*" for prefix in PROVIDER_PREFIXES)
    raise ValueError(f"No sé qué proveedor sirve el modelo {model!r}: se admiten {known}")


class Settings(BaseSettings):
    """Variables que cambian entre entornos: desarrollo, staging y producción."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # una variable vacía cuenta como no definida
        extra="ignore",  # otras variables del .env no rompen la carga
    )

    # Proveedores del LLM. SecretStr evita que las claves aparezcan en logs o trazas.
    ANTHROPIC_API_KEY: SecretStr | None = None
    GEMINI_API_KEY: SecretStr | None = None
    LLM_MODEL: str = "claude-haiku-5-5"
    LLM_FALLBACK_MODEL: str = "gemini-4-hydrogen"
    # Segundos que una llamada al LLM puede pasar sin recibir datos antes de fallar. No limita la
    # duración total: con streaming, el contador vuelve a cero con cada fragmento que llega.
    LLM_TIMEOUT_SECONDS: float = Field(default=180, gt=0)

    # Vertex AI, para cuando el estimador corra en Google Cloud
    USE_VERTEX_AI: bool = False
    GCP_PROJECT_ID: str | None = None
    GCP_LOCATION: str | None = None

    # Base de datos: postgresql+asyncpg://usuario:contraseña@servidor:puerto/base. SecretStr porque
    # lleva la contraseña.
    DATABASE_URL: SecretStr | None = None
    RETENTION_DAYS: int = Field(default=90, gt=0)  # días que se guarda cada estimación

    # Caché de respuestas: apagada por defecto, porque con ella la misma reunión da siempre la
    # primera estimación. Las 24 horas son las que propone la lectura 6 para el estimador.
    RESPONSE_CACHE: bool = False
    RESPONSE_CACHE_TTL_HOURS: float = Field(default=24, gt=0)

    # Guardrails locales de entrada: política para PII (redactar localmente por defecto)
    PII_GUARDRAIL_MODE: PiiGuardrailMode = "redact"

    # Sesiones conversacionales multi-turno: ventana deslizante y tiempo de vida por inactividad
    SESSION_MAX_TURNS: int = Field(default=6, ge=1, le=50)
    SESSION_TTL_HOURS: float = Field(default=24, gt=0)

    # Aplicación
    APP_ENV: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "DEBUG"

    @property
    def provider(self) -> Provider:
        """El proveedor del modelo principal."""
        return provider_of(self.LLM_MODEL)

    @property
    def fallback_model(self) -> str | None:
        """El modelo de respaldo, si está activo: tiene su API key y no es el mismo que el principal."""
        model = self.LLM_FALLBACK_MODEL.strip()
        if model.lower() == NO_FALLBACK or model == self.LLM_MODEL:
            return None
        return model if self.has_credentials(provider_of(model)) else None

    def has_credentials(self, provider: Provider) -> bool:
        if self.USE_VERTEX_AI:
            return True  # Vertex usa las credenciales de Google Cloud, no una API key
        key = self.ANTHROPIC_API_KEY if provider == "anthropic" else self.GEMINI_API_KEY
        return key is not None and bool(key.get_secret_value().strip())

    @model_validator(mode="after")
    def check_models_and_keys(self) -> Self:
        """Exige la API key del modelo principal: mejor fallar al arrancar que en una petición."""
        provider = provider_of(self.LLM_MODEL)  # un modelo desconocido también falla aquí
        if self.LLM_FALLBACK_MODEL.strip().lower() != NO_FALLBACK:
            provider_of(self.LLM_FALLBACK_MODEL.strip())
        if self.USE_VERTEX_AI and not (self.GCP_PROJECT_ID and self.GCP_LOCATION):
            raise ValueError("Con USE_VERTEX_AI=true hacen falta GCP_PROJECT_ID y GCP_LOCATION.")
        if not self.has_credentials(provider):
            name = KEY_NAMES[provider]
            raise ValueError(
                f"Falta {name}, obligatoria con LLM_MODEL={self.LLM_MODEL}. "
                "Defínela en .env (ver .env.example)."
            )
        if self.APP_ENV == "production" and self.database_url is None:
            raise ValueError("En producción hace falta DATABASE_URL: en memoria, las estimaciones se pierden al apagar.")
        if self.RESPONSE_CACHE_TTL_HOURS > self.RETENTION_DAYS * 24:
            raise ValueError(
                "RESPONSE_CACHE_TTL_HOURS no puede pasar de RETENTION_DAYS: las respuestas guardadas "
                "pueden citar frases de la reunión y no deben durar más que la estimación."
            )
        return self

    @property
    def response_cache_ttl(self) -> timedelta:
        return timedelta(hours=self.RESPONSE_CACHE_TTL_HOURS)

    @property
    def session_ttl(self) -> timedelta:
        return timedelta(hours=self.SESSION_TTL_HOURS)

    @property
    def database_url(self) -> str | None:
        """La URL de PostgreSQL, o None para guardar en memoria."""
        if self.DATABASE_URL is None or not self.DATABASE_URL.get_secret_value().strip():
            return None
        return self.DATABASE_URL.get_secret_value().strip()


@lru_cache
def get_settings() -> Settings:
    """Carga la configuración una sola vez y la reutiliza en todas las peticiones."""
    return Settings()
