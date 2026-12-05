"""Los logs de la aplicación, en JSON: una línea por evento, con el identificador de la estimación.

Cada línea es un objeto JSON con la hora, el nivel, el módulo, el nombre del evento y sus datos.
Así se pueden filtrar todas las líneas de una estimación por su `estimation_id`, sumar costos o
contar cuántas veces respondió el respaldo, sin leer texto libre.

Decisiones:
- La librería estándar `logging`, con un formateador propio, en lugar de structlog: basta para
  escribir JSON y no suma una dependencia.
- Cada línea lleva el identificador de la estimación en curso (app/services/tracing.py), también
  las de los módulos que no lo conocen, como el router.
- Nunca se registra el texto de la transcripción ni el de las respuestas, solo datos de control
  (duda 5 de la S3), porque las transcripciones traen datos de empleados. Por eso, de una excepción
  solo se registra su tipo: el mensaje de un error de validación puede citar la respuesta del
  modelo. El texto completo se guarda aparte, en la base de datos (app/services/estimation_runs.py),
  y se borra a los RETENTION_DAYS días.
- `LOG_LEVEL` solo afecta a la aplicación (`app.*`). Las librerías solo muestran advertencias, para
  que en DEBUG ningún SDK vuelque las transcripciones al log.
"""

import json
import logging
from datetime import UTC, datetime

from app.services.tracing import current_estimation_id


class JsonFormatter(logging.Formatter):
    """Una línea JSON por registro, con los datos del evento que vienen en `extra={"fields": ...}`."""

    def format(self, record: logging.LogRecord) -> str:
        data = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }
        estimation_id = getattr(record, "estimation_id", None)
        if estimation_id:
            data["estimation_id"] = estimation_id
        data.update(getattr(record, "fields", None) or {})
        if record.exc_info and record.exc_info[1] is not None:
            data["exception"] = type(record.exc_info[1]).__name__  # solo el tipo, nunca el mensaje
        return json.dumps(data, ensure_ascii=False, default=str)


class EstimationIdFilter(logging.Filter):
    """Pone en cada registro el identificador de la estimación en curso, si lo hay."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not getattr(record, "estimation_id", None):
            record.estimation_id = current_estimation_id()
        return True


def log_event(logger: logging.Logger, event: str, level: int = logging.INFO, **fields: object) -> None:
    """Registra un evento con sus datos, por ejemplo `log_event(logger, "llm.call.finished", cost_usd=0.01)`."""
    logger.log(level, event, extra={"fields": fields, "estimation_id": current_estimation_id()})


def configure_logging(level: str) -> None:
    """Los logs de la aplicación en JSON por la salida de errores. Se puede llamar más de una vez."""
    root = logging.getLogger()
    if not any(isinstance(handler.formatter, JsonFormatter) for handler in root.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        handler.addFilter(EstimationIdFilter())
        root.addHandler(handler)
    root.setLevel(logging.WARNING)
    logging.getLogger("app").setLevel(level)
