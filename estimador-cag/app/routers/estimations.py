"""Endpoints de estimación: las preguntas, la estimación y el historial.

- `POST /api/v1/estimate/questions` hace solo el inventario, guarda la estimación y devuelve su
  `estimation_id` con lo que hay que preguntarle a la consultora: lo que la reunión dejó abierto y
  los datos que faltan.
- `POST /api/v1/estimate` recibe ese `estimation_id` con las respuestas y devuelve la estimación,
  sin volver a recibir la transcripción. Python escribe las respuestas como cambios de alcance, así
  que la consultora nunca redacta instrucciones para el modelo.
- `GET /api/v1/estimates` es el historial, y `GET /api/v1/estimates/{id}` una estimación completa.
- `POST /api/v1/estimates/{id}/retry` reintenta una que falló, desde donde falló.
- `DELETE /api/v1/estimates/{id}` la borra, con su transcripción.

El router solo hace de capa HTTP: valida el request, llama al historial
(app/services/estimation_runs.py) y traduce cada fallo a un código HTTP. El prefijo /api/v1 lo pone
main.py.

El estimador y la revisión se inyectan con `Depends`, así los tests los sustituyen con
`app.dependency_overrides` y prueban los endpoints sin llamar al modelo ni tener una API key. El
repositorio es el que abrió main.py al arrancar.

| Situación | Código |
|---|---|
| El body no es válido, por ejemplo una transcripción vacía o un identificador que no es UUID (FastAPI) | 422 |
| La transcripción no describe un proyecto de software | 422 |
| No existe la estimación, o ya se borró | 404 |
| La estimación está en curso, ya está completa, o no se puede reintentar porque no falló | 409 |
| El modelo devolvió algo que no sirve como estimación | 502 |
| El proveedor está saturado, limita las peticiones o no responde, y el respaldo tampoco | 503 |
| El proveedor tardó demasiado | 504 |
| El proveedor rechazó la petición | 502 |
| La API key no es válida o no tiene permisos | 500, sin dar detalles |

Los errores son los del puerto del LLM (app/services/llm_port.py), no los de un SDK: el router no
sabe qué proveedor respondió.
"""

