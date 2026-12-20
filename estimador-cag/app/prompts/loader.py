"""Cargador único de plantillas de prompts (Jinja2) para el servicio IA.

Los prompts viven en disco en `app/prompts/<caso>/<version>/` (`system.j2`, `user.j2` y, en
`estimation`, `examples.j2`), separados de la lógica de negocio y de los cálculos. Toda la
aritmética (horas del catálogo, tarifas, referencias de `app/context/examples.py`, horas base por
semana) sigue en Python; Jinja2 solo interpola datos ya calculados, aplica condicionales simples de
modo (`detail_level` y `output_format`) y recorre listas de presentación.

Configuración clave del `Environment`:
- `StrictUndefined`: si una plantilla referencia una variable que no está en el contexto, falla de
  inmediato en tiempo de render en lugar de dejar un hueco vacío en silencio.
- `trim_blocks=True` y `lstrip_blocks=True`: eliminan saltos de línea y espacios sobrantes de los
  bloques `{% %}`.

En cada render emite un evento estructurado `prompt.rendered` con el nombre del prompt, su versión
y su huella SHA-256 (sin volcar nunca transcripciones ni datos de empleados).
"""

import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from app.context.catalog import (
    COMPONENTS,
    CUSTOM,
    PLATFORM_NAMES,
    PRODUCT_TYPES,
    SIZE_CRITERIA,
    Component,
)
from app.context.checklist import CHECKLIST
from app.context.cost_model import CONTINGENCY_RATE, HOURS_PER_WEEK, ROLES
from app.context.examples import ESTIMATION_EXAMPLES, ReferenceEstimation
from app.logging_config import log_event
from app.schemas.estimation import (
    DEFAULT_PROMPT_VERSION,
    DetailLevel,
    EstimateRequest,
    OutputFormat,
)
from app.schemas.sessions import ProjectMetadata
from app.services.attachments import ExtractedAttachment
from app.services.draft_assembly import work_items
from app.services.formatting import number, pct
from app.services.scope_rules import CONVENTIONS
from app.services.tracing import fingerprint

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent
_VERSION_RE = re.compile(r"^v\d+$")

# Horas base que caben en una semana de una persona, con los imprevistos incluidos (calculado en Python).
WEEKLY_BASE_HOURS = int(HOURS_PER_WEEK / (1 + CONTINGENCY_RATE))

_env = Environment(
    loader=FileSystemLoader(PROMPTS_DIR),
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=False,
    undefined=StrictUndefined,
)


@dataclass(frozen=True)
class ReferenceProjectView:
    """Una estimación de referencia preparada por Python para renderizarse en `examples.j2`."""

    number: int
    meeting_summary: str
    items: tuple[str, ...]
    plan_json: str


class UnknownPromptVersionError(ValueError):
    """La versión de prompt no cumple `v<N>` o no existe en `app/prompts/`."""


def validate_version(version: str) -> str:
    """Asegura que la versión siga la convención `v1`, `v2`, ... y evita rutas fuera de `app/prompts/`."""
    if not _VERSION_RE.match(version):
        raise UnknownPromptVersionError(
            f"Versión de prompt inválida: {version!r}. Usa el formato 'v1', 'v2', etc."
        )
    return version


def available_versions(prompt_name: str = "estimation") -> tuple[str, ...]:
    """Versiones disponibles en disco para `prompt_name`, ordenadas numéricamente."""
    base = PROMPTS_DIR / prompt_name
    if not base.is_dir():
        return ()
    versions = [
        entry.name
        for entry in base.iterdir()
        if entry.is_dir() and _VERSION_RE.match(entry.name) and (entry / "system.j2").is_file()
    ]
    return tuple(sorted(versions, key=lambda item: int(item[1:])))


def ensure_prompt_version(prompt_name: str, version: str) -> str:
    """Valida el formato de `version` y comprueba que exista en `app/prompts/<prompt_name>/`."""
    validate_version(version)
    known = available_versions(prompt_name)
    if version not in known:
        options = ", ".join(known) if known else "ninguna"
        raise UnknownPromptVersionError(
            f"No existe la versión de prompt {version!r} para '{prompt_name}'. Versiones disponibles: {options}."
        )
    return version


def _format_work_item(index: int, name: str, hours: dict[str, int]) -> str:
    detail = ", ".join(f"{role} {value}" for role, value in hours.items())
    return f"{index}. {name}: {number(sum(hours.values()))} h ({detail})"


