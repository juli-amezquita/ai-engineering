"""La interfaz de chat (streamlit_app.py), probada con AppTest de Streamlit y sin llamar al modelo.

El estimador se sustituye por uno falso: aquí solo se prueba lo que hace la interfaz con su
respuesta, no la estimación.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from app.context.examples import ESTIMATION_EXAMPLES
from app.services import estimation_service
from app.services.inventory_service import get_hours_prompt, get_inventory_prompt
from app.services.llm_service import CallUsage
from app.services.plan_prompt import format_plan_example
from app.services.plan_service import get_plan_prompt
from app.services.planning import NotASoftwareProjectError
from app.services.progress import (
    ProposalSoFar,
    Requirement,
    RequirementsSoFar,
    StepDone,
    StepStarted,
)

APP = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")
TRANSCRIPTION = (
    "Cliente: necesitamos una app móvil para que los supervisores registren las inspecciones de "
    "seguridad de las canteras, con fotos y firma, en unos cuatro meses."
)


# Las llamadas de una estimación real del 2026-11-29: el inventario escribe su system prompt en la
# caché y el plan, el suyo.
CALLS = (
    CallUsage("claude-haiku-5-5", 1_656, 7_938, 0, 9_013, 38_136, label="Inventario"),
    CallUsage("claude-haiku-5-5", 3_418, 18_476, 0, 11_317, 48_495, label="Plan"),
)
LLM = SimpleNamespace(calls=CALLS)

# El avance que manda el estimador falso, como lo mandaría el real mientras el modelo escribe.
PROGRESS = [
    StepStarted("inventario"),
    RequirementsSoFar((Requirement("Registro de inspecciones con fot", None),)),
    RequirementsSoFar((
        Requirement("Registro de inspecciones con fotos y firma", "acordado"),
        Requirement("Panel web para Seguridad", "opcional"),
    )),
    StepDone("inventario", "2 requisitos: 1 acordado y 1 por confirmar"),
    StepDone("horas", "612 horas base"),
    StepStarted("plan"),
    ProposalSoFar((("Resumen del proyecto", "Una app para regis"),)),
    ProposalSoFar((("Resumen del proyecto", "Una app para registrar inspecciones en las canteras."),)),
    StepDone("plan", "3 etapas en 17 semanas, como las propuso el modelo"),
    StepStarted("precio"),
    StepDone("precio", "Cronograma de 17 semanas y precio de 98,400 USD"),
]


@pytest.fixture
def calls(monkeypatch):
    """Sustituye el estimador por uno falso y guarda con qué transcripciones lo llamaron."""
    received = []

    async def fake_estimate(transcription, scope_changes=None, on_event=None):
        received.append(transcription)
        if on_event is not None:
            for event in PROGRESS:
                on_event(event)
        return SimpleNamespace(
            internal_report=f"# Informe interno {len(received)}\n\nPrecio: $263,044",
            client_proposal=f"# Propuesta {len(received)}",
            llm=LLM,
        )

    monkeypatch.setattr(estimation_service, "estimate", fake_estimate)
    return received


def start() -> AppTest:
    app = AppTest.from_file(APP, default_timeout=10)
    app.run()
    return app


def send(app: AppTest, text: str) -> AppTest:
    app.chat_input[0].set_value(text).run()
    return app


def test_muestra_la_transcripcion_y_los_dos_informes(calls):
    app = send(start(), TRANSCRIPTION)

    assert not app.exception
    assert calls == [TRANSCRIPTION]
    assert [message.name for message in app.chat_message] == ["user", "assistant"]
    assert [tab.label for tab in app.tabs] == [
        "Informe interno (confidencial)",
        "Propuesta para el cliente",
    ]
    texts = [block.value for block in app.markdown]
    assert r"# Informe interno 1" + "\n\nPrecio: \\$263,044" in texts  # el $ no se lee como LaTeX
    assert "# Propuesta 1" in texts
    assert app.text[0].value == TRANSCRIPTION


def test_solo_deja_pasar_el_html_de_los_saltos_de_linea(monkeypatch):
    """Los entregables de una etapa se separan con <br>; cualquier otro HTML se ve como texto."""
    report = (
        "> Confidencial\n\n"
        "| Etapa | Entregables |\n|---|---|\n"
        "| 1. Descubrimiento | Mapa del proceso<br>Revisión con EHS |\n"
        "| 2. Piloto | <script>alert(1)</script><img src=x onerror=alert(2)><br onclick=alert(3)> |"
    )

    async def with_html(transcription, scope_changes=None, on_event=None):
        return SimpleNamespace(internal_report=report, client_proposal=report, llm=LLM)

    monkeypatch.setattr(estimation_service, "estimate", with_html)
    app = send(start(), TRANSCRIPTION)

    blocks = [block for block in app.markdown if "Etapa" in block.value]
    assert len(blocks) == 2
    for block in blocks:
        assert block.proto.allow_html
        assert block.value.startswith("> Confidencial")  # la cita del informe se mantiene
        assert "Mapa del proceso<br>Revisión con EHS" in block.value
        assert block.value.count("<") == 1  # solo el <br> de los entregables
        assert "&lt;script>" in block.value and "&lt;br onclick" in block.value


def test_el_historial_sigue_en_pantalla_despues_de_varias_estimaciones(calls):
    app = send(send(start(), TRANSCRIPTION), TRANSCRIPTION + " Y con un panel web.")

    assert len(calls) == 2
    assert [message.name for message in app.chat_message] == ["user", "assistant"] * 2
    texts = [block.value for block in app.markdown]
    assert "# Propuesta 1" in texts and "# Propuesta 2" in texts


def test_muestra_el_avance_mientras_el_modelo_escribe(calls):
    app = send(start(), TRANSCRIPTION)

    assert not app.exception
    status = app.status[0]
    assert status.label.startswith("Estimación lista en") and status.label.endswith("segundos")
    texts = [block.value for block in app.markdown]
    steps = next(text for text in texts if text.startswith("- ✓ "))
    for summary in ("2 requisitos: 1 acordado y 1 por confirmar", "612 horas base", "3 etapas en 17 semanas",
                    "precio de 98,400 USD"):
        assert summary in steps
    # cada zona muestra la última versión de lo que el modelo escribió
    assert (
        "**Requisitos que encontró el modelo**\n\n"
        "- Registro de inspecciones con fotos y firma · *acordado*\n"
        "- Panel web para Seguridad · *opcional, por confirmar*"
    ) in texts
    assert "**Resumen del proyecto**\n\nUna app para registrar inspecciones en las canteras." in texts
    assert not any(text.endswith("con fot") for text in texts)  # la versión a medias se reemplazó

    # en el historial, los pasos quedan en un desplegable cerrado
    app = send(app, TRANSCRIPTION + " Y con un panel web.")
    assert [expander.label for expander in app.expander if expander.label.startswith("Cómo se armó")] == [
        "Cómo se armó · 0 segundos"
    ]


def test_el_panel_lateral_muestra_el_contexto_cag(calls):
    app = start()

    codes = [block.value for block in app.sidebar.code]
    assert codes == [
        get_inventory_prompt(),
        get_plan_prompt(),
        get_hours_prompt(),
        *(format_plan_example(n, example) for n, example in enumerate(ESTIMATION_EXAMPLES, start=1)),
    ]
    assert all(block.value in get_plan_prompt() for block in app.sidebar.code[3:])  # las referencias van en el prompt
    assert "Todavía no hay estimaciones." in [caption.value for caption in app.sidebar.caption]

    app = send(app, TRANSCRIPTION)
    metrics = next(block.value for block in app.sidebar.markdown if "de entrada" in block.value)
    # la entrada suma la caché: el inventario tiene 1,656 tokens nuevos y 7,938 de su system prompt
    assert "- **Inventario:** 9,594 de entrada, 9,013 de salida, 38.1 s" in metrics
    assert "- **Plan:** 21,894 de entrada, 11,317 de salida, 48.5 s" in metrics
    assert "- **Total:** 31,488 de entrada, 20,330 de salida, 86.6 s" in metrics
    assert "26,414 tokens se escribieron en la caché" in metrics and "Costo estimado:" in metrics

    # las métricas siguen ahí al escribir otro mensaje, aunque sea uno que no llega al modelo
    app = send(app, "hola")
    assert any("- **Inventario:** 9,594 de entrada" in block.value for block in app.sidebar.markdown)


def test_un_texto_corto_no_llama_al_modelo(calls):
    app = send(start(), "hola")

    assert calls == []
    assert "entre 50 y 200,000 caracteres" in app.error[0].value


def test_explica_que_la_transcripcion_no_es_un_proyecto(monkeypatch):
    async def not_a_project(transcription, scope_changes=None, on_event=None):
        raise NotASoftwareProjectError("habla de un evento, no de software")

    monkeypatch.setattr(estimation_service, "estimate", not_a_project)
    app = send(start(), TRANSCRIPTION)

    assert not app.exception
    assert "no describe un proyecto de software" in app.error[0].value
    assert app.status[0].label == "La estimación no se pudo completar"


def test_sin_api_key_no_abre_el_chat(monkeypatch, calls):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    app = start()

    assert "Falta ANTHROPIC_API_KEY" in app.error[0].value
    assert len(app.chat_input) == 0
