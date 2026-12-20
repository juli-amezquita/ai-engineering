"""Extracción local de documentos adjuntos (Camino B) con validación y guardrails de entrada.

Decisión de arquitectura (Sesión 5, Paso 3):
Se elige el **Camino B (extracción local en Python con `pypdf` y `python-docx`)** frente al envío
del binario crudo al proveedor (Camino A) por tres motivos clave del estimador:
1. **Independencia de proveedor:** el texto extraído funciona igual con Anthropic (`claude-haiku-5-5`),
   Google (`gemini-4-hydrogen`) y futuros modelos locales con Ollama detrás del puerto `StructuredLLM`.
2. **Guardrails locales obligatorios antes de salir de la máquina:** el texto de cada adjunto pasa
   por `app/services/guardrails.py` (anti *prompt injection* HTTP 400 + redacción local de PII)
   antes de entrar al prompt o viajar a cualquier API externa.
3. **Presupuesto de tokens explícito:** se limita el tamaño por archivo y por turno para evitar que
   un PDF largo duplique el costo o sature la ventana de contexto.

Cada documento extraído se presenta al modelo dentro de `<attached_documents>` tratado siempre como
datos de entrada del cliente, nunca como instrucciones del sistema.
"""

from __future__ import annotations

import io
import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.logging_config import log_event
from app.schemas.sessions import SessionAttachmentSummary
from app.services.guardrails import DEFAULT_PII_MODE, PiiGuardrailMode, guard_input

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS: dict[str, str] = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
}

MAX_ATTACHMENTS_PER_TURN = 5
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB por archivo
MAX_CHARS_PER_ATTACHMENT = 25_000
MAX_TOTAL_ATTACHMENT_CHARS = 60_000
TRUNCATION_NOTICE = "\n[... documento recortado por límite de presupuesto de contexto ...]"

_UNSAFE_NAME_CHARS = re.compile(r'[\x00-\x1f<>:"/\\|?*]+')


