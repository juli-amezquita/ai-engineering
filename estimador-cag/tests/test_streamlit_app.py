"""La interfaz guiada (streamlit_app.py), probada con AppTest de Streamlit y sin llamar al modelo.

La interfaz habla con la API de verdad, en el mismo proceso: su cliente (api_client.py) usa el
TestClient de FastAPI, así que cada clic pasa por HTTP, por los endpoints en streaming y por el
historial en memoria. Lo único simulado son la revisión del alcance y el estimador, que mandan el
avance como lo mandarían los reales.
"""

import dataclasses
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

import api_client
from api_client import EstimatorClient
from app.context.checklist import CHECKLIST
from app.context.examples import ESTIMATION_EXAMPLES
from app.main import app
from app.routers.estimations import get_estimator, get_reviewer
from app.schemas.estimation import DetailLevel, OutputFormat
from app.services.estimation_service import ScopeReview, estimate_from_draft
from app.services.inventory_service import (
    InventoryResult,
    get_hours_prompt,
    get_inventory_prompt,
)
from app.services.llm_service import CallUsage, DraftResult, ProviderUnavailableError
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
    with_answers,
)

from .test_inventory import SAMPLE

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
    """La revisión y el estimador falsos que usa la API. Guardan con qué los llamaron."""

    def __init__(self, questions=(PILOT, CONTENTS_QUESTION)):
        self.questions = tuple(questions)
        self.reviewed: list[str] = []
        self.estimated: list[dict] = []
        self.report = None  # el informe interno; por defecto, uno con su número
        self.failures: list[Exception] = []  # errores para las próximas estimaciones, en orden

    async def review_scope(self, transcription, scope_changes=None, on_event=None):
        self.reviewed.append(transcription)
        for event in REVIEW_PROGRESS:
            on_event(event)
        return ScopeReview(InventoryResult(SAMPLE, CALLS[:1], scope_changes), self.questions, scope_changes)

    async def estimate(
        self,
        transcription,
        scope_changes=None,
        on_event=None,
        *,
        review=None,
        answers=(),
        detail_level=DetailLevel.MEDIUM,
        output_format=OutputFormat.PHASES_TABLE,
        **_,
    ):
        self.estimated.append({
            "transcription": transcription,
            "review": review,
            "answers": list(answers),
            "detail_level": detail_level,
            "output_format": output_format,
        })
        if self.failures:
            raise self.failures.pop(0)
        for event in PROGRESS if on_event is not None else ():  # el reintento no pide el avance
            on_event(event)
        n = len(self.estimated)
        changes = with_answers(scope_changes, answers)
        result = estimate_from_draft(
            DraftResult(ESTIMATION_EXAMPLES[1].draft, "anthropic", CALLS, changes),
            detail_level=detail_level,
            output_format=output_format,
        )
        return dataclasses.replace(
            result,
            internal_report=self.report or f"# Informe interno {n}\n\nPrecio: $263,044",
            client_proposal=f"# Propuesta {n}",
        )


@pytest.fixture
def services(monkeypatch):
    """La API en el mismo proceso, con los servicios falsos, y la interfaz conectada a ella."""
    fake = FakeServices()
    app.dependency_overrides[get_reviewer] = lambda: fake.review_scope
    app.dependency_overrides[get_estimator] = lambda: fake.estimate
    with TestClient(app) as http:
        monkeypatch.setattr(api_client, "connect", lambda: EstimatorClient("http://testserver", http=http))
        yield fake
    app.dependency_overrides.clear()


def start() -> AppTest:
    test = AppTest.from_file(APP, default_timeout=10)
    test.run()
    return test


def button(test: AppTest, label: str):
    return next(item for item in test.button if item.label == label)


def review(test: AppTest, text: str = TRANSCRIPTION, name: str = "") -> AppTest:
    test.text_input[0].input(name)
    test.text_area[0].input(text)
    button(test, "Revisar el alcance").click().run()
    return test


def markdowns(test: AppTest) -> list[str]:
    return [block.value for block in test.markdown]


