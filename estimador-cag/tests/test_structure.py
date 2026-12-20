"""La estructura del proyecto y la higiene de los secretos."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = [
    "pyproject.toml",
    "uv.lock",
    ".python-version",
    ".env.example",
    ".gitignore",
    "README.md",
    "app/__init__.py",
    "app/main.py",
    "app/config.py",
    "app/logging_config.py",
    "app/routers/__init__.py",
    "app/routers/estimations.py",
    "app/routers/sessions.py",
    "app/services/__init__.py",
    "app/services/llm_service.py",
    "app/services/llm_port.py",
    "app/services/tracing.py",
    "app/adapters/__init__.py",
    "app/adapters/pydantic_ai_llm.py",
    "app/adapters/postgres_repository.py",
    "app/adapters/memory_repository.py",
    "app/services/repository_port.py",
    "app/services/estimation_runs.py",
    "app/services/documents.py",
    "app/services/responses.py",
    "app/services/response_cache_port.py",
    "app/services/response_cache.py",
    "app/adapters/postgres_response_cache.py",
    "app/adapters/memory_response_cache.py",
    "app/schemas/stream.py",
    "app/schemas/context.py",
    "api_client.py",
    "streamlit_app.py",
    "docker-compose.yml",
    "docker/postgres-init/01-test-database.sql",
    "app/services/prompt_builder.py",
    "app/services/guardrails.py",
    "app/prompts/__init__.py",
    "app/prompts/loader.py",
    "app/prompts/estimation/v1/system.j2",
    "app/prompts/estimation/v1/user.j2",
    "app/prompts/estimation/v1/examples.j2",
    "app/prompts/estimation/v2/system.j2",
    "app/prompts/estimation/v2/user.j2",
    "app/prompts/estimation/v2/examples.j2",
    "app/prompts/inventory/v1/system.j2",
    "app/prompts/inventory/v1/user.j2",
    "app/prompts/missing_hours/v1/system.j2",
    "app/prompts/missing_hours/v1/user.j2",
    "app/prompts/metadata/v1/system.j2",
    "app/prompts/metadata/v1/user.j2",
    "app/context/__init__.py",
    "app/context/examples.py",
    "app/schemas/__init__.py",
    "app/schemas/estimation.py",
    "app/schemas/sessions.py",
    "app/services/sessions.py",
    "app/services/session_service.py",
    "app/services/attachments.py",
    "app/services/metadata_updater.py",
]

ENV_VARIABLES = [
    "LLM_MODEL", "LLM_FALLBACK_MODEL", "LLM_TIMEOUT_SECONDS", "ANTHROPIC_API_KEY", "GEMINI_API_KEY",
    "USE_VERTEX_AI", "GCP_PROJECT_ID", "GCP_LOCATION", "APP_ENV", "LOG_LEVEL",
    "DATABASE_URL", "RETENTION_DAYS", "TEST_DATABASE_URL", "RESPONSE_CACHE", "RESPONSE_CACHE_TTL_HOURS",
    "PII_GUARDRAIL_MODE", "SESSION_MAX_TURNS", "SESSION_TTL_HOURS", "ESTIMATOR_API_URL",
]


@pytest.mark.parametrize("path", REQUIRED)
def test_required_file_exists(path):
    assert (ROOT / path).is_file(), f"falta {path}"


def test_there_is_a_test_transcription():
    transcriptions = list((ROOT / "transcripciones").glob("*.txt"))
    assert transcriptions, "falta una transcripción de prueba en transcripciones/"
    assert all(len(path.read_text(encoding="utf-8")) > 500 for path in transcriptions)


def test_env_is_ignored_by_git():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in ignored and "!.env.example" in ignored


def test_env_example_lists_every_variable_without_values():
    values = {}
    for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    assert sorted(values) == sorted(ENV_VARIABLES)
    assert all(value == "" for value in values.values()), "el .env.example no debe llevar valores"


def test_no_api_key_in_the_code():
    pattern = re.compile(r"sk-(ant-)?[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}")  # Anthropic y Google
    for path in (ROOT / "app").rglob("*.py"):
        assert not pattern.search(path.read_text(encoding="utf-8")), f"posible clave en {path}"


ADAPTER = ROOT / "app" / "adapters" / "pydantic_ai_llm.py"
CLIENT = ROOT / "api_client.py"
INTERFACE = ROOT / "streamlit_app.py"
SDK_IMPORT = re.compile(r"^\s*(import|from)\s+(anthropic|google|pydantic_ai|httpx2)\b", re.MULTILINE)
LLM_SDK_IMPORT = re.compile(r"^\s*(import|from)\s+(anthropic|google|pydantic_ai)\b", re.MULTILINE)


def test_only_the_adapter_imports_the_sdks():
    """Detrás del puerto: si mañana cambia el proveedor o la librería, solo cambia el adaptador.
    El cliente de la interfaz usa httpx2 para hablar con nuestra API, nunca con un proveedor."""
    files = [*(ROOT / "app").rglob("*.py"), *(ROOT / "evals").rglob("*.py"), INTERFACE]
    offenders = [
        str(path.relative_to(ROOT)) for path in files
        if path != ADAPTER and SDK_IMPORT.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []
    assert SDK_IMPORT.search(ADAPTER.read_text(encoding="utf-8"))
    assert not LLM_SDK_IMPORT.search(CLIENT.read_text(encoding="utf-8"))


APP_IMPORT = re.compile(r"^\s*(?:import|from)\s+(app(?:\.\w+)*)", re.MULTILINE)


def test_the_interface_only_knows_the_contract_of_the_api():
    """Streamlit es un cliente de la API: de la aplicación solo importa los esquemas, que son el
    contrato. Ni servicios, ni adaptadores, ni la configuración con las claves."""
    for path in (INTERFACE, CLIENT):
        modules = APP_IMPORT.findall(path.read_text(encoding="utf-8"))
        assert modules, f"{path.name} debería leer las respuestas con los esquemas"
        assert all(module.startswith("app.schemas") for module in modules), f"{path.name}: {modules}"


POSTGRES_ADAPTERS = [
    ROOT / "app" / "adapters" / "postgres_repository.py",
    ROOT / "app" / "adapters" / "postgres_response_cache.py",
]
DATABASE_IMPORT = re.compile(r"^\s*(import|from)\s+(sqlalchemy|asyncpg)\b", re.MULTILINE)


def test_only_the_postgres_adapters_import_sqlalchemy():
    """Detrás de los puertos del repositorio y de la caché: los servicios no saben dónde se guarda nada."""
    files = [*(ROOT / "app").rglob("*.py"), *(ROOT / "evals").rglob("*.py"), ROOT / "streamlit_app.py"]
    offenders = [
        str(path.relative_to(ROOT)) for path in files
        if path not in POSTGRES_ADAPTERS and DATABASE_IMPORT.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []
    assert all(DATABASE_IMPORT.search(path.read_text(encoding="utf-8")) for path in POSTGRES_ADAPTERS)


def test_postgres_only_listens_on_this_machine():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert '"127.0.0.1:5432:5432"' in compose and '"5432:5432"' not in compose


def test_importing_the_app_does_not_need_an_api_key():
    """En un proceso aparte y sin variables: importar no carga la configuración."""
    code = "import app.main, app.services.llm_service; from app.config import get_settings; " \
           "assert get_settings.cache_info().currsize == 0"
    env = {"PATH": "", "PYTHONPATH": str(ROOT)}
    command = [sys.executable, "-c", code]
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
