"""Interfaz guiada del estimador: un cliente de la API (sesión 3 y bloque 5 del plan de capas).

Arranque, desde `estimador-cag/`, con la API corriendo en otra terminal:

    uv run uvicorn app.main:app
    uv run streamlit run streamlit_app.py

Es solo la capa de presentación. No importa ningún servicio: pide todo a la API con el cliente de
api_client.py y lee las respuestas con los esquemas de la API (app/schemas), que son el contrato.
La API key, el modelo, la base de datos y los cálculos viven en el servidor, así que la interfaz no
necesita el `.env` con las claves, y lo que estima queda en el historial de la API.

Funciona en dos pasos, como pidió el docente en la clase de la sesión 3, para guiar al usuario en
lugar de darle un chat en el que tiene que saber redactar:
1. Se pega la transcripción y la API hace la revisión del alcance: el inventario y lo que hay que
   preguntar. La estimación queda guardada como `revisada` y se abre.
2. Si hay preguntas, se muestran en un formulario, con sus opciones como botones. La consultora
   responde las que sabe y estima, o estima sin responder. Python convierte las respuestas en
   cambios de alcance en el servidor.

Decisiones:
- La pantalla muestra la estimación abierta, y lo que se ve depende de su estado: si está
  revisada, las preguntas; si está completa, los informes; si falló, el error y un botón para
  reintentar desde donde falló. El selector de estimaciones guardadas abre cualquiera del
  historial, también las de otra sesión o las que se hicieron con la API.
- La transcripción se valida con `QuestionsRequest`, el mismo esquema del endpoint, antes de
  mandarla: un texto corto no llega al servidor.
- Nivel 2, streaming: la interfaz usa los endpoints en streaming de la API y dibuja cada aviso
  mientras llega: los requisitos del inventario con su estado, y después el resumen y la propuesta
  de valor del plan. Un recuadro de estado dice en qué paso va, también mientras el modelo piensa
  sin escribir nada.
- Nivel 3, contexto CAG: el panel lateral muestra, de solo lectura, los system prompts y las tres
  estimaciones de referencia tal como entran al prompt del plan, que da `GET /api/v1/context`, y
  las métricas de cada llamada de la estimación abierta. La entrada cuenta también los tokens que
  se escriben o se leen de la caché del proveedor: si no, el inventario parecería tener 1,656
  tokens de entrada cuando su system prompt solo ya tiene unos 7,900.
- Los errores se explican con el código y el mensaje que da la API.
"""

import logging

import streamlit as st
from pydantic import ValidationError

import api_client
from api_client import ApiError, ApiUnavailableError, EstimatorClient
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    OTHER_OPTION,
    UNKNOWN_OPTION,
    CallOut,
    DetailLevel,
    EstimateResponse,
    EstimationDetail,
    EstimationOverview,
    OutputFormat,
    QuestionsRequest,
    QuestionsResponse,
    ScopeQuestionOut,
)
from app.schemas.sessions import (
    ProjectMetadata,
    SessionDetailResponse,
    SessionEstimateResponse,
)
from app.schemas.stream import (
    ProgressEventOut,
    ProposalEvent,
    RequirementsEvent,
    StepDoneEvent,
    StepStartedEvent,
)

logger = logging.getLogger("streamlit_app")

