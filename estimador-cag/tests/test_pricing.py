"""Planificación, precios e informes: los cálculos que hace Python, no el modelo."""

import pytest

from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.draft import EstimationDraft, Phase, RoleHours, Task
from app.services.catalog_hours import DISCOVERY_NAME
from app.services.planning import (
    InvalidDraftError,
    NotASoftwareProjectError,
    build_plan,
    fit_to_deadline,
)
from app.services.pricing import INFO, OK, WARNING, price_project
from app.services.report_builder import build_client_proposal, build_internal_report

# Referencias armadas con el catálogo (2026-11-28): precio, honorarios, costo del equipo, utilidad
# neta y tarifa media. Hasta esa fecha reproducían los precios del análisis v6 del vault (366,797,
# 265,951 y 272,637 USD), con horas puestas a mano.
REFERENCE_PRICES = [
    (350_872, 348_150, 182_831, 105_254, 145.92),
    (309_496, 304_180, 152_580, 92_843, 120.23),
    (369_834, 366_939, 190_113, 110_952, 138.30),
]
HIDDEN_FROM_CLIENT = [
    "Latinoamérica", "Los Ángeles", "imprevistos", "margen", "rentabilidad", "Contratista", "W-2",
]


def pricing_of(draft: EstimationDraft):
    return price_project(build_plan(draft))


@pytest.mark.parametrize(("example", "expected"), list(zip(ESTIMATION_EXAMPLES, REFERENCE_PRICES)))
def test_reproduces_the_reference_prices(example, expected):
    pricing = pricing_of(example.draft)
    s = pricing.statement
    assert (s.price, s.fees, s.labor, s.net_profit, pricing.rate) == expected
    assert round(s.net_margin, 3) == 0.300


@pytest.mark.parametrize("example", ESTIMATION_EXAMPLES)
def test_examples_fit_without_extending_the_schedule(example):
    plan = build_plan(example.draft)
    assert plan.adjustments == ()
    assert all(plan.peak_dedication(role) <= 1 for role in plan.weekly_hours)


@pytest.mark.parametrize("example", ESTIMATION_EXAMPLES)
def test_client_proposal_adds_up_and_hides_costs(example):
    pricing = pricing_of(example.draft)
    s = pricing.statement
    consultants = sum(line.client_amount for line in pricing.lines)
    total = consultants + pricing.overhead_client_amount + s.expenses
    assert total == s.price
    assert sum(milestone.amount for milestone in pricing.milestones) == s.fees
    proposal = build_client_proposal(pricing)
    for word in HIDDEN_FROM_CLIENT:
        assert word not in proposal, f"la propuesta no debería decir {word!r}"
    assert "## 6. Cronograma de implementación" in proposal
    assert "| Actividad | Horas | Tarifa (USD/h) | Importe (USD) |" in proposal


@pytest.mark.parametrize("example", ESTIMATION_EXAMPLES)
def test_internal_report_has_every_section(example):
    report = build_internal_report(pricing_of(example.draft))
    for number in range(1, 19):
        assert f"\n## {number}. " in report


def test_overloaded_phase_is_extended():
    draft = ESTIMATION_EXAMPLES[0].draft.model_copy(deep=True)
    hours = [RoleHours(role="IA / ML", hours=120)]
    extra = Task(name="Más IA", first_phase=2, last_phase=2, hours=hours)
    draft.tasks.append(extra)
    plan = build_plan(draft)
    assert plan.adjustments and plan.phases[1].weeks > plan.phases[1].proposed_weeks
    assert all(plan.peak_dedication(role) <= 1 + 1e-9 for role in plan.weekly_hours)


def test_rate_is_capped_at_the_market_price():
    draft = ESTIMATION_EXAMPLES[0].draft.model_copy(deep=True)
    hours = [RoleHours(role="Liderazgo técnico", hours=300)]
    extra = Task(name="Arquitectura", first_phase=1, last_phase=4, hours=hours)
    draft.tasks.append(extra)
    pricing = pricing_of(draft)
    assert pricing.rate == 150 and pricing.capped and pricing.statement.net_margin < 0.30
    assert any(check.status == WARNING and "tope" in check.text for check in pricing.checks)


