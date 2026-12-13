"""Formateo de datos del inventario y fachada hacia las plantillas Jinja2 de `estimation`.

El texto del system prompt, las reglas, las preferencias de salida y la envoltura del mensaje del
usuario viven en `app/prompts/estimation/v1/` y se cargan desde `app/prompts/loader.py`. Aquí solo
vive el formateo determinista de los datos del inventario (`format_inventory`) y las funciones de
fachada que mantienen estable la interfaz para servicios, evaluadores y tests.
"""

from app.context.catalog import PLATFORM_NAMES, PRODUCT_TYPES
from app.context.checklist import CHECKLIST
from app.context.examples import ESTIMATION_EXAMPLES, ReferenceEstimation
from app.prompts.loader import (
    WEEKLY_BASE_HOURS,
    render_estimation_prompt,
    render_estimation_system,
    render_reference_example,
)
from app.schemas.estimation import DEFAULT_PROMPT_VERSION, DetailLevel, OutputFormat
from app.schemas.inventory import Requirement, ScopeInventory
from app.services.catalog_hours import OVERHEAD, InventoryHours
from app.services.draft_assembly import work_items
from app.services.formatting import number
from app.services.scope_rules import missing_data, pending, questions_of

# La versión de las instrucciones de este system prompt en los logs y en /api/v1/context.
PLAN_PROMPT_VERSION = f"plan-{DEFAULT_PROMPT_VERSION}"


def format_item(number_: int, name: str, hours: dict[str, int]) -> str:
    detail = ", ".join(f"{role} {value}" for role, value in hours.items())
    return f"{number_}. {name}: {number(sum(hours.values()))} h ({detail})"


def format_plan_example(
    number_: int,
    example: ReferenceEstimation,
    version: str = DEFAULT_PROMPT_VERSION,
) -> str:
    """Una referencia tal como entra en `estimation/<version>/system.j2` desde `examples.j2`."""
    return render_reference_example(number_, example, version=version)


def build_plan_prompt(
    examples: tuple[ReferenceEstimation, ...] = ESTIMATION_EXAMPLES,
    *,
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    version: str = DEFAULT_PROMPT_VERSION,
) -> str:
    """System prompt del plan renderizado desde `app/prompts/estimation/<version>/system.j2`."""
    return render_estimation_system(
        detail_level=detail_level,
        output_format=output_format,
        version=version,
        examples=examples,
    )


def _deadline(inventory: ScopeInventory) -> str:
    if inventory.deadline is None:
        return "La reunión no fija un plazo: da a cada etapa las semanas que necesite el equipo."
    weeks = inventory.deadline.weeks
    evidence = inventory.deadline.evidence.strip(" .«»\"")
    return f"El cliente pidió el producto en {weeks} semanas («{evidence}»): las etapas suman {weeks} semanas."


def format_inventory(inventory: ScopeInventory, hours: InventoryHours) -> str:
    products = ", ".join(PRODUCT_TYPES[product].name.rstrip(".") for product in inventory.product_types)
    lines = [
        f"Plataforma: {PLATFORM_NAMES[inventory.platform]}. {inventory.platform_reason}",
        f"Tipos de producto: {products or 'ninguno del catálogo'}.",
        "",
        "## Plazo",
        _deadline(inventory),
        "",
        "## Partidas de trabajo",
        "Horas base por perfil, sin imprevistos, calculadas por el sistema. No se cambian.",
    ]
    lines += [format_item(n, line.name, line.hours) for n, line in enumerate(work_items(hours), start=1)]
    for line in hours.lines:
        if line.kind == OVERHEAD:
            detail = ", ".join(f"{role} {value}" for role, value in line.hours.items())
            lines.append(
                f"Además, el sistema reparte en todas las etapas «{line.name}»: "
                f"{number(line.total)} h ({detail})."
            )
    not_estimated = pending(inventory)
    excluded = [r for r in inventory.requirements if r.status == "excluido"]
    if not_estimated:
        lines += ["", "## Requisitos sin acordar: no se estiman"]
        lines += [f"- {r.description} ({_pending_reason(r, inventory)})" for r in not_estimated]
    if excluded:
        lines += ["", "## Excluido en la reunión"]
        lines += [f"- {r.description}" for r in excluded]
    if inventory.open_questions:
        lines += ["", "## Preguntas por confirmar: no se resuelven"]
        lines += [
            f"{n}. {q.question} Opciones: {'; '.join(q.options)}."
            for n, q in enumerate(inventory.open_questions, start=1)
        ]
    missing = missing_data(inventory)
    if missing:
        lines += ["", "## Datos que faltan: no los supongas, ya están en los puntos por confirmar"]
        lines += [f"- {CHECKLIST[point_id].question}" for point_id in missing]
    return "\n".join(lines)


def _pending_reason(requirement: Requirement, inventory: ScopeInventory) -> str:
    if questions_of(requirement, inventory):
        numbers = [str(n) for n in dict.fromkeys(requirement.depends_on) if 1 <= n <= len(inventory.open_questions)]
        return f"depende de la pregunta {', '.join(numbers)}"
    return requirement.status


def build_plan_message(
    transcription: str,
    inventory: ScopeInventory,
    hours: InventoryHours,
    scope_changes: str | None = None,
    version: str = DEFAULT_PROMPT_VERSION,
) -> str:
    """La transcripción, el inventario y, si los hay, los cambios de alcance renderizados desde `user.j2`."""
    _, user = render_estimation_prompt(
        version=version,
        transcription=transcription,
        inventory_text=format_inventory(inventory, hours),
        scope_changes=scope_changes,
    )
    return user


__all__ = [
    "PLAN_PROMPT_VERSION",
    "WEEKLY_BASE_HOURS",
    "build_plan_message",
    "build_plan_prompt",
    "format_inventory",
    "format_item",
    "format_plan_example",
    "work_items",
]
