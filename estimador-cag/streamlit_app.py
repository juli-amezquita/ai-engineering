"""Interfaz guiada del estimador (sesión 3, niveles 1, 2 y 3, y paso 7 del plan del alcance).

Arranque, desde `estimador-cag/`: `uv run streamlit run streamlit_app.py`.

Es solo la capa de presentación, en dos pasos:
1. Se pega la transcripción y la interfaz pide la revisión del alcance
   (`estimation_service.review_scope`): el inventario y lo que hay que preguntar.
2. Si hay preguntas, se muestran en un formulario, con sus opciones como botones. La consultora
   responde las que sabe y estima, o estima sin responder (`estimation_service.estimate`). No
   escribe instrucciones para el modelo: Python convierte las respuestas en cambios de alcance.

Es lo que pidió el docente en la clase de la sesión 3: que la herramienta guíe al usuario, en lugar
de un chat en el que el usuario tiene que saber redactar. Usa el mismo servicio que la API, así que
el system prompt, el catálogo de horas, las estimaciones de referencia y los cálculos son los del
endpoint por construcción, y la API key se lee del `.env` con `config.py`, igual que en FastAPI.

Decisiones:
- Cada transcripción es una estimación independiente. El historial se ve en pantalla, pero no se
  reenvía al modelo.
- La transcripción se valida con `QuestionsRequest`, el mismo esquema del endpoint.
- El servicio es asíncrono y el script de Streamlit no: cada llamada corre con `asyncio.run`.
- Una sola ronda de preguntas. Sin respuestas, la estimación usa el inventario de la revisión y no
  hay otra llamada; con respuestas, el inventario se repite una vez con ellas.
- Nivel 2, streaming: el modelo responde en JSON y el informe lo escribe Python al final, así que
  lo que se ve escribiéndose es lo que el modelo escribe, leído aunque llegue incompleto
  (app/services/progress.py): los requisitos del inventario con su estado, y después el resumen
  y la propuesta de valor del plan. Un recuadro de estado dice en qué paso va, también mientras el
  modelo piensa sin escribir nada. Es el patrón de placeholder que se va completando.
- Nivel 3, contexto CAG: el panel lateral muestra, de solo lectura, los system prompts (el del
  inventario, el del plan y el corto que completa horas), las tres estimaciones de referencia tal
  como entran al prompt del plan y las métricas de cada llamada de la última estimación. Salen de
  las mismas funciones que usa el servicio, así que son los que se envían. La entrada cuenta
  también los tokens que se escriben o se leen de la caché del proveedor: si no, el inventario
  parecería tener 1,656 tokens de entrada cuando el system prompt solo ya tiene unos 7,900.
- Los errores se explican en el chat con el mismo criterio que los códigos HTTP del endpoint.
"""

import asyncio
import logging
import time

import streamlit as st
from pydantic import ValidationError

