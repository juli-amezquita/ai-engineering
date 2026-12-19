"""Tests rápidos de contrato para el versionado real de plantillas (`v1/` frente a `v2/`)."""

import re
from pathlib import Path

import pytest

from app.prompts.loader import (
    UnknownPromptVersionError,
    available_versions,
    render_estimation_prompt,
    render_estimation_system,
)
from app.schemas.estimation import DetailLevel, OutputFormat
from app.services.tracing import fingerprint

PROMPTS_V2_DIR = Path(__file__).resolve().parents[2] / "app" / "prompts" / "estimation" / "v2"


def test_available_versions_lists_v1_and_v2():
    assert available_versions("estimation") == ("v1", "v2")


def test_v2_adds_explicit_scope_and_privacy_guardrail_block():
    v1 = render_estimation_system(version="v1")
    v2 = render_estimation_system(version="v2")
    assert "<scope>" not in v1
    assert "<scope>" in v2
    assert "</scope>" in v2
    assert "[EMAIL_REDACTADO]" in v2
    # Huellas distintas garantizan invalidación natural en caché exacta
    assert fingerprint(v1) != fingerprint(v2)


def test_v2_preserves_byte_identical_fixed_prefix_before_output_preferences():
    prefixes = {
        render_estimation_system(detail, fmt, version="v2").split("<output_preferences>")[0]
        for detail in DetailLevel
        for fmt in OutputFormat
    }
    assert len(prefixes) == 1
    prefix = next(iter(prefixes))
    assert "<instructions>" in prefix
    assert "<reference_projects>" in prefix
    assert "<scope>" in prefix


def test_v2_renders_user_blocks_and_output_conditionals():
    system, user = render_estimation_prompt(
        version="v2",
        transcription="Reunión sobre portal de seguridad MSHA.",
        inventory_text="1. Portal: 100 h",
        scope_changes="Incluir inglés y español.",
        detail_level=DetailLevel.DETAILED,
        output_format=OutputFormat.LINE_ITEMS,
    )
    assert "<transcripcion>\nReunión sobre portal de seguridad MSHA.\n</transcripcion>" in user
    assert "<inventario>\n1. Portal: 100 h\n</inventario>" in user
    assert "<cambios_de_alcance>\nIncluir inglés y español.\n</cambios_de_alcance>" in user
    assert "Formato preferido (`line_items`)" in system
    assert "Formato preferido (`phases_table`)" not in system
    assert "criterio de mitigación" in system


def test_v2_contains_zero_arithmetic_inside_jinja_expressions():
    expr_re = re.compile(r"\{\{(.*?)\}\}", re.DOTALL)
    arith_re = re.compile(r"[+\-*/%]")
    for path in sorted(PROMPTS_V2_DIR.glob("*.j2")):
        content = path.read_text(encoding="utf-8")
        for expr in expr_re.findall(content):
            assert not arith_re.search(expr), f"Aritmética prohibida en {path.name}: {expr!r}"


@pytest.mark.parametrize("bad_version", ["v99", "latest", "../v1", "1"])
def test_unknown_or_invalid_prompt_version_raises_error(bad_version):
    with pytest.raises(UnknownPromptVersionError):
        render_estimation_system(version=bad_version)