def test_revisa_el_alcance_y_pregunta_con_opciones(services):
    test = review(start(), name="Canteras")

    assert not test.exception
    assert services.reviewed == [TRANSCRIPTION] and services.estimated == []
    assert test.status[0].label == "Alcance revisado en 38 segundos"
    assert any("1 pregunta que la reunión dejó abierta y 1 dato que falta" in text for text in markdowns(test))
    pilot, contents, detail_radio = test.radio
    assert pilot.label == PILOT.question and contents.label == CONTENTS.question
    assert pilot.options == ["En dos canteras", "En las nueve", OTHER, UNKNOWN]
    assert contents.options == [*CONTENTS.options, OTHER, UNKNOWN]
    assert pilot.value is None and contents.value is None  # nada elegido de antemano
    assert detail_radio.label == "Nivel de detalle" and detail_radio.value == DetailLevel.MEDIUM
    assert test.selectbox[1].label == "Formato de salida" and test.selectbox[1].value == OutputFormat.PHASES_TABLE
    captions = [caption.value for caption in test.caption]
    assert "Sin respuesta, no se estima: Piloto en dos canteras con formación a supervisores." in captions
    # quedó guardada en la API y abierta
    assert test.selectbox[0].value is not None
    assert test.selectbox[0].format_func(test.selectbox[0].value).startswith("Canteras · 20")
    assert "Canteras" in [header.value for header in test.subheader]
    assert any(caption.value.startswith("Falta estimar · ") for caption in test.caption)


def test_estima_con_las_respuestas(services):
    test = review(start())
    test.radio[0].set_value("En dos canteras")
    test.radio[1].set_value(OTHER)
    test.text_input[2].input("Los graba el cliente con un proveedor")
    button(test, "Estimar con estas respuestas").click().run()

    assert not test.exception
    (call,) = services.estimated
    assert call["review"].questions == (PILOT, CONTENTS_QUESTION)
    assert call["answers"] == [
        ScopeAnswer(PILOT.question, "En dos canteras"),
        ScopeAnswer(CONTENTS.question, "Los graba el cliente con un proveedor"),
    ]
    assert [tab.label for tab in test.tabs] == ["Informe interno (confidencial)", "Propuesta para el cliente"]
    texts = markdowns(test)
    assert "# Informe interno 1" + "\n\nPrecio: \\$263,044" in texts  # el $ no se lee como LaTeX
    assert "# Propuesta 1" in texts
    assert "Respuestas antes de estimar · 2" in [expander.label for expander in test.expander]
    assert test.text[0].value == TRANSCRIPTION
    assert len(test.radio) == 0  # el formulario de preguntas desaparece al estimar


def test_estimar_sin_responder_no_manda_respuestas(services):
    test = review(start())
    test.radio[1].set_value(UNKNOWN)  # «todavía no se sabe» no es una respuesta
    button(test, "Estimar sin responder").click().run()

    assert services.estimated[0]["answers"] == []
    assert not any(expander.label.startswith("Respuestas antes de estimar") for expander in test.expander)


def test_todavia_no_se_sabe_y_otra_respuesta_vacia_no_cuentan(services):
    test = review(start())
    test.radio[0].set_value(UNKNOWN)
    test.radio[1].set_value(OTHER)
    button(test, "Estimar con estas respuestas").click().run()

    assert services.estimated[0]["answers"] == []


def test_si_la_reunion_responde_todo_estima_sin_formulario(services):
    services.questions = ()
    test = review(start())

    assert "La reunión responde todo lo que hace falta para estimar." in [block.value for block in test.success]
    assert [radio.label for radio in test.radio] == ["Nivel de detalle"]
    test.radio[0].set_value(DetailLevel.SUMMARY)
    test.selectbox[1].set_value(OutputFormat.LINE_ITEMS)
    button(test, "Estimar").click().run()
    assert services.estimated[0]["answers"] == []
    assert services.estimated[0]["detail_level"] is DetailLevel.SUMMARY
    assert services.estimated[0]["output_format"] is OutputFormat.LINE_ITEMS
    assert "# Propuesta 1" in markdowns(test)