import logging
from collections.abc import Awaitable
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from app.config import get_settings
from app.schemas.estimation import (
    ErrorResponse,
    EstimateRequest,
    EstimateResponse,
    EstimationDetail,
    HistoryResponse,
    QuestionsRequest,
    QuestionsResponse,
)
from app.services.estimation_runs import (
    EstimationConflictError,
    EstimationNotFoundError,
    EstimationRuns,
    Estimator,
    Reviewer,
)
from app.services.estimation_service import estimate, review_scope
from app.services.llm_service import (
    EstimationError,
    ProviderAuthError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.services.planning import InvalidDraftError, NotASoftwareProjectError
from app.services.scope_questions import ScopeAnswer

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Estimaciones"])

T = TypeVar("T")


def get_estimator() -> Estimator:
    """El estimador real. Los tests lo sustituyen por uno que no llama al modelo."""
    return estimate


def get_reviewer() -> Reviewer:
    """La revisión del alcance real. Los tests la sustituyen por una que no llama al modelo."""
    return review_scope


def get_runs(
    request: Request,
    reviewer: Annotated[Reviewer, Depends(get_reviewer)],
    estimator: Annotated[Estimator, Depends(get_estimator)],
) -> EstimationRuns:
    """El historial, con el repositorio que abrió main.py al arrancar."""
    retention_days = get_settings().RETENTION_DAYS
    return EstimationRuns(request.app.state.repository, reviewer, estimator, retention_days=retention_days)


Runs = Annotated[EstimationRuns, Depends(get_runs)]


def _error(status_code: int, detail: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail=detail)


NOT_FOUND = {404: {"model": ErrorResponse, "description": "No existe la estimación, o ya se borró"}}
CONFLICT = {409: {"model": ErrorResponse, "description": "La estimación no está en un estado que lo permita"}}
RESPONSES: dict[int | str, dict] = {
    422: {"model": ErrorResponse, "description": "Transcripción inválida o que no es un proyecto"},
    500: {"model": ErrorResponse, "description": "Error de configuración del servidor"},
    502: {"model": ErrorResponse, "description": "El modelo devolvió algo que no sirve"},
    503: {"model": ErrorResponse, "description": "El proveedor del LLM no está disponible"},
    504: {"model": ErrorResponse, "description": "El proveedor del LLM tardó demasiado"},
}


@router.post(
    "/estimate",
    response_model=EstimateResponse,
    summary="Estima un proyecto ya revisado, con las respuestas a sus preguntas",
    description=(
        "Recibe el `estimation_id` que devolvió POST /api/v1/estimate/questions y las respuestas. "
        "Si las respuestas cambian el alcance, el modelo repite el inventario con ellas; si no, usa "
        "el que ya está guardado. Después, con las estimaciones de referencia (CAG), el modelo "
        "reparte las horas del catálogo en etapas y redacta la propuesta. Python calcula el "
        "cronograma, los costos, el precio y los márgenes, y escribe el informe interno y la "
        "propuesta para el cliente. La estimación queda guardada, completa o fallida."
    ),
    responses={**RESPONSES, **NOT_FOUND, **CONFLICT},
)
async def create_estimate(request: EstimateRequest, runs: Runs) -> EstimateResponse:
    answers = [ScopeAnswer(answer.question, answer.answer) for answer in request.answers]
    return await _run(runs.estimate(str(request.estimation_id), answers))


@router.post(
    "/estimate/questions",
    response_model=QuestionsResponse,
    summary="Guarda la transcripción y devuelve lo que hay que preguntar antes de estimar",
    description=(
        "Una llamada al LLM: el inventario de alcance. Guarda la estimación y devuelve su "
        "`estimation_id`, con lo que la reunión dejó abierto (sus opciones y lo que no se estima "
        "sin respuesta) y los datos de la lista que la reunión no dio. Las respuestas van después "
        "en `answers` de POST /api/v1/estimate, con el mismo `estimation_id`."
    ),
    responses=RESPONSES,
)
async def create_questions(request: QuestionsRequest, runs: Runs) -> QuestionsResponse:
    return await _run(runs.ask(request.transcription, request.scope_changes, request.name))


@router.get(
    "/estimates",
    response_model=HistoryResponse,
    summary="El historial de estimaciones",
    description=(
        "De la más reciente a la más antigua, sin la transcripción ni los informes. Cada una se "
        "borra sola a los RETENTION_DAYS días de creada."
    ),
)
async def list_estimates(
    runs: Runs, limit: Annotated[int, Query(ge=1, le=200, description="Cuántas devolver")] = 50
) -> HistoryResponse:
    return HistoryResponse(estimations=await runs.history(limit))


@router.get(
    "/estimates/{estimation_id}",
    response_model=EstimationDetail,
    summary="Una estimación guardada, completa",
    description="La transcripción, las preguntas, las respuestas y, si está completa, el resultado.",
    responses=NOT_FOUND,
)
async def get_estimate(estimation_id: UUID, runs: Runs) -> EstimationDetail:
    return await _run(runs.get(str(estimation_id)))


@router.post(
    "/estimates/{estimation_id}/retry",
    response_model=EstimateResponse,
    summary="Reintenta una estimación que falló, desde donde falló",
    description=(
        "Con las mismas respuestas. No vuelve a leer la reunión: usa el inventario guardado y, si "
        "las respuestas ya lo habían cambiado, también ese. Si falló el plan, solo se repite el plan."
    ),
    responses={**RESPONSES, **NOT_FOUND, **CONFLICT},
)
async def retry_estimate(estimation_id: UUID, runs: Runs) -> EstimateResponse:
    return await _run(runs.retry(str(estimation_id)))


@router.delete(
    "/estimates/{estimation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Borra una estimación, con su transcripción",
    responses=NOT_FOUND,
)
async def delete_estimate(estimation_id: UUID, runs: Runs) -> Response:
    await _run(runs.delete(str(estimation_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


async def _run(call: Awaitable[T]) -> T:
    """Espera al servicio y traduce cada fallo a un código HTTP."""
    try:
        return await call
    except EstimationNotFoundError as error:
        raise _error(status.HTTP_404_NOT_FOUND, str(error)) from error
    except EstimationConflictError as error:
        raise _error(status.HTTP_409_CONFLICT, str(error)) from error
    except NotASoftwareProjectError as error:
        detail = f"La transcripción no describe un proyecto de software: {error}"
        raise _error(status.HTTP_422_UNPROCESSABLE_CONTENT, detail) from error
    except (EstimationError, InvalidDraftError) as error:
        logger.warning("Respuesta del modelo inservible: %s", error)
        raise _error(status.HTTP_502_BAD_GATEWAY, str(error)) from error
    except ProviderAuthError as error:
        logger.error("El proveedor %s rechazó la API key (%s)", error.provider, error.status_code)
        detail = "Error de configuración del servidor con el proveedor del LLM"
        raise _error(status.HTTP_500_INTERNAL_SERVER_ERROR, detail) from error
    except ProviderUnavailableError as error:
        logger.warning("Proveedor no disponible: %s", error)
        detail = "El proveedor del LLM no está disponible. Inténtalo de nuevo en unos minutos"
        raise _error(status.HTTP_503_SERVICE_UNAVAILABLE, detail) from error
    except ProviderTimeoutError as error:
        detail = "El proveedor del LLM tardó demasiado en responder"
        raise _error(status.HTTP_504_GATEWAY_TIMEOUT, detail) from error
    except ProviderRequestError as error:
        logger.error("El proveedor %s rechazó la petición (%s)", error.provider, error.status_code)
        code = f" ({error.status_code})" if error.status_code else ""
        detail = f"El proveedor del LLM rechazó la petición{code}"
        raise _error(status.HTTP_502_BAD_GATEWAY, detail) from error
