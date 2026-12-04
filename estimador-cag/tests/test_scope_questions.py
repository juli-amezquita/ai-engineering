"""Preguntar antes de estimar: la lista de datos, las preguntas, las respuestas y el servicio."""

import asyncio

import pytest

from app.context.checklist import CHECKLIST
from app.services.catalog_hours import inventory_hours
from app.services.estimation_service import estimate, review_scope
from app.schemas.inventory import ScopeInventory
from app.services.inventory_service import get_inventory_prompt
from app.services.plan_prompt import build_plan_message
from app.services.planning import NotASoftwareProjectError
from app.services.scope_questions import (
    ANSWERS_HEADER,
    DATA,
    MEETING,
    OTHER,
    UNKNOWN,
    ScopeAnswer,
    answers_to_scope_changes,
    scope_questions,
    with_answers,
)
from app.services.scope_rules import pending_points

from .conftest import claude_schema, model_response, user_text
from .test_inventory import HRIS_QUESTION, SAMPLE, inventory, requirement
from .test_plan import PLAN

WITH_GAPS = inventory(
    [
        requirement("cuentas_y_roles"),
        requirement("integracion_hris", depends_on=[1]),
        requirement("lecciones_y_cuestionarios", status="opcional"),
    ],
    missing=["formacion", "contenidos", "contenidos"],
)


def test_the_list_has_eleven_closed_data_points():
    assert list(CHECKLIST) == [
        "sistema_rrhh", "datos_rrhh", "contenidos", "idiomas", "tipos_de_usuario",
        "inicio_de_sesion", "sin_conexion", "puesta_en_marcha", "formacion", "datos_personales", "plazo",
    ]
    for point in CHECKLIST.values():
        assert point.question.startswith("¿") and point.question.endswith("?")
        assert 3 <= len(point.options) <= 4 and point.changes
        assert OTHER not in point.options and UNKNOWN not in point.options  # esas las suma Python


def test_the_model_can_only_mark_data_from_the_list():
    schema = claude_schema(ScopeInventory)
    items = schema["properties"]["missing_data"]["items"]
    assert items["enum"] == list(CHECKLIST)
    prompt = get_inventory_prompt()
    assert "# Datos que hay que conocer" in prompt
    for point in CHECKLIST.values():
        assert f"- {point.id}: {point.question}" in prompt
    # el modelo no ve las opciones: no las redacta ni elige entre ellas
    for option in ("El cliente los prepara durante el proyecto", "Un piloto, y el resto se decide después"):
        assert option not in prompt
    assert "de dos a cuatro opciones" in prompt


def test_questions_put_the_meeting_first_and_then_the_missing_data():
    questions = scope_questions(WITH_GAPS)
    assert [(q.id, q.kind) for q in questions] == [
        ("pregunta-1", MEETING), ("contenidos", DATA), ("formacion", DATA)  # en el orden de la lista, sin repetir
    ]
    meeting, contents, _ = questions
    assert meeting.question == HRIS_QUESTION.question
    assert meeting.not_estimated == ("Requisito de integracion_hris",)
    assert meeting.choices == (*HRIS_QUESTION.options, OTHER, UNKNOWN)
    assert contents.options == CHECKLIST["contenidos"].options and contents.not_estimated == ()


def test_the_model_cannot_add_the_two_extra_options_twice():
    repeated = HRIS_QUESTION.model_copy(update={"options": ["Solo los empleados", " Otra respuesta ", ""]})
    (question,) = scope_questions(inventory([], questions=(repeated,)))
    assert question.choices == ("Solo los empleados", OTHER, UNKNOWN)


def test_missing_data_go_to_the_points_to_confirm_without_removing_anything():
    points = pending_points(WITH_GAPS)
    assert points[-2:] == [
        (
            "¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los "
            "tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo."
        ),
        (
            "¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con "
            "materiales de la consultora; el cliente, por su cuenta."
        ),
    ]
    systems = pending_points(inventory([], questions=(), missing=["sistema_rrhh"]))[0]
    assert "; ADP; Workday o SAP SuccessFactors; no hay que" in systems  # los nombres propios no cambian
    without_gaps = WITH_GAPS.model_copy(update={"missing_data": []})
    assert inventory_hours(WITH_GAPS) == inventory_hours(without_gaps)


