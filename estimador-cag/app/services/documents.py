"""Cómo se guarda en JSON cada parte de una estimación, y cómo se lee de vuelta.

El repositorio (app/services/repository_port.py) guarda documentos JSON, que en PostgreSQL son
columnas JSONB, y no sabe qué tienen. Aquí está la traducción entre esos documentos y los objetos
del servicio: las llamadas al modelo (`CallUsage`), el inventario con sus llamadas
(`InventoryResult`), las preguntas y las respuestas.

`SCHEMA_VERSION` es la versión de estos documentos. Cada fila guarda con cuál se escribió, así que
si un día cambia su forma, las filas viejas se pueden leer o migrar.
"""

from collections.abc import Iterable
from dataclasses import asdict

from app.schemas.inventory import ScopeInventory
from app.services.estimation_service import ScopeReview
from app.services.inventory_service import InventoryResult
from app.services.llm_port import CallUsage, LLMError
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.repository_port import Document, EstimationRecord, Status
from app.services.scope_questions import ScopeAnswer, ScopeQuestion

SCHEMA_VERSION = 1

# Los errores cuyo mensaje escribimos nosotros. De cualquier otro solo se guarda el tipo, porque su
# mensaje podría traer cualquier cosa.
KNOWN_ERRORS = (LLMError, InvalidDraftError, NotASoftwareProjectError)
UNEXPECTED_ERROR = "Error inesperado del servidor"


def call_document(call: CallUsage) -> Document:
    return asdict(call)


def call_from(document: Document) -> CallUsage:
    return CallUsage(**document)


def calls_cost(calls: Iterable[CallUsage]) -> float | None:
    """El costo de varias llamadas; None si alguna es de un modelo sin precio conocido."""
    costs = [call.estimated_cost_usd for call in calls]
    return None if None in costs else round(sum(costs), 6)


def inventory_document(result: InventoryResult) -> Document:
    return {
        "inventory": result.inventory.model_dump(mode="json"),
        "calls": [call_document(call) for call in result.calls],
        "scope_changes": result.scope_changes,
        "completed": list(result.completed),
    }


def inventory_from(document: Document) -> InventoryResult:
    return InventoryResult(
        ScopeInventory.model_validate(document["inventory"]),
        tuple(call_from(call) for call in document["calls"]),
        document["scope_changes"],
        tuple(document["completed"]),
    )


def question_document(question: ScopeQuestion) -> Document:
    return {
        "id": question.id,
        "kind": question.kind,
        "question": question.question,
        "options": list(question.options),
        "not_estimated": list(question.not_estimated),
    }


def question_from(document: Document) -> ScopeQuestion:
    return ScopeQuestion(
        document["id"], document["kind"], document["question"],
        tuple(document["options"]), tuple(document["not_estimated"]),
    )


def answer_document(answer: ScopeAnswer) -> Document:
    return {"question": answer.question, "answer": answer.answer}


def answer_from(document: Document) -> ScopeAnswer:
    return ScopeAnswer(document["question"], document["answer"])


def error_document(error: BaseException) -> Document:
    """El error, para el historial. Solo guarda el mensaje de los errores propios."""
    message = str(error) if isinstance(error, KNOWN_ERRORS) else UNEXPECTED_ERROR
    return {"type": type(error).__name__, "message": message}


def spent_usd(record: EstimationRecord) -> float | None:
    """Lo que costó la estimación hasta ahora, con las llamadas que se descartaron o fallaron.

    Mientras no está completa, sus llamadas son las de la revisión y, si lo hay, las del
    inventario con las respuestas. Cuando se completa, el resultado ya las incluye.
    """
    calls = [call_from(call) for call in record.calls]
    if record.status != Status.COMPLETE and record.inventory is not None:
        calls += inventory_from(record.inventory).calls
    cost = calls_cost(calls)
    return None if cost is None else round(cost + record.discarded_cost_usd, 6)


def review_from(record: EstimationRecord) -> ScopeReview:
    """La revisión del alcance de una estimación guardada, como la devolvió `review_scope`."""
    return ScopeReview(
        inventory_from(record.review),
        tuple(question_from(question) for question in record.questions),
        record.scope_changes,
        record.id,
    )