# Lo que dice el recuadro de estado mientras dura cada paso.
STEP_LABELS = {
    "inventario": "Leyendo el alcance de la reunión…",
    "horas_faltantes": "Completando las horas que faltan…",
    "horas": "Calculando las horas con el catálogo…",
    "plan": "Organizando las etapas y redactando la propuesta…",
    "precio": "Calculando el cronograma y el precio…",
}
# Los system prompts del panel lateral, por el nombre que les da la API: título y qué llevan.
PROMPTS = {
    "inventario": ("Inventario de alcance", "Las reglas y el catálogo de componentes, sin horas."),
    "plan": ("Plan", "El rol, las tres estimaciones de referencia y las reglas."),
    "horas": ("Horas que faltan", "Solo se usa si el inventario deja un componente sin horas."),
}
STATUS_LABELS = {
    "acordado": "acordado",
    "opcional": "opcional, por confirmar",
    "condicionado": "condicionado, por confirmar",
    "excluido": "excluido",
    "depende": "depende de una pregunta, por confirmar",
}
ESTIMATION_STATUS = {
    "revisada": "falta estimar",
    "estimando": "en curso",
    "completa": "completa",
    "fallida": "falló",
}
DETAIL_LEVEL_LABELS = {
    DetailLevel.SUMMARY: "Resumen",
    DetailLevel.MEDIUM: "Medio",
    DetailLevel.DETAILED: "Detallado",
}
OUTPUT_FORMAT_LABELS = {
    OutputFormat.PHASES_TABLE: "Tabla por fases",
    OutputFormat.LINE_ITEMS: "Desglose por partidas",
    OutputFormat.NARRATIVE: "Narrativo",
}


def number(value: int) -> str:
    return f"{value:,}"


def plural(count: int, singular: str, plural_form: str) -> str:
    return f"{count} {singular if count == 1 else plural_form}"


def error_message(error: ApiError) -> str:
    """Un error de la API, explicado para quien estima."""
    if isinstance(error, ApiUnavailableError):
        return f"{error.detail} Revisa que la API siga corriendo."
    if error.status_code == 500:
        return f"{error.detail}. Revisa las API keys en el .env del servidor."
    if error.status_code == 502 and not error.detail.startswith("El proveedor"):
        return f"El modelo devolvió algo que no sirve como estimación. Inténtalo de nuevo. ({error.detail})"
    return error.detail if error.detail.endswith(".") else f"{error.detail}."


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
        self.steps: list[str] = []  # los pasos terminados, para "Cómo se armó"

    def __call__(self, event: ProgressEventOut) -> None:
        if isinstance(event, StepStartedEvent):
            # Sin `expanded`, Streamlit cierra el recuadro al cambiar el texto, y lo que se está
            # escribiendo quedaría escondido.
            self.status.update(label=STEP_LABELS[event.step], expanded=True)
        elif isinstance(event, StepDoneEvent):
            self.steps.append(event.summary)
            self.steps_area.markdown(markdown(steps_markdown(self.steps)))
        elif isinstance(event, RequirementsEvent):
            self.requirements_area.markdown(markdown(requirements_markdown(event)))
        elif isinstance(event, ProposalEvent):
            self.proposal_area.markdown(markdown(proposal_markdown(event)))


def steps_markdown(steps: list[str]) -> str:
    return "\n".join(f"- ✓ {step}" for step in steps)


def requirements_markdown(event: RequirementsEvent) -> str:
    if not event.requirements:
        return ""
    lines = [
        f"- {requirement.description}"
        + (f" · *{STATUS_LABELS[requirement.status]}*" if requirement.status in STATUS_LABELS else "")
        for requirement in event.requirements
    ]
    return "**Requisitos que encontró el modelo**\n\n" + "\n".join(lines)


def proposal_markdown(event: ProposalEvent) -> str:
    return "\n\n".join(f"**{section.title}**\n\n{section.text}" for section in event.sections)


def total_input(call: CallOut) -> int:
    return call.input_tokens + call.cache_creation_input_tokens + call.cache_read_input_tokens


