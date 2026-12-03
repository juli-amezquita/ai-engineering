"""Interfaz de chat del estimador (sesión 3, niveles 1, 2 y 3).

Arranque, desde `estimador-cag/`: `uv run streamlit run streamlit_app.py`.

Es solo la capa de presentación. Se pega la transcripción, la interfaz llama al mismo servicio que
usa el endpoint (`estimation_service.estimate`) y muestra los dos informes. Por eso el system
prompt, el catálogo de horas, las estimaciones de referencia y los cálculos son los del endpoint
por construcción, y la API key se lee del `.env` con `config.py`, igual que en FastAPI.

Decisiones:
- Cada mensaje es una transcripción nueva y una estimación independiente. El historial se ve en
  pantalla, pero no se reenvía al modelo: el estimador es single-turn.
- La transcripción se valida con `EstimateRequest`, el mismo esquema del endpoint.
- El servicio es asíncrono y el script de Streamlit no: cada estimación corre con `asyncio.run`.
- Una estimación tarda alrededor de un minuto. Mientras tanto, la caja de texto se desactiva
  para que un segundo mensaje no interrumpa la llamada en curso.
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

import anthropic
import streamlit as st
from pydantic import ValidationError

from app.config import get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.estimation import EstimateRequest
from app.services.estimation_service import estimate
from app.services.formatting import number
from app.services.inventory_service import get_hours_prompt, get_inventory_prompt
from app.services.llm_service import CallUsage, EstimationError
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

logger = logging.getLogger("app.streamlit")

SATURATED = (
    anthropic.RateLimitError,
    anthropic.OverloadedError,
    anthropic.ServiceUnavailableError,
)
REJECTED_KEY = (anthropic.AuthenticationError, anthropic.PermissionDeniedError)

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
    if isinstance(error, NotImplementedError):
        return str(error)
    if isinstance(error, REJECTED_KEY):
        return "El proveedor rechazó la API key. Revisa ANTHROPIC_API_KEY en el archivo .env."
    if isinstance(error, SATURATED):
        return "El proveedor del LLM está saturado. Inténtalo de nuevo en unos minutos."
    if isinstance(error, anthropic.APITimeoutError):  # antes que APIConnectionError, su clase madre
        return "El proveedor del LLM tardó demasiado en responder."
    if isinstance(error, anthropic.APIConnectionError):
        return "No se pudo conectar con el proveedor del LLM."
    if isinstance(error, anthropic.APIStatusError):
        return f"El proveedor del LLM respondió con un error ({error.status_code})."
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

    models = ", ".join(sorted({call.model for call in calls}))
    lines = [f"Modelo: `{models}`", "", "Tokens y tiempo de cada llamada:", ""]
    for call in calls:
        name = call.label or "Llamada"
        if call.retries:
            name += f" ({plural(call.retries, 'reintento', 'reintentos')})"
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
            "precio normal."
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


def estimate_reply(transcription: str) -> dict:
    """Valida la transcripción, pide la estimación mostrando el avance y devuelve la respuesta."""
    try:
        request = EstimateRequest(transcription=transcription)
    except ValidationError:
        return {"kind": "error", "text": "La transcripción debe tener entre 50 y 200,000 caracteres."}
    start = time.perf_counter()
    with st.status("Estimando. Tarda alrededor de un minuto…", expanded=True) as status:
        view = ProgressView(status)
        try:
            result = asyncio.run(estimate(request.transcription, on_event=view))
        except Exception as error:
            logger.warning("La estimación falló: %s", type(error).__name__)
            status.update(label="La estimación no se pudo completar", state="error", expanded=False)
            return {"kind": "error", "text": error_message(error)}
        seconds = round(time.perf_counter() - start)
        status.update(label=f"Estimación lista en {seconds} segundos", state="complete", expanded=False)
    st.session_state.last_calls = result.llm.calls
    return {
        "kind": "estimation",
        "internal_report": result.internal_report,
        "client_proposal": result.client_proposal,
        "steps": view.steps,
        "seconds": seconds,
    }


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


def show(message: dict, live: bool = False) -> None:
    """Dibuja un mensaje. En vivo, el recuadro de estado ya mostró los pasos; en el historial, van
    en un desplegable cerrado."""
    if message["kind"] == "transcription":
        words = len(message["text"].split())
        with st.expander(f"Transcripción · {words:,} palabras"):
            st.text(message["text"])
    elif message["kind"] == "error":
        st.error(message["text"])
    else:
        if message.get("steps") and not live:
            with st.expander(f"Cómo se armó · {message['seconds']} segundos"):
                st.markdown(markdown(steps_markdown(message["steps"])), unsafe_allow_html=True)
        internal, proposal = st.tabs(["Informe interno (confidencial)", "Propuesta para el cliente"])
        with internal:
            st.markdown(markdown(message["internal_report"]), unsafe_allow_html=True)
        with proposal:
            st.markdown(markdown(message["client_proposal"]), unsafe_allow_html=True)


st.set_page_config(page_title="Estimador de software", layout="wide")
st.title("Estimador de proyectos de software")
st.caption(
    "Pega la transcripción de la reunión con el cliente. Recibes el informe interno, "
    "con costos y márgenes, y la propuesta para el cliente."
)

try:
    get_settings()  # si falta la API key, la interfaz no se abre, como el servidor
except ValidationError as error:
    st.error(error.errors()[0]["msg"].removeprefix("Value error, "))
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

metrics_area = sidebar()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        show(message)

transcription = st.chat_input(
    "Pega aquí la transcripción de la reunión", max_chars=200_000, submit_mode="disable"
)
if transcription:
    question = {"role": "user", "kind": "transcription", "text": transcription}
    st.session_state.messages.append(question)
    with st.chat_message("user"):
        show(question)
    with st.chat_message("assistant"):
        answer = {"role": "assistant", **estimate_reply(transcription)}
        show(answer, live=True)
    st.session_state.messages.append(answer)
    show_metrics(metrics_area, st.session_state.get("last_calls"))
