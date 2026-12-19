"""Tests de contrato para las plantillas Jinja2 versionadas (`v1/`).

Estos tests prueban las plantillas y el `loader.py`, no el modelo: corren en milisegundos, sin API
key y sin tocar APIs externas. Verifican:
1. Que el render incluye literalmente la entrada dentro de sus bloques delimitadores XML.
2. Que cada `output_format` activa solo sus instrucciones y excluye las de los demás formatos.
3. Que `detail_level=detailed` incluye las asunciones por etapa y `summary`/`medium` no.
4. Que `examples.j2` incluye las 3 referencias calculadas en Python (`app/context/examples.py`).
5. Que el prefijo fijo de `system.j2` es idéntico byte a byte entre preferencias (caché de prefijo).
6. Que `StrictUndefined` falla ante variables faltantes y que `version` valida `^v\\d+$`.
7. Que ninguna plantilla `.j2` contiene operadores aritméticos dentro de `{{ ... }}`.
8. Que `inventory/v1` y `missing_hours/v1` renderizan correctamente y el log no filtra PII.
"""

import re
from uuid import uuid4

import pytest
from jinja2 import UndefinedError

from app.context.examples import ESTIMATION_EXAMPLES
from app.prompts.loader import (
    PROMPTS_DIR,
    UnknownPromptVersionError,
    _env,
    render_estimation_prompt,
    render_inventory_prompt,
    render_missing_hours_prompt,
)
from app.schemas.estimation import DetailLevel, EstimateRequest, OutputFormat
from app.services.tracing import fingerprint

SAMPLE_TRANSCRIPTION = (
    "Reunión con la directora de RR. HH. para construir una app de formación MSHA en tablets "
    "sin conexión para 350 operadores en nueve canteras de California."
)
SAMPLE_INVENTORY = (
    "Plataforma: Móvil (iOS y Android).\n\n"
    "## Partidas de trabajo\n"
    "1. Descubrimiento: 120 h (PM 40, Arquitectura 40, Diseño 40)"
)


def _request(
    detail_level: DetailLevel = DetailLevel.MEDIUM,
    output_format: OutputFormat = OutputFormat.PHASES_TABLE,
) -> EstimateRequest:
    return EstimateRequest(
        estimation_id=uuid4(),
        detail_level=detail_level,
        output_format=output_format,
    )


# ---------------------------------------------------------------------------
# 1. Los tres tests obligatorios del enunciado (Parte 4)
# ---------------------------------------------------------------------------