def metrics_markdown(calls: list[CallOut]) -> str:
    """Las métricas de cada llamada de una estimación y el total, para el panel lateral.

    Van en una lista y no en una tabla, porque una tabla de cuatro columnas no cabe en el ancho del
    panel.
    """

    def line(name: str, input_tokens: int, output: int, milliseconds: float) -> str:
        return (
            f"- **{name}:** {number(input_tokens)} de entrada, {number(output)} de salida, "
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
        if call.from_cache:
            name += " (de la caché de respuestas)"
        lines.append(line(name, total_input(call), call.output_tokens, call.latency_ms))
    lines.append(line(
        "Total",
        sum(total_input(call) for call in calls),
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


def show_metrics(area, calls: list[CallOut] | None) -> None:
    if calls:
        area.markdown(metrics_markdown(calls))
    elif calls is None:
        area.caption("Abre o haz una estimación para ver sus métricas.")
    else:
        area.caption("Se guardó con una versión anterior de la API, sin el detalle de cada llamada.")


def ensure_session(client: EstimatorClient) -> SessionDetailResponse:
    """Crea una sesión conversacional al cargar la página si todavía no hay una en `session_state`."""
    session_id = st.session_state.get("session_id")
    if not session_id:
        created = client.create_session()
        session_id = created.session_id
        st.session_state.session_id = session_id
        st.session_state.session_last_response = None
    try:
        detail = client.get_session(session_id)
    except ApiError as error:
        if error.status_code not in (404, 410):
            raise
        created = client.create_session()
        st.session_state.session_id = created.session_id
        st.session_state.session_last_response = None
        detail = client.get_session(created.session_id)
    st.session_state.session_detail = detail
    return detail


def reset_session(client: EstimatorClient) -> SessionDetailResponse:
    """Política 3 (reset explícito): crea una nueva sesión limpia y despeja la vista actual."""
    created = client.create_session()
    st.session_state.session_id = created.session_id
    st.session_state.session_last_response = None
    # Cierra la estimación abierta en pantalla (sigue guardada en el historial) para partir limpio.
    st.session_state.pop("shown", None)
    detail = client.get_session(created.session_id)
    st.session_state.session_detail = detail
    return detail


def project_metadata_markdown(metadata: ProjectMetadata) -> str:
    """Formatea `project_metadata` para inspección visual en el panel lateral."""
    if not metadata.has_facts:
        return "_Sin hechos establecidos todavía. Envía el primer turno para poblar la memoria._"
    lines: list[str] = []
    if metadata.project_name:
        lines.append(f"- **Proyecto:** {metadata.project_name}")
    if metadata.assumed_team_size is not None:
        lines.append(f"- **Equipo asumido:** {metadata.assumed_team_size} personas")
    if metadata.mentioned_technologies:
        lines.append("- **Tecnologías:** " + ", ".join(metadata.mentioned_technologies))
    if metadata.agreed_scope:
        lines.append("- **Alcance acordado:** " + "; ".join(metadata.agreed_scope))
    if metadata.explicit_constraints:
        lines.append("- **Restricciones:** " + "; ".join(metadata.explicit_constraints))
    if metadata.rejected_options:
        lines.append("- **Opciones descartadas:** " + "; ".join(metadata.rejected_options))
    return "\n".join(lines)


def show_session_memory(area, detail: SessionDetailResponse) -> None:
    """Muestra la memoria destilada (`project_metadata`) separada del contador de ventana."""
    with area.container():
        st.caption(
            f"Sesión `{detail.session_id[:8]}…` · "
            f"{detail.turn_count} turnos totales · "
            f"ventana {detail.window_turns}/{detail.max_turns}"
        )
        st.markdown(markdown(project_metadata_markdown(detail.project_metadata)), unsafe_allow_html=True)


def sidebar(client: EstimatorClient):
    """El panel lateral: memoria de la sesión multi-turno, contexto CAG de solo lectura y métricas."""
    if "context" not in st.session_state:
        st.session_state.context = client.context()
    context = st.session_state.context
    with st.sidebar:
        st.header("Memoria de la sesión")
        st.caption(
            "Hechos destilados (`project_metadata`) separados del historial con ventana deslizante."
        )
        memory_area = st.empty()
        if st.button("Nueva conversación", key="new_conversation_btn", use_container_width=True):
            reset_session(client)
            st.rerun()
        st.divider()
        st.header("Contexto CAG")
        st.caption("Lo que recibe el modelo en cada estimación, de solo lectura.")
        st.subheader("System prompts")
        for prompt in context.prompts:
            title, description = PROMPTS[prompt.name]
            with st.expander(f"{title} · {number(len(prompt.text))} caracteres"):
                st.caption(f"{description} Versión `{prompt.version}`, huella `{prompt.fingerprint}`.")
                st.code(prompt.text, language=None, wrap_lines=True, height=400)
        st.subheader("Estimaciones de referencia")
        st.caption(
            "El contexto estático del CAG: van dentro del system prompt del plan, tal como se ven "
            "aquí. El catálogo de componentes también es contexto estático y va, sin horas, en el "
            "system prompt del inventario."
        )
        for n, example in enumerate(context.examples, start=1):
            with st.expander(f"{n}. {example.title}"):
                st.code(example.text, language=None, wrap_lines=True, height=400)
        st.subheader("Estimación abierta")
        metrics_area = st.empty()
        return metrics_area, memory_area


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


def remember_steps(estimation_id: str, steps: list[str]) -> None:
    """Los pasos de lo que se hizo en esta sesión, para "Cómo se armó"."""
    st.session_state.setdefault("steps", {}).setdefault(estimation_id, []).extend(steps)


def run_review(client: EstimatorClient, transcription: str, name: str) -> str | None:
    """Valida la transcripción y pide la revisión del alcance, mostrando el avance. Devuelve el
    identificador de la estimación guardada."""
    try:
        request = QuestionsRequest(transcription=transcription, name=name)
    except ValidationError:
        st.error("La transcripción debe tener entre 50 y 200,000 caracteres.")
        return None
    with st.status("Revisando el alcance de la reunión…", expanded=True) as status:
        view = ProgressView(status)
        try:
            questions = client.ask(request.transcription, request.name, on_event=view)
        except ApiError as error:
            logger.warning("La revisión falló: %s", error.status_code)
            status.update(label="La revisión no se pudo completar", state="error", expanded=False)
            st.error(error_message(error))
            return None
        seconds = round(questions.latency_ms / 1000)
        status.update(label=f"Alcance revisado en {seconds} segundos", state="complete", expanded=False)
    remember_steps(questions.estimation_id, view.steps)
    return questions.estimation_id


def questions_intro(questions: list[ScopeQuestionOut]) -> str:
    meeting = sum(1 for question in questions if question.kind == "reunion")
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


def answers_from_form(estimation_id: str, questions: list[ScopeQuestionOut]) -> list[tuple[str, str]]:
    """Las respuestas elegidas. "Otra respuesta" usa lo que se escribió debajo."""
    answers = []
    for question in questions:
        choice = st.session_state.get(f"opcion-{estimation_id}-{question.id}")
        if choice == OTHER_OPTION:
            choice = st.session_state.get(f"otra-{estimation_id}-{question.id}", "").strip() or None
        if choice and choice != UNKNOWN_OPTION:
            answers.append((question.question, choice))
    return answers


def output_preferences_inputs(estimation_id: str) -> tuple[DetailLevel, OutputFormat]:
    """Selectores tipados de nivel de detalle y formato de salida dentro del formulario."""
    detail_levels = list(DetailLevel)
    output_formats = list(OutputFormat)
    detail_level = st.radio(
        "Nivel de detalle",
        detail_levels,
        index=detail_levels.index(DetailLevel.MEDIUM),
        format_func=lambda level: DETAIL_LEVEL_LABELS[level],
        horizontal=True,
        key=f"detalle-{estimation_id}",
    )
    output_format = st.selectbox(
        "Formato de salida",
        output_formats,
        index=output_formats.index(OutputFormat.PHASES_TABLE),
        format_func=lambda fmt: OUTPUT_FORMAT_LABELS[fmt],
        key=f"formato-{estimation_id}",
    )
    return detail_level, output_format


def questions_form(
    review: QuestionsResponse,
) -> tuple[list[tuple[str, str]], DetailLevel, OutputFormat] | None:
    """El formulario del paso 2: preguntas (si hay) y preferencias tipadas de salida.
    Devuelve (respuestas, detail_level, output_format) al pulsar un botón; si no, None."""
    estimation_id = review.estimation_id
    st.subheader("2. Antes de estimar")
    if not review.questions:
        st.success("La reunión responde todo lo que hace falta para estimar.")
        with st.form(f"preguntas-{estimation_id}"):
            detail_level, output_format = output_preferences_inputs(estimation_id)
            submitted = st.form_submit_button("Estimar", type="primary")
        return ([], detail_level, output_format) if submitted else None
    st.write(questions_intro(review.questions))
    with st.form(f"preguntas-{estimation_id}"):
        for question in review.questions:
            st.radio(question.question, question.options, index=None, key=f"opcion-{estimation_id}-{question.id}")
            if question.not_estimated_until_answered:
                st.caption("Sin respuesta, no se estima: " + "; ".join(question.not_estimated_until_answered) + ".")
            st.text_input(
                f"Si elegiste «{OTHER_OPTION}», escríbela aquí",
                key=f"otra-{estimation_id}-{question.id}",
                max_chars=2_000,
            )
        st.divider()
        detail_level, output_format = output_preferences_inputs(estimation_id)
        with_answers = st.form_submit_button("Estimar con estas respuestas", type="primary")
        without = st.form_submit_button("Estimar sin responder")
    if with_answers:
        return answers_from_form(estimation_id, review.questions), detail_level, output_format
    return ([], detail_level, output_format) if without else None


def run_estimate(
    client: EstimatorClient,
    estimation_id: str,
    answers: list[tuple[str, str]],
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
) -> bool:
    """Pide la estimación con las respuestas y preferencias, mostrando el avance. Devuelve si terminó."""
    with st.status("Estimando. Tarda alrededor de un minuto…", expanded=True) as status:
        view = ProgressView(status)
        try:
            client.estimate(
                estimation_id,
                answers,
                on_event=view,
                detail_level=detail_level,
                output_format=output_format,
            )
        except ApiError as error:
            logger.warning("La estimación falló: %s", error.status_code)
            status.update(label="La estimación no se pudo completar", state="error", expanded=False)
            st.error(error_message(error))
            return False
        status.update(label="Estimación lista", state="complete", expanded=False)
    remember_steps(estimation_id, view.steps)
    return True


def run_retry(client: EstimatorClient, estimation_id: str) -> bool:
    with st.spinner("Reintentando desde donde falló…"):
        try:
            client.retry(estimation_id)
        except ApiError as error:
            st.error(error_message(error))
            return False
    return True


def overview_label(item: EstimationOverview) -> str:
    """El nombre y la fecha, sin el estado: Streamlit no vuelve a dibujar la etiqueta de la opción
    elegida si cambia, así que la de una estimación recién terminada seguiría diciendo «falta
    estimar». El estado se ve debajo, en la estimación abierta."""
    title = item.name or item.project_name or "Sin nombre"
    return f"{title} · {item.created_at:%Y-%m-%d %H:%M} UTC"


def choose_estimation(client: EstimatorClient) -> str | None:
    """El selector de estimaciones guardadas. Devuelve la que está abierta."""
    st.subheader("Estimaciones guardadas")
    saved = {item.estimation_id: item for item in client.history(50)}
    shown = st.session_state.get("shown")
    if not saved and shown is None:
        st.caption("Todavía no hay estimaciones guardadas.")
        return None
    options = list(saved)
    if shown is not None and shown not in saved:
        options.insert(0, shown)
    return st.selectbox(
        "Abre una estimación del historial",
        options,
        format_func=lambda estimation_id: overview_label(saved[estimation_id]) if estimation_id in saved else estimation_id,
        placeholder="Elige una estimación",
        key="shown",
        **({} if "shown" in st.session_state else {"index": None}),
    )


def show_estimation(client: EstimatorClient, detail: EstimationDetail) -> None:
    """La estimación abierta: lo que se ve depende de su estado."""
    st.subheader(detail.name or detail.project_name or "Estimación sin nombre")
    cost = f"{detail.cost_usd:.4f} USD" if detail.cost_usd is not None else "sin precio conocido"
    st.caption(
        f"{ESTIMATION_STATUS[detail.status].capitalize()} · costó {cost} · se borra el "
        f"{detail.expires_at:%Y-%m-%d} · `{detail.estimation_id}`"
    )
    words = len(detail.transcription.split())
    with st.expander(f"Transcripción · {words:,} palabras"):
        st.text(detail.transcription)

    if detail.status == "revisada":
        submission = questions_form(detail.questions)
        if submission is not None:
            answers, detail_level, output_format = submission
            if run_estimate(client, detail.estimation_id, answers, detail_level, output_format):
                st.rerun()
    elif detail.status == "estimando":
        st.info("Esta estimación está en curso. Actualiza en un momento para ver el resultado.")
        st.button("Actualizar")
    elif detail.status == "fallida":
        reason = detail.error.message if detail.error else "Error desconocido"
        st.error(f"La estimación falló: {reason}")
        if st.button("Reintentar desde donde falló") and run_retry(client, detail.estimation_id):
            st.rerun()
    elif detail.result is not None:
        show_result(detail, detail.result)


def show_result(detail: EstimationDetail, result: EstimateResponse) -> None:
    """Una estimación completa: cómo se armó, las respuestas y los dos informes."""
    with st.expander(f"Cómo se armó · {round(result.latency_ms / 1000)} segundos con el modelo"):
        steps = st.session_state.get("steps", {}).get(detail.estimation_id)
        if steps:
            st.markdown(markdown(steps_markdown(steps)), unsafe_allow_html=True)
        st.caption(
            f"Prompt `{result.prompt_version}` · detalle: {DETAIL_LEVEL_LABELS[result.detail_level]} · "
            f"formato: {OUTPUT_FORMAT_LABELS[result.output_format]} · "
            f"identificador en los logs: `{detail.estimation_id}`"
        )
    if detail.answers:
        with st.expander(f"Respuestas antes de estimar · {len(detail.answers)}"):
            lines = [f"- {answer.question} **{answer.answer}**" for answer in detail.answers]
            st.markdown(markdown("\n".join(lines)), unsafe_allow_html=True)
    internal, proposal = st.tabs(["Informe interno (confidencial)", "Propuesta para el cliente"])
    with internal:
        st.markdown(markdown(result.estimation), unsafe_allow_html=True)
    with proposal:
        st.markdown(markdown(result.client_proposal), unsafe_allow_html=True)


def open_estimation(client: EstimatorClient, estimation_id: str) -> EstimationDetail | None:
    try:
        return client.get(estimation_id)
    except ApiError as error:
        if error.status_code != 404:
            raise
        st.warning("Esa estimación ya no existe: se borró o pasó su fecha de borrado.")
        return None


st.set_page_config(page_title="Estimador de software", layout="wide")
st.title("Estimador de proyectos de software")
st.caption(
    "Pega la transcripción de la reunión con el cliente. Antes de estimar, el estimador te pregunta "
    "lo que la reunión no dejó claro, con opciones. Recibes el informe interno, con costos y "
    "márgenes, y la propuesta para el cliente. Todo queda guardado en el historial."
)

client = api_client.connect()
try:
    client.health()
except ApiError:
    st.error(
        f"No encuentro la API del estimador en {client.base_url}. Arráncala en otra terminal con "
        "`uv run uvicorn app.main:app` y vuelve a cargar esta página. Si corre en otra dirección, "
        "ponla en ESTIMATOR_API_URL."
    )
    st.stop()

def run_session_turn_ui(
    client: EstimatorClient,
    session_id: str,
    transcript: str,
    uploaded_files,
) -> SessionEstimateResponse | None:
    """Envía un turno con adjuntos opcionales a `POST /sessions/{session_id}/estimate`."""
    cleaned = (transcript or "").strip()
    if len(cleaned) < 10:
        st.error("Escribe al menos 10 caracteres en el mensaje o transcripción del turno.")
        return None
    attachments = [
        (file.name, file.getvalue(), file.type or "application/octet-stream")
        for file in (uploaded_files or ())
    ]
    with st.spinner("Estimando turno en la sesión y actualizando la memoria del proyecto…"):
        try:
            response = client.estimate_in_session(
                session_id,
                cleaned,
                attachments=attachments,
                prompt_version=DEFAULT_PROMPT_VERSION,
            )
        except ApiError as error:
            logger.warning("El turno de sesión falló: %s", error.status_code)
            st.error(error_message(error))
            return None
    st.session_state.session_last_response = response
    st.session_state.session_detail = client.get_session(session_id)
    return response


def show_multiturn_session(client: EstimatorClient, session_detail: SessionDetailResponse) -> SessionDetailResponse:
    """Sección de sesión conversacional multi-turno con carga múltiple de PDF/Word."""
    st.divider()
    with st.expander("Sesión conversacional multi-turno y adjuntos (PDF / Word)", expanded=True):
        st.caption(
            "Refina una estimación en varios turnos sin perder hechos del proyecto (`project_metadata`) "
            "y adjunta documentos PDF, Word (DOCX), TXT o Markdown."
        )
        with st.form(f"sesion-multiturno-{session_detail.session_id}", clear_on_submit=True):
            turn_text = st.text_area(
                "Mensaje o transcripción del turno",
                key=f"session_transcript_{session_detail.session_id}",
                max_chars=200_000,
                height=130,
                placeholder="Describe el proyecto o indica cambios: equipo, tecnologías, restricciones u opciones descartadas…",
            )
            uploaded = st.file_uploader(
                "Documentos adjuntos (PDF, DOCX, TXT, MD)",
                type=["pdf", "docx", "txt", "md"],
                accept_multiple_files=True,
                key=f"session_files_{session_detail.session_id}",
            )
            submitted = st.form_submit_button("Enviar turno a la sesión", type="primary")
        if submitted:
            run_session_turn_ui(client, session_detail.session_id, turn_text, uploaded)
            session_detail = st.session_state.session_detail

        if session_detail.recent_turns:
            st.caption(
                f"Turnos en ventana deslizante: {session_detail.window_turns}/{session_detail.max_turns} "
                f"(total acumulados: {session_detail.turn_count})"
            )
            for turn in session_detail.recent_turns:
                attached_names = ", ".join(doc.filename for doc in turn.attachments)
                suffix = f" · adjuntos: {attached_names}" if attached_names else ""
                st.markdown(
                    markdown(f"**Turno {turn.turn_number}**{suffix}\n\n- **Usuario:** {turn.user_summary}\n- **Estimador:** {turn.assistant_summary}"),
                    unsafe_allow_html=True,
                )

        last_response: SessionEstimateResponse | None = st.session_state.get("session_last_response")
        if last_response is not None and last_response.session_id == session_detail.session_id:
            with st.expander(f"Informe interno del turno {last_response.turn_number} (confidencial)"):
                st.markdown(markdown(last_response.result.estimation), unsafe_allow_html=True)
            with st.expander(f"Propuesta al cliente del turno {last_response.turn_number}"):
                st.markdown(markdown(last_response.result.client_proposal), unsafe_allow_html=True)
    return session_detail


metrics_area, memory_area = sidebar(client)
session_detail = ensure_session(client)

st.subheader("1. Transcripción")
with st.form("transcripcion", clear_on_submit=True):
    name = st.text_input("Nombre para el historial (opcional)", max_chars=200)
    transcription = st.text_area("Pega aquí la transcripción de la reunión", max_chars=200_000, height=200)
    reviewed = st.form_submit_button("Revisar el alcance", type="primary")
if reviewed:
    new_id = run_review(client, transcription, name)
    if new_id is not None:
        st.session_state.shown = new_id  # se abre la que se acaba de revisar

shown = choose_estimation(client)
detail = open_estimation(client, shown) if shown else None
calls = None
if detail is not None:
    calls = detail.result.calls if detail.result is not None else detail.questions.calls
show_metrics(metrics_area, calls)
if detail is not None:
    st.divider()
    show_estimation(client, detail)

session_detail = show_multiturn_session(client, session_detail)
show_session_memory(memory_area, session_detail)
