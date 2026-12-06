"""El avance de una estimación, para mostrarlo mientras el modelo escribe.

Una estimación tarda más de un minuto. Para que quien estima no mire un spinner todo ese tiempo,
el servicio avisa en qué paso va y qué está escribiendo el modelo. El modelo responde en JSON, y
mostrar ese JSON tal como llega sería ilegible, así que aquí se lee aunque esté incompleto y se
convierte en algo que se puede leer:
- del inventario de alcance, los requisitos que el modelo lleva escritos, con su estado;
- del plan, el resumen del proyecto y la propuesta de valor, a medida que se escriben.

Los avisos son datos, no pantalla: los endpoints en streaming los convierten en eventos
(app/schemas/stream.py) y la interfaz los dibuja. Quien no pasa `on_event` no recibe nada y la
estimación es la misma.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from pydantic_core import from_json

Step = Literal["inventario", "horas_faltantes", "horas", "plan", "precio"]
# Los estados del inventario y "depende": acordado, pero depende de una pregunta por confirmar.
STATUSES = ("acordado", "opcional", "condicionado", "excluido", "depende")


@dataclass(frozen=True)
class StepStarted:
    step: Step


@dataclass(frozen=True)
class StepDone:
    step: Step
    summary: str  # una frase para mostrar, por ejemplo "15 requisitos: 12 acordados y 3 por confirmar"


@dataclass(frozen=True)
class Requirement:
    description: str
    status: str | None  # None mientras el modelo no termina de escribirlo


@dataclass(frozen=True)
class RequirementsSoFar:
    requirements: tuple[Requirement, ...]


@dataclass(frozen=True)
class ProposalSoFar:
    sections: tuple[tuple[str, str], ...]  # (título, texto), en el orden en que los escribe el modelo


ProgressEvent = StepStarted | StepDone | RequirementsSoFar | ProposalSoFar
EventCallback = Callable[[ProgressEvent], None]


def partial_json(text: str) -> dict | None:
    """Lee un JSON aunque esté cortado. El texto a medio escribir se devuelve tal como va.

    Si el corte cae en un sitio que no se puede leer, por ejemplo en mitad de un carácter
    escapado, devuelve None y quien llama se queda con lo último que sí pudo leer.
    """
    try:
        data = from_json(text, allow_partial="trailing-strings")
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def requirements_so_far(data: dict) -> RequirementsSoFar:
    """Los requisitos del inventario que el modelo lleva escritos. Lo acordado que depende de una
    pregunta se muestra aparte, porque no se estima."""
    lines = []
    for item in data.get("requirements") or []:
        description = _text(item.get("description")) if isinstance(item, dict) else ""
        if description:
            status = item.get("status")
            if status == "acordado" and item.get("depends_on"):
                status = "depende"
            lines.append(Requirement(description, status if status in STATUSES else None))
    return RequirementsSoFar(tuple(lines))


def _bullets(value: object) -> str:
    items = [_text(item) for item in value] if isinstance(value, list) else []
    return "\n".join(f"- {item}" for item in items if item)


def proposal_so_far(data: dict) -> ProposalSoFar:
    """El resumen del proyecto y la propuesta de valor que el modelo lleva escritos."""
    proposal = data.get("value_proposition")
    proposal = proposal if isinstance(proposal, dict) else {}
    sections = (
        ("Resumen del proyecto", _text(data.get("project_summary"))),
        ("Situación actual", _text(proposal.get("current_situation"))),
        ("Objetivos", _bullets(proposal.get("objectives"))),
        ("Solución", _text(proposal.get("solution"))),
        ("Beneficios", _bullets(proposal.get("benefits"))),
    )
    return ProposalSoFar(tuple((title, text) for title, text in sections if text))


class JsonWatcher:
    """Recibe el texto que el modelo lleva escrito y, cada tanto, avisa lo que se puede leer.

    Lee el JSON como mucho cada `interval` segundos, para no redibujar la pantalla con cada
    fragmento, y solo avisa si cambió algo. Un texto vacío es una llamada que vuelve a empezar:
    se avisa siempre, para borrar lo que se había mostrado.
    """

    def __init__(
        self,
        read: Callable[[dict], ProgressEvent],
        on_event: EventCallback,
        interval: float = 0.1,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.read = read
        self.on_event = on_event
        self.interval = interval
        self.clock = clock
        self._last_read: float | None = None
        self._last_event: ProgressEvent | None = None

    def __call__(self, text: str) -> None:
        now = self.clock()
        if text and self._last_read is not None and now - self._last_read < self.interval:
            return
        self._last_read = now
        data = partial_json(text) if text else {}
        if data is None:
            return
        event = self.read(data)
        if event != self._last_event:
            self._last_event = event
            self.on_event(event)


def watch(read: Callable[[dict], ProgressEvent], on_event: EventCallback | None) -> Callable[[str], None] | None:
    """Un `JsonWatcher` si alguien escucha el avance; si no, nada que hacer."""
    return JsonWatcher(read, on_event) if on_event is not None else None


def plural(count: int, singular: str, plural_form: str) -> str:
    return f"{count} {singular if count == 1 else plural_form}"
