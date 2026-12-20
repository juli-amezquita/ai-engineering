"""Actualizador híbrido de `ProjectMetadata` en tres capas (Sesión 5, Paso 4).

Combina precisión determinista y comprensión del lenguaje libre sin comprometer la integridad de
la memoria de la sesión:
1. **Capa 1 · Base determinista del propio pipeline (`extract_pipeline_metadata`):** aprovecha los
   objetos tipados que el estimador ya generó en el turno (`ScopeInventory` y `EstimationDraft`):
   `project_name`, requisitos `acordado` (`agreed_scope`), requisitos `excluido` (`rejected_options`)
   y `deadline` (`explicit_constraints`). Costo cero y consistencia garantizada con lo presupuestado.
2. **Capa 2 · Extractor LLM ligero (`StructuredLLM` con `app/prompts/metadata/v1/`):** llamada corta
   sin el bloque CAG de ~18.500 tokens que captura matices del lenguaje natural (ES/EN):
   `mentioned_technologies`, `assumed_team_size`, restricciones de negocio (`explicit_constraints`)
   y revisiones o descartes coloquiales (`rejected_options`). Si la llamada falla o no está
   disponible, cae con degradación elegante a una heurística determinista en Python.
3. **Capa 3 · Validador y reconciliador determinista (`reconcile_metadata`):** aplica cotas
   plausibles en Pydantic, deduplica y ejecuta la **Política 1 de olvido** (todo lo que figure en
   `rejected_options` se retira de `mentioned_technologies` y `agreed_scope` para eliminar
   contradicciones internas).
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass

from pydantic import ValidationError

from app.logging_config import log_event
from app.prompts.loader import render_metadata_prompt
from app.schemas.draft import EstimationDraft
from app.schemas.inventory import ScopeInventory
from app.schemas.sessions import ProjectMetadata
from app.services.llm_port import CallUsage, LLMError, StructuredLLM

logger = logging.getLogger(__name__)

METADATA_PROMPT_VERSION = "v1"
METADATA_CALL_LABEL = "Memoria del proyecto"

# Vocabulario de tecnologías de respaldo para la heurística determinista cuando el extractor LLM falla.
_KNOWN_TECHNOLOGIES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.IGNORECASE))
    for name in (
        "React Native",
        "Next.js",
        "Node.js",
        "Vertex AI",
        "Power BI",
        "FastAPI",
        "PostgreSQL",
        "TypeScript",
        "JavaScript",
        "Kubernetes",
        "Python",
        "Django",
        "Rails",
        "React",
        "Angular",
        "Vue",
        "Flutter",
        "Swift",
        "Kotlin",
        "Redis",
        "Docker",
        "GraphQL",
        "Firebase",
        "Supabase",
        "Stripe",
        "Polars",
        "DuckDB",
        "Ollama",
        "AWS",
        "GCP",
        "Azure",
    )
)

_TEAM_SIZE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?:equipo\s+(?:de|es\s+de|será\s+de)|somos(?:\s+un\s+equipo\s+de)?|team\s+(?:size\s+)?(?:of|is)\s+)"
        r"\s*(\d{1,3})\s*(?:personas|devs|desarrolladores|ingenieros|miembros|developers|engineers|people|members)?\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(\d{1,3})\s+(?:personas\s+en\s+el\s+equipo|desarrolladores|developers|engineers)\b",
        re.IGNORECASE,
    ),
)

_REJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?:ya\s+no\s+(?:vamos\s+a\s+usar|usamos|usaremos|queremos)|descarta(?:mos)?|descartamos\s+usar|"
        r"no\s+vamos\s+con|deja\s+fuera|drop|no\s+longer\s+use|stop\s+using|instead\s+of)\s+"
        r"([A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .+/_-]{2,60}?)(?=[.,;\n]|(?:\s+(?:y|e|pero|sino|and|but|vamos|usaremos|we)\b)|$)",
        re.IGNORECASE,
    ),
)

_BUDGET_PATTERN = re.compile(
    r"(?:presupuesto\s+(?:máximo|tope|límite|de)|budget\s+(?:cap|limit|of)\s*(?:is\s*)?)"
    r"\s*((?:\$|USD\s*)?\d[\d.,]*(?:\s*[kK]|\s*(?:USD|dólares|dolares))?)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class MetadataUpdateResult:
    """Resultado de actualizar `ProjectMetadata` en un turno, incluyendo telemetría del extractor."""

    metadata: ProjectMetadata
    call: CallUsage | None = None
    used_llm: bool = False
    fallback_reason: str | None = None


def extract_pipeline_metadata(
    inventory: ScopeInventory | None,
    draft: EstimationDraft | None,
) -> ProjectMetadata:
    """Capa 1: hechos deterministas extraídos del `ScopeInventory` y `EstimationDraft` del turno."""
    project_name = draft.project_name.strip() if draft is not None and draft.project_name.strip() else None
    agreed_scope: list[str] = []
    rejected_options: list[str] = []
    explicit_constraints: list[str] = []

    if inventory is not None:
        for req in inventory.requirements:
            if req.status == "acordado":
                agreed_scope.append(req.description)
            elif req.status == "excluido":
                rejected_options.append(req.description)
        if inventory.deadline is not None:
            explicit_constraints.append(
                f"Plazo solicitado: {inventory.deadline.amount} {inventory.deadline.unit} "
                f"({inventory.deadline.weeks} semanas)"
            )

    return ProjectMetadata(
        project_name=project_name,
        agreed_scope=agreed_scope,
        explicit_constraints=explicit_constraints,
        rejected_options=rejected_options,
    )


def extract_heuristic_metadata(current: ProjectMetadata, user_turn: str) -> ProjectMetadata:
    """Heurística determinista de respaldo si el extractor LLM no corre o falla."""
    team_size = current.assumed_team_size
    for pattern in _TEAM_SIZE_PATTERNS:
        match = pattern.search(user_turn)
        if match:
            candidate = int(match.group(1))
            if 1 <= candidate <= 200:
                team_size = candidate
                break

    rejected = list(current.rejected_options)
    newly_rejected_lower: set[str] = set()
    for pattern in _REJECTION_PATTERNS:
        for match in pattern.finditer(user_turn):
            phrase = match.group(1).strip(" .,:;\"'")
            if phrase:
                rejected.append(phrase)
                newly_rejected_lower.add(phrase.casefold())

    technologies = list(current.mentioned_technologies)
    for tech_name, tech_pattern in _KNOWN_TECHNOLOGIES:
        if tech_pattern.search(user_turn):
            if not any(_matches_rejected(tech_name, r) for r in newly_rejected_lower):
                technologies.append(tech_name)

    constraints = list(current.explicit_constraints)
    budget_match = _BUDGET_PATTERN.search(user_turn)
    if budget_match:
        constraints.append(f"Presupuesto máximo: {budget_match.group(1).strip()}")

    return ProjectMetadata(
        project_name=current.project_name,
        assumed_team_size=team_size,
        mentioned_technologies=technologies,
        agreed_scope=list(current.agreed_scope),
        explicit_constraints=constraints,
        rejected_options=rejected,
    )


def _matches_rejected(item: str, rejected: str) -> bool:
    """Comprueba si `item` entra en conflicto directo con una opción descartada."""
    item_norm = item.casefold().strip()
    rej_norm = rejected.casefold().strip()
    if not item_norm or not rej_norm:
        return False
    if item_norm == rej_norm:
        return True
    # Coincidencia por palabra completa cuando una opción corta (p. ej. "Firebase" o "Rails")
    # figura dentro de la descripción o la frase descartada.
    shorter, longer = (item_norm, rej_norm) if len(item_norm) <= len(rej_norm) else (rej_norm, item_norm)
    if len(shorter) >= 3 and re.search(rf"(?<!\w){re.escape(shorter)}(?!\w)", longer):
        return True
    return False


def _replace_deadline_if_updated(constraints: list[str], pipeline_constraints: list[str]) -> list[str]:
    has_new_deadline = any(c.startswith("Plazo solicitado:") for c in pipeline_constraints)
    if not has_new_deadline:
        return [*constraints, *pipeline_constraints]
    filtered = [c for c in constraints if not c.startswith("Plazo solicitado:")]
    return [*filtered, *pipeline_constraints]


def reconcile_metadata(
    current: ProjectMetadata,
    *,
    pipeline: ProjectMetadata,
    extracted: ProjectMetadata,
    used_llm: bool,
) -> ProjectMetadata:
    """Capa 3: fusiona fuentes, valida con Pydantic y aplica la Política 1 de olvido."""
    # Nombre del proyecto: prioriza el nombre fijado o preservado por el extractor semántico, y si
    # el usuario no dio uno explícito, adopta el del plan estructurado del pipeline.
    if used_llm and extracted.project_name:
        project_name = extracted.project_name
    else:
        project_name = current.project_name or extracted.project_name or pipeline.project_name

    # Tamaño de equipo: el último valor explícito válido reemplaza al anterior.
    assumed_team_size = (
        extracted.assumed_team_size
        if extracted.assumed_team_size is not None
        else current.assumed_team_size
    )

    # Opciones rechazadas: conserva lo extraído y añade exclusiones deterministas del inventario.
    base_rejected = list(extracted.rejected_options) if used_llm else [*current.rejected_options, *extracted.rejected_options]
    rejected_options = [*base_rejected, *pipeline.rejected_options]

    # Restricciones explícitas: conserva/actualiza y sustituye plazo si cambió en el inventario.
    base_constraints = (
        list(extracted.explicit_constraints)
        if used_llm
        else [*current.explicit_constraints, *extracted.explicit_constraints]
    )
    explicit_constraints = _replace_deadline_if_updated(base_constraints, pipeline.explicit_constraints)

    # Tecnologías y alcance activo: aplica Política 1 de olvido contra `rejected_options`.
    raw_technologies = (
        list(extracted.mentioned_technologies)
        if used_llm
        else [*current.mentioned_technologies, *extracted.mentioned_technologies]
    )
    mentioned_technologies = [
        tech
        for tech in raw_technologies
        if not any(_matches_rejected(tech, rej) for rej in rejected_options)
    ]

    raw_scope = (
        [*extracted.agreed_scope, *pipeline.agreed_scope]
        if used_llm
        else [*current.agreed_scope, *extracted.agreed_scope, *pipeline.agreed_scope]
    )
    agreed_scope = [
        item
        for item in raw_scope
        if not any(_matches_rejected(item, rej) for rej in rejected_options)
    ]

    return ProjectMetadata(
        project_name=project_name,
        assumed_team_size=assumed_team_size,
        mentioned_technologies=mentioned_technologies,
        agreed_scope=agreed_scope,
        explicit_constraints=explicit_constraints,
        rejected_options=rejected_options,
    )


async def update_project_metadata(
    current: ProjectMetadata,
    *,
    user_turn: str,
    assistant_summary: str,
    inventory: ScopeInventory | None = None,
    draft: EstimationDraft | None = None,
    llm: StructuredLLM | None = None,
) -> MetadataUpdateResult:
    """Actualiza `ProjectMetadata` con el enfoque híbrido de 3 capas y degradación elegante."""
    pipeline = extract_pipeline_metadata(inventory, draft)

    if llm is None:
        heuristic = extract_heuristic_metadata(current, user_turn)
        merged = reconcile_metadata(current, pipeline=pipeline, extracted=heuristic, used_llm=False)
        return MetadataUpdateResult(metadata=merged, call=None, used_llm=False, fallback_reason="llm_disabled")

    system_prompt, user_prompt = render_metadata_prompt(
        current,
        user_turn=user_turn,
        assistant_summary=assistant_summary,
        version=METADATA_PROMPT_VERSION,
    )
    try:
        extracted, call = await llm.call(
            system_prompt,
            user_prompt,
            ProjectMetadata,
            label=METADATA_CALL_LABEL,
            prompt_version=METADATA_PROMPT_VERSION,
        )
    except (LLMError, ValidationError, ValueError, RuntimeError) as error:
        reason = type(error).__name__
        log_event(
            logger,
            "metadata.extractor.fallback",
            logging.WARNING,
            error=reason,
        )
        heuristic = extract_heuristic_metadata(current, user_turn)
        merged = reconcile_metadata(current, pipeline=pipeline, extracted=heuristic, used_llm=False)
        return MetadataUpdateResult(
            metadata=merged,
            call=None,
            used_llm=False,
            fallback_reason=reason,
        )

    merged = reconcile_metadata(current, pipeline=pipeline, extracted=extracted, used_llm=True)
    log_event(
        logger,
        "metadata.updated",
        used_llm=True,
        has_facts=merged.has_facts,
        technologies_count=len(merged.mentioned_technologies),
        scope_count=len(merged.agreed_scope),
        constraints_count=len(merged.explicit_constraints),
        rejected_count=len(merged.rejected_options),
    )
    return MetadataUpdateResult(metadata=merged, call=call, used_llm=True)