def test_alerts_are_only_what_depends_on_the_estimate():
    """El margen del 30 %, el tope de 150 USD/h y el rango de tarifas son política de la empresa: van
    como contexto en su sección, no como alertas, y las alertas salen una sola vez, en el resumen."""
    pricing = pricing_of(ESTIMATION_EXAMPLES[1].draft)  # 120.23 USD/h, dos puntos por confirmar
    warnings = [check.text for check in pricing.checks if check.status == WARNING]
    assert warnings and all("por confirmar" in text for text in warnings)

    report = build_internal_report(pricing)
    assert all(report.count(text) == 1 for text in warnings)
    controls = report[report.index("## 17. "):report.index("## 18. ")]
    assert "⚠️" not in controls and "Las alertas están en el resumen (sección 1)" in controls
    assert "no pasa del tope de 150 USD/h" in controls
    assert "es la política de la empresa para todas las estimaciones" in report
    assert "un 19.8 % por debajo del tope. Ese es el espacio que hay para subir el precio" in report
    assert "Quedan fuera del rango de 75 a 175 USD/h de las consultoras pequeñas" in report


def test_not_a_software_project_is_rejected():
    data = ESTIMATION_EXAMPLES[0].draft.model_dump()
    reason = "Es una reunión de presupuesto anual."
    data.update(is_software_project=False, not_software_reason=reason)
    with pytest.raises(NotASoftwareProjectError, match="presupuesto anual"):
        build_plan(EstimationDraft.model_validate(data))


def test_invalid_draft_is_rejected():
    draft = ESTIMATION_EXAMPLES[0].draft.model_copy(update={"phases": []})
    with pytest.raises(InvalidDraftError, match="no hay etapas"):
        build_plan(draft)


def test_open_scope_questions_are_flagged_not_estimated():
    with_questions = pricing_of(ESTIMATION_EXAMPLES[1].draft)
    proposal = build_client_proposal(with_questions)
    assert "## 10. Puntos por confirmar" in proposal and "sistema de despacho" in proposal
    assert not any("despacho" in task.name for task in with_questions.plan.tasks)
    warnings = [check.text for check in with_questions.checks if check.status == WARNING]
    assert any("puntos por confirmar" in text for text in warnings)
    without = pricing_of(ESTIMATION_EXAMPLES[0].draft)
    assert "Puntos por confirmar" not in build_client_proposal(without)
    assert not any("por confirmar" in check.text for check in without.checks)


@pytest.mark.parametrize(
    ("weeks", "deadline", "fitted"),
    [
        ([3, 9, 4, 2], 17, [3, 8, 4, 2]),  # 18 semanas: se quita una a la etapa con menos resto
        ([3, 7, 3], 17, [4, 9, 4]),  # 13 semanas: se reparten 4 más en la misma proporción
        ([3, 9, 2, 2], 16, [3, 9, 2, 2]),  # ya suma el plazo
        ([1, 1, 10], 4, [1, 1, 2]),  # cada etapa conserva al menos una semana
        ([2, 2], 1, [2, 2]),  # más etapas que semanas: no se toca
    ],
)
def test_phases_are_fitted_to_the_deadline(weeks, deadline, fitted):
    assert fit_to_deadline(weeks, deadline) == fitted
    assert sum(fitted) == deadline or deadline < len(weeks)


def test_a_feasible_deadline_is_met():
    draft = ESTIMATION_EXAMPLES[0].draft  # 19 semanas propuestas
    plan = build_plan(draft, deadline_weeks=20)
    assert plan.duration_weeks == 20 and plan.proposed_weeks == 19 and plan.meets_deadline
    assert build_plan(draft).meets_deadline is None
    checks = price_project(plan).checks
    assert any(check.status == OK and "cumple el plazo" in check.text for check in checks)


def test_an_impossible_deadline_is_flagged_not_forced():
    draft = ESTIMATION_EXAMPLES[0].draft  # 19 semanas propuestas: [3, 9, 2, 5]
    plan = build_plan(draft, deadline_weeks=15)
    assert plan.fitted_to_deadline and plan.meets_deadline is False and plan.moved_weeks is None
    assert plan.duration_weeks == 19
    assert all(plan.peak_dedication(role) <= 1 + 1e-9 for role in plan.weekly_hours)
    # el alargue parte de las semanas ajustadas al plazo, no de las del modelo
    assert plan.adjustments == (
        "La etapa 2, «Construcción», pasa de 7 a 10 semanas para que Backend, IA / ML no pase de 40 horas por semana.",
        "La etapa 4, «Despliegue y acompañamiento», pasa de 4 a 5 semanas para que QA no pase de 40 horas por semana.",
    )
    checks = price_project(plan).checks
    assert any(check.status == WARNING and "el cliente pidió 15" in check.text for check in checks)


