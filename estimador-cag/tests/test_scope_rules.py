"""Las reglas de alcance: qué se estima, qué queda por confirmar y qué hay que revisar."""

from app.schemas.draft import Phase
from app.schemas.inventory import OpenQuestion
from app.services.catalog_hours import inventory_hours
from app.services.estimation_service import estimate_from_draft
from app.services.llm_service import CallUsage, DraftResult
from app.services.plan_service import assemble_draft
from app.services.pricing import WARNING
from app.services.progress import requirements_so_far
from app.services.scope_rules import (
    depends_on_question,
    doubtful,
    estimated,
    named_pending,
    pending,
    pending_points,
    scope_warnings,
)

from .test_inventory import inventory, requirement
from .test_plan import plan

PILOT = OpenQuestion(
    question="¿El piloto se hace en dos canteras o en las nueve?",
    options=["En dos canteras", "En las nueve"],
    evidence="lo vemos con Luis",
)


def described(component, description, status="acordado", depends_on=(), evidence="frase de la reunión"):
    return requirement(component, status=status, depends_on=depends_on).model_copy(
        update={"description": description, "evidence": evidence}
    )


SCOPE = inventory(
    [
        described("lecciones_y_cuestionarios", "Lecciones de seguridad con cuestionarios"),
        described("formacion_y_cambio", "Piloto de la incorporación con formación a supervisores", depends_on=[1]),
        described("notificaciones", "Aviso de vencimiento de los certificados", status="opcional"),
        described("paneles_y_reportes", "Panel de rotación por despachador", status="excluido"),
    ],
    questions=(PILOT,),
)


def test_what_depends_on_a_question_is_pending_even_if_agreed():
    assert [r.description for r in estimated(SCOPE)] == ["Lecciones de seguridad con cuestionarios"]
    assert [r.description for r in pending(SCOPE)] == [
        "Piloto de la incorporación con formación a supervisores",
        "Aviso de vencimiento de los certificados",
    ]
    assert [r.description for r in depends_on_question(SCOPE)] == [
        "Piloto de la incorporación con formación a supervisores"
    ]


def test_each_question_says_what_is_not_estimated_until_it_is_confirmed():
    assert pending_points(SCOPE) == [
        (
            "¿El piloto se hace en dos canteras o en las nueve? Opciones: en dos canteras; en las nueve. "
            "Hasta confirmarlo, no se estima: piloto de la incorporación con formación a supervisores."
        ),
        "Aviso de vencimiento de los certificados: se mencionó como deseable, sin decidirlo.",
    ]


def test_a_question_without_dependents_and_without_options():
    alone = OpenQuestion(question="Cuánto tiempo se guardan los documentos", options=[], evidence="el abogado")
    assert pending_points(inventory([], questions=(alone,))) == ["Cuánto tiempo se guardan los documentos."]


def test_doubtful_phrases_are_marked_but_keep_their_status():
    marked = inventory([
        described("lecciones_y_cuestionarios", "Lecciones", evidence="Eso lo vemos con Luis"),
        described("notificaciones", "Avisos", evidence="No sé todavía, PUEDE QUE sí"),
        described("encuestas", "Encuestas", evidence="Solo vemos dos preguntas"),  # «so-lo vemos» no cuenta
        described("cuentas_y_roles", "Cuentas", status="opcional", evidence="lo vemos"),  # no se estima
    ], questions=())
    assert [(r.description, phrase) for r, phrase in doubtful(marked)] == [
        ("Lecciones", "lo vemos"),
        ("Avisos", "no sé todavía"),
    ]
    assert [r.status for r in marked.requirements] == ["acordado", "acordado", "acordado", "opcional"]


def test_a_phase_named_after_something_pending_is_flagged():
    phases = [
        Phase(name="Descubrimiento y diseño", weeks=2, deliverables=["Prototipo de las lecciones"]),
        Phase(name="Piloto en dos canteras", weeks=3, deliverables=["Lecciones en producción"]),
    ]
    assert named_pending(SCOPE, phases) == ["la etapa 2, «Piloto en dos canteras» («piloto»)"]