def test_envia_nivel_de_detalle_y_formato_de_salida(services):
    test = review(start())
    test.radio[2].set_value(DetailLevel.DETAILED)
    test.selectbox[1].set_value(OutputFormat.NARRATIVE)
    button(test, "Estimar sin responder").click().run()

    assert not test.exception
    (call,) = services.estimated
    assert call["detail_level"] is DetailLevel.DETAILED
    assert call["output_format"] is OutputFormat.NARRATIVE
    captions = [caption.value for caption in test.caption]
    assert any("Prompt `v1` · detalle: Detallado · formato: Narrativo" in text for text in captions)


def test_solo_deja_pasar_el_html_de_los_saltos_de_linea(services):
    """Los entregables de una etapa se separan con <br>; cualquier otro HTML se ve como texto."""
    services.report = (
        "> Confidencial\n\n"
        "| Etapa | Entregables |\n|---|---|\n"
        "| 1. Descubrimiento | Mapa del proceso<br>Revisión con EHS |\n"
        "| 2. Piloto | <script>alert(1)</script><img src=x onerror=alert(2)><br onclick=alert(3)> |"
    )
    test = review(start())
    button(test, "Estimar sin responder").click().run()

    (block,) = [block for block in test.markdown if "Etapa" in block.value]
    assert block.proto.allow_html
    assert block.value.startswith("> Confidencial")  # la cita del informe se mantiene
    assert "Mapa del proceso<br>Revisión con EHS" in block.value
    assert block.value.count("<") == 1  # solo el <br> de los entregables
    assert "&lt;script>" in block.value and "&lt;br onclick" in block.value


def test_el_historial_abre_cualquier_estimacion_guardada(services):
    test = review(start(), name="Primera")
    button(test, "Estimar sin responder").click().run()
    test = review(test, TRANSCRIPTION + " Y con un panel web.", name="Segunda")
    button(test, "Estimar sin responder").click().run()

    assert len(services.estimated) == 2
    assert "# Propuesta 2" in markdowns(test) and "# Propuesta 1" not in markdowns(test)
    history = test.selectbox[0]
    labels = [history.format_func(option) for option in history.options]
    assert [label.split(" · ")[0] for label in labels] == ["Segunda", "Primera"]

    history.set_value(history.options[1]).run()
    assert "# Propuesta 1" in markdowns(test) and "# Propuesta 2" not in markdowns(test)

    # otra sesión, como otra pestaña: el historial está en la API, no en la interfaz
    other = start()
    assert len(other.selectbox[0].options) == 2 and other.selectbox[0].value is None


def test_muestra_el_avance_mientras_el_modelo_escribe(services):
    test = review(start())

    # en la revisión, la zona de requisitos muestra la última versión de lo que el modelo escribió
    texts = markdowns(test)
    assert (
        "**Requisitos que encontró el modelo**\n\n"
        "- Registro de inspecciones con fotos y firma · *acordado*\n"
        "- Panel web para Seguridad · *opcional, por confirmar*"
    ) in texts
    assert not any(text.endswith("con fot") for text in texts)  # la versión a medias se reemplazó

    button(test, "Estimar sin responder").click().run()
    # los pasos de la revisión y de la estimación quedan en un desplegable
    (expander,) = [expander for expander in test.expander if expander.label.startswith("Cómo se armó")]
    assert expander.label == "Cómo se armó · 87 segundos con el modelo"
    steps = next(block.value for block in expander.markdown)
    for summary in ("2 requisitos: 1 se estima y 1 por confirmar", "612 horas base", "3 etapas en 17 semanas",
                    "precio de 98,400 USD"):
        assert summary in steps


def test_el_panel_lateral_muestra_el_contexto_cag(services):
    test = start()

    codes = [block.value for block in test.sidebar.code]
    assert codes == [
        get_inventory_prompt(),
        get_plan_prompt(),
        get_hours_prompt(),
        *(format_plan_example(n, example) for n, example in enumerate(ESTIMATION_EXAMPLES, start=1)),
    ]
    assert all(block.value in get_plan_prompt() for block in test.sidebar.code[3:])  # las referencias van en el prompt
    assert "Abre o haz una estimación para ver sus métricas." in [caption.value for caption in test.sidebar.caption]

    # después de la revisión, solo está la llamada del inventario
    test = review(test)
    metrics = next(block.value for block in test.sidebar.markdown if "de entrada" in block.value)
    assert "- **Inventario:** 9,594 de entrada, 9,013 de salida, 38.1 s" in metrics and "Plan" not in metrics

    button(test, "Estimar sin responder").click().run()
    metrics = next(block.value for block in test.sidebar.markdown if "de entrada" in block.value)
    # la entrada suma la caché: el inventario tiene 1,656 tokens nuevos y 7,938 de su system prompt
    assert "- **Inventario:** 9,594 de entrada, 9,013 de salida, 38.1 s" in metrics
    assert "- **Plan:** 21,894 de entrada, 11,317 de salida, 48.5 s" in metrics
    assert "- **Total:** 31,488 de entrada, 20,330 de salida, 86.6 s" in metrics
    assert "26,414 tokens se escribieron en la caché" in metrics and "Costo estimado:" in metrics


