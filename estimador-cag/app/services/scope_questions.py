"""Las preguntas antes de estimar y las respuestas de la consultora (paso 7 del plan del alcance).

En la clase de la sesión 3, el docente pidió que la herramienta guíe al usuario: que revise qué
falta y lo pregunte con opciones, en lugar de un chat en el que el usuario tiene que saber
redactar. Aquí se arman esas preguntas a partir del inventario, de dos tipos:
- las de la reunión: lo que la reunión dejó abierto. Si nadie las responde, lo que depende de ellas
  no se estima (regla estricta de app/services/scope_rules.py);
- los datos que faltan: los de la lista de app/context/checklist.py que la reunión no responde. Si
  nadie los responde, no sacan nada de la estimación y pasan a los puntos por confirmar.

A las opciones de cada pregunta, Python les suma siempre "Otra respuesta" y "Todavía no se sabe".
Con las respuestas, Python escribe los cambios de alcance (`scope_changes`): la consultora ya no
los redacta. "Todavía no se sabe" y una respuesta vacía no se escriben, así que esa pregunta sigue
por confirmar.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from app.context.checklist import CHECKLIST
from app.schemas.estimation import OTHER_OPTION, UNKNOWN_OPTION
from app.schemas.inventory import ScopeInventory
from app.services.scope_rules import missing_data, pending

OTHER, UNKNOWN = OTHER_OPTION, UNKNOWN_OPTION  # son parte del contrato de la API
MEETING, DATA = "reunion", "dato"
ANSWERS_HEADER = "Respuestas de la consultora antes de estimar:"


@dataclass(frozen=True)
class ScopeQuestion:
    id: str  # "pregunta-1" para las de la reunión; el identificador de la lista para los datos
    kind: Literal["reunion", "dato"]
    question: str
    options: tuple[str, ...]  # las del modelo o las de la lista, sin las dos que suma Python
    not_estimated: tuple[str, ...] = ()  # lo que no se estima mientras no se responda

    @property
    def choices(self) -> tuple[str, ...]:
        """Lo que se ofrece al responder: las opciones, otra respuesta y todavía no se sabe."""
        return (*self.options, OTHER, UNKNOWN)


@dataclass(frozen=True)
class ScopeAnswer:
    question: str
    answer: str  # una opción, o el texto que se escribió en "Otra respuesta"


def scope_questions(inventory: ScopeInventory) -> list[ScopeQuestion]:
    """Primero las preguntas que dejó abiertas la reunión, después los datos que faltan."""
    not_estimated = pending(inventory)
    questions = []
    for number, open_question in enumerate(inventory.open_questions, start=1):
        options = tuple(
            option.strip() for option in open_question.options if option.strip() and option.strip() not in (OTHER, UNKNOWN)
        )
        dependents = tuple(r.description for r in not_estimated if number in r.depends_on)
        questions.append(ScopeQuestion(f"pregunta-{number}", MEETING, open_question.question.strip(), options, dependents))
    for point_id in missing_data(inventory):
        point = CHECKLIST[point_id]
        questions.append(ScopeQuestion(point_id, DATA, point.question, point.options))
    return questions


def answers_to_scope_changes(answers: Sequence[ScopeAnswer]) -> str | None:
    """Las respuestas, escritas como cambios de alcance. Sin ninguna respuesta útil, nada."""
    lines = [
        f"- {answer.question.strip()} Respuesta: {answer.answer.strip().rstrip('.')}."
        for answer in answers
        if answer.question.strip() and answer.answer.strip() and answer.answer.strip() not in (OTHER, UNKNOWN)
    ]
    return "\n".join([ANSWERS_HEADER, *lines]) if lines else None


def with_answers(scope_changes: str | None, answers: Sequence[ScopeAnswer]) -> str | None:
    """Los cambios de alcance que ya había, si los hay, y debajo las respuestas."""
    answered = answers_to_scope_changes(answers)
    parts = [part for part in (scope_changes and scope_changes.strip(), answered) if part]
    return "\n\n".join(parts) or None