def test_a_phase_name_only_counts_the_main_word_of_a_pending_point():
    # «supervisores» sale en el piloto por confirmar, pero no es lo que lo distingue: es «piloto»
    phases = [
        Phase(name="Formación de supervisores", weeks=2, deliverables=[]),
        Phase(name="Lanzamiento y acompañamiento", weeks=2, deliverables=[]),
    ]
    assert named_pending(SCOPE, phases) == []


def test_a_deliverable_needs_two_words_of_the_same_pending_point():
    phases = [
        Phase(name="Construcción", weeks=4, deliverables=[
            "Aviso a los supervisores",  # una sola palabra («aviso»): no basta
            "Avisos de vencimiento listos",  # dos del mismo punto
        ]),
    ]
    assert named_pending(SCOPE, phases) == [
        "un entregable de la etapa 1, «Avisos de vencimiento listos» («avisos», «vencimiento»)"
    ]


def test_words_of_what_is_estimated_do_not_count():
    # «lecciones» está en algo que se estima, aunque también la nombre un punto por confirmar
    lessons = inventory([
        described("lecciones_y_cuestionarios", "Lecciones de seguridad"),
        described("notificaciones", "Lecciones para contratistas", status="opcional"),
    ], questions=())
    assert named_pending(lessons, [Phase(name="Lecciones", weeks=2, deliverables=[])]) == []


def test_scope_warnings_are_one_per_rule():
    phases = [Phase(name="Piloto en dos canteras", weeks=3, deliverables=[])]
    clean = inventory([described("lecciones_y_cuestionarios", "Lecciones")], questions=())
    assert scope_warnings(clean, phases) == []
    doubtful_scope = SCOPE.model_copy(update={"requirements": [
        described("lecciones_y_cuestionarios", "Lecciones", evidence="si se puede, mejor"),
        *SCOPE.requirements[1:],
    ]})
    warnings = scope_warnings(doubtful_scope, phases)
    assert len(warnings) == 2
    assert warnings[0].startswith("El plan nombra algo que está por confirmar: la etapa 1, «Piloto en dos canteras»")
    assert warnings[1] == (
        "Un requisito estimado tiene una frase dudosa en la reunión, como «si se puede» (sección 2). "
        "Revisa que de verdad se haya acordado."
    )


def test_the_alerts_reach_the_summary_of_the_internal_report():
    doubtful_scope = inventory([
        described("cuentas_y_roles", "Cuentas", evidence="lo revisamos"),
        described("integracion_hris", "Leer los empleados del HRIS", depends_on=[1]),
        described("paneles_y_reportes", "Panel de rotación", evidence="un panel de rotación"),
    ], questions=(PILOT,))
    hours = inventory_hours(doubtful_scope)
    draft = assemble_draft(doubtful_scope, hours, plan((1, 1, 1), (2, 1, 3), (3, 1, 2), (4, 2, 2), (5, 2, 3)))
    llm = DraftResult(draft, "anthropic", (CallUsage("claude-haiku-5-5", 1, 0, 0, 1, 1),), inventory=doubtful_scope)
    result = estimate_from_draft(llm)
    warnings = [check.text for check in result.pricing.checks if check.status == WARNING]
    assert any("frase dudosa" in text for text in warnings)
    report = result.internal_report
    summary = report.split("## 2.")[0]
    assert "frase dudosa" in summary
    assert "**Requisitos estimados con una frase dudosa.**" in report
    assert "- ⚠️ Cuentas: «lo revisamos» (lo revisamos)." in report
    # la integración depende de una pregunta: no es una partida, y la propuesta la muestra por confirmar
    assert not any("HRIS" in task.name for task in draft.tasks)
    assert "Hasta confirmarlo, no se estima: leer los empleados del HRIS." in result.client_proposal


def test_while_streaming_what_depends_on_a_question_is_shown_apart():
    data = {"requirements": [
        {"description": "Lecciones", "status": "acordado", "depends_on": []},
        {"description": "Piloto", "status": "acordado", "depends_on": [1]},
    ]}
    assert [r.status for r in requirements_so_far(data).requirements] == ["acordado", "depende"]