def test_the_deadline_is_asked_only_if_the_inventory_has_none():
    marked = inventory([], questions=(), missing=["plazo", "idiomas"])  # con el plazo de cuatro meses
    assert scope_questions(marked)[0].id == "idiomas" and len(scope_questions(marked)) == 1
    without_deadline = inventory([], questions=(), missing=["plazo"], deadline=None)
    (question,) = scope_questions(without_deadline)
    assert question.question == "¿Para cuándo necesitan tenerlo?"
    assert question.choices[-3:] == ("No hay una fecha fija", OTHER, UNKNOWN)
    prompt = get_inventory_prompt()
    assert "- plazo: ¿Para cuándo necesitan tenerlo?" in prompt
    assert "Si <cambios_de_alcance> dice para cuándo lo necesitan, regístralo en deadline" in prompt


def test_the_plan_knows_what_data_is_missing():
    message = build_plan_message("Transcripción", WITH_GAPS, inventory_hours(WITH_GAPS))
    assert (
        "## Datos que faltan: no los supongas, ya están en los puntos por confirmar\n"
        "- ¿Quién prepara los contenidos, como textos, videos y cuestionarios?\n"
        "- ¿Quién forma a los usuarios y acompaña el lanzamiento?"
    ) in message


def test_python_writes_the_answers_as_scope_changes():
    answers = [
        ScopeAnswer("¿Qué sistema de RR. HH. o de nómina usan?", "ADP"),
        ScopeAnswer("¿Tiene que funcionar sin conexión?", UNKNOWN),
        ScopeAnswer("¿Cómo entran los usuarios?", "  "),
        ScopeAnswer("¿Quién forma a los usuarios?", "La consultora."),
    ]
    assert answers_to_scope_changes(answers) == (
        f"{ANSWERS_HEADER}\n"
        "- ¿Qué sistema de RR. HH. o de nómina usan? Respuesta: ADP.\n"
        "- ¿Quién forma a los usuarios? Respuesta: La consultora."
    )
    assert answers_to_scope_changes([ScopeAnswer("¿Algo?", UNKNOWN)]) is None
    assert with_answers("Sin piloto.", []) == "Sin piloto."
    assert with_answers(None, answers[:1]).startswith(ANSWERS_HEADER)
    assert with_answers("Sin piloto.", answers[:1]).startswith("Sin piloto.\n\n" + ANSWERS_HEADER)
    assert with_answers(" ", []) is None


def test_without_answers_the_estimate_reuses_the_review(fake_anthropic):
    messages = fake_anthropic(model_response(text=SAMPLE.model_dump_json()), model_response(text=PLAN.model_dump_json()))
    review = asyncio.run(review_scope("Transcripción de prueba"))
    assert [question.id for question in review.questions] == ["pregunta-1"]
    result = asyncio.run(estimate("Transcripción de prueba", review=review, answers=[ScopeAnswer("¿Algo?", UNKNOWN)]))
    assert len(messages.calls) == 2  # el inventario de la revisión y el plan: no hay otra llamada
    assert [call.label for call in result.llm.calls] == ["Inventario", "Plan"]
    assert result.llm.scope_changes is None


def test_with_answers_the_inventory_is_repeated_once(fake_anthropic):
    messages = fake_anthropic(
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=SAMPLE.model_dump_json()),
        model_response(text=PLAN.model_dump_json()),
    )
    review = asyncio.run(review_scope("Transcripción de prueba"))
    answers = [ScopeAnswer(HRIS_QUESTION.question, "Solo los empleados")]
    result = asyncio.run(estimate("Transcripción de prueba", review=review, answers=answers))
    assert len(messages.calls) == 3
    second_inventory = user_text(messages.calls[1])
    assert "<cambios_de_alcance>\nRespuestas de la consultora antes de estimar:\n" in second_inventory
    assert "Respuesta: Solo los empleados." in second_inventory
    # las tres llamadas cuentan en el costo
    assert [call.label for call in result.llm.calls] == ["Inventario", "Inventario con las respuestas", "Plan"]
    assert "Respuesta: Solo los empleados." in result.internal_report  # en los cambios de alcance del informe


def test_the_review_stops_if_it_is_not_software(fake_anthropic):
    not_software = SAMPLE.model_copy(update={"is_software_project": False, "not_software_reason": "Es un evento."})
    messages = fake_anthropic(model_response(text=not_software.model_dump_json()))
    with pytest.raises(NotASoftwareProjectError, match="evento"):
        asyncio.run(review_scope("Transcripción de prueba"))
    assert len(messages.calls) == 1
