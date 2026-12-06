"""Los eventos de los endpoints en streaming (SSE): el avance, el resultado y el error.

`POST /api/v1/estimate/questions/stream` y `POST /api/v1/estimate/stream` reciben lo mismo que sus
versiones normales y responden con Server-Sent Events. Cada evento tiene un nombre (`event:`) y sus
datos en JSON (`data:`):

| Evento | Cuándo | Datos |
|---|---|---|
| `step_started` | Empieza un paso: el inventario, las horas, el plan o el precio | `StepStartedEvent` |
| `step_done` | Termina un paso, con una frase que lo resume | `StepDoneEvent` |
| `requirements` | El modelo escribió más requisitos del inventario | `RequirementsEvent` |
| `proposal` | El modelo escribió más del resumen o de la propuesta de valor | `ProposalEvent` |
| `result` | La estimación terminó: es el último evento | `QuestionsResponse` o `EstimateResponse` |
| `error` | La estimación falló: es el último evento | `StreamErrorEvent` |

Los avisos salen de app/services/progress.py, que lee el JSON del modelo aunque esté incompleto.
`requirements` y `proposal` traen siempre todo lo escrito hasta ese momento, no solo lo nuevo: un
cliente reemplaza lo que mostraba. Una lista vacía quiere decir que la llamada volvió a empezar.

Cuando la respuesta sale de la caché, los avisos llegan igual, pero de una vez.
"""

from typing import Literal

from pydantic import BaseModel, Field

Step = Literal["inventario", "horas_faltantes", "horas", "plan", "precio"]


class StepStartedEvent(BaseModel):
    step: Step


class StepDoneEvent(BaseModel):
    step: Step
    summary: str = Field(description='Una frase para mostrar, como "15 requisitos: 12 se estiman y 3 por confirmar"')


class RequirementLine(BaseModel):
    description: str
    status: str | None = Field(
        description=(
            "acordado, opcional, condicionado, excluido, o depende si está acordado pero depende de una "
            "pregunta; null mientras el modelo no termina de escribirlo"
        )
    )


class RequirementsEvent(BaseModel):
    requirements: list[RequirementLine] = Field(description="Los requisitos escritos hasta ahora")


class ProposalSection(BaseModel):
    title: str
    text: str


class ProposalEvent(BaseModel):
    sections: list[ProposalSection] = Field(description="El resumen y la propuesta de valor escritos hasta ahora")


class StreamErrorEvent(BaseModel):
    """Un fallo después de abrir el stream, que ya respondió 200: lleva el código que tendría la
    versión normal del endpoint."""

    status_code: int = Field(description="El código HTTP que respondería el endpoint normal: 422, 500, 502, 503 o 504")
    detail: str


ProgressEventOut = StepStartedEvent | StepDoneEvent | RequirementsEvent | ProposalEvent

# El nombre de cada evento de avance en el stream.
PROGRESS_EVENTS: dict[str, type[BaseModel]] = {
    "step_started": StepStartedEvent,
    "step_done": StepDoneEvent,
    "requirements": RequirementsEvent,
    "proposal": ProposalEvent,
}
