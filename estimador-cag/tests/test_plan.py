"""La estimación en dos llamadas: el prompt del plan, la unión con el inventario y la orquestación."""

import asyncio

import pytest

from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.draft import Phase
from app.schemas.plan import PlanDraft, WorkAssignment
from app.services.catalog_hours import inventory_hours
from app.services.estimation_service import estimate_from_draft
from app.services.llm_service import CallUsage, DraftResult
from app.services.plan_prompt import build_plan_message, format_plan_example, work_items
from app.services.plan_service import (
    assemble_draft,
    generate_draft_from_inventory,
    get_plan_prompt,
)
from app.services.planning import (
    InvalidDraftError,
    NotASoftwareProjectError,
    build_plan,
)

from .conftest import claude_schema, model_response, user_text
from .test_inventory import SAMPLE, inventory, requirement


def plan(*assignments: tuple[int, int, int], client_questions: tuple[str, ...] = ()) -> PlanDraft:
    example = ESTIMATION_EXAMPLES[1].draft
    return PlanDraft(
        project_name="Formación de seguridad en tablet",
        project_type="Web instalable en tablets",
        project_summary="Resumen interno.",
        value_proposition=example.value_proposition,
        phases=[
            Phase(name="Descubrimiento y diseño", weeks=3, deliverables=["Prototipo validado"]),
            Phase(name="Construcción", weeks=6, deliverables=["Aplicación en pruebas"]),
            Phase(name="Piloto y lanzamiento", weeks=2, deliverables=["Aplicación en producción"]),
        ],
        assignments=[WorkAssignment(item=i, first_phase=f, last_phase=l) for i, f, l in assignments],
        expenses=[],
        internal_risks=["El HRIS puede no tener la API que dice el cliente."],
        client_questions=list(client_questions),
    )


# Las partidas de SAMPLE: descubrimiento, configuración, diseño, cuentas, HRIS y encuestas.
PLAN = plan((1, 1, 1), (2, 1, 3), (3, 1, 2), (4, 2, 2), (5, 2, 3), (6, 2, 2))


def test_prompt_order_examples_and_no_money():
    prompt = get_plan_prompt()
    headings = [
        "<instructions>", "# Rol", "# Tarea", "# Qué devolver",
        "\n<reference_projects>\n", '<example index="1">', "## Partidas de trabajo", "</reference_projects>",
        "<rules>", "# Alcance", "# Reglas del cronograma", "# Restricciones",
        "<output_preferences>",
    ]
    positions = [prompt.index(heading) for heading in headings]
    assert positions == sorted(positions)
    assert '"assignments"' in prompt and '"tasks"' not in prompt
    for word in ["USD/h", "146.79", "366,797", "margen", "Latinoamérica", "Los Ángeles"]:
        assert word not in prompt, f"el prompt no debería contener {word!r}"


@pytest.mark.parametrize("example", ESTIMATION_EXAMPLES, ids=lambda e: e.draft.project_name[:30])
def test_examples_look_like_a_real_call(example):
    """Partidas con las horas del catálogo, sin la gestión ni el QA transversal, y el plan como respuesta."""
    block = format_plan_example(1, example)
    items = work_items(example.hours)
    assert f"{len(items)}. {items[-1].name}:" in block
    assert f"{len(items) + 1}. " not in block.split("## Respuesta")[0].split("## Partidas de trabajo")[1]
    assert "Gestión, liderazgo técnico, QA y lanzamiento" not in block
    assert example.plan.model_dump_json(indent=2) in block


def test_schema_has_no_hours():
    schema = claude_schema(PlanDraft)
    assert "assignments" in schema["properties"] and "tasks" not in schema["properties"]
    assert "hours" not in str(schema["$defs"]["WorkAssignment"])


