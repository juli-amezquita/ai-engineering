"""El inventario de alcance: la primera llamada, antes de estimar.

El modelo lee la reunión y clasifica cada requisito con el catálogo de componentes; Python calcula
las horas con app/services/catalog_hours.py. La llamada usa la misma configuración que el borrador:
salida estructurada, streaming y el system prompt en la caché del proveedor.

Los componentes sin horas en el catálogo necesitan horas del modelo, y a veces el modelo deja la
lista vacía. El esquema no puede exigir una lista con elementos (la API no admite esa restricción),
así que Python lo comprueba: si a algún requisito que se estima le faltan horas, una llamada corta pide
solo esas horas. Si siguen faltando, el inventario falla en vez de dar una estimación incompleta.

Con `on_event`, avisa el avance (app/services/progress.py): los requisitos a medida que el modelo
los escribe y un resumen al terminar.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache

from app.prompts.loader import (
    render_inventory_prompt,
    render_inventory_system,
    render_missing_hours_prompt,
    render_missing_hours_system,
)
from app.schemas.estimation import DEFAULT_PROMPT_VERSION
from app.schemas.inventory import MissingHours, ScopeInventory
from app.schemas.sessions import ProjectMetadata
from app.services.attachments import ExtractedAttachment
from app.services.catalog_hours import InventoryHours, inventory_hours, missing_hours
from app.services.inventory_prompt import format_missing
from app.services.llm_service import CallUsage, ChatTurn, EstimationError, call_structured
from app.services.progress import (
    EventCallback,
    StepDone,
    StepStarted,
    plural,
    requirements_so_far,
    watch,
)
from app.services.scope_rules import estimated, pending


@dataclass(frozen=True)
class InventoryResult:
    inventory: ScopeInventory
    calls: tuple[CallUsage, ...]  # el inventario y, si hizo falta, la que completó las horas
    scope_changes: str | None = None
    completed: tuple[str, ...] = ()  # requisitos cuyas horas puso la segunda llamada

    @property
    def hours(self) -> InventoryHours:
        return inventory_hours(self.inventory)

    @property
    def estimated_cost_usd(self) -> float | None:
        costs = [call.estimated_cost_usd for call in self.calls]
        return None if None in costs else round(sum(costs), 6)


@lru_cache
def get_inventory_prompt(version: str = DEFAULT_PROMPT_VERSION) -> str:
    return render_inventory_system(version=version)


@lru_cache
def get_hours_prompt(version: str = DEFAULT_PROMPT_VERSION) -> str:
    return render_missing_hours_system(version=version)


def fill_hours(inventory: ScopeInventory, positions: list[int], answer: MissingHours) -> ScopeInventory:
    """Pone en cada requisito de `positions` las horas de la respuesta, por su número en la lista."""
    requirements = list(inventory.requirements)
    for entry in answer.requirements:
        if 1 <= entry.item <= len(positions):
            index = positions[entry.item - 1]
            requirements[index] = requirements[index].model_copy(update={"custom_hours": entry.hours})
    return inventory.model_copy(update={"requirements": requirements})


def inventory_summary(inventory: ScopeInventory) -> str:
    """Por ejemplo: "15 requisitos: 12 se estiman, 2 por confirmar y 1 excluido; 1 pregunta abierta"."""
    excluded = sum(1 for requirement in inventory.requirements if requirement.status == "excluido")
    parts = [plural(len(estimated(inventory)), "se estima", "se estiman")]
    not_estimated = len(pending(inventory))
    if not_estimated:
        parts.append(f"{not_estimated} por confirmar")
    if excluded:
        parts.append(plural(excluded, "excluido", "excluidos"))
    detail = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " y " + parts[-1]
    summary = f"{plural(len(inventory.requirements), 'requisito', 'requisitos')}: {detail}"
    if inventory.open_questions:
        summary += f"; {plural(len(inventory.open_questions), 'pregunta abierta', 'preguntas abiertas')}"
    return summary


async def generate_inventory(
    transcription: str,
    scope_changes: str | None = None,
    on_event: EventCallback | None = None,
    label: str = "Inventario",
    *,
    prompt_version: str = DEFAULT_PROMPT_VERSION,
    project_metadata: ProjectMetadata | None = None,
    attached_documents: Sequence[ExtractedAttachment] = (),
    history: Sequence[ChatTurn] = (),
) -> InventoryResult:
    """Pide al modelo el inventario de alcance y completa las horas que falten. `label` nombra la
    llamada en las métricas: el inventario que se repite con las respuestas lleva otro nombre."""
    notify = on_event or (lambda event: None)
    notify(StepStarted("inventario"))
    system_prompt, user_message = render_inventory_prompt(
        transcription,
        scope_changes,
        version=prompt_version,
        project_metadata=project_metadata,
        attached_documents=attached_documents,
    )
    inventory, call = await call_structured(
        system_prompt,
        user_message,
        ScopeInventory,
        label,
        on_text=watch(requirements_so_far, on_event),
        prompt_version=f"inventario-{prompt_version}",
        history=history,
    )
    if inventory.is_software_project:  # si no lo es, la estimación se detiene después
        notify(requirements_so_far(inventory.model_dump()))
        notify(StepDone("inventario", inventory_summary(inventory)))
    positions = missing_hours(inventory)
    if not positions:
        return InventoryResult(inventory, (call,), scope_changes)

    notify(StepStarted("horas_faltantes"))

    missing = [inventory.requirements[index] for index in positions]
    hours_system, hours_message = render_missing_hours_prompt(
        user_message, format_missing(missing, inventory.platform), version=prompt_version
    )
    answer, hours_call = await call_structured(
        hours_system,
        hours_message,
        MissingHours,
        "Horas que faltaban",
        prompt_version=f"horas-{prompt_version}",
    )
    inventory = fill_hours(inventory, positions, answer)
    still_missing = [inventory.requirements[index].description for index in missing_hours(inventory)]
    if still_missing:
        raise EstimationError("El modelo no puso horas a: " + "; ".join(still_missing))
    completed = tuple(requirement.description for requirement in missing)
    notify(StepDone("horas_faltantes", f"El modelo completó las horas de {plural(len(completed), 'requisito', 'requisitos')}"))
    return InventoryResult(inventory, (call, hours_call), scope_changes, completed)
