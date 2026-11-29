"""El borrador de una estimación a partir del inventario, las horas del catálogo y el plan.

Lo usan la estimación en dos llamadas (app/services/plan_service.py) y las estimaciones de
referencia (app/context/examples.py), que se arman igual que una estimación real. Por eso vive
aparte: no depende ni del modelo ni de las referencias.
"""

from app.schemas.draft import EstimationDraft, RoleHours, Task
from app.schemas.inventory import ScopeInventory
from app.schemas.plan import PlanDraft
from app.services.catalog_hours import OVERHEAD, HoursLine, InventoryHours
from app.services.planning import InvalidDraftError

# Cómo se presenta al cliente cada requisito que la reunión no dio por acordado.
PENDING = {
    "opcional": "se mencionó como deseable, sin decidirlo",
    "condicionado": "depende de algo que la reunión no decidió",
}


def work_items(hours: InventoryHours) -> list[HoursLine]:
    """Las partidas que el modelo reparte en etapas: todo menos la gestión y el QA transversal,
    que el sistema reparte en todas las etapas, y las líneas sin horas."""
    return [line for line in hours.lines if line.kind != OVERHEAD and line.total > 0]


def open_questions(inventory: ScopeInventory) -> list[str]:
    """Los requisitos opcionales o condicionados: no se estiman, los decide la consultora."""
    return [
        f"{requirement.description.rstrip('. ')}: {PENDING[requirement.status]}."
        for requirement in inventory.requirements
        if requirement.status in PENDING
    ]


def _task(line: HoursLine, first_phase: int, last_phase: int) -> Task:
    return Task(
        name=line.name,
        first_phase=first_phase,
        last_phase=last_phase,
        hours=[RoleHours(role=role, hours=value) for role, value in line.hours.items()],
    )


def assemble_draft(inventory: ScopeInventory, hours: InventoryHours, plan: PlanDraft) -> EstimationDraft:
    """Une el inventario, las horas del catálogo y el plan del modelo en el borrador de siempre."""
    items = work_items(hours)
    assigned: dict[int, tuple[int, int]] = {}
    problems: list[str] = []
    for assignment in plan.assignments:
        if not 1 <= assignment.item <= len(items):
            problems.append(f"la partida {assignment.item} no existe")
        elif assignment.item in assigned:
            problems.append(f"la partida {assignment.item} está repetida")
        else:
            assigned[assignment.item] = (assignment.first_phase, assignment.last_phase)
    missing = [str(item) for item in range(1, len(items) + 1) if item not in assigned]
    if missing:
        problems.append(f"faltan las partidas {', '.join(missing)}")
    if problems:
        raise InvalidDraftError(problems)

    tasks = [_task(line, *assigned[item]) for item, line in enumerate(items, start=1)]
    last_phase = max(len(plan.phases), 1)
    tasks += [_task(line, 1, last_phase) for line in hours.lines if line.kind == OVERHEAD and line.total > 0]
    return EstimationDraft(
        is_software_project=True,
        not_software_reason="",
        project_name=plan.project_name,
        project_type=plan.project_type,
        project_summary=plan.project_summary,
        value_proposition=plan.value_proposition,
        phases=plan.phases,
        tasks=tasks,
        expenses=plan.expenses,
        open_scope_questions=open_questions(inventory),
        internal_risks=plan.internal_risks,
    )