def test_message_has_numbered_items_and_what_is_not_agreed():
    message = build_plan_message("Transcripción", SAMPLE, inventory_hours(SAMPLE), "Sin piloto.")
    assert message.startswith("<transcripcion>\nTranscripción\n</transcripcion>\n\n<inventario>")
    assert "1. Descubrimiento: 120 h" in message
    assert "6. Encuestas a empleados (S): Requisito de encuestas: 30 h (Full-stack 30)" in message
    assert "7." not in message  # la gestión y el QA no son partidas
    assert "el sistema reparte en todas las etapas «Gestión, liderazgo técnico, QA y lanzamiento»: 168 h" in message
    assert "- Requisito de lecciones_y_cuestionarios (opcional)" in message
    assert (
        "## Preguntas por confirmar: no se resuelven\n"
        "1. ¿Qué datos del HRIS se pueden leer? Opciones: Solo los empleados; También el historial de puestos."
    ) in message
    assert "Se asume" not in message
    assert "## Plazo\nEl cliente pidió el producto en 17 semanas («en unos cuatro meses»): las etapas suman 17 semanas." in message
    assert message.endswith("<cambios_de_alcance>\nSin piloto.\n</cambios_de_alcance>")


def test_message_says_what_depends_on_a_question():
    dependent = inventory([*SAMPLE.requirements, requirement("analitica_de_personas", depends_on=[1])])
    message = build_plan_message("Transcripción", dependent, inventory_hours(dependent))
    assert "- Requisito de analitica_de_personas (depende de la pregunta 1)" in message
    assert "analitica" not in message.split("## Requisitos sin acordar")[0]  # no es una partida


def test_plan_prompt_does_not_ask_for_assumptions():
    prompt = get_plan_prompt()
    assert "supuesto razonable" not in prompt and "la opción que el inventario asume" not in prompt
    assert "no lo supongas ni lo inventes" in prompt and "`client_questions`" in prompt
    assert "ni lo que ya responde la sección <cambios_de_alcance>" in prompt
    assert "solo dos cosas: las condiciones fijas de la consultora" in prompt
    assert '"client_questions": []' in prompt  # las referencias lo muestran vacío


def test_without_deadline_the_model_gives_the_weeks():
    without_deadline = SAMPLE.model_copy(update={"deadline": None})
    message = build_plan_message("Transcripción", without_deadline, inventory_hours(without_deadline))
    assert "La reunión no fija un plazo: da a cada etapa las semanas que necesite el equipo." in message
    assert "suman exactamente ese plazo" in get_plan_prompt()


def test_assemble_uses_the_catalog_hours():
    hours = inventory_hours(SAMPLE)
    draft = assemble_draft(SAMPLE, hours, PLAN)
    plan_ = build_plan(draft)
    assert sum(plan_.base_hours_by_role.values()) == hours.base_hours == 768
    assert len(draft.tasks) == 7
    overhead = draft.tasks[-1]
    assert overhead.name == "Gestión, liderazgo técnico, QA y lanzamiento"
    assert (overhead.first_phase, overhead.last_phase) == (1, 3)
    assert draft.open_scope_questions == [
        "¿Qué datos del HRIS se pueden leer? Opciones: solo los empleados; también el historial de puestos.",
        "Requisito de lecciones_y_cuestionarios: se mencionó como deseable, sin decidirlo.",
    ]
    assert draft.value_proposition == PLAN.value_proposition


def test_the_data_the_plan_lacks_become_points_to_confirm():
    asked = plan(*((a.item, a.first_phase, a.last_phase) for a in PLAN.assignments),
                 client_questions=("¿Cuántas tablets hay en cada cantera?", "  "))
    draft = assemble_draft(SAMPLE, inventory_hours(SAMPLE), asked)
    assert draft.open_scope_questions[-1] == "¿Cuántas tablets hay en cada cantera?"
    assert len(draft.open_scope_questions) == 3


@pytest.mark.parametrize(
    ("assignments", "problem"),
    [
        (PLAN.assignments[:-1], "faltan las partidas 6"),
        ([*PLAN.assignments, WorkAssignment(item=2, first_phase=1, last_phase=1)], "la partida 2 está repetida"),
        ([*PLAN.assignments, WorkAssignment(item=9, first_phase=1, last_phase=1)], "la partida 9 no existe"),
    ],
)
def test_assemble_rejects_incomplete_assignments(assignments, problem):
    with pytest.raises(InvalidDraftError, match=problem):
        assemble_draft(SAMPLE, inventory_hours(SAMPLE), PLAN.model_copy(update={"assignments": assignments}))


