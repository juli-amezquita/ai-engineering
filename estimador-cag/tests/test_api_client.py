"""El cliente HTTP de la interfaz (api_client.py), con un servidor simulado por HTTP.

Que funcione contra la API de verdad lo prueban los tests de la interfaz (tests/test_streamlit_app.py)
y los de los endpoints en streaming (tests/test_stream.py).
"""

import json

import httpx2
import pytest

import api_client
from api_client import ApiError, ApiUnavailableError, EstimatorClient, read_events
from app.schemas.estimation import DetailLevel, OutputFormat

from .test_api import EXAMPLE_TRANSCRIPTION


def test_read_events_follows_the_sse_format():
    lines = [
        ": ping",  # un comentario: FastAPI lo manda cada 15 segundos sin eventos
        "event: step_started",
        'data: {"step": "inventario"}',
        "",
        "",
        "data: primera línea",
        "data: segunda línea",
        "",
        "event: result",
        "data:{}",  # el espacio después de los dos puntos es opcional
    ]
    assert list(read_events(iter(lines))) == [
        ("step_started", '{"step": "inventario"}'),
        ("message", "primera línea\nsegunda línea"),
        ("result", "{}"),  # el último evento cuenta aunque no termine en una línea vacía
    ]


def client_answering(handler) -> EstimatorClient:
    http = httpx2.Client(base_url="http://api.prueba", transport=httpx2.MockTransport(handler))
    return EstimatorClient("http://api.prueba", http=http)


def sse(*events: tuple[str, str]) -> httpx2.Response:
    body = "".join(f"event: {name}\ndata: {data}\n\n" for name, data in events)
    return httpx2.Response(200, headers={"content-type": "text/event-stream"}, text=body)


def test_an_error_event_becomes_an_api_error_with_its_code():
    received = []
    client = client_answering(lambda request: sse(
        ("step_started", '{"step": "inventario"}'),
        ("error", '{"status_code": 503, "detail": "El proveedor del LLM no está disponible"}'),
    ))
    with pytest.raises(ApiError) as raised:
        client.ask(EXAMPLE_TRANSCRIPTION, on_event=received.append)
    assert (raised.value.status_code, raised.value.detail) == (503, "El proveedor del LLM no está disponible")
    assert [event.step for event in received] == ["inventario"]


def test_an_http_error_before_the_stream_keeps_its_code_and_message():
    detail = "No existe la estimación 8a1c… Puede que se haya borrado."
    client = client_answering(lambda request: httpx2.Response(404, json={"detail": detail}))
    with pytest.raises(ApiError) as raised:
        client.estimate("8a1c0b52-3f7e-4c6b-9a0e-2f4d5b6c7d8e")
    assert (raised.value.status_code, raised.value.detail) == (404, detail)


def test_a_422_from_fastapi_shows_its_first_message():
    body = {"detail": [{"loc": ["body", "transcription"], "msg": "String should have at least 50 characters"}]}
    client = client_answering(lambda request: httpx2.Response(422, json=body))
    with pytest.raises(ApiError, match="at least 50 characters"):
        client.ask("hola")


def test_a_stream_cut_before_the_result_says_where_the_estimation_is():
    client = client_answering(lambda request: sse(("step_started", '{"step": "plan"}')))
    with pytest.raises(ApiUnavailableError, match="queda en el historial"):
        client.estimate("8a1c0b52-3f7e-4c6b-9a0e-2f4d5b6c7d8e")


def test_an_api_that_does_not_answer_is_unavailable():
    client = EstimatorClient("http://127.0.0.1:1")
    with pytest.raises(ApiUnavailableError, match=r"http://127\.0\.0\.1:1 \(ConnectError\)"):
        client.health()


def test_the_answers_go_as_question_and_answer():
    sent = []

    def handler(request):
        sent.append(json.loads(request.read()))
        return httpx2.Response(409, json={"detail": "La estimación está en curso."})

    with pytest.raises(ApiError):
        client_answering(handler).estimate("id", [("¿Piloto?", "En dos canteras")])
    assert sent == [
        {
            "estimation_id": "id",
            "answers": [{"question": "¿Piloto?", "answer": "En dos canteras"}],
            "detail_level": "medium",
            "output_format": "phases_table",
        }
    ]


def test_estimate_sends_selected_detail_level_and_output_format():
    sent = []

    def handler(request):
        sent.append(json.loads(request.read()))
        return httpx2.Response(409, json={"detail": "La estimación está en curso."})

    with pytest.raises(ApiError):
        client_answering(handler).estimate(
            "id",
            detail_level=DetailLevel.DETAILED,
            output_format=OutputFormat.NARRATIVE,
        )
    assert sent == [
        {
            "estimation_id": "id",
            "answers": [],
            "detail_level": "detailed",
            "output_format": "narrative",
        }
    ]


def test_the_api_address_comes_from_the_environment(monkeypatch, tmp_path):
    monkeypatch.setattr(api_client, "ENV_FILE", tmp_path / ".env")  # sin .env
    monkeypatch.delenv("ESTIMATOR_API_URL", raising=False)
    assert api_client.api_url() == "http://127.0.0.1:8000"
    (tmp_path / ".env").write_text("ESTIMATOR_API_URL=http://otra:9000/\n", encoding="utf-8")
    assert api_client.api_url() == "http://otra:9000"
    monkeypatch.setenv("ESTIMATOR_API_URL", "http://entorno:8001")
    assert api_client.api_url() == "http://entorno:8001"  # el entorno manda sobre el .env


def test_session_client_creates_and_submits_multipart_with_attachments():
    seen_requests: list[tuple[str, str, str]] = []

    def handler(request: httpx2.Request):
        seen_requests.append((request.method, request.url.path, request.headers.get("content-type", "")))
        if request.method == "POST" and request.url.path == "/sessions":
            return httpx2.Response(201, json={"session_id": "11111111-1111-4111-8111-111111111111"})
        if request.method == "POST" and request.url.path.endswith("/estimate"):
            body = request.read()
            assert b"Proyecto Atlas" in body
            assert b"anexo.pdf" in body
            return httpx2.Response(400, json={"detail": "validación de prueba"})
        return httpx2.Response(404, json={"detail": "no encontrado"})

    client = client_answering(handler)
    created = client.create_session()
    assert created.session_id == "11111111-1111-4111-8111-111111111111"

    with pytest.raises(ApiError) as raised:
        client.estimate_in_session(
            created.session_id,
            "Proyecto Atlas: estimación inicial",
            attachments=[("anexo.pdf", b"%PDF-1.4 fake", "application/pdf")],
        )
    assert raised.value.status_code == 400
    assert seen_requests[0][:2] == ("POST", "/sessions")
    assert seen_requests[1][:2] == ("POST", "/sessions/11111111-1111-4111-8111-111111111111/estimate")
    assert "multipart/form-data" in seen_requests[1][2]
