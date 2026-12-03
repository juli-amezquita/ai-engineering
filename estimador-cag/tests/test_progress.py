"""El avance de una estimación: leer el JSON del modelo aunque llegue incompleto y avisar cada paso."""

import asyncio
from itertools import pairwise

from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.draft import EstimationDraft
from app.services.estimation_service import estimate
from app.services.formatting import number
from app.services.inventory_service import inventory_summary
from app.services.llm_service import (
    call_structured,
    get_output_format,
    get_system_prompt,
)
from app.services.plan_service import generate_draft_from_inventory
from app.services.planning import NotASoftwareProjectError
from app.services.progress import (
    JsonWatcher,
    ProposalSoFar,
    Requirement,
    RequirementsSoFar,
    StepDone,
    StepStarted,
    partial_json,
    proposal_so_far,
    requirements_so_far,
)

from .conftest import model_response
from .test_inventory import SAMPLE, inventory, requirement
from .test_llm_service import stopped_arriving
from .test_plan import PLAN

REFERENCE = ESTIMATION_EXAMPLES[0]


def test_every_cut_of_the_json_can_be_read_and_the_list_only_grows():
    text = REFERENCE.inventory.model_dump_json()
    shown = 0
    for end in range(0, len(text) + 1, 7):
        data = partial_json(text[:end])
        if data is None:
            continue
        count = len(requirements_so_far(data).requirements)
        assert count >= shown
        shown = count
    final = requirements_so_far(partial_json(text)).requirements
    assert [line.description for line in final] == [r.description.strip() for r in REFERENCE.inventory.requirements]
    assert [line.status for line in final] == [r.status for r in REFERENCE.inventory.requirements]


def test_the_text_being_written_is_shown_as_it_goes():
    data = partial_json('{"project_name": "App", "project_summary": "Una app para incorpo')
    assert proposal_so_far(data) == ProposalSoFar((("Resumen del proyecto", "Una app para incorpo"),))
    full = proposal_so_far(REFERENCE.plan.model_dump())
    assert [title for title, _ in full.sections] == [
        "Resumen del proyecto", "Situación actual", "Objetivos", "Solución", "Beneficios",
    ]
    assert full.sections[2][1].startswith("- ")  # los objetivos van como lista


def test_a_half_written_status_or_escape_is_not_shown():
    data = partial_json('{"requirements": [{"description": "Cuentas y roles", "status": "acor')
    assert requirements_so_far(data) == RequirementsSoFar((Requirement("Cuentas y roles", None),))
    # cortado en mitad de un carácter escapado: se muestra lo anterior
    assert partial_json('{"project_summary": "Formaci\\u00') == {"project_summary": "Formaci"}


def test_the_watcher_reads_at_most_every_interval_and_only_reports_changes():
    events = []
    now = [0.0]
    watcher = JsonWatcher(requirements_so_far, events.append, interval=0.1, clock=lambda: now[0])
    watcher('{"requirements": [{"description": "Cuentas"')
    now[0] = 0.05
    watcher('{"requirements": [{"description": "Cuentas y roles"')  # muy pronto: no se lee
    now[0] = 0.2
    watcher('{"requirements": [{"description": "Cuentas y roles"')
    now[0] = 0.4
    watcher('{"requirements": [{"description": "Cuentas y roles", "st')  # no cambió nada
    now[0] = 0.41
    watcher("")  # la llamada vuelve a empezar: se borra lo mostrado aunque sea muy pronto
    assert [tuple(line.description for line in event.requirements) for event in events] == [
        ("Cuentas",), ("Cuentas y roles",), (),
    ]


def test_the_inventory_summary():
    sample = inventory([
        requirement("cuentas_y_roles"),
        requirement("integracion_hris"),
        requirement("lecciones_y_cuestionarios", status="opcional"),
        requirement("encuestas", status="condicionado"),
        requirement("paneles_y_reportes", status="excluido"),
    ])
    assert inventory_summary(sample) == (
        "5 requisitos: 2 se estiman, 2 por confirmar y 1 excluido; 1 pregunta abierta"
    )
    assert inventory_summary(inventory([requirement("cuentas_y_roles")], questions=())) == "1 requisito: 1 se estima"
    # lo acordado que depende de una pregunta no se estima
    dependent = inventory([requirement("cuentas_y_roles"), requirement("encuestas", depends_on=[1])])
    assert inventory_summary(dependent) == "2 requisitos: 1 se estima y 1 por confirmar; 1 pregunta abierta"


def test_the_estimate_reports_each_step_in_order(fake_anthropic):
    fake_anthropic(model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json()))
    events = []
    result = asyncio.run(estimate("Transcripción de prueba", on_event=events.append))

    steps = [(type(event).__name__, event.step) for event in events if isinstance(event, (StepStarted, StepDone))]
    assert steps == [
        ("StepStarted", "inventario"), ("StepDone", "inventario"), ("StepDone", "horas"),
        ("StepStarted", "plan"), ("StepDone", "plan"), ("StepStarted", "precio"), ("StepDone", "precio"),
    ]
    requirements = [event for event in events if isinstance(event, RequirementsSoFar)]
    assert requirements[-1] == requirements_so_far(SAMPLE.model_dump())
    assert events.index(requirements[-1]) < events.index(StepDone("inventario", inventory_summary(SAMPLE)))
    proposals = [event for event in events if isinstance(event, ProposalSoFar)]
    assert proposals[-1].sections[0] == ("Resumen del proyecto", "Resumen interno.")

    done = {event.step: event.summary for event in events if isinstance(event, StepDone)}
    assert done["horas"].startswith(f"{number(result.hours.base_hours)} horas base")
    assert done["plan"] == "3 etapas en 11 semanas, como las propuso el modelo"
    weeks, price = result.pricing.plan.duration_weeks, result.pricing.statement.price
    assert done["precio"] == f"Cronograma de {weeks} semanas y precio de {number(price)} USD"


def test_nothing_is_reported_without_a_listener_and_the_result_is_the_same(fake_anthropic):
    responses = (model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json()))
    fake_anthropic(*responses)
    quiet = asyncio.run(estimate("Transcripción de prueba"))
    fake_anthropic(*responses)
    watched = asyncio.run(estimate("Transcripción de prueba", on_event=lambda event: None))
    assert quiet.internal_report == watched.internal_report
    assert quiet.client_proposal == watched.client_proposal


def test_not_software_does_not_report_an_inventory(fake_anthropic):
    not_software = SAMPLE.model_copy(update={"is_software_project": False, "not_software_reason": "Presupuesto."})
    fake_anthropic(model_response(text=not_software.model_dump_json()))
    events = []
    try:
        asyncio.run(generate_draft_from_inventory("Transcripción de prueba", on_event=events.append))
    except NotASoftwareProjectError:
        pass
    assert events[0] == StepStarted("inventario")
    assert not any(isinstance(event, StepDone) for event in events)


def test_the_text_arrives_as_it_is_written_and_starts_over_on_a_retry(fake_anthropic):
    fake_anthropic(stopped_arriving(), model_response())
    seen = []
    draft, call = asyncio.run(call_structured(
        get_system_prompt(), "Transcripción de prueba", get_output_format(), EstimationDraft, "Borrador",
        on_text=seen.append,
    ))
    full = model_response().content[1].text
    restart = seen.index("")
    assert seen[0].startswith('{"project_name"') and restart > 0  # el primer intento se cortó
    after = seen[restart + 1:]
    assert all(later.startswith(earlier) for earlier, later in pairwise(after))
    assert after[-1] == full and call.retries == 1
    assert draft == EstimationDraft.model_validate_json(full)