def test_a_requirement_without_hours_is_not_a_task_but_is_reported():
    without_hours = inventory([requirement("cuentas_y_roles"), requirement("encuestas")])
    hours = inventory_hours(without_hours)
    assert len(work_items(hours)) == 4  # descubrimiento, configuración, diseño y cuentas
    draft = assemble_draft(without_hours, hours, plan((1, 1, 1), (2, 1, 3), (3, 1, 2), (4, 2, 2)))
    llm = DraftResult(draft, "anthropic", (CallUsage("claude-haiku-5-5", 1, 0, 0, 1, 1),), inventory=without_hours)
    report = estimate_from_draft(llm).internal_report
    assert "Encuestas a empleados (S): Requisito de encuestas: sin horas; no está en la estimación." in report


def test_internal_report_shows_where_the_hours_come_from():
    llm = DraftResult(
        assemble_draft(SAMPLE, inventory_hours(SAMPLE), PLAN),
        "anthropic",
        (CallUsage("claude-haiku-5-5", 1, 0, 0, 1, 1),),
        inventory=SAMPLE,
    )
    result = estimate_from_draft(llm)
    report = result.internal_report
    assert "**De dónde salen las horas.**" in report
    # PLAN suma 11 semanas y el cliente pidió cuatro meses: Python ajusta las etapas a 17
    plan_ = result.pricing.plan
    assert [phase.weeks for phase in plan_.phases] == [5, 9, 3] and plan_.meets_deadline
    assert "- Plazo que pidió el cliente: 17 semanas («en unos cuatro meses»)." in report
    assert "- Las etapas del modelo sumaban 11 semanas: Python las ajustó al plazo en la misma proporción." in report
    assert "- El cronograma cumple el plazo." in report
    assert "| Encuestas a empleados (S): Requisito de encuestas | a revisar | 30 |" in report
    # la referencia de los tamaños, para quien lee el informe
    assert "**Convención de tamaños.**" in report
    assert "- **S:** primera versión, solo lo esencial. Son las horas base." in report
    assert "- **M:** con variantes, configuración o varios tipos de usuario. El doble de S." in report
    assert "- **L:** producto completo, con casos límite y pulido. El triple de S." in report
    assert "**Convenciones de la consultora.**" in report
    assert "Se asume" not in report and "Decisiones abiertas" not in report
    assert result.hours is not None and result.hours.base_hours == result.pricing.base_hours


def test_generate_draft_from_inventory(fake_anthropic):
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json())
    )
    result = asyncio.run(generate_draft_from_inventory("Transcripción de prueba"))
    inventory_call, plan_call = messages.calls
    assert plan_call["system"][0]["text"] == get_plan_prompt()
    assert plan_call["system"][0]["cache_control"] == {"type": "ephemeral", "ttl": "5m"}
    assert plan_call["output_config"]["format"] == {"type": "json_schema", "schema": claude_schema(PlanDraft)}
    assert "<inventario>" in user_text(plan_call)
    assert "<inventario>" not in user_text(inventory_call)
    assert result.inventory == SAMPLE and len(result.calls) == 2
    assert result.estimated_cost_usd == pytest.approx(2 * result.calls[0].estimated_cost_usd)


def test_missing_hours_are_completed_before_the_plan(fake_anthropic):
    from .test_inventory import FILLED, WITHOUT_HOURS

    messages = fake_anthropic(
        model_response(text=WITHOUT_HOURS.model_dump_json()),
        model_response(text=FILLED.model_dump_json()),
        model_response(text=plan((1, 1, 1), (2, 1, 3), (3, 1, 2), (4, 2, 2), (5, 2, 2)).model_dump_json()),
    )
    result = asyncio.run(generate_draft_from_inventory("Transcripción de prueba"))
    assert len(messages.calls) == len(result.calls) == 3
    assert "5. Encuestas a empleados (S): Requisito de encuestas: 25 h" in user_text(messages.calls[2])
    assert result.inventory.requirements[1].custom_hours[0].hours == 25


def test_not_software_stops_after_the_inventory(fake_anthropic):
    not_software = SAMPLE.model_copy(
        update={"is_software_project": False, "not_software_reason": "Es una reunión de presupuesto."}
    )
    messages = fake_anthropic(model_response(text=not_software.model_dump_json()))
    with pytest.raises(NotASoftwareProjectError, match="presupuesto"):
        asyncio.run(generate_draft_from_inventory("Transcripción de prueba"))
    assert len(messages.calls) == 1
