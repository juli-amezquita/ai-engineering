"""Schema de GET /api/v1/context: el contexto CAG que recibe el modelo, de solo lectura.

Son los system prompts tal como se envían y las estimaciones de referencia tal como entran al
prompt del plan. Los muestra el panel lateral de la interfaz. No llevan dinero: el system prompt no
tiene tarifas, costos ni márgenes.
"""

from typing import Literal

from pydantic import BaseModel, Field


class PromptOut(BaseModel):
    name: Literal["inventario", "plan", "horas"] = Field(
        description="inventario: el de la primera llamada; plan: el de la segunda; horas: el que completa las horas que faltan"
    )
    version: str = Field(description="La versión escrita en el código, que se sube cuando cambian sus instrucciones")
    fingerprint: str = Field(description="Los primeros 12 caracteres de su SHA-256: cambia si cambia cualquier parte del texto")
    text: str


class ExampleOut(BaseModel):
    title: str = Field(description="El nombre del proyecto de referencia")
    text: str = Field(description="La estimación tal como entra al system prompt del plan")


class ContextResponse(BaseModel):
    prompts: list[PromptOut]
    examples: list[ExampleOut]
