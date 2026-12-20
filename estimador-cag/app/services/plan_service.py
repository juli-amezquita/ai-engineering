"""La estimación en dos llamadas: primero el inventario de alcance, después el plan.

1. El modelo hace el inventario de alcance (app/services/inventory_service.py) y Python calcula
   las horas de cada partida con el catálogo (app/services/catalog_hours.py).
2. El modelo recibe la transcripción y el inventario, reparte las partidas en etapas y redacta la
   propuesta (app/schemas/plan.py). No puede cambiar ni el alcance ni las horas.
3. Python une las dos respuestas en un `EstimationDraft`: las tareas son las partidas con las
   horas del catálogo, la gestión y el QA transversal abarcan todas las etapas, y los puntos por
   confirmar son los requisitos que el inventario no da por acordados.

Desde el `EstimationDraft`, la planificación, el precio y los informes son los mismos que con una
sola llamada (app/services/llm_service.generate_draft), que se mantiene como línea base para el
evaluador de consistencia.

Con `on_event`, avisa el avance (app/services/progress.py): el inventario, las horas y el plan,
con el resumen y la propuesta de valor a medida que el modelo los escribe.

Si el inventario ya se hizo, por ejemplo para preguntarle a la consultora lo que falta antes de
estimar (app/services/estimation_service.review_scope), se pasa en `inventory_result` y no se
vuelve a pedir.
"""

from collections.abc import Sequence
from functools import lru_cache

from app.prompts.loader import render_estimation_prompt, render_estimation_system
from app.schemas.estimation import DEFAULT_PROMPT_VERSION, DetailLevel, OutputFormat
from app.schemas.inventory import ScopeInventory
from app.schemas.plan import PlanDraft
from app.schemas.sessions import ProjectMetadata
from app.services.attachments import ExtractedAttachment
from app.services.catalog_hours import REVIEW, inventory_hours
from app.services.draft_assembly import assemble_draft
from app.services.formatting import number
from app.services.inventory_service import InventoryResult, generate_inventory
from app.services.llm_service import CallUsage, ChatTurn, DraftResult, answered_by, call_structured
from app.services.plan_prompt import format_inventory
from app.services.planning import NotASoftwareProjectError
from app.services.progress import (
    EventCallback,
    StepDone,
    StepStarted,
    plural,
    proposal_so_far,
    watch,
)


@lru_cache
def get_plan_prompt(
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    version: str = DEFAULT_PROMPT_VERSION,
) -> str:
    return render_estimation_system(detail_level=detail_level, output_format=output_format, version=version)


def hours_summary(base_hours: int, review_hours: int) -> str:
    """Por ejemplo: "1,759 horas base; 136 las puso el modelo y hay que revisarlas"."""
    summary = f"{number(base_hours)} horas base"
    if review_hours:
        summary += f"; {number(review_hours)} las puso el modelo y hay que revisarlas"
    return summary


def ensure_software(inventory: ScopeInventory) -> None:
    if not inventory.is_software_project:
        raise NotASoftwareProjectError(
            inventory.not_software_reason or "La transcripción no describe un proyecto de software"
        )


async def generate_draft_from_inventory(
    transcription: str,
    scope_changes: str | None = None,
    on_event: EventCallback | None = None,
    *,
    inventory_result: InventoryResult | None = None,
    earlier_calls: tuple[CallUsage, ...] = (),
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    prompt_version: str = DEFAULT_PROMPT_VERSION,
    project_metadata: ProjectMetadata | None = None,
    attached_documents: Sequence[ExtractedAttachment] = (),
    history: Sequence[ChatTurn] = (),
) -> DraftResult:
    """El borrador en dos llamadas. Si el inventario dice que no es software, no hay segunda.

    `earlier_calls` son las llamadas que ya se hicieron antes en la misma estimación, como el
    inventario de la revisión cuando después se repite con las respuestas: así cuentan en el costo.
    """
    notify = on_event or (lambda event: None)
    if inventory_result is None:
        inventory_result = await generate_inventory(
            transcription,
            scope_changes,
            on_event,
            prompt_version=DEFAULT_PROMPT_VERSION,
            project_metadata=project_metadata,
            attached_documents=attached_documents,
            history=history,
        )
    inventory = inventory_result.inventory
    ensure_software(inventory)
    hours = inventory_hours(inventory)
    notify(StepDone("horas", hours_summary(hours.base_hours, hours.hours_of(REVIEW))))
    notify(StepStarted("plan"))
    system_prompt, user_message = render_estimation_prompt(
        version=prompt_version,
        transcription=transcription,
        inventory_text=format_inventory(inventory, hours),
        scope_changes=scope_changes,
        detail_level=detail_level,
        output_format=output_format,
        project_metadata=project_metadata,
        attached_documents=attached_documents,
    )
    plan, plan_call = await call_structured(
        system_prompt,
        user_message,
        PlanDraft,
        "Plan",
        on_text=watch(proposal_so_far, on_event),
        prompt_version=f"plan-{prompt_version}",
        history=history,
    )
    notify(proposal_so_far(plan.model_dump()))
    weeks = sum(phase.weeks for phase in plan.phases)
    notify(StepDone("plan", (
        f"{plural(len(plan.phases), 'etapa', 'etapas')} en {plural(weeks, 'semana', 'semanas')}, "
        "como las propuso el modelo"
    )))
    calls = (*earlier_calls, *inventory_result.calls, plan_call)
    return DraftResult(
        draft=assemble_draft(inventory, hours, plan),
        provider=answered_by(calls),
        calls=calls,
        scope_changes=scope_changes,
        inventory=inventory,
    )