def test_un_texto_corto_no_llega_a_la_api(services):
    test = review(start(), "hola")

    assert services.reviewed == []
    assert "entre 50 y 200,000 caracteres" in test.error[0].value


def test_explica_que_la_transcripcion_no_es_un_proyecto(services):
    async def not_a_project(transcription, scope_changes=None, on_event=None):
        raise NotASoftwareProjectError("habla de un evento, no de software")

    app.dependency_overrides[get_reviewer] = lambda: not_a_project
    test = review(start())

    assert not test.exception
    assert test.error[0].value == "La transcripción no describe un proyecto de software: habla de un evento, no de software."
    assert test.status[0].label == "La revisión no se pudo completar"
    assert len(test.radio) == 0


def test_una_estimacion_que_fallo_se_reintenta(services):
    services.failures = [ProviderUnavailableError("Claude y Gemini saturados")]
    test = review(start())
    button(test, "Estimar sin responder").click().run()

    assert "El proveedor del LLM no está disponible" in test.error[0].value
    test.run()  # al volver a dibujar, la estimación guardada ya dice que falló
    assert test.error[0].value.startswith("La estimación falló:")
    button(test, "Reintentar desde donde falló").click().run()

    assert len(services.estimated) == 2
    assert "# Propuesta 2" in markdowns(test)


def test_sin_la_api_lo_dice_y_no_sigue(monkeypatch):
    monkeypatch.setattr(api_client, "connect", lambda: EstimatorClient("http://127.0.0.1:1"))
    test = start()

    assert "No encuentro la API del estimador en http://127.0.0.1:1" in test.error[0].value
    assert len(test.text_area) == 0


def test_sesion_multiturno_crea_sesion_actualiza_memoria_y_resetea(services, monkeypatch):
    from app.services import llm_service
    from tests.test_session_integration import RecordingFakeLLM

    fake_llm = RecordingFakeLLM()
    monkeypatch.setattr(llm_service, "get_llm", lambda: fake_llm)

    test = start()
    assert not test.exception
    first_session_id = test.session_state["session_id"]
    assert first_session_id
    assert any("Sin hechos establecidos todavía" in block.value for block in test.sidebar.markdown)

    # Enviar un turno en el formulario de sesión multi-turno (segundo text_area de la página)
    test.text_area[1].input(
        "Proyecto Atlas: app de formación MSHA para tablets. Somos un equipo de 4 personas con React."
    )
    button(test, "Enviar turno a la sesión").click().run()
    assert not test.exception

    sidebar_text = "\n".join(block.value for block in test.sidebar.markdown)
    assert "Proyecto Atlas" in sidebar_text
    assert "4 personas" in sidebar_text
    assert "React" in sidebar_text

    # Abrir también una estimación guardada para comprobar que "Nueva conversación" despeja la pantalla
    test = review(test, name="Canteras")
    assert test.session_state["shown"] is not None

    # Pulsar "Nueva conversación" crea una sesión limpia, borra informes en pantalla y despeja `shown`
    next(b for b in test.sidebar.button if b.label == "Nueva conversación").click().run()
    assert not test.exception
    second_session_id = test.session_state["session_id"]
    assert second_session_id != first_session_id
    assert test.session_state["shown"] is None
    assert test.session_state["session_last_response"] is None
    assert any("Sin hechos establecidos todavía" in block.value for block in test.sidebar.markdown)
    assert not any("Turno 1" in block.value for block in test.markdown)
