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
"""

from functools import lru_cache

from anthropic import transform_schema

from app.config import get_settings
from app.schemas.plan import PlanDraft
from app.services.catalog_hours import inventory_hours
from app.services.draft_assembly import assemble_draft
from app.services.inventory_service import generate_inventory
from app.services.llm_service import DraftResult, call_structured
from app.services.plan_prompt import build_plan_message, build_plan_prompt
from app.services.planning import NotASoftwareProjectError


@lru_cache
def get_plan_prompt() -> str:
    return build_plan_prompt()


@lru_cache
def get_plan_format() -> dict:
    return {"type": "json_schema", "schema": transform_schema(PlanDraft)}


async def generate_draft_from_inventory(
    transcription: str, scope_changes: str | None = None
) -> DraftResult:
    """El borrador en dos llamadas. Si el inventario dice que no es software, no hay segunda."""
    inventory_result = await generate_inventory(transcription, scope_changes)
    inventory = inventory_result.inventory
    if not inventory.is_software_project:
        raise NotASoftwareProjectError(
            inventory.not_software_reason or "La transcripción no describe un proyecto de software"
        )
    hours = inventory_hours(inventory)
    plan, plan_call = await call_structured(
        get_plan_prompt(),
        build_plan_message(transcription, inventory, hours, scope_changes),
        get_plan_format(),
        PlanDraft,
        "Plan",
    )
    return DraftResult(
        draft=assemble_draft(inventory, hours, plan),
        provider=get_settings().LLM_PROVIDER,
        calls=(*inventory_result.calls, plan_call),
        scope_changes=scope_changes,
        inventory=inventory,
    )