def build_reference_view(index: int, example: ReferenceEstimation) -> ReferenceProjectView:
    """Prepara una referencia calculada en Python para `examples.j2`."""
    items = tuple(
        _format_work_item(item_index, line.name, line.hours)
        for item_index, line in enumerate(work_items(example.hours), start=1)
    )
    return ReferenceProjectView(
        number=index,
        meeting_summary=example.meeting_summary,
        items=items,
        plan_json=example.plan.model_dump_json(indent=2),
    )


def build_reference_views(
    examples: Sequence[ReferenceEstimation] = ESTIMATION_EXAMPLES,
) -> tuple[ReferenceProjectView, ...]:
    """Prepara las referencias calculadas en Python para el bucle `{% for %}` de `examples.j2`."""
    return tuple(build_reference_view(index, example) for index, example in enumerate(examples, start=1))


def render_reference_example(
    index: int,
    example: ReferenceEstimation,
    version: str = DEFAULT_PROMPT_VERSION,
) -> str:
    """Renderiza un bloque `<example>` individual desde `examples.j2` (para `GET /api/v1/context`)."""
    ensure_prompt_version("estimation", version)
    template = _env.get_template(f"estimation/{version}/examples.j2")
    rendered = template.render(reference_projects=(build_reference_view(index, example),)).strip()
    return rendered.removeprefix("<reference_projects>\n").removesuffix("\n</reference_projects>").strip()


def _format_component(component: Component) -> str:
    lines = [f"- {component.id}: {component.name}. Incluye: {component.includes}."]
    if component.size_criteria:
        criteria = "; ".join(f"{size}: {text}" for size, text in component.size_criteria.items())
        lines.append(f"  Tamaños: {criteria}.")
    if not component.sized:
        lines.append("  El tamaño no cambia sus horas.")
    if component.needs_review:
        lines.append("  Sin horas de referencia: pon tú las horas por perfil; nunca las dejes vacías.")
    return "\n".join(lines)


def _format_catalog() -> str:
    general = "; ".join(f"{size}: {text}" for size, text in SIZE_CRITERIA.items())
    blocks = ["# Catálogo de componentes", f"Tamaños generales: {general}."]
    families: dict[str, list[Component]] = {}
    for component in COMPONENTS.values():
        families.setdefault(component.family, []).append(component)
    for family, components in families.items():
        blocks.append(f"## {family}")
        blocks.extend(_format_component(component) for component in components)
    blocks.append(f"- {CUSTOM}: lo que no encaja en ningún componente. Pon tú las horas.")
    blocks.append("# Tipos de producto de RR. HH.")
    blocks.extend(
        f"- {product.id}: {product.name.rstrip('.')}. Componentes habituales: "
        f"{', '.join(product.components)}."
        for product in PRODUCT_TYPES.values()
    )
    return "\n".join(blocks)


def render_estimation_system(
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
    *,
    version: str = DEFAULT_PROMPT_VERSION,
    examples: Sequence[ReferenceEstimation] = ESTIMATION_EXAMPLES,
    project_metadata: ProjectMetadata | None = None,
) -> str:
    """Renderiza solo el system prompt del plan de estimación."""
    ensure_prompt_version("estimation", version)
    template = _env.get_template(f"estimation/{version}/system.j2")
    return template.render(
        reference_projects=build_reference_views(examples),
        hours_per_week=HOURS_PER_WEEK,
        contingency=pct(CONTINGENCY_RATE, 0),
        weekly_base_hours=WEEKLY_BASE_HOURS,
        detail_level=detail_level.value,
        output_format=output_format.value,
        project_metadata=project_metadata,
    ).strip()


def render_estimation_prompt(
    request: EstimateRequest | None = None,
    version: str = DEFAULT_PROMPT_VERSION,
    *,
    transcription: str,
    inventory_text: str,
    scope_changes: str | None = None,
    detail_level: DetailLevel | None = None,
    output_format: OutputFormat | None = None,
    examples: Sequence[ReferenceEstimation] = ESTIMATION_EXAMPLES,
    project_metadata: ProjectMetadata | None = None,
    attached_documents: Sequence[ExtractedAttachment] = (),
) -> tuple[str, str]:
    """Renderiza `(system, user)` para el plan de estimación desde `app/prompts/estimation/<version>/`.

    Acepta un `EstimateRequest` (como pide el contrato de la API) y/o overrides explícitos de
    `detail_level` y `output_format`. Emite `prompt.rendered` con versión y huella sin datos sensibles.
    """
    ensure_prompt_version("estimation", version)
    resolved_detail = detail_level or (request.detail_level if request is not None else DetailLevel.MEDIUM)
    resolved_format = output_format or (request.output_format if request is not None else OutputFormat.PHASES_TABLE)
    system = render_estimation_system(
        resolved_detail,
        resolved_format,
        version=version,
        examples=examples,
        project_metadata=project_metadata,
    )
    user_template = _env.get_template(f"estimation/{version}/user.j2")
    user = user_template.render(
        transcription=transcription,
        inventory_text=inventory_text,
        scope_changes=scope_changes,
        attached_documents=tuple(attached_documents),
    ).strip()
    log_event(
        logger,
        "prompt.rendered",
        prompt="estimation",
        version=version,
        prompt_hash=fingerprint(system),
        detail_level=resolved_detail.value,
        output_format=resolved_format.value,
        has_project_metadata=bool(project_metadata and project_metadata.has_facts),
        attachments_count=len(attached_documents),
    )
    return system, user


