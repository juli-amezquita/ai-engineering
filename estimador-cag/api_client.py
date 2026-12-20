"""El cliente HTTP de la API del estimador: lo único que la interfaz sabe del servidor.

La interfaz de Streamlit (streamlit_app.py) no importa ningún servicio: pide todo a la API con este
cliente y lee las respuestas con los esquemas de la API (app/schemas), que son el contrato. Así,
la API key, el modelo, la base de datos y los cálculos viven solo en el servidor, y la interfaz se
podría cambiar por otra sin tocarlo.

Las preguntas y la estimación usan los endpoints en streaming (app/schemas/stream.py): el cliente
lee los Server-Sent Events, pasa cada aviso de avance a `on_event` y devuelve el resultado. Un
evento `error`, o un código HTTP de error antes de abrir el stream, se convierte en `ApiError`, con
el código y el mensaje de la API.

La dirección de la API sale de `ESTIMATOR_API_URL`, en el entorno o en el `.env`; por defecto,
http://127.0.0.1:8000, donde arranca `uv run uvicorn app.main:app`.
"""

import os
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import TypeVar

import httpx2
from dotenv import dotenv_values
from pydantic import BaseModel

from app.schemas.context import ContextResponse
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    DetailLevel,
    EstimateResponse,
    EstimationDetail,
    EstimationOverview,
    HistoryResponse,
    OutputFormat,
    QuestionsResponse,
)
from app.schemas.health import HealthResponse
from app.schemas.sessions import (
    SessionCreateResponse,
    SessionDetailResponse,
    SessionEstimateResponse,
)
from app.schemas.stream import PROGRESS_EVENTS, ProgressEventOut, StreamErrorEvent

DEFAULT_URL = "http://127.0.0.1:8000"
ENV_FILE = Path(__file__).resolve().parent / ".env"
# Para abrir la conexión bastan 5 segundos. Mientras dura un stream, la API manda un ping cada 15
# segundos, así que 60 sin recibir nada ya es una conexión caída.
TIMEOUT = httpx2.Timeout(180, connect=5)

ProgressCallback = Callable[[ProgressEventOut], None]
R = TypeVar("R", bound=BaseModel)


