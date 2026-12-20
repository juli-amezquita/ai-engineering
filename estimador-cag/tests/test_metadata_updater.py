"""Tests unitarios del actualizador híbrido de `ProjectMetadata` y render condicional (Parte 2)."""

import asyncio
from collections.abc import Mapping, Sequence

from app.context.examples import ESTIMATION_EXAMPLES
from app.prompts.loader import (
    render_estimation_prompt,
    render_estimation_system,
    render_inventory_prompt,
    render_metadata_prompt,
)
from app.schemas.estimation import DetailLevel, OutputFormat
from app.schemas.inventory import Deadline, Requirement, ScopeInventory
from app.schemas.sessions import ProjectMetadata
from app.services.attachments import ExtractedAttachment
from app.services.llm_port import CallUsage, ChatTurn, ProviderUnavailableError, T, TextCallback
from app.services.metadata_updater import (
    extract_pipeline_metadata,
    reconcile_metadata,
    update_project_metadata,
)


def _sample_draft(project_name: str = "Plataforma MSHA Canteras"):
    return ESTIMATION_EXAMPLES[0].draft.model_copy(update={"project_name": project_name})


class FakeMetadataLLM:
    """Fake ligero de `StructuredLLM` para probar la capa LLM y el fallback del actualizador."""

    def __init__(self, response: ProjectMetadata | Exception) -> None:
        self.response = response
        self.calls: list[tuple[str, str]] = []

    @property
    def identity(self) -> Mapping[str, object]:
        return {"provider": "anthropic", "model": "claude-haiku-5-5"}

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        schema: type[T],
        *,
        label: str,
        on_text: TextCallback | None = None,
        prompt_version: str = "",
        history: Sequence[ChatTurn] = (),
    ) -> tuple[T, CallUsage]:
        self.calls.append((system_prompt, user_message))
        if isinstance(self.response, Exception):
            raise self.response
        usage = CallUsage(
            model="claude-haiku-5-5",
            input_tokens=220,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            output_tokens=90,
            latency_ms=150,
            label=label,
            provider="anthropic",
            requested_model="claude-haiku-5-5",
            prompt_version=prompt_version,
        )
        return self.response, usage  # type: ignore[return-value]


def _sample_inventory() -> ScopeInventory:
    return ScopeInventory(
        is_software_project=True,
        not_software_reason="",
        product_types=["formacion"],
        platform="web_y_movil",
        platform_reason="App móvil offline y panel web",
        open_questions=[],
        requirements=[
            Requirement(
                description="App offline de formación MSHA",
                status="acordado",
                depends_on=[],
                evidence="Quieren app offline para tablet",
                component="modo_sin_conexion",
                size="M",
                quantity=1,
                size_reason="Tamaño medio",
                custom_hours=[],
            ),
            Requirement(
                description="Módulo de nómina integrado",
                status="excluido",
                depends_on=[],
                evidence="Nómina queda fuera de esta fase",
                component="integracion_servicio_externo",
                size="S",
                quantity=1,
                size_reason="Excluido",
                custom_hours=[],
            ),
        ],
        missing_data=[],
        deadline=Deadline(amount=4, unit="meses", evidence="en unos cuatro meses"),
    )


def test_pipeline_extraction_captures_project_name_scope_exclusions_and_deadline():
    inventory = _sample_inventory()
    draft = _sample_draft(project_name="Plataforma MSHA Canteras")

    extracted = extract_pipeline_metadata(inventory, draft)
    assert extracted.project_name == "Plataforma MSHA Canteras"
    assert extracted.agreed_scope == ["App offline de formación MSHA"]
    assert extracted.rejected_options == ["Módulo de nómina integrado"]
    assert extracted.explicit_constraints == ["Plazo solicitado: 4 meses (17 semanas)"]


def test_hybrid_updater_merges_llm_and_pipeline_and_enforces_forgetting_policy():
    current = ProjectMetadata(
        project_name="Proyecto Inicial",
        assumed_team_size=4,
        mentioned_technologies=["Firebase", "React"],
        agreed_scope=["App móvil con Firebase", "Panel web"],
        explicit_constraints=["Plazo solicitado: 3 meses (13 semanas)"],
    )
    llm_output = ProjectMetadata(
        project_name="Portal MSHA v2",
        assumed_team_size=6,
        # Incluso si el LLM olvidó limpiar Firebase de mentioned_technologies, la Capa 3 lo resuelve.
        mentioned_technologies=["Firebase", "React", "Supabase", "FastAPI"],
        agreed_scope=["App móvil con Firebase", "Panel web"],
        explicit_constraints=["Presupuesto máximo: 80,000 USD", "Cumplimiento CCPA"],
        rejected_options=["Firebase"],
    )
    fake_llm = FakeMetadataLLM(llm_output)
    inventory = _sample_inventory()
    draft = _sample_draft(project_name="Plataforma MSHA Canteras")

    result = asyncio.run(
        update_project_metadata(
            current,
            user_turn="Al final somos 6 personas, ya no vamos a usar Firebase, pásalo a Supabase y FastAPI.",
            assistant_summary="Estimación actualizada con nuevo plazo de 4 meses.",
            inventory=inventory,
            draft=draft,
            llm=fake_llm,
        )
    )

    assert result.used_llm is True
    assert result.call is not None
    assert len(fake_llm.calls) == 1
    # El prompt del extractor es ligero y no arrastra el bloque CAG de referencias
    assert "<reference_projects>" not in fake_llm.calls[0][0]
    assert result.metadata.project_name == "Portal MSHA v2"
    assert result.metadata.assumed_team_size == 6
    # Política 1 de olvido: Firebase sale de tecnologías y alcance activo y queda en rejected_options
    assert "Firebase" not in result.metadata.mentioned_technologies
    assert "Supabase" in result.metadata.mentioned_technologies
    assert "FastAPI" in result.metadata.mentioned_technologies
    assert all("Firebase" not in item for item in result.metadata.agreed_scope)
    assert "App offline de formación MSHA" in result.metadata.agreed_scope
    assert "Firebase" in result.metadata.rejected_options
    assert "Módulo de nómina integrado" in result.metadata.rejected_options
    # El plazo nuevo sustituye al antiguo en explicit_constraints
    assert "Plazo solicitado: 4 meses (17 semanas)" in result.metadata.explicit_constraints
    assert "Plazo solicitado: 3 meses (13 semanas)" not in result.metadata.explicit_constraints
    assert "Presupuesto máximo: 80,000 USD" in result.metadata.explicit_constraints