def render_inventory_system(
    version: str = DEFAULT_PROMPT_VERSION,
    *,
    project_metadata: ProjectMetadata | None = None,
) -> str:
    """Renderiza solo el system prompt del inventario de alcance."""
    ensure_prompt_version("inventory", version)
    platforms = "; ".join(f"{key} ({name})" for key, name in PLATFORM_NAMES.items())
    template = _env.get_template(f"inventory/{version}/system.j2")
    return template.render(
        roles=", ".join(ROLES),
        platforms=platforms,
        checklist_items=list(CHECKLIST.values()),
        conventions=list(CONVENTIONS),
        catalog_text=_format_catalog(),
        project_metadata=project_metadata,
    ).strip()


def render_inventory_prompt(
    transcription: str,
    scope_changes: str | None = None,
    version: str = DEFAULT_PROMPT_VERSION,
    *,
    project_metadata: ProjectMetadata | None = None,
    attached_documents: Sequence[ExtractedAttachment] = (),
) -> tuple[str, str]:
    """Renderiza `(system, user)` para el inventario de alcance desde `app/prompts/inventory/<version>/`."""
    ensure_prompt_version("inventory", version)
    system = render_inventory_system(version=version, project_metadata=project_metadata)
    user_template = _env.get_template(f"inventory/{version}/user.j2")
    user = user_template.render(
        transcription=transcription,
        scope_changes=scope_changes,
        attached_documents=tuple(attached_documents),
    ).strip()
    log_event(
        logger,
        "prompt.rendered",
        prompt="inventory",
        version=version,
        prompt_hash=fingerprint(system),
        has_project_metadata=bool(project_metadata and project_metadata.has_facts),
        attachments_count=len(attached_documents),
    )
    return system, user


def render_metadata_prompt(
    current_metadata: ProjectMetadata,
    *,
    user_turn: str,
    assistant_summary: str,
    version: str = DEFAULT_PROMPT_VERSION,
) -> tuple[str, str]:
    """Renderiza `(system, user)` ligero para el extractor LLM de `ProjectMetadata` (sin contexto CAG)."""
    ensure_prompt_version("metadata", version)
    system = _env.get_template(f"metadata/{version}/system.j2").render().strip()
    user = _env.get_template(f"metadata/{version}/user.j2").render(
        current_metadata_json=current_metadata.model_dump_json(indent=2),
        user_turn=user_turn,
        assistant_summary=assistant_summary,
    ).strip()
    log_event(
        logger,
        "prompt.rendered",
        prompt="metadata",
        version=version,
        prompt_hash=fingerprint(system),
    )
    return system, user


def render_missing_hours_system(version: str = DEFAULT_PROMPT_VERSION) -> str:
    """Renderiza solo el system prompt de la llamada que completa horas faltantes."""
    ensure_prompt_version("missing_hours", version)
    sizes = "; ".join(f"{size}: {text}" for size, text in SIZE_CRITERIA.items())
    template = _env.get_template(f"missing_hours/{version}/system.j2")
    return template.render(roles=", ".join(ROLES), sizes=sizes).strip()


def render_missing_hours_prompt(
    base_message: str,
    missing_text: str,
    version: str = DEFAULT_PROMPT_VERSION,
) -> tuple[str, str]:
    """Renderiza `(system, user)` para completar horas faltantes desde `app/prompts/missing_hours/<version>/`."""
    ensure_prompt_version("missing_hours", version)
    system = render_missing_hours_system(version=version)
    user_template = _env.get_template(f"missing_hours/{version}/user.j2")
    user = user_template.render(base_message=base_message, missing_text=missing_text).strip()
    log_event(
        logger,
        "prompt.rendered",
        prompt="missing_hours",
        version=version,
        prompt_hash=fingerprint(system),
    )
    return system, user