def backend_bottleneck() -> EstimationDraft:
    """Tres etapas de 2, 2 y 4 semanas: Backend necesita 5 semanas de construcción y el lanzamiento, una."""
    phases = [
        Phase(name=name, weeks=weeks, deliverables=[f"Entregable de {name.lower()}"])
        for name, weeks in (("Descubrimiento", 2), ("Construcción", 2), ("Lanzamiento", 4))
    ]
    tasks = [
        Task(name="Diseño", first_phase=1, last_phase=1, hours=[RoleHours(role="Diseño UX/UI", hours=40)]),
        Task(name="Servicios", first_phase=2, last_phase=2, hours=[RoleHours(role="Backend", hours=160)]),
        Task(name="Pruebas", first_phase=3, last_phase=3, hours=[RoleHours(role="QA", hours=30)]),
    ]
    return ESTIMATION_EXAMPLES[0].draft.model_copy(update={"phases": phases, "tasks": tasks})


def test_weeks_move_between_phases_before_passing_the_deadline():
    draft = backend_bottleneck()
    plan = build_plan(draft, deadline_weeks=8)
    assert [phase.weeks for phase in plan.phases] == [2, 5, 1]
    assert plan.meets_deadline and plan.adjustments == () and not plan.fitted_to_deadline
    assert all(plan.peak_dedication(role) <= 1 + 1e-9 for role in plan.weekly_hours)
    assert plan.moved_weeks == (
        "Python movió semanas entre etapas para que Backend no pase de 40 horas por semana sin pasar del "
        "plazo: la etapa 2, «Construcción», pasa de 2 a 5 semanas y la 3, «Lanzamiento», de 4 a 1."
    )
    assert plan.schedule_changes == (plan.moved_weeks,)
    pricing = price_project(plan)
    assert any(check.status == INFO and check.text.startswith("Python movió semanas") for check in pricing.checks)
    assert not any(check.status == WARNING and "plazo" in check.text for check in pricing.checks)
    assert plan.moved_weeks in build_internal_report(pricing)

    # Sin plazo, las semanas del modelo no se tocan: la etapa que no cabe se alarga
    unbounded = build_plan(draft)
    assert [phase.weeks for phase in unbounded.phases] == [2, 5, 4] and unbounded.moved_weeks is None


def test_moving_weeks_never_shortens_the_discovery():
    # Cuatro semanas de descubrimiento y cuatro de lanzamiento: las dos tienen holgura para dar
    draft = backend_bottleneck()
    draft.phases[0].weeks = 4
    draft.tasks[0].name = DISCOVERY_NAME
    plan = build_plan(draft, deadline_weeks=10)
    assert [phase.weeks for phase in plan.phases] == [4, 5, 1] and plan.meets_deadline

    # Si la partida no es el descubrimiento, la primera etapa también puede dar semanas
    draft.tasks[0].name = "Diseño"
    assert build_plan(draft, deadline_weeks=10).phases[0].weeks < 4


def test_if_moving_weeks_is_not_enough_the_schedule_is_extended():
    # En 7 semanas no caben las 2 del diseño, las 5 de Backend y la del lanzamiento
    plan = build_plan(backend_bottleneck(), deadline_weeks=7)
    assert plan.moved_weeks is None and plan.adjustments and plan.meets_deadline is False
    assert all(plan.peak_dedication(role) <= 1 + 1e-9 for role in plan.weekly_hours)


def test_a_squeezed_schedule_never_ends_later_than_the_model_proposal():
    draft = ESTIMATION_EXAMPLES[0].draft
    # Apretadas a 8 semanas y alargadas etapa por etapa, terminarían más tarde que las del modelo (19).
    plan = build_plan(draft, deadline_weeks=8)
    assert plan.duration_weeks == build_plan(draft).duration_weeks == 19
    assert not plan.fitted_to_deadline and plan.meets_deadline is False
    report = build_internal_report(price_project(plan))
    assert "Ajustarlas al plazo daba un cronograma más largo" in report
    assert "El cronograma no cabe en el plazo: dura 19 semanas." in report
