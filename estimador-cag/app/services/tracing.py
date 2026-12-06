"""La trazabilidad de una estimación: el identificador que une sus llamadas y la huella de cada prompt.

Una estimación son varias llamadas al modelo: el inventario, a veces las horas que faltan o el
inventario con las respuestas, y el plan. Para sumar su costo o saber cuál falló, todas tienen que
llevar el mismo identificador.

Decisiones:
- El identificador se crea en el servicio de estimación y no en un middleware de FastAPI (duda 6
  de la S3): así lo comparten los endpoints y el evaluador, que no pasa por HTTP. Es también la
  clave con la que se guarda la estimación en la base de datos (app/services/estimation_runs.py).
- Viaja en una `ContextVar`, una variable que vale solo para la tarea en curso: se fija una vez al
  empezar la estimación y cada log que se escribe dentro la lleva, sin pasarla de función en
  función. Con asyncio, cada tarea copia el contexto de la que la creó, así que dos estimaciones en
  paralelo, como las del evaluador, no se mezclan.
- Si ya hay un identificador en curso, un `estimation_scope` sin identificador lo reutiliza: así,
  la estimación que sigue a las preguntas se registra con el mismo.
- La huella de un prompt son los primeros 12 caracteres de su SHA-256, como en el evaluador: dice
  si dos llamadas usaron el mismo texto, sin guardarlo.
"""

import hashlib
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

_estimation_id: ContextVar[str | None] = ContextVar("estimation_id", default=None)


def new_estimation_id() -> str:
    return str(uuid.uuid4())


def current_estimation_id() -> str | None:
    """El identificador de la estimación en curso, o None fuera de una estimación."""
    return _estimation_id.get()


@contextmanager
def estimation_scope(estimation_id: str | None = None) -> Iterator[str]:
    """Fija el identificador mientras dura el bloque. Sin uno, reutiliza el que haya o crea uno."""
    value = estimation_id or current_estimation_id() or new_estimation_id()
    token = _estimation_id.set(value)
    try:
        yield value
    finally:
        _estimation_id.reset(token)


def fingerprint(text: str) -> str:
    """Huella corta de un texto: dice si dos llamadas o dos ejecuciones usaron el mismo, sin guardarlo."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
