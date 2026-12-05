"""La interfaz guiada (streamlit_app.py), probada con AppTest de Streamlit y sin llamar al modelo.

La revisión del alcance y el estimador se sustituyen por unos falsos: aquí solo se prueba lo que
hace la interfaz con sus respuestas, no la estimación.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from app.context.checklist import CHECKLIST
from app.context.examples import ESTIMATION_EXAMPLES
from app.services import estimation_service
from app.services.estimation_service import ScopeReview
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
from app.services.scope_questions import (
    DATA,
    MEETING,
    OTHER,
    UNKNOWN,
    ScopeAnswer,
    ScopeQuestion,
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

# El avance que mandan los servicios falsos, como lo mandarían los reales mientras el modelo escribe:
# primero la revisión, que es el inventario, y después la estimación.
REVIEW_PROGRESS = [
    StepStarted("inventario"),
    RequirementsSoFar((Requirement("Registro de inspecciones con fot", None),)),
    RequirementsSoFar((
        Requirement("Registro de inspecciones con fotos y firma", "acordado"),
        Requirement("Panel web para Seguridad", "opcional"),
    )),
    StepDone("inventario", "2 requisitos: 1 se estima y 1 por confirmar"),
]
PILOT = ScopeQuestion(
    "pregunta-1", MEETING, "¿El piloto se hace en dos canteras o en las nueve?", ("En dos canteras", "En las nueve"),
    ("Piloto en dos canteras con formación a supervisores",),
)
CONTENTS = CHECKLIST["contenidos"]
CONTENTS_QUESTION = ScopeQuestion("contenidos", DATA, CONTENTS.question, CONTENTS.options)
PROGRESS = [
    StepDone("horas", "612 horas base"),
    StepStarted("plan"),
    ProposalSoFar((("Resumen del proyecto", "Una app para regis"),)),
    ProposalSoFar((("Resumen del proyecto", "Una app para registrar inspecciones en las canteras."),)),
    StepDone("plan", "3 etapas en 17 semanas, como las propuso el modelo"),
    StepStarted("precio"),
    StepDone("precio", "Cronograma de 17 semanas y precio de 98,400 USD"),
]


class FakeServices:
    """La revisión y el estimador falsos. Guardan con qué los llamaron."""

    def __init__(self, questions=(PILOT, CONTENTS_QUESTION)):
        self.questions = tuple(questions)
        self.reviewed: list[str] = []
        self.estimated: list[dict] = []

    async def review_scope(self, transcription, scope_changes=None, on_event=None):
        self.reviewed.append(transcription)
        for event in REVIEW_PROGRESS:
            on_event(event)
        return ScopeReview(SimpleNamespace(calls=CALLS[:1]), self.questions, scope_changes)

    async def estimate(self, transcription, scope_changes=None, on_event=None, *, review=None, answers=()):
        self.estimated.append({"transcription": transcription, "review": review, "answers": list(answers)})
        for event in PROGRESS:
            on_event(event)
        n = len(self.estimated)
        return SimpleNamespace(
            internal_report=f"# Informe interno {n}\n\nPrecio: $263,044",
            client_proposal=f"# Propuesta {n}",
            llm=LLM,
            estimation_id=f"estimacion-{n}",
        )


@pytest.fixture
def services(monkeypatch):
    fake = FakeServices()
    monkeypatch.setattr(estimation_service, "review_scope", fake.review_scope)
    monkeypatch.setattr(estimation_service, "estimate", fake.estimate)
    return fake


def start() -> AppTest:
    app = AppTest.from_file(APP, default_timeout=10)
    app.run()
    return app


def button(app: AppTest, label: str):
    return next(item for item in app.button if item.label == label)


def review(app: AppTest, text: str = TRANSCRIPTION) -> AppTest:
    app.text_area[0].input(text)
    button(app, "Revisar el alcance").click().run()
    return app


def test_revisa_el_alcance_y_pregunta_con_opciones(services):
    app = review(start())

    assert not app.exception
    assert services.reviewed == [TRANSCRIPTION] and services.estimated == []
    assert app.status[0].label.startswith("Alcance revisado en")
    texts = [block.value for block in app.markdown]
    assert any("1 pregunta que la reunión dejó abierta y 1 dato que falta" in text for text in texts)
    pilot, contents = app.radio
    assert pilot.label == PILOT.question and contents.label == CONTENTS.question
    assert pilot.options == ["En dos canteras", "En las nueve", OTHER, UNKNOWN]
    assert contents.options == [*CONTENTS.options, OTHER, UNKNOWN]
    assert pilot.value is None and contents.value is None  # nada elegido de antemano
    captions = [caption.value for caption in app.caption]
    assert "Sin respuesta, no se estima: Piloto en dos canteras con formación a supervisores." in captions


def test_estima_con_las_respuestas(services):
    app = review(start())
    app.radio[0].set_value("En dos canteras")
    app.radio[1].set_value(OTHER)
    app.text_input[1].input("Los graba el cliente con un proveedor")
    button(app, "Estimar con estas respuestas").click().run()

    assert not app.exception
    (call,) = services.estimated
    assert call["review"].questions == (PILOT, CONTENTS_QUESTION)
    assert call["answers"] == [
        ScopeAnswer(PILOT.question, "En dos canteras"),
        ScopeAnswer(CONTENTS.question, "Los graba el cliente con un proveedor"),
    ]
    assert [tab.label for tab in app.tabs] == ["Informe interno (confidencial)", "Propuesta para el cliente"]
    texts = [block.value for block in app.markdown]
    assert r"# Informe interno 1" + "\n\nPrecio: \\$263,044" in texts  # el $ no se lee como LaTeX
    assert "# Propuesta 1" in texts
    assert "Respuestas antes de estimar · 2" in [expander.label for expander in app.expander]
    assert app.text[0].value == TRANSCRIPTION
    assert len(app.radio) == 0  # el formulario de preguntas desaparece al estimar


def test_estimar_sin_responder_no_manda_respuestas(services):
    app = review(start())
    app.radio[1].set_value(UNKNOWN)  # «todavía no se sabe» no es una respuesta
    button(app, "Estimar sin responder").click().run()

    assert services.estimated[0]["answers"] == []
    assert not any(expander.label.startswith("Respuestas antes de estimar") for expander in app.expander)


def test_todavia_no_se_sabe_y_otra_respuesta_vacia_no_cuentan(services):
    app = review(start())
    app.radio[0].set_value(UNKNOWN)
    app.radio[1].set_value(OTHER)
    button(app, "Estimar con estas respuestas").click().run()

    assert services.estimated[0]["answers"] == []


def test_si_la_reunion_responde_todo_estima_sin_formulario(monkeypatch):
    fake = FakeServices(questions=())
    monkeypatch.setattr(estimation_service, "review_scope", fake.review_scope)
    monkeypatch.setattr(estimation_service, "estimate", fake.estimate)
    app = review(start())

    assert "La reunión responde todo lo que hace falta para estimar." in [block.value for block in app.success]
    assert len(app.radio) == 0
    button(app, "Estimar").click().run()
    assert fake.estimated[0]["answers"] == []
    assert "# Propuesta 1" in [block.value for block in app.markdown]


def test_solo_deja_pasar_el_html_de_los_saltos_de_linea(monkeypatch, services):
    """Los entregables de una etapa se separan con <br>; cualquier otro HTML se ve como texto."""
    report = (
        "> Confidencial\n\n"
        "| Etapa | Entregables |\n|---|---|\n"
        "| 1. Descubrimiento | Mapa del proceso<br>Revisión con EHS |\n"
        "| 2. Piloto | <script>alert(1)</script><img src=x onerror=alert(2)><br onclick=alert(3)> |"
    )

    async def with_html(transcription, scope_changes=None, on_event=None, *, review=None, answers=()):
        return SimpleNamespace(internal_report=report, client_proposal=report, llm=LLM, estimation_id="estimacion-html")

    monkeypatch.setattr(estimation_service, "estimate", with_html)
    app = review(start())
    button(app, "Estimar sin responder").click().run()

    blocks = [block for block in app.markdown if "Etapa" in block.value]
    assert len(blocks) == 2
    for block in blocks:
        assert block.proto.allow_html
        assert block.value.startswith("> Confidencial")  # la cita del informe se mantiene
        assert "Mapa del proceso<br>Revisión con EHS" in block.value
        assert block.value.count("<") == 1  # solo el <br> de los entregables
        assert "&lt;script>" in block.value and "&lt;br onclick" in block.value


def test_el_historial_sigue_en_pantalla_despues_de_varias_estimaciones(services):
    app = review(start())
    button(app, "Estimar sin responder").click().run()
    app = review(app, TRANSCRIPTION + " Y con un panel web.")
    button(app, "Estimar sin responder").click().run()

    assert len(services.estimated) == 2
    assert [header.value for header in app.subheader if header.value.startswith("Estimación")] == [
        "Estimación 1", "Estimación 2"
    ]
    texts = [block.value for block in app.markdown]
    assert "# Propuesta 1" in texts and "# Propuesta 2" in texts


def test_muestra_el_avance_mientras_el_modelo_escribe(services):
    app = review(start())

    # en la revisión, la zona de requisitos muestra la última versión de lo que el modelo escribió
    texts = [block.value for block in app.markdown]
    assert (
        "**Requisitos que encontró el modelo**\n\n"
        "- Registro de inspecciones con fotos y firma · *acordado*\n"
        "- Panel web para Seguridad · *opcional, por confirmar*"
    ) in texts
    assert not any(text.endswith("con fot") for text in texts)  # la versión a medias se reemplazó

    button(app, "Estimar sin responder").click().run()
    # en el historial, los pasos de la revisión y de la estimación quedan en un desplegable
    (expander,) = [expander for expander in app.expander if expander.label.startswith("Cómo se armó")]
    assert expander.label == "Cómo se armó · 0 segundos"
    steps = next(block.value for block in expander.markdown)
    for summary in ("2 requisitos: 1 se estima y 1 por confirmar", "612 horas base", "3 etapas en 17 semanas",
                    "precio de 98,400 USD"):
        assert summary in steps


def test_el_panel_lateral_muestra_el_contexto_cag(services):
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

    # después de la revisión, solo está la llamada del inventario
    app = review(app)
    metrics = next(block.value for block in app.sidebar.markdown if "de entrada" in block.value)
    assert "- **Inventario:** 9,594 de entrada, 9,013 de salida, 38.1 s" in metrics and "Plan" not in metrics

    button(app, "Estimar sin responder").click().run()
    metrics = next(block.value for block in app.sidebar.markdown if "de entrada" in block.value)
    # la entrada suma la caché: el inventario tiene 1,656 tokens nuevos y 7,938 de su system prompt
    assert "- **Inventario:** 9,594 de entrada, 9,013 de salida, 38.1 s" in metrics
    assert "- **Plan:** 21,894 de entrada, 11,317 de salida, 48.5 s" in metrics
    assert "- **Total:** 31,488 de entrada, 20,330 de salida, 86.6 s" in metrics
    assert "26,414 tokens se escribieron en la caché" in metrics and "Costo estimado:" in metrics


def test_un_texto_corto_no_llama_al_modelo(services):
    app = review(start(), "hola")

    assert services.reviewed == []
    assert "entre 50 y 200,000 caracteres" in app.error[0].value


def test_explica_que_la_transcripcion_no_es_un_proyecto(monkeypatch, services):
    async def not_a_project(transcription, scope_changes=None, on_event=None):
        raise NotASoftwareProjectError("habla de un evento, no de software")

    monkeypatch.setattr(estimation_service, "review_scope", not_a_project)
    app = review(start())

    assert not app.exception
    assert "no describe un proyecto de software" in app.error[0].value
    assert app.status[0].label == "La revisión no se pudo completar"
    assert len(app.radio) == 0


def test_sin_api_key_no_abre_la_interfaz(monkeypatch, services):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    app = start()

    assert "Falta ANTHROPIC_API_KEY" in app.error[0].value
    assert len(app.text_area) == 0
