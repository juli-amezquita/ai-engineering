"""Comparación de cada estimación con los datos de la industria (app/context/benchmarks.py).

No cambia ni las horas ni el precio. Calcula:
- la duración de referencia: lo que dura, según QSM, un proyecto con el esfuerzo estimado, sin el
  descubrimiento, y el mínimo razonable (el 75 % de esa duración);
- el esfuerzo en análisis y diseño: el descubrimiento, el diseño de la interfaz, la arquitectura
  (las horas de liderazgo técnico de la configuración) y el diseño UX/UI de cada componente. Solo
  se puede calcular con el inventario de alcance;
- el equipo a tiempo completo, de media y en la semana de más carga.

Los controles que salen de aquí los redacta app/services/pricing.py.
"""

from dataclasses import dataclass

from app.context.benchmarks import (
    HOURS_PER_PERSON_MONTH,
    MIN_SCHEDULE_SHARE,
    QSM_TYPICAL_MONTHS,
    QSM_TYPICAL_PERSON_MONTHS,
    SCHEDULE_EXPONENT,
    TYPICAL_GROWTH,
    WEEKS_PER_MONTH,
)
from app.context.cost_model import CONTINGENCY_RATE, HOURS_PER_WEEK
from app.services.catalog_hours import (
    DESIGN_NAME,
    DISCOVERY_NAME,
    SETUP_NAME,
    InventoryHours,
)
from app.services.planning import ProjectPlan

DESIGNER, ARCHITECT = "Diseño UX/UI", "Liderazgo técnico"


def reference_weeks(hours: float) -> float:
    """Semanas que dura un proyecto típico de QSM con este esfuerzo (horas con imprevistos)."""
    person_months = hours / HOURS_PER_PERSON_MONTH
    months = QSM_TYPICAL_MONTHS * (person_months / QSM_TYPICAL_PERSON_MONTHS) ** SCHEDULE_EXPONENT
    return months * WEEKS_PER_MONTH


def analysis_design_hours(breakdown: InventoryHours) -> int:
    """Horas base de análisis y diseño, con los nombres de las líneas del inventario."""
    total = 0
    for line in breakdown.lines:
        if line.name in (DISCOVERY_NAME, DESIGN_NAME):
            total += line.total
        elif line.name == SETUP_NAME:
            total += line.hours.get(ARCHITECT, 0)
        else:
            total += line.hours.get(DESIGNER, 0)
    return total


@dataclass(frozen=True)
class IndustryComparison:
    hours: float  # horas con imprevistos que se comparan con QSM: sin el descubrimiento, si se conoce
    discovery_hours: float  # las del descubrimiento que se dejaron fuera; 0 si no hay inventario
    reference_weeks: float  # lo que dura un proyecto típico de QSM con ese esfuerzo
    weeks: int  # el cronograma de la estimación
    deadline_weeks: int | None  # el plazo que pidió el cliente, si pidió alguno
    analysis_design_share: float | None  # None si la estimación no tiene inventario de alcance
    average_fte: float
    peak_fte: float

    @property
    def minimum_weeks(self) -> float:
        return self.reference_weeks * MIN_SCHEDULE_SHARE

    @property
    def compressed(self) -> bool:
        return self.weeks < self.minimum_weeks

    @property
    def deadline_below_minimum(self) -> bool:
        """El plazo que pidió el cliente está por debajo del mínimo razonable para este esfuerzo."""
        return self.deadline_weeks is not None and self.deadline_weeks < self.minimum_weeks

    @property
    def reference_fte(self) -> float:
        """Personas a tiempo completo de un proyecto típico de QSM con este esfuerzo."""
        return self.hours / (self.reference_weeks * HOURS_PER_WEEK)

    @property
    def growth_weeks(self) -> float:
        """El cronograma con el crecimiento típico del plazo según QSM."""
        return self.weeks * (1 + TYPICAL_GROWTH["plazo"])


def compare_with_industry(plan: ProjectPlan, breakdown: InventoryHours | None = None) -> IndustryComparison:
    total_hours = sum(plan.total_hours(role) for role in plan.base_hours_by_role)
    discovery = 0.0
    share = None
    if breakdown is not None:
        discovery = sum(line.total for line in breakdown.lines if line.name == DISCOVERY_NAME) * (1 + CONTINGENCY_RATE)
        share = analysis_design_hours(breakdown) / breakdown.base_hours if breakdown.base_hours else None
    compared = total_hours - discovery
    weeks = plan.duration_weeks
    weekly = [sum(load[week] for load in plan.weekly_hours.values()) for week in range(weeks)]
    return IndustryComparison(
        hours=compared,
        discovery_hours=discovery,
        reference_weeks=reference_weeks(compared),
        weeks=weeks,
        deadline_weeks=plan.deadline_weeks,
        analysis_design_share=share,
        average_fte=total_hours / (weeks * HOURS_PER_WEEK),
        peak_fte=max(weekly) / HOURS_PER_WEEK,
    )
