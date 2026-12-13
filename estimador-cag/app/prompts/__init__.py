"""Plantillas Jinja2 versionadas y cargador único de prompts del servicio IA."""

from app.prompts.loader import (
    PROMPTS_DIR,
    ReferenceProjectView,
    render_estimation_prompt,
    render_estimation_system,
    render_inventory_prompt,
    render_inventory_system,
    render_missing_hours_prompt,
    render_missing_hours_system,
)

__all__ = [
    "PROMPTS_DIR",
    "ReferenceProjectView",
    "render_estimation_prompt",
    "render_estimation_system",
    "render_inventory_prompt",
    "render_inventory_system",
    "render_missing_hours_prompt",
    "render_missing_hours_system",
]
