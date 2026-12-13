"""Formateo de requisitos faltantes y fachada hacia las plantillas Jinja2 de `inventory` y `missing_hours`.

El texto de los prompts vive en `app/prompts/inventory/v1/` y `app/prompts/missing_hours/v1/` y se
carga desde `app/prompts/loader.py`. Aquí queda solo el formateo de requisitos sin horas y las
funciones de fachada para mantener estable la interfaz de servicios y tests.
"""

from app.context.catalog import COMPONENTS, PLATFORM_NAMES
from app.prompts.loader import render_inventory_system, render_missing_hours_system
from app.schemas.estimation import DEFAULT_PROMPT_VERSION
from app.schemas.inventory import Requirement

INVENTORY_PROMPT_VERSION = f"inventario-{DEFAULT_PROMPT_VERSION}"
HOURS_PROMPT_VERSION = f"horas-{DEFAULT_PROMPT_VERSION}"


def build_inventory_prompt(version: str = DEFAULT_PROMPT_VERSION) -> str:
    """System prompt del inventario renderizado desde `app/prompts/inventory/<version>/system.j2`."""
    return render_inventory_system(version=version)


def build_hours_prompt(version: str = DEFAULT_PROMPT_VERSION) -> str:
    """System prompt de horas faltantes renderizado desde `app/prompts/missing_hours/<version>/system.j2`."""
    return render_missing_hours_system(version=version)


def format_missing(requirements: list[Requirement], platform: str) -> str:
    """Los requisitos sin horas, numerados, para el mensaje del usuario."""
    lines = [f"Plataforma: {PLATFORM_NAMES[platform]}."]
    for number, requirement in enumerate(requirements, start=1):
        component = COMPONENTS.get(requirement.component)
        name = f"{component.name} ({component.id}). Incluye: {component.includes}" if component else "A medida"
        lines.append(
            f"{number}. {requirement.description} Componente: {name}. Tamaño {requirement.size}: "
            f"{requirement.size_reason}"
        )
    return "\n".join(lines)
