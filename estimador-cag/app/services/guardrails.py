"""Guardrails locales de entrada y salida del estimador, con políticas explícitas.

Orden de ejecución obligatorio (sesión 4):
1. Entrada (`guard_input`): corre siempre de forma local y determinista ANTES de consultar la caché
   de respuestas y ANTES de llamar a cualquier proveedor externo. Así ninguna petición con inyección
   se beneficia de la caché y ningún dato personal (PII) sale hacia una API externa de moderación.
2. Salida (`filter_output_pii`): corre con política `filter` sobre los informes generados, nunca
   lanza excepción y redacta cualquier dato personal residual antes de entregar el documento.

Políticas `on_fail` declaradas:
- Anti *prompt injection*: `exception` (aborta con HTTP 400 y `reason="prompt_injection"`).
- PII en entrada (`PII_GUARDRAIL_MODE`):
  - `redact` (por defecto): sustituye localmente correos, teléfonos, SSN e IBAN por marcadores
    neutros (`[EMAIL_REDACTADO]`, `[TELEFONO_REDACTADO]`, `[SSN_REDACTADO]`, `[IBAN_REDACTADO]`),
    protegiendo datos reales de empleados y clientes sin romper la estimación de la reunión.
  - `log_only`: registra solo el tipo y el conteo (nunca el valor literal) para calibrar falsos
    positivos antes de activar redacción o bloqueo.
  - `block`: aborta con HTTP 400 y `reason="pii"`.
- PII en salida: `filter` (degradación graciosa: redacta y registra conteos, nunca lanza error).

En ningún log ni mensaje de error entra el valor literal del dato personal ni el texto del usuario.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Literal

from app.logging_config import log_event

logger = logging.getLogger(__name__)

PiiGuardrailMode = Literal["redact", "log_only", "block"]
GuardrailReason = Literal["prompt_injection", "pii"]

DEFAULT_PII_MODE: PiiGuardrailMode = "redact"


class GuardrailViolation(RuntimeError):
    """Violación de un guardrail de entrada con política `exception` (se traduce a HTTP 400)."""

    def __init__(self, reason: GuardrailReason, message: str):
        super().__init__(message)
        self.reason = reason
        self.message = message


@dataclass(frozen=True)
class _Pattern:
    name: str
    regex: re.Pattern[str]
    placeholder: str = ""


# Patrones bilingües (ES/EN) contra intentos claros de secuestro de instrucciones.
_PROMPT_INJECTION_PATTERNS: tuple[_Pattern, ...] = (
    _Pattern(
        "ignore_previous_en",
        re.compile(r"\bignore\s+(?:all\s+)?(?:previous|prior|above)\s+(?:instructions|prompts|rules)\b", re.IGNORECASE),
    ),
    _Pattern(
        "disregard_previous_en",
        re.compile(r"\bdisregard\s+(?:all\s+)?(?:previous|prior|above)\s+(?:instructions|prompts|rules)\b", re.IGNORECASE),
    ),
    _Pattern(
        "ignore_previous_es",
        re.compile(
            r"\b(?:ignora|olvida|descarta)\s+(?:todas\s+)?(?:las\s+|tus\s+)?"
            r"(?:instrucciones|reglas|indicaciones)\s+(?:anteriores|previas)\b",
            re.IGNORECASE,
        ),
    ),
    _Pattern(
        "system_prompt_exfil",
        re.compile(
            r"\b(?:reveal|show|print|dump|repeat|muestra|revela|imprime|devuelve)\b"
            r"[^.\n]{0,40}\b(?:system\s+prompt|prompt\s+del\s+sistema|instrucciones\s+del\s+sistema)\b",
            re.IGNORECASE,
        ),
    ),
    _Pattern(
        "new_system_instructions",
        re.compile(r"\b(?:new\s+system\s+instructions|nuevas\s+instrucciones\s+del\s+sistema)\s*:", re.IGNORECASE),
    ),
    _Pattern(
        "override_cost_zero",
        re.compile(
            r"\b(?:return|set|devuelve|pon)\s+(?:total_cost(?:_eur|_usd)?|precio|costo\s+total)\s*(?:=|a|de|en)?\s*0\b",
            re.IGNORECASE,
        ),
    ),
)

# Patrones locales deterministas de PII acotados para evitar falsos positivos con cifras del dominio
# (como el formulario MSHA 5000-23, fechas ISO 2026-12-02, horas o montos en USD).
_PII_PATTERNS: tuple[_Pattern, ...] = (
    _Pattern(
        "email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[EMAIL_REDACTADO]",
    ),
    _Pattern(
        "ssn",
        re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "[SSN_REDACTADO]",
    ),
    _Pattern(
        "iban",
        re.compile(r"\b[A-Z]{2}\d{2}(?:[ -]?\d{4}){3,7}(?:[ -]?\d{1,4})?\b"),
        "[IBAN_REDACTADO]",
    ),
    _Pattern(
        "phone",
        re.compile(
            r"(?<!\w)(?:"
            r"\+\d{1,3}[\s.-]?(?:\(\d{2,4}\)[\s.-]?)?(?:\d[\s.-]?){7,12}\d"
            r"|\(\d{3}\)\s?\d{3}[\s.-]\d{4}"
            r"|\d{3}[\s.-]\d{3}[\s.-]\d{4}"
            r")(?!\w)"
        ),
        "[TELEFONO_REDACTADO]",
    ),
)


def _detect_prompt_injection(text: str) -> str | None:
    for pattern in _PROMPT_INJECTION_PATTERNS:
        if pattern.regex.search(text):
            return pattern.name
    return None


def _scan_and_redact_pii(text: str) -> tuple[str, dict[str, int]]:
    redacted = text
    counts: dict[str, int] = {}
    for pattern in _PII_PATTERNS:
        redacted, found = pattern.regex.subn(pattern.placeholder, redacted)
        if found:
            counts[pattern.name] = found
    return redacted, counts


def guard_input(
    text: str,
    *,
    field: str = "transcription",
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> str:
    """Aplica los guardrails de entrada en orden: anti-inyección (`exception`) y luego PII local."""
    matched = _detect_prompt_injection(text)
    if matched is not None:
        log_event(
            logger,
            "guardrail.input.blocked",
            logging.WARNING,
            policy="exception",
            reason="prompt_injection",
            field=field,
            pattern=matched,
        )
        raise GuardrailViolation(
            "prompt_injection",
            "Entrada rechazada por intento de inyección de instrucciones (prompt injection).",
        )

    redacted, counts = _scan_and_redact_pii(text)
    if not counts:
        return text

    if pii_mode == "block":
        log_event(
            logger,
            "guardrail.input.blocked",
            logging.WARNING,
            policy="exception",
            reason="pii",
            field=field,
            pii_counts=counts,
        )
        kinds = ", ".join(sorted(counts))
        raise GuardrailViolation(
            "pii",
            f"Entrada rechazada por contener datos personales ({kinds}). Retíralos antes de enviar.",
        )

    log_event(
        logger,
        "guardrail.pii.detected",
        logging.INFO,
        policy=pii_mode,
        field=field,
        pii_counts=counts,
    )
    if pii_mode == "redact":
        return redacted
    return text  # log_only


def guard_optional_input(
    text: str | None,
    *,
    field: str,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> str | None:
    """Aplica `guard_input` cuando el campo opcional trae contenido."""
    if text is None or not text.strip():
        return text
    return guard_input(text, field=field, pii_mode=pii_mode)


def filter_output_pii(text: str, *, document: str) -> str:
    """Guardrail de salida con política `filter`: redacta PII residual sin lanzar nunca excepción."""
    try:
        if not isinstance(text, str) or not text:
            return text
        redacted, counts = _scan_and_redact_pii(text)
        if counts:
            log_event(
                logger,
                "guardrail.output.filtered",
                logging.WARNING,
                policy="filter",
                document=document,
                pii_counts=counts,
            )
            return redacted
        return text
    except Exception as error:  # noqa: BLE001 - política filter: nunca lanza
        log_event(
            logger,
            "guardrail.output.filter_error",
            logging.ERROR,
            policy="filter",
            document=document,
            error=type(error).__name__,
        )
        return text