def test_user_prompt_includes_literal_transcription_and_inventory_blocks():
    _, user = render_estimation_prompt(
        _request(),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    assert f"<transcripcion>\n{SAMPLE_TRANSCRIPTION}\n</transcripcion>" in user
    assert f"<inventario>\n{SAMPLE_INVENTORY}\n</inventario>" in user
    assert "<cambios_de_alcance>" not in user

    _, user_with_changes = render_estimation_prompt(
        _request(),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
        scope_changes="Incluir producción de videos en español.",
    )
    assert "<cambios_de_alcance>\nIncluir producción de videos en español.\n</cambios_de_alcance>" in user_with_changes


@pytest.mark.parametrize(
    ("chosen", "expected_marker", "excluded_markers"),
    [
        (
            OutputFormat.PHASES_TABLE,
            "Formato preferido (`phases_table`)",
            ("Formato preferido (`line_items`)", "Formato preferido (`narrative`)"),
        ),
        (
            OutputFormat.LINE_ITEMS,
            "Formato preferido (`line_items`)",
            ("Formato preferido (`phases_table`)", "Formato preferido (`narrative`)"),
        ),
        (
            OutputFormat.NARRATIVE,
            "Formato preferido (`narrative`)",
            ("Formato preferido (`phases_table`)", "Formato preferido (`line_items`)"),
        ),
    ],
)
def test_system_prompt_switches_instructions_by_output_format(chosen, expected_marker, excluded_markers):
    system, _ = render_estimation_prompt(
        _request(output_format=chosen),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    assert expected_marker in system
    for marker in excluded_markers:
        assert marker not in system


def test_system_prompt_includes_phase_assumptions_only_for_detailed_level():
    detailed_marker = "lista explícitamente las asunciones aplicables por etapa"

    detailed_system, _ = render_estimation_prompt(
        _request(detail_level=DetailLevel.DETAILED),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    summary_system, _ = render_estimation_prompt(
        _request(detail_level=DetailLevel.SUMMARY),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    medium_system, _ = render_estimation_prompt(
        _request(detail_level=DetailLevel.MEDIUM),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )

    assert "<detail_level>detailed</detail_level>" in detailed_system
    assert detailed_marker in detailed_system
    assert "<detail_level>summary</detail_level>" in summary_system
    assert detailed_marker not in summary_system
    assert "<detail_level>medium</detail_level>" in medium_system
    assert detailed_marker not in medium_system


# ---------------------------------------------------------------------------
# 2. Contratos de arquitectura: referencias, caché de prefijo, StrictUndefined y cero aritmética
# ---------------------------------------------------------------------------


def test_examples_j2_renders_python_computed_references_and_skips_when_empty():
    system, _ = render_estimation_prompt(
        _request(),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    assert "\n<reference_projects>\n" in system and "</reference_projects>" in system
    for index, example in enumerate(ESTIMATION_EXAMPLES, start=1):
        assert f'<example index="{index}">' in system
        assert example.meeting_summary in system

    without_examples, _ = render_estimation_prompt(
        _request(),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
        examples=(),
    )
    assert "\n<reference_projects>\n" not in without_examples


def test_fixed_prefix_before_output_preferences_is_byte_identical_across_modes():
    """Protección del prompt caching por prefijo: lo fijo va primero y solo varía el bloque final."""
    system_a, _ = render_estimation_prompt(
        _request(DetailLevel.SUMMARY, OutputFormat.PHASES_TABLE),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    system_b, _ = render_estimation_prompt(
        _request(DetailLevel.DETAILED, OutputFormat.NARRATIVE),
        transcription=SAMPLE_TRANSCRIPTION,
        inventory_text=SAMPLE_INVENTORY,
    )
    prefix_a, tail_a = system_a.split("<output_preferences>", 1)
    prefix_b, tail_b = system_b.split("<output_preferences>", 1)
    assert prefix_a == prefix_b
    assert tail_a != tail_b


def test_strict_undefined_raises_when_template_variable_is_missing():
    template = _env.get_template("estimation/v1/user.j2")
    with pytest.raises(UndefinedError):
        template.render(transcription=SAMPLE_TRANSCRIPTION)  # falta inventory_text y scope_changes


@pytest.mark.parametrize("bad_version", ["", "latest", "../etc", "v1/../../secret", "1", "v1a"])
def test_invalid_prompt_version_is_rejected(bad_version):
    with pytest.raises(ValueError, match="Versión de prompt inválida"):
        render_estimation_prompt(
            _request(),
            version=bad_version,
            transcription=SAMPLE_TRANSCRIPTION,
            inventory_text=SAMPLE_INVENTORY,
        )


def test_missing_prompt_version_raises_unknown_prompt_version_error():
    with pytest.raises(UnknownPromptVersionError):
        render_estimation_prompt(
            _request(),
            version="v99",
            transcription=SAMPLE_TRANSCRIPTION,
            inventory_text=SAMPLE_INVENTORY,
        )


def test_no_arithmetic_expressions_inside_jinja_templates():
    """Decisión de diseño: Python calcula y decide; las plantillas `.j2` no hacen aritmética."""
    interpolation = re.compile(r"\{\{(.*?)\}\}", re.DOTALL)
    arithmetic = re.compile(r"[+\-*/%]")
    templates = list(PROMPTS_DIR.rglob("*.j2"))
    assert len(templates) == 10
    for path in templates:
        for expr in interpolation.findall(path.read_text(encoding="utf-8")):
            assert not arithmetic.search(expr), f"aritmética prohibida en {path.name}: {expr!r}"


def test_inventory_and_missing_hours_templates_and_pii_safe_logging(caplog):
    caplog.set_level("INFO")
    secret = "Contacto: Marta Quintero (marta@canteras.example)."
    inv_system, inv_user = render_inventory_prompt(
        f"{SAMPLE_TRANSCRIPTION} {secret}",
        scope_changes="Piloto en dos canteras.",
    )
    assert "<instructions>" in inv_system and "<catalog>" in inv_system
    assert f"<transcripcion>\n{SAMPLE_TRANSCRIPTION} {secret}\n</transcripcion>" in inv_user
    assert "<cambios_de_alcance>\nPiloto en dos canteras.\n</cambios_de_alcance>" in inv_user

    hours_system, hours_user = render_missing_hours_prompt(inv_user, "1. Encuestas (S)")
    assert "<instructions>" in hours_system
    assert hours_user.startswith(inv_user)
    assert "<requisitos_sin_horas>\n1. Encuestas (S)\n</requisitos_sin_horas>" in hours_user

    rendered = [
        getattr(record, "fields", {})
        for record in caplog.records
        if record.getMessage() == "prompt.rendered"
    ]
    assert [entry["prompt"] for entry in rendered] == ["inventory", "missing_hours"]
    assert rendered[0]["prompt_hash"] == fingerprint(inv_system)
    assert rendered[1]["prompt_hash"] == fingerprint(hours_system)
    assert all("Marta Quintero" not in str(entry) and "marta@canteras.example" not in str(entry) for entry in rendered)