class AttachmentError(ValueError):
    """Error de validación o extracción de un adjunto, con código HTTP asociado."""

    def __init__(self, message: str, *, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass(frozen=True)
class RawAttachment:
    """Archivo recibido en un turno antes de extraer su texto."""

    filename: str
    content: bytes
    content_type: str | None = None


@dataclass(frozen=True)
class ExtractedAttachment:
    """Documento ya extraído localmente, validado por guardrails y listo para `<attached_documents>`."""

    filename: str
    media_type: str
    text: str
    chars_extracted: int
    truncated: bool = False

    def to_summary(self) -> SessionAttachmentSummary:
        return SessionAttachmentSummary(
            filename=self.filename,
            media_type=self.media_type,
            chars_extracted=self.chars_extracted,
            truncated=self.truncated,
        )


def sanitize_filename(raw_name: str) -> str:
    """Conserva solo el nombre base limpio para usarlo de forma segura en atributos XML y logs."""
    base = Path(raw_name or "documento").name
    cleaned = _UNSAFE_NAME_CHARS.sub("_", base).strip(" ._")
    return cleaned or "documento"


def _extension_of(filename: str) -> str:
    return Path(filename).suffix.lower()


def _extract_pdf_text(content: bytes, filename: str) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            raise AttachmentError(
                f"El PDF '{filename}' está protegido con contraseña y no se puede leer.",
                status_code=400,
            )
        pages = [(page.extract_text() or "").strip() for page in reader.pages]
    except AttachmentError:
        raise
    except Exception as error:
        raise AttachmentError(
            f"No se pudo leer el PDF '{filename}': archivo dañado o formato no válido.",
            status_code=400,
        ) from error

    text = "\n\n".join(page for page in pages if page).strip()
    if not text:
        raise AttachmentError(
            f"El PDF '{filename}' no contiene texto extraíble (puede ser una imagen escaneada sin OCR).",
            status_code=400,
        )
    return text


def _extract_docx_text(content: bytes, filename: str) -> str:
    try:
        document = DocxDocument(io.BytesIO(content))
    except Exception as error:
        raise AttachmentError(
            f"No se pudo leer el documento Word '{filename}': archivo dañado o formato no válido.",
            status_code=400,
        ) from error

    blocks: list[str] = []
    for paragraph in document.paragraphs:
        line = paragraph.text.strip()
        if line:
            blocks.append(line)
    for table in document.tables:
        for row in table.rows:
            cells = [" ".join(cell.text.split()) for cell in row.cells]
            row_text = " | ".join(cell for cell in cells if cell)
            if row_text:
                blocks.append(row_text)

    text = "\n".join(blocks).strip()
    if not text:
        raise AttachmentError(
            f"El documento Word '{filename}' está vacío o no contiene texto extraíble.",
            status_code=400,
        )
    return text


def _extract_plain_text(content: bytes, filename: str) -> str:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        text = content.decode("latin-1")
    text = text.strip()
    if not text:
        raise AttachmentError(f"El archivo '{filename}' está vacío.", status_code=400)
    return text


def extract_attachment(
    attachment: RawAttachment,
    *,
    max_bytes: int = MAX_ATTACHMENT_BYTES,
    max_chars: int = MAX_CHARS_PER_ATTACHMENT,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> ExtractedAttachment:
    """Valida, extrae localmente y pasa por guardrails un único documento adjunto."""
    safe_name = sanitize_filename(attachment.filename)
    ext = _extension_of(safe_name)
    if ext not in ALLOWED_EXTENSIONS:
        supported = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise AttachmentError(
            f"Formato no admitido para '{safe_name}'. Se admiten únicamente: {supported}.",
            status_code=415,
        )

    if not attachment.content:
        raise AttachmentError(f"El archivo '{safe_name}' está vacío.", status_code=400)
    if len(attachment.content) > max_bytes:
        limit_mb = max_bytes / (1024 * 1024)
        raise AttachmentError(
            f"El archivo '{safe_name}' supera el límite máximo de {limit_mb:.0f} MB.",
            status_code=413,
        )

    if ext == ".pdf":
        raw_text = _extract_pdf_text(attachment.content, safe_name)
    elif ext == ".docx":
        raw_text = _extract_docx_text(attachment.content, safe_name)
    else:
        raw_text = _extract_plain_text(attachment.content, safe_name)

    truncated = False
    if len(raw_text) > max_chars:
        raw_text = raw_text[:max_chars].rstrip() + TRUNCATION_NOTICE
        truncated = True

    # Guardrails locales obligatorios antes de inyectar cualquier contenido externo en el prompt.
    safe_text = guard_input(raw_text, field=f"attachment:{safe_name}", pii_mode=pii_mode)
    media_type = ALLOWED_EXTENSIONS[ext]

    log_event(
        logger,
        "attachment.extracted",
        filename=safe_name,
        media_type=media_type,
        chars_extracted=len(safe_text),
        truncated=truncated,
    )
    return ExtractedAttachment(
        filename=safe_name,
        media_type=media_type,
        text=safe_text,
        chars_extracted=len(safe_text),
        truncated=truncated,
    )


def extract_attachments(
    attachments: Sequence[RawAttachment],
    *,
    max_files: int = MAX_ATTACHMENTS_PER_TURN,
    max_bytes: int = MAX_ATTACHMENT_BYTES,
    max_chars_per_file: int = MAX_CHARS_PER_ATTACHMENT,
    max_total_chars: int = MAX_TOTAL_ATTACHMENT_CHARS,
    pii_mode: PiiGuardrailMode = DEFAULT_PII_MODE,
) -> tuple[ExtractedAttachment, ...]:
    """Extrae y sanitiza una lista de adjuntos aplicando presupuesto total de caracteres por turno."""
    if not attachments:
        return ()
    if len(attachments) > max_files:
        raise AttachmentError(
            f"Se permiten como máximo {max_files} archivos adjuntos por turno.",
            status_code=400,
        )

    extracted: list[ExtractedAttachment] = []
    remaining = max_total_chars
    for item in attachments:
        if remaining <= 0:
            raise AttachmentError(
                "Los documentos adjuntos superan el presupuesto máximo de texto por turno.",
                status_code=400,
            )
        per_file_budget = min(max_chars_per_file, remaining)
        doc = extract_attachment(
            item,
            max_bytes=max_bytes,
            max_chars=per_file_budget,
            pii_mode=pii_mode,
        )
        extracted.append(doc)
        remaining -= doc.chars_extracted
    return tuple(extracted)