class ApiError(RuntimeError):
    """La API respondió con un error, antes o durante el stream."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ApiUnavailableError(ApiError):
    """No se pudo hablar con la API: no está corriendo, o se cortó la conexión."""

    def __init__(self, detail: str):
        super().__init__(503, detail)


def api_url() -> str:
    """La dirección de la API: del entorno, del .env o la de siempre."""
    url = os.environ.get("ESTIMATOR_API_URL") or dotenv_values(ENV_FILE).get("ESTIMATOR_API_URL")
    return (url or DEFAULT_URL).strip().rstrip("/")


class EstimatorClient:
    """La API del estimador. `http` solo lo pasan los tests, con el TestClient de FastAPI."""

    def __init__(self, base_url: str | None = None, http: httpx2.Client | None = None):
        self.base_url = base_url or api_url()
        self.http = http or httpx2.Client(base_url=self.base_url, timeout=TIMEOUT)

    def health(self) -> HealthResponse:
        return HealthResponse.model_validate(self._get("/health"))

    def context(self) -> ContextResponse:
        return ContextResponse.model_validate(self._get("/api/v1/context"))

    def history(self, limit: int = 50) -> list[EstimationOverview]:
        return HistoryResponse.model_validate(self._get("/api/v1/estimates", limit=limit)).estimations

    def get(self, estimation_id: str) -> EstimationDetail:
        return EstimationDetail.model_validate(self._get(f"/api/v1/estimates/{estimation_id}"))

    def ask(
        self, transcription: str, name: str | None = None, on_event: ProgressCallback | None = None
    ) -> QuestionsResponse:
        """La revisión del alcance: guarda la estimación y devuelve lo que hay que preguntar."""
        body = {"transcription": transcription, "name": name}
        return self._stream("/api/v1/estimate/questions/stream", body, QuestionsResponse, on_event)

    def estimate(
        self,
        estimation_id: str,
        answers: Sequence[tuple[str, str]] = (),
        on_event: ProgressCallback | None = None,
        *,
        detail_level: DetailLevel = DetailLevel.MEDIUM,
        output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    ) -> EstimateResponse:
        """La estimación de una ya revisada, con las respuestas como (pregunta, respuesta) y las
        preferencias de salida."""
        body = {
            "estimation_id": estimation_id,
            "answers": [{"question": question, "answer": answer} for question, answer in answers],
            "detail_level": detail_level.value,
            "output_format": output_format.value,
        }
        return self._stream("/api/v1/estimate/stream", body, EstimateResponse, on_event)

    def retry(self, estimation_id: str) -> EstimateResponse:
        """Reintenta una que falló, desde donde falló. Sin streaming: no hay avance que mostrar."""
        response = self._send("POST", f"/api/v1/estimates/{estimation_id}/retry")
        return EstimateResponse.model_validate(response.json())

    def create_session(self) -> SessionCreateResponse:
        """Crea una sesión conversacional multi-turno vacía y devuelve su `session_id`."""
        response = self._send("POST", "/sessions")
        return SessionCreateResponse.model_validate(response.json())

    def get_session(self, session_id: str) -> SessionDetailResponse:
        """Devuelve la memoria (`project_metadata`) y el estado actual de la sesión."""
        return SessionDetailResponse.model_validate(self._get(f"/sessions/{session_id}"))

    def estimate_in_session(
        self,
        session_id: str,
        transcript: str,
        attachments: Sequence[tuple[str, bytes, str]] = (),
        *,
        detail_level: DetailLevel = DetailLevel.MEDIUM,
        output_format: OutputFormat = OutputFormat.PHASES_TABLE,
        prompt_version: str = DEFAULT_PROMPT_VERSION,
    ) -> SessionEstimateResponse:
        """Envía un turno (`multipart/form-data`) con transcripción y adjuntos opcionales."""
        data = {
            "transcript": transcript,
            "detail_level": detail_level.value,
            "output_format": output_format.value,
            "prompt_version": prompt_version,
        }
        files = [
            ("attachments", (filename, content, content_type))
            for filename, content, content_type in attachments
        ]
        response = self._send(
            "POST",
            f"/sessions/{session_id}/estimate",
            data=data,
            files=files or None,
        )
        return SessionEstimateResponse.model_validate(response.json())

    def _get(self, path: str, **params: object) -> dict:
        return self._send("GET", path, params=params or None).json()

    def _send(self, method: str, path: str, **kwargs) -> httpx2.Response:
        try:
            response = self.http.request(method, path, **kwargs)
        except httpx2.TransportError as error:
            raise ApiUnavailableError(self._unreachable(error)) from error
        if response.status_code >= 400:
            raise ApiError(response.status_code, _detail(response))
        return response

    def _stream(
        self, path: str, body: dict, result: type[R], on_event: ProgressCallback | None
    ) -> R:
        try:
            with self.http.stream("POST", path, json=body) as response:
                if response.status_code >= 400:
                    response.read()
                    raise ApiError(response.status_code, _detail(response))
                for name, data in read_events(response.iter_lines()):
                    if name == "result":
                        return result.model_validate_json(data)
                    if name == "error":
                        error = StreamErrorEvent.model_validate_json(data)
                        raise ApiError(error.status_code, error.detail)
                    if name in PROGRESS_EVENTS and on_event is not None:
                        on_event(PROGRESS_EVENTS[name].model_validate_json(data))
        except httpx2.TransportError as error:
            raise ApiUnavailableError(self._unreachable(error)) from error
        raise ApiUnavailableError(
            "La conexión con la API se cortó antes del resultado. Si la estimación ya había empezado, "
            "termina en el servidor y queda en el historial."
        )

    def _unreachable(self, error: Exception) -> str:
        return f"No se pudo hablar con la API en {self.base_url} ({type(error).__name__})."


def read_events(lines: Iterator[str]) -> Iterator[tuple[str, str]]:
    """Los eventos de un stream SSE, como (nombre, datos). Ignora los comentarios, como `: ping`."""
    name, data = "message", []
    for line in lines:
        if not line:
            if data:
                yield name, "\n".join(data)
            name, data = "message", []
        elif line.startswith(":"):
            continue
        else:
            field, _, value = line.partition(":")
            value = value.removeprefix(" ")
            if field == "event":
                name = value
            elif field == "data":
                data.append(value)
    if data:
        yield name, "\n".join(data)


def _detail(response: httpx2.Response) -> str:
    """El mensaje de un error de la API. El de un 422 de FastAPI es una lista: se toma el primero."""
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):  # no es JSON, o no es un objeto
        return f"La API respondió {response.status_code}"
    if isinstance(detail, list) and detail:
        first = detail[0]
        return str(first.get("msg", first)) if isinstance(first, dict) else str(first)
    return str(detail or f"La API respondió {response.status_code}")


_shared: EstimatorClient | None = None


def connect() -> EstimatorClient:
    """El cliente del proceso: Streamlit vuelve a correr el script con cada clic, y la conexión se
    reutiliza. Los tests lo sustituyen por uno que habla con la API en el mismo proceso."""
    global _shared
    if _shared is None:
        _shared = EstimatorClient()
    return _shared
