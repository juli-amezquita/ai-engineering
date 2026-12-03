"""Las estimaciones de referencia se arman como una estimación real, con las horas del catálogo."""

import pytest

from app.context.catalog import COMPONENTS, CUSTOM
from app.context.examples import ESTIMATION_EXAMPLES, PROPOSAL
from app.services.catalog_hours import REVIEW, inventory_hours, needs_model_hours
from app.services.draft_assembly import assemble_draft, work_items
from app.services.planning import build_plan
from app.services.pricing import price_project
from app.services.scope_rules import scope_warnings

EXAMPLES = pytest.mark.parametrize("example", ESTIMATION_EXAMPLES, ids=lambda e: e.draft.project_name[:30])


@EXAMPLES
def test_the_hours_come_from_the_catalog(example):
    hours = inventory_hours(example.inventory)
    assert example.hours == hours
    assert example.draft == assemble_draft(example.inventory, hours, example.plan)
    assert sum(sum(entry.hours for entry in task.hours) for task in example.draft.tasks) == hours.base_hours


@EXAMPLES
def test_only_components_without_public_hours_carry_their_own(example):
    for requirement in example.inventory.requirements:
        if requirement.status == "acordado" and needs_model_hours(requirement):
            assert requirement.custom_hours, requirement.description
        else:
            assert not requirement.custom_hours, requirement.description
        assert requirement.component == CUSTOM or requirement.component in COMPONENTS


@EXAMPLES
def test_the_evidence_comes_from_the_meeting(example):
    for requirement in example.inventory.requirements:
        assert requirement.evidence == PROPOSAL or requirement.evidence in example.meeting_summary, requirement.evidence
    for question in example.inventory.open_questions:
        assert question.evidence in example.meeting_summary


@EXAMPLES
def test_every_work_item_has_its_phases(example):
    items = work_items(example.hours)
    assert [assignment.item for assignment in example.plan.assignments] == list(range(1, len(items) + 1))
    last = len(example.plan.phases)
    assert all(1 <= a.first_phase <= a.last_phase <= last for a in example.plan.assignments)


@EXAMPLES
def test_nobody_needs_more_weeks_and_the_schedule_is_not_compressed(example):
    pricing = price_project(build_plan(example.draft), breakdown=example.hours)
    assert not pricing.plan.adjustments
    assert not pricing.industry.compressed


def test_the_first_reference_lasts_what_qsm_says():
    pricing = price_project(build_plan(ESTIMATION_EXAMPLES[0].draft), breakdown=ESTIMATION_EXAMPLES[0].hours)
    assert abs(pricing.plan.duration_weeks - pricing.industry.reference_weeks) < 1


def test_what_was_not_agreed_becomes_an_open_question():
    assert [len(example.draft.open_scope_questions) for example in ESTIMATION_EXAMPLES] == [0, 2, 1]


@EXAMPLES
def test_the_references_follow_the_scope_rules(example):
    """Nada depende de una pregunta sin estar por confirmar, el plan no nombra lo que está por
    confirmar y los supuestos no resuelven ninguna pregunta."""
    assert not scope_warnings(example.inventory, example.plan.phases)
    assumptions = " ".join(example.plan.value_proposition.assumptions)
    for question in example.inventory.open_questions:
        for option in question.options:
            assert option not in assumptions


def test_items_without_catalog_hours_are_marked_for_review():
    kinds = {line.kind for example in ESTIMATION_EXAMPLES for line in example.hours.lines}
    assert REVIEW in kinds
