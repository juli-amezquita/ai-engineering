"""La comparación con los datos de la industria (QSM): avisa, pero no cambia ni horas ni precio."""

import pytest

from app.context.benchmarks import (
    HOURS_PER_PERSON_MONTH,
    QSM_TYPICAL_MONTHS,
    QSM_TYPICAL_PERSON_MONTHS,
    SOURCES,
    WEEKS_PER_MONTH,
)
from app.context.cost_model import CONTINGENCY_RATE
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.inventory import Deadline
from app.services.catalog_hours import inventory_hours
from app.services.industry import (
    IndustryComparison,
    analysis_design_hours,
    compare_with_industry,
    reference_weeks,
)
from app.services.plan_service import assemble_draft
from app.services.planning import build_plan
from app.services.pricing import OK, WARNING, _industry_checks, price_project
from app.services.report_builder import build_internal_report

from .test_inventory import SAMPLE
from .test_plan import PLAN


def priced(deadline_weeks: int):
    """SAMPLE con el plazo que se pida, valorado con las horas del inventario."""
    inventory = SAMPLE.model_copy(update={"deadline": Deadline(amount=deadline_weeks, unit="semanas", evidence="plazo")})
    hours = inventory_hours(inventory)
    plan = build_plan(assemble_draft(inventory, hours, PLAN), deadline_weeks=deadline_weeks)
    return price_project(plan, breakdown=hours), hours


def comparison(**changes) -> IndustryComparison:
    values = {
        "hours": 2000.0, "discovery_hours": 0.0, "reference_weeks": 20.0, "weeks": 17, "deadline_weeks": None,
        "analysis_design_share": None, "average_fte": 3.0, "peak_fte": 4.0,
    }
    return IndustryComparison(**{**values, **changes})


def test_the_typical_qsm_project_gets_its_own_duration():
    hours = QSM_TYPICAL_PERSON_MONTHS * HOURS_PER_PERSON_MONTH
    assert reference_weeks(hours) == pytest.approx(QSM_TYPICAL_MONTHS * WEEKS_PER_MONTH)


def test_half_the_effort_does_not_halve_the_duration():
    assert reference_weeks(1000) == pytest.approx(reference_weeks(2000) * 0.5 ** (1 / 3))


def test_sources_are_documented():
    for source in SOURCES.values():
        assert source.url.startswith("https://") and source.note and source.date


def test_analysis_and_design_counts_discovery_design_architecture_and_ux():
    hours = inventory_hours(SAMPLE)
    lines = {line.name: line for line in hours.lines}
    # descubrimiento 120 + diseño de la interfaz 90 + arquitectura 31 + diseño UX/UI de las cuentas 8
    assert lines["Configuración, arquitectura y lanzamiento"].hours["Liderazgo técnico"] == 31
    assert analysis_design_hours(hours) == 120 + 90 + 31 + 8 == 249


def test_comparison_leaves_out_discovery_and_measures_the_team():
    pricing, _ = priced(17)
    industry = pricing.industry
    discovery = 120 * (1 + CONTINGENCY_RATE)
    assert industry.discovery_hours == pytest.approx(discovery)
    assert industry.hours == pytest.approx(pricing.total_hours - discovery)
    assert industry.reference_weeks == pytest.approx(reference_weeks(pricing.total_hours - discovery))
    assert industry.analysis_design_share == pytest.approx(249 / 768)
    assert industry.average_fte == pytest.approx(pricing.full_time_equivalents)
    assert industry.peak_fte >= industry.average_fte


def test_without_inventory_it_compares_all_the_hours_and_skips_analysis_and_design():
    plan = build_plan(ESTIMATION_EXAMPLES[0].draft)
    industry = compare_with_industry(plan)
    assert industry.hours == pytest.approx(sum(plan.total_hours(role) for role in plan.base_hours_by_role))
    assert industry.analysis_design_share is None
    texts = [check.text for check in price_project(plan).checks]
    assert not any("análisis y diseño" in text for text in texts)


@pytest.mark.parametrize("example", ESTIMATION_EXAMPLES, ids=lambda e: e.draft.project_name[:30])
def test_the_reference_estimates_are_not_compressed(example):
    pricing = price_project(build_plan(example.draft))
    assert not pricing.industry.compressed
    assert any(check.status == OK and "no está comprimido" in check.text for check in pricing.checks)


def test_a_reasonable_deadline_passes():
    pricing, _ = priced(17)
    texts = {check.text: check.status for check in pricing.checks}
    assert any(status == OK and "17 semanas no está comprimido" in text for text, status in texts.items())
    assert any(status == OK and "32.4 % del esfuerzo va a análisis y diseño" in text for text, status in texts.items())


@pytest.mark.parametrize(("deadline", "weeks", "result"), [
    (8, 9, "todavía comprimido"),
    (6, 10, "sin comprimir porque Python lo alargó"),
])
def test_a_deadline_below_the_minimum_is_flagged(deadline, weeks, result):
    pricing, _ = priced(deadline)
    assert pricing.plan.duration_weeks == weeks
    warnings = [check.text for check in pricing.checks if check.status == WARNING]
    flagged = [text for text in warnings if text.startswith(f"El plazo que pidió el cliente, {deadline} semanas, es demasiado corto")]
    assert len(flagged) == 1 and result in flagged[0]


def test_a_compressed_schedule_without_a_deadline_is_flagged():
    checks = _industry_checks(comparison(weeks=12))  # el mínimo es 15
    assert checks[0].status == WARNING and checks[0].text.startswith("El cronograma de 12 semanas está comprimido")


def test_little_analysis_and_design_is_flagged():
    checks = _industry_checks(comparison(analysis_design_share=0.198))
    assert checks[-1].status == WARNING and checks[-1].text.startswith("Solo un 19.8 % del esfuerzo")


def test_the_comparison_does_not_change_the_price():
    pricing, _ = priced(17)
    without = price_project(pricing.plan)
    assert pricing.statement == without.statement and pricing.lines == without.lines


def test_sensitivity_includes_the_typical_growth():
    pricing, _ = priced(17)
    budget = next(s for s in pricing.sensitivity if s.label.startswith("Presupuesto"))
    growth = next(s for s in pricing.sensitivity if s.label.startswith("Crecimiento típico (QSM)"))
    assert growth.hours == pytest.approx(budget.hours * 1.16 / (1 + CONTINGENCY_RATE))
    assert budget.statement.net_profit > growth.statement.net_profit


def test_internal_report_shows_the_comparison():
    pricing, hours = priced(17)
    with_inventory = build_internal_report(pricing, inventory=SAMPLE, breakdown=hours)
    assert "### Frente a proyectos terminados (QSM)" in with_inventory
    assert "| Análisis y diseño | 32.4 % del esfuerzo | al menos un 20 % |" in with_inventory
    assert "sin las 132.0 del descubrimiento, que QSM no cuenta" in with_inventory
    assert "el plazo un 8 %" in with_inventory and "el cronograma pasaría de 17 a unas 18 semanas" in with_inventory
    without = build_internal_report(price_project(build_plan(ESTIMATION_EXAMPLES[0].draft)))
    assert "### Frente a proyectos terminados (QSM)" in without and "| Análisis y diseño |" not in without
    assert "con todas sus horas, porque sin inventario" in without