def test_hybrid_updater_degrades_gracefully_to_deterministic_heuristic_when_llm_fails(caplog):
    caplog.set_level("WARNING")
    current = ProjectMetadata(
        assumed_team_size=3,
        mentioned_technologies=["Rails", "PostgreSQL"],
    )
    failing_llm = FakeMetadataLLM(ProviderUnavailableError("saturado", provider="anthropic", status_code=529))
    inventory = _sample_inventory()
    draft = _sample_draft(project_name="Portal MSHA")

    result = asyncio.run(
        update_project_metadata(
            current,
            user_turn="Somos 5 personas, ya no vamos a usar Rails y vamos con Python y FastAPI. Presupuesto máximo 60k USD.",
            assistant_summary="Plan generado.",
            inventory=inventory,
            draft=draft,
            llm=failing_llm,
        )
    )

    assert result.used_llm is False
    assert result.call is None
    assert result.fallback_reason == "ProviderUnavailableError"
    assert result.metadata.project_name == "Portal MSHA"
    assert result.metadata.assumed_team_size == 5
    assert "Rails" not in result.metadata.mentioned_technologies
    assert "Rails" in result.metadata.rejected_options
    assert "Python" in result.metadata.mentioned_technologies
    assert "FastAPI" in result.metadata.mentioned_technologies
    assert any("Presupuesto máximo" in c for c in result.metadata.explicit_constraints)
    assert any(record.getMessage() == "metadata.extractor.fallback" for record in caplog.records)


def test_project_metadata_renders_at_tail_without_breaking_cached_prefix():
    metadata = ProjectMetadata(
        project_name="Portal Seguridad Canteras",
        assumed_team_size=5,
        mentioned_technologies=["FastAPI", "PostgreSQL"],
        agreed_scope=["Panel EHS"],
        explicit_constraints=["Plazo de 16 semanas"],
        rejected_options=["Firebase"],
    )
    attachment = ExtractedAttachment(
        filename="especificacion.pdf",
        media_type="application/pdf",
        text="Requisitos adicionales del documento PDF.",
        chars_extracted=41,
    )

    base_v2 = render_estimation_system(DetailLevel.MEDIUM, OutputFormat.PHASES_TABLE, version="v2")
    with_meta_v2, user_v2 = render_estimation_prompt(
        version="v2",
        transcription="Transcripción base de prueba.",
        inventory_text="1. Panel EHS: 80 h",
        project_metadata=metadata,
        attached_documents=(attachment,),
    )

    # El prefijo anterior a <output_preferences> es idéntico byte a byte (protege caché de prefijo)
    assert base_v2.split("<output_preferences>")[0] == with_meta_v2.split("<output_preferences>")[0]
    assert "<project_metadata>" not in base_v2
    assert "<project_metadata>" in with_meta_v2
    assert with_meta_v2.index("</output_preferences>") < with_meta_v2.index("<project_metadata>")
    assert "Portal Seguridad Canteras" in with_meta_v2
    assert "Opciones descartadas" in with_meta_v2
    assert "Firebase" in with_meta_v2
    assert '<document name="especificacion.pdf">' in user_v2
    assert "Requisitos adicionales del documento PDF." in user_v2

    inv_system, inv_user = render_inventory_prompt(
        "Transcripción base.",
        project_metadata=metadata,
        attached_documents=(attachment,),
    )
    assert "<project_metadata>" in inv_system
    assert inv_system.index("</catalog>") < inv_system.index("<project_metadata>")
    assert '<document name="especificacion.pdf">' in inv_user

    meta_sys, meta_user = render_metadata_prompt(
        metadata,
        user_turn="Cambiamos a 6 personas.",
        assistant_summary="Resumen.",
    )
    assert "ProjectMetadata" in meta_sys
    assert "Portal Seguridad Canteras" in meta_user
    assert "Cambiamos a 6 personas." in meta_user


def test_reconcile_metadata_handles_empty_current_and_empty_pipeline():
    merged = reconcile_metadata(
        ProjectMetadata(),
        pipeline=ProjectMetadata(),
        extracted=ProjectMetadata(mentioned_technologies=["Python"]),
        used_llm=True,
    )
    assert merged.mentioned_technologies == ["Python"]
    assert merged.has_facts is True