from app.config import get_settings
from app.logging_config import configure_logging
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.estimation import QuestionsRequest
from app.services.estimation_service import ScopeReview, estimate, review_scope
from app.services.formatting import number
from app.services.inventory_service import get_hours_prompt, get_inventory_prompt
from app.services.llm_service import (
    CallUsage,
    EstimationError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.plan_prompt import format_plan_example
from app.services.plan_service import get_plan_prompt
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.progress import (
    ProgressEvent,
    ProposalSoFar,
    RequirementsSoFar,
    StepDone,
    StepStarted,
    plural,
)
from app.services.scope_questions import (
    MEETING,
    OTHER,
    UNKNOWN,
    ScopeAnswer,
    ScopeQuestion,
)

logger = logging.getLogger("app.streamlit")

# Lo que dice el recuadro de estado mientras dura cada paso.
STEP_LABELS = {
    "inventario": "Leyendo el alcance de la reunión…",
    "horas_faltantes": "Completando las horas que faltan…",
    "horas": "Calculando las horas con el catálogo…",
    "plan": "Organizando las etapas y redactando la propuesta…",
    "precio": "Calculando el cronograma y el precio…",
}
# Los system prompts del panel lateral: título, qué llevan y la función que usa el servicio.
PROMPTS = (
    ("Inventario de alcance", "Las reglas y el catálogo de componentes, sin horas.", get_inventory_prompt),
    ("Plan", "El rol, las tres estimaciones de referencia y las reglas.", get_plan_prompt),
    ("Horas que faltan", "Solo se usa si el inventario deja un componente sin horas.", get_hours_prompt),
)
STATUS_LABELS = {
    "acordado": "acordado",
    "opcional": "opcional, por confirmar",
    "condicionado": "condicionado, por confirmar",
    "excluido": "excluido",
    "depende": "depende de una pregunta, por confirmar",
}


def error_message(error: Exception) -> str:
    """Traduce un fallo de la estimación a un mensaje para el chat. Lo inesperado se relanza."""
    if isinstance(error, NotASoftwareProjectError):
        return f"La transcripción no describe un proyecto de software: {error}"
    if isinstance(error, (EstimationError, InvalidDraftError)):
        return f"El modelo devolvió algo que no sirve como estimación. Inténtalo de nuevo. ({error})"
    if isinstance(error, ProviderAuthError):
        key = "GEMINI_API_KEY" if error.provider == "google" else "ANTHROPIC_API_KEY"
        return f"El proveedor rechazó la API key. Revisa {key} en el archivo .env."
    if isinstance(error, ProviderUnavailableError):
        return f"{error}. Inténtalo de nuevo en unos minutos."
    if isinstance(error, ProviderTimeoutError):
        return "El proveedor del LLM tardó demasiado en responder."
    if isinstance(error, ProviderRequestError):
        return f"{error}."
    raise error


class ProgressView:
    """Dibuja el avance dentro del recuadro de estado: los pasos, los requisitos y la propuesta.

    Cada zona es un placeholder (`st.empty`) que se vuelve a escribir con cada aviso, así que el
    texto se ve crecer a medida que el modelo lo escribe.
    """

    def __init__(self, status):
        self.status = status
        with status:
            self.steps_area = st.empty()
            self.requirements_area = st.empty()
            self.proposal_area = st.empty()
        self.steps: list[str] = []  # los pasos terminados, para el historial

    def __call__(self, event: ProgressEvent) -> None:
        if isinstance(event, StepStarted):
            # Sin `expanded`, Streamlit cierra el recuadro al cambiar el texto, y lo que se está
            # escribiendo quedaría escondido.
            self.status.update(label=STEP_LABELS[event.step], expanded=True)
        elif isinstance(event, StepDone):
            self.steps.append(event.summary)
            self.steps_area.markdown(markdown(steps_markdown(self.steps)))
        elif isinstance(event, RequirementsSoFar):
            self.requirements_area.markdown(markdown(requirements_markdown(event)))
        elif isinstance(event, ProposalSoFar):
            self.proposal_area.markdown(markdown(proposal_markdown(event)))


def steps_markdown(steps: list[str]) -> str:
    return "\n".join(f"- ✓ {step}" for step in steps)


def requirements_markdown(event: RequirementsSoFar) -> str:
    if not event.requirements:
        return ""
    lines = [
        f"- {requirement.description}"
        + (f" · *{STATUS_LABELS[requirement.status]}*" if requirement.status else "")
        for requirement in event.requirements
    ]
    return "**Requisitos que encontró el modelo**\n\n" + "\n".join(lines)


def proposal_markdown(event: ProposalSoFar) -> str:
    return "\n\n".join(f"**{title}**\n\n{text}" for title, text in event.sections)


def metrics_markdown(calls: tuple[CallUsage, ...]) -> str:
    """Las métricas de cada llamada de una estimación y el total, para el panel lateral.

    Van en una lista y no en una tabla, porque una tabla de cuatro columnas no cabe en el ancho del
    panel.
    """

    def line(name: str, total_input: int, output: int, milliseconds: float) -> str:
        return (
            f"- **{name}:** {number(total_input)} de entrada, {number(output)} de salida, "
            f"{milliseconds / 1000:.1f} s"
        )

    models = ", ".join(dict.fromkeys(call.model for call in calls))
    lines = [f"Modelo: `{models}`", "", "Tokens y tiempo de cada llamada:", ""]
    for call in calls:
        name = call.label or "Llamada"
        if call.retries:
            name += f" ({plural(call.retries, 'reintento', 'reintentos')})"
        if call.fallback_reason:
            name += f" (respondió el respaldo, {call.model})"
        lines.append(line(name, call.total_input_tokens, call.output_tokens, call.latency_ms))
    lines.append(line(
        "Total",
        sum(call.total_input_tokens for call in calls),
        sum(call.output_tokens for call in calls),
        sum(call.latency_ms for call in calls),
    ))
    written = sum(call.cache_creation_input_tokens for call in calls)
    read = sum(call.cache_read_input_tokens for call in calls)
    lines += [
        "",
        (
            f"La entrada incluye el system prompt: {number(written)} tokens se escribieron en la caché del "
            f"proveedor y {number(read)} se leyeron de ella. Leer de la caché cuesta una décima parte del "
            "precio normal en Claude y el 5 % en Gemini."
        ),
    ]
    costs = [call.estimated_cost_usd for call in calls]
    if None not in costs:
        lines += ["", f"Costo estimado: {sum(costs):.4f} USD."]
    return "\n".join(lines)


def show_metrics(area, calls: tuple[CallUsage, ...] | None) -> None:
    if calls:
        area.markdown(metrics_markdown(calls))
    else:
        area.caption("Todavía no hay estimaciones.")


def sidebar() -> object:
    """El panel lateral: el contexto CAG, de solo lectura, y un lugar para las métricas."""
    with st.sidebar:
        st.header("Contexto CAG")
        st.caption("Lo que recibe el modelo en cada estimación, de solo lectura.")
        st.subheader("System prompts")
        for title, description, prompt in PROMPTS:
            text = prompt()
            with st.expander(f"{title} · {number(len(text))} caracteres"):
                st.caption(description)
                st.code(text, language=None, wrap_lines=True, height=400)
        st.subheader("Estimaciones de referencia")
        st.caption(
            "El contexto estático del CAG: van dentro del system prompt del plan, tal como se ven "
            "aquí. El catálogo de componentes también es contexto estático y va, sin horas, en el "
            "system prompt del inventario."
        )
        for n, example in enumerate(ESTIMATION_EXAMPLES, start=1):
            with st.expander(f"{n}. {example.plan.project_name}"):
                st.code(format_plan_example(n, example), language=None, wrap_lines=True, height=400)
        st.subheader("Última estimación")
        area = st.empty()
    show_metrics(area, st.session_state.get("last_calls"))
    return area


def markdown(text: str) -> str:
    """Prepara un informe para `st.markdown(..., unsafe_allow_html=True)`.

    - En las tablas, los entregables de cada etapa van separados por `<br>`, y Streamlit solo lo
      convierte en salto de línea si se le permite HTML. Pero el texto del informe sale del modelo
      a partir de la transcripción, así que antes se escapa todo `<`: el único HTML que pasa es
      `<br>`. El `>` no se escapa porque abre las citas del informe, y sin `<` no hay etiqueta.
    - Streamlit lee `$...$` como LaTeX; un signo de dólar en un informe debe verse tal cual.
    """
    text = text.replace("<", "&lt;").replace("&lt;br>", "<br>")
    return text.replace("$", r"\$")


def run_review(transcription: str) -> None:
    """Valida la transcripción y pide la revisión del alcance, mostrando el avance."""
    try:
        request = QuestionsRequest(transcription=transcription)
    except ValidationError:
        st.error("La transcripción debe tener entre 50 y 200,000 caracteres.")
        return
    start = time.perf_counter()
    with st.status("Revisando el alcance de la reunión…", expanded=True) as status:
        view = ProgressView(status)
        try:
            review = asyncio.run(review_scope(request.transcription, on_event=view))
        except Exception as error:
            logger.warning("La revisión falló: %s", type(error).__name__)
            status.update(label="La revisión no se pudo completar", state="error", expanded=False)
            st.error(error_message(error))
            return
        seconds = round(time.perf_counter() - start)
        status.update(label=f"Alcance revisado en {seconds} segundos", state="complete", expanded=False)
    st.session_state.last_calls = review.inventory.calls
    st.session_state.round = st.session_state.get("round", 0) + 1
    st.session_state.pending = {
        "transcription": request.transcription,
        "review": review,
        "steps": view.steps,
        "seconds": seconds,
    }


def questions_intro(questions: tuple[ScopeQuestion, ...]) -> str:
    meeting = sum(1 for question in questions if question.kind == MEETING)
    data = len(questions) - meeting
    parts = []
    if meeting:
        parts.append(plural(meeting, "pregunta que la reunión dejó abierta", "preguntas que la reunión dejó abiertas"))
    if data:
        parts.append(plural(data, "dato que falta", "datos que faltan"))
    return (
        f"Antes de estimar: {' y '.join(parts)}. Responde lo que sepas. Lo que no respondas queda "
        "por confirmar en la propuesta."
    )


def answers_from_form(questions: tuple[ScopeQuestion, ...], round_: int) -> list[ScopeAnswer]:
    """Las respuestas elegidas. "Otra respuesta" usa lo que se escribió debajo."""
    answers = []
    for question in questions:
        choice = st.session_state.get(f"opcion-{round_}-{question.id}")
        if choice == OTHER:
            choice = st.session_state.get(f"otra-{round_}-{question.id}", "").strip() or None
        if choice and choice != UNKNOWN:
            answers.append(ScopeAnswer(question.question, choice))
    return answers


def questions_form(pending: dict) -> list[ScopeAnswer] | None:
    """El formulario de preguntas. Devuelve las respuestas al pulsar un botón; si no, None."""
    review: ScopeReview = pending["review"]
    round_ = st.session_state.round
    st.subheader("2. Antes de estimar")
    if not review.questions:
        st.success("La reunión responde todo lo que hace falta para estimar.")
        return [] if st.button("Estimar", type="primary") else None
    st.write(questions_intro(review.questions))
    with st.form(f"preguntas-{round_}"):
        for question in review.questions:
            st.radio(question.question, question.choices, index=None, key=f"opcion-{round_}-{question.id}")
            if question.not_estimated:
                st.caption("Sin respuesta, no se estima: " + "; ".join(question.not_estimated) + ".")
            st.text_input(
                "Si elegiste «Otra respuesta», escríbela aquí",
                key=f"otra-{round_}-{question.id}",
                max_chars=2_000,
            )
        with_answers = st.form_submit_button("Estimar con estas respuestas", type="primary")
        without = st.form_submit_button("Estimar sin responder")
    if with_answers:
        return answers_from_form(review.questions, round_)
    return [] if without else None


def run_estimate(pending: dict, answers: list[ScopeAnswer]) -> dict | None:
    """Pide la estimación a partir de la revisión y de las respuestas, mostrando el avance."""
    start = time.perf_counter()
    with st.status("Estimando. Tarda alrededor de un minuto…", expanded=True) as status:
        view = ProgressView(status)
        try:
            result = asyncio.run(
                estimate(pending["transcription"], on_event=view, review=pending["review"], answers=answers)
            )
        except Exception as error:
            logger.warning("La estimación falló: %s", type(error).__name__)
            status.update(label="La estimación no se pudo completar", state="error", expanded=False)
            st.error(error_message(error))
            return None
        seconds = round(time.perf_counter() - start)
        status.update(label=f"Estimación lista en {seconds} segundos", state="complete", expanded=False)
    st.session_state.last_calls = result.llm.calls
    return {
        "transcription": pending["transcription"],
        "answers": [(answer.question, answer.answer) for answer in answers],
        "internal_report": result.internal_report,
        "client_proposal": result.client_proposal,
        "steps": [*pending["steps"], *view.steps],
        "seconds": pending["seconds"] + seconds,
        "estimation_id": result.estimation_id,
    }


def show(estimation: dict) -> None:
    """Una estimación del historial: la transcripción, cómo se armó, las respuestas y los informes."""
    words = len(estimation["transcription"].split())
    with st.expander(f"Transcripción · {words:,} palabras"):
        st.text(estimation["transcription"])
    with st.expander(f"Cómo se armó · {estimation['seconds']} segundos"):
        st.markdown(markdown(steps_markdown(estimation["steps"])), unsafe_allow_html=True)
        if estimation.get("estimation_id"):
            st.caption(f"Identificador para buscarla en los logs: `{estimation['estimation_id']}`")
    if estimation["answers"]:
        with st.expander(f"Respuestas antes de estimar · {len(estimation['answers'])}"):
            lines = [f"- {question} **{answer}**" for question, answer in estimation["answers"]]
            st.markdown(markdown("\n".join(lines)), unsafe_allow_html=True)
    internal, proposal = st.tabs(["Informe interno (confidencial)", "Propuesta para el cliente"])
    with internal:
        st.markdown(markdown(estimation["internal_report"]), unsafe_allow_html=True)
    with proposal:
        st.markdown(markdown(estimation["client_proposal"]), unsafe_allow_html=True)


st.set_page_config(page_title="Estimador de software", layout="wide")
st.title("Estimador de proyectos de software")
st.caption(
    "Pega la transcripción de la reunión con el cliente. Antes de estimar, el estimador te pregunta "
    "lo que la reunión no dejó claro, con opciones. Recibes el informe interno, con costos y "
    "márgenes, y la propuesta para el cliente."
)

try:
    configure_logging(get_settings().LOG_LEVEL)  # si falta la API key, la interfaz no se abre, como el servidor
except ValidationError as error:
    st.error(error.errors()[0]["msg"].removeprefix("Value error, "))
    st.stop()

if "estimations" not in st.session_state:
    st.session_state.estimations = []

metrics_area = sidebar()

for number_, estimation in enumerate(st.session_state.estimations, start=1):
    st.subheader(f"Estimación {number_}")
    show(estimation)
    st.divider()

st.subheader("1. Transcripción")
with st.form("transcripcion", clear_on_submit=True):
    transcription = st.text_area("Pega aquí la transcripción de la reunión", max_chars=200_000, height=200)
    reviewed = st.form_submit_button("Revisar el alcance", type="primary")
if reviewed:
    st.session_state.pop("pending", None)
    run_review(transcription)
    show_metrics(metrics_area, st.session_state.get("last_calls"))

pending = st.session_state.get("pending")
if pending:
    answers = questions_form(pending)
    if answers is not None:
        estimation = run_estimate(pending, answers)
        if estimation is not None:
            st.session_state.estimations.append(estimation)
            del st.session_state.pending
            st.rerun()
