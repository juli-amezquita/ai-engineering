"""Evaluador de consistencia: ¿la misma reunión da siempre la misma estimación?

Manda la misma transcripción varias veces al modelo real, guarda cada borrador y mide cuánto
cambian las cifras que Python calcula con ellos: horas base, precio, semanas, horas de cada perfil
y los puntos de alcance que quedan por confirmar.

Con el inventario, cada estimación también se compara con los datos de QSM, como en el informe
interno: la duración de referencia, si el cronograma queda comprimido, la parte del esfuerzo que
va a análisis y diseño y los avisos que verá la consultora.

Mide cualquiera de los dos recorridos, con `--pipeline`:
- inventario (el del servicio): el inventario de alcance, las horas del catálogo y el plan, en dos
  llamadas (app/services/plan_service.py);
- directo: el borrador en una sola llamada, con las horas del modelo. Es la línea base.

Sirve para juzgar con números cualquier cambio del prompt, de los ejemplos o del preprocesamiento:
se mide una línea base, se hace el cambio y se vuelve a medir con la misma transcripción.

Cada estimación cuesta dinero (unos 0.01 USD con claude-haiku-5-5) y tarda cerca de un minuto, así
que no se ejecuta en los tests ni en el pipeline: se lanza a mano desde estimador-cag/.

    uv run python -m evals.consistency run transcripciones/onboarding_seguridad_canteras.txt --runs 10 --label inventario-v1
    uv run python -m evals.consistency run transcripciones/onboarding_seguridad_canteras.txt --runs 5 --pipeline directo --label linea-base
    uv run python -m evals.consistency report evals/resultados/<carpeta> [<otra carpeta> ...]

`run` guarda en evals/resultados/<fecha>_<etiqueta>/ un JSON por llamada, la configuración y el
informe. `report` vuelve a calcular el informe con los borradores guardados y el código actual, sin
llamar al modelo. Con varias carpetas solo las compara: no reescribe sus informes, que quedan como
los dio el código de su día.

La carpeta guarda los borradores, que no llevan nombres (lo exigen las reglas del prompt), y una
huella de la transcripción, nunca su texto.

Cada llamada se salta la caché de respuestas (app/services/response_cache.py), aunque esté
encendida: el evaluador mide cuánto varía el modelo, y con la caché solo la primera llamada
llegaría al modelo y la variación daría 0 %.
"""

import argparse
import asyncio
import json
import re
import statistics
import subprocess
import sys
import time
import unicodedata
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from app.config import get_settings
from app.context.benchmarks import MIN_ANALYSIS_DESIGN_SHARE
from app.schemas.draft import EstimationDraft
from app.schemas.inventory import Deadline, ScopeInventory
from app.services.catalog_hours import inventory_hours
from app.services.formatting import number, pct
from app.services.inventory_service import get_inventory_prompt
from app.services.llm_service import (
    DraftResult,
    ProviderAuthError,
    ProviderRequestError,
    generate_draft,
    get_system_prompt,
)
from app.services.plan_service import generate_draft_from_inventory, get_plan_prompt
from app.services.planning import build_plan
from app.services.pricing import WARNING, price_project
from app.services.response_cache import skip_cache
from app.services.scope_rules import scope_warnings
from app.services.tracing import estimation_scope, fingerprint

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = Path(__file__).resolve().parent / "resultados"
CONFIG_FILE = "config.json"
REPORT_FILE = "informe.md"
SUMMARY_FILE = "resumen.json"
RUN_PATTERN = "llamada_*.json"

# Errores de configuración: si la clave, el modelo o la petición están mal, fallarán todas las
# llamadas. Un modelo que no existe pasa al respaldo si lo hay, y sin respaldo llega aquí.
FATAL_ERRORS = (ProviderAuthError, ProviderRequestError)

Generator = Callable[[str, str | None], Awaitable[DraftResult]]

# Los dos recorridos: cómo se genera el borrador y con qué system prompts.
PIPELINES: dict[str, tuple[Generator, Callable[[], list[str]]]] = {
    "inventario": (generate_draft_from_inventory, lambda: [get_inventory_prompt(), get_plan_prompt()]),
    "directo": (generate_draft, lambda: [get_system_prompt()]),
}

# Las cifras que se comparan entre llamadas: (atributo de RunMetrics, nombre en el informe).
FIGURES = (("base_hours", "Horas base"), ("price", "Precio (USD)"), ("weeks", "Semanas"))


# ---------------------------------------------------------------------------
# Lanzar las llamadas
# ---------------------------------------------------------------------------


def git_commit() -> str | None:
    """El commit del código, y si `app/` tiene cambios sin guardar (por ejemplo, en el prompt)."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        changes = subprocess.run(
            ["git", "status", "--porcelain", "--", "app"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    return f"{commit} con cambios sin commit en app/" if changes else commit


def run_path(folder: Path, run: int) -> Path:
    return folder / f"llamada_{run:02d}.json"


def draft_record(result: DraftResult) -> dict:
    """Lo que se guarda de una estimación: el borrador, el inventario si lo hubo y cada llamada."""
    record = {
        "model": result.model,
        "provider": result.provider,
        "input_tokens": result.input_tokens,
        "cache_creation_input_tokens": result.cache_creation_input_tokens,
        "cache_read_input_tokens": result.cache_read_input_tokens,
        "output_tokens": result.output_tokens,
        "latency_ms": result.latency_ms,
        "estimated_cost_usd": result.estimated_cost_usd,
        "draft": result.draft.model_dump(mode="json"),
        "calls": [
            {**vars(call), "estimated_cost_usd": call.estimated_cost_usd} for call in result.calls
        ],
    }
    if result.inventory is not None:
        record["inventory"] = result.inventory.model_dump(mode="json")
    return record


async def call_once(
    run: int,
    transcription: str,
    scope_changes: str | None,
    generate: Generator,
    folder: Path,
    serialize: Callable[[object], dict] = draft_record,
) -> dict:
    """Una llamada. Si falla, el error se guarda como un resultado más: también cuenta."""
    start = time.perf_counter()
    # Cada llamada es una estimación aparte en el log, y siempre llega al modelo.
    with estimation_scope() as estimation_id, skip_cache():
        try:
            result = await generate(transcription, scope_changes)
        except FATAL_ERRORS:
            raise
        except Exception as error:  # noqa: BLE001
            result, failure = None, error
    if result is None:
        record = {
            "run": run,
            "ok": False,
            "estimation_id": estimation_id,
            "error": f"{type(failure).__name__}: {failure}",
            "latency_ms": round((time.perf_counter() - start) * 1000),
            # una respuesta cortada se cobra aunque la llamada falle
            "estimated_cost_usd": getattr(failure, "cost_usd", None),
        }
        print(f"  Llamada {run}: falló ({record['error']})", flush=True)
    else:
        record = {"run": run, "ok": True, "estimation_id": estimation_id, **serialize(result)}
        print(f"  Llamada {run}: lista en {record['latency_ms'] / 1000:.0f} s", flush=True)
    run_path(folder, run).write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return record


async def run_many(
    transcription: str,
    *,
    runs: int,
    folder: Path,
    scope_changes: str | None = None,
    concurrency: int = 4,
    generate: Generator = generate_draft,
    serialize: Callable[[object], dict] = draft_record,
) -> list[dict]:
    """Lanza `runs` llamadas con la misma transcripción y guarda cada una en `folder`.

    La primera va sola: escribe el system prompt en la caché del proveedor, y las demás lo leen
    a una décima parte del precio. Las demás van en paralelo, como mucho `concurrency` a la vez.
    `serialize` decide qué se guarda de cada respuesta (el borrador por defecto).
    """
    records = [await call_once(1, transcription, scope_changes, generate, folder, serialize)]
    semaphore = asyncio.Semaphore(concurrency)

    async def limited(run: int) -> dict:
        async with semaphore:
            return await call_once(run, transcription, scope_changes, generate, folder, serialize)

    records += await asyncio.gather(*(limited(run) for run in range(2, runs + 1)))
    return records


# ---------------------------------------------------------------------------
# Medir
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RunMetrics:
    """Las cifras de una llamada, calculadas con el mismo código que usa el servicio."""

    run: int
    base_hours: int
    price: int
    weeks: int  # duración final, después de los ajustes de Python
    proposed_weeks: int  # lo que propuso el modelo
    requested_weeks: int | None  # el plazo que pidió el cliente, según el inventario
    tasks: int
    hours_by_role: dict[str, int]
    open_scope_questions: tuple[str, ...]
    adjustments: int  # etapas que Python alargó porque alguien no cabía
    moved_weeks: bool  # si Python movió semanas entre etapas para cumplir el plazo
    reference_weeks: float  # lo que dura un proyecto típico de QSM con ese esfuerzo
    minimum_weeks: float  # por debajo, el cronograma queda comprimido
    compressed: bool
    deadline_below_minimum: bool  # el plazo del cliente es más corto que el mínimo
    analysis_design_share: float | None  # None sin inventario de alcance
    average_fte: float
    peak_fte: float
    warnings: tuple[str, ...]  # los avisos del informe interno
    cost_usd: float | None = None
    latency_ms: int = 0


def measure(
    run: int,
    draft: EstimationDraft,
    *,
    deadline_weeks: int | None = None,
    inventory: ScopeInventory | None = None,
    cost_usd: float | None = None,
    latency_ms: int = 0,
) -> RunMetrics:
    """Con el inventario, el precio se calcula como en el servicio: con el desglose de horas, que
    deja fuera el descubrimiento al comparar con QSM y permite medir el análisis y diseño."""
    breakdown = inventory_hours(inventory) if inventory is not None else None
    warnings = scope_warnings(inventory, draft.phases) if inventory is not None else ()
    pricing = price_project(
        build_plan(draft, deadline_weeks=deadline_weeks), breakdown=breakdown, scope_warnings=warnings
    )
    plan, industry = pricing.plan, pricing.industry
    return RunMetrics(
        run=run,
        base_hours=pricing.base_hours,
        price=pricing.statement.price,
        weeks=plan.duration_weeks,
        proposed_weeks=sum(phase.weeks for phase in draft.phases),
        requested_weeks=deadline_weeks,
        tasks=len(draft.tasks),
        hours_by_role=dict(plan.base_hours_by_role),
        open_scope_questions=tuple(draft.open_scope_questions),
        adjustments=len(plan.adjustments),
        moved_weeks=plan.moved_weeks is not None,
        reference_weeks=industry.reference_weeks,
        minimum_weeks=industry.minimum_weeks,
        compressed=industry.compressed,
        deadline_below_minimum=industry.deadline_below_minimum,
        analysis_design_share=industry.analysis_design_share,
        average_fte=industry.average_fte,
        peak_fte=industry.peak_fte,
        warnings=tuple(check.text for check in pricing.checks if check.status == WARNING),
        cost_usd=cost_usd,
        latency_ms=latency_ms,
    )


@dataclass(frozen=True)
class Spread:
    """Cuánto cambia una cifra de una llamada a otra."""

    values: tuple[float, ...]

    @property
    def mean(self) -> float:
        return statistics.fmean(self.values)

    @property
    def median(self) -> float:
        return statistics.median(self.values)

    @property
    def minimum(self) -> float:
        return min(self.values)

    @property
    def maximum(self) -> float:
        return max(self.values)

    @property
    def stdev(self) -> float | None:
        return statistics.stdev(self.values) if len(self.values) > 1 else None

    @property
    def amplitude(self) -> float | None:
        """Cuánto más alta es la llamada más alta que la más baja: 0.35 es un 35 % más."""
        if len(self.values) < 2 or self.minimum <= 0:
            return None
        return self.maximum / self.minimum - 1

    @property
    def cv(self) -> float | None:
        """Coeficiente de variación: la desviación estándar sobre la media. Más bajo, más estable."""
        if self.stdev is None or self.mean <= 0:
            return None
        return self.stdev / self.mean

    def as_dict(self) -> dict:
        return {
            "media": self.mean,
            "mediana": self.median,
            "minimo": self.minimum,
            "maximo": self.maximum,
            "desviacion_estandar": self.stdev,
            "amplitud": self.amplitude,
            "cv": self.cv,
        }


@dataclass(frozen=True)
class Summary:
    """Todas las llamadas de una carpeta: las que dieron un borrador válido y las que no."""

    label: str
    config: dict
    metrics: tuple[RunMetrics, ...]
    failures: tuple[dict, ...]  # {"run": n, "error": "..."}

    @property
    def attempts(self) -> int:
        return len(self.metrics) + len(self.failures)

    def spread(self, figure: str) -> Spread:
        return Spread(tuple(getattr(metrics, figure) for metrics in self.metrics))

    @property
    def roles(self) -> list[str]:
        """Los perfiles que aparecen en alguna llamada, en el orden en que salen."""
        seen: dict[str, None] = {}
        for metrics in self.metrics:
            seen.update(dict.fromkeys(metrics.hours_by_role))
        return list(seen)

    def role_spread(self, role: str) -> Spread:
        """Las horas del perfil en cada llamada; si no aparece en una, cuenta como 0."""
        return Spread(tuple(metrics.hours_by_role.get(role, 0) for metrics in self.metrics))

    def count(self, flag: Callable[[RunMetrics], bool]) -> int:
        """Cuántas llamadas cumplen una condición, por ejemplo tener el cronograma comprimido."""
        return sum(1 for metrics in self.metrics if flag(metrics))

    @property
    def analysis_design(self) -> Spread | None:
        """La parte del esfuerzo en análisis y diseño, en las llamadas que traen inventario."""
        shares = tuple(m.analysis_design_share for m in self.metrics if m.analysis_design_share is not None)
        return Spread(shares) if shares else None

    def role_presence(self, role: str) -> int:
        return sum(1 for metrics in self.metrics if metrics.hours_by_role.get(role, 0) > 0)

    @property
    def partial_roles(self) -> list[str]:
        """Perfiles que el modelo incluye en unas llamadas y en otras no."""
        return [role for role in self.roles if self.role_presence(role) < len(self.metrics)]

    @property
    def total_cost_usd(self) -> float | None:
        """Lo que costaron las llamadas válidas y lo que se sabe de las que fallaron, como una
        respuesta cortada, que el proveedor cobra igual."""
        costs = [metrics.cost_usd for metrics in self.metrics]
        if not costs or None in costs:
            return None
        failed = [failure.get("cost_usd") or 0.0 for failure in self.failures]
        return round(sum(costs) + sum(failed), 4)

    def as_dict(self) -> dict:
        return {
            "etiqueta": self.label,
            "config": self.config,
            "llamadas": self.attempts,
            "validas": len(self.metrics),
            "fallidas": list(self.failures),
            "cifras": {figure: self.spread(figure).as_dict() for figure, _ in FIGURES}
            if self.metrics
            else {},
            "perfiles": {
                role: {"llamadas": self.role_presence(role), **self.role_spread(role).as_dict()}
                for role in self.roles
            },
            "qsm": {
                "semanas_de_referencia": self.spread("reference_weeks").as_dict(),
                "comprimidas": self.count(lambda m: m.compressed),
                "plazo_por_debajo_del_minimo": self.count(lambda m: m.deadline_below_minimum),
                "analisis_y_diseno": self.analysis_design.as_dict() if self.analysis_design else None,
                "analisis_y_diseno_bajo": self.count(_low_analysis_design),
            }
            if self.metrics
            else {},
            "avisos_por_llamada": [len(m.warnings) for m in self.metrics],
            "costo_total_usd": self.total_cost_usd,
        }


def _low_analysis_design(metrics: RunMetrics) -> bool:
    share = metrics.analysis_design_share
    return share is not None and share < MIN_ANALYSIS_DESIGN_SHARE


def upgrade_inventory(saved: dict) -> dict:
    """Un inventario guardado, en el esquema actual.

    Hasta el 2 de diciembre, las decisiones abiertas traían una opción supuesta y los requisitos no
    decían de qué pregunta dependían. Se leen como preguntas sin dependencias: así se estimaban, y
    la suposición se descarta.
    """
    upgraded = dict(saved)
    if "open_decisions" in upgraded and "open_questions" not in upgraded:
        upgraded["open_questions"] = [
            {key: value for key, value in decision.items() if key != "assumed"}
            for decision in upgraded.pop("open_decisions") or []
        ]
    upgraded["requirements"] = [
        {"depends_on": [], **requirement} for requirement in upgraded.get("requirements") or []
    ]
    upgraded.setdefault("missing_data", [])  # los inventarios de antes de la lista de datos no la traen
    return upgraded


def assumed_options(saved: dict) -> list[str]:
    """Las opciones que suponía cada decisión abierta, en los inventarios de antes del 2 de diciembre."""
    return [decision.get("assumed", "") for decision in saved.get("open_decisions") or [] if "assumed" in decision]


def _saved_inventory(record: dict) -> tuple[ScopeInventory | None, int | None]:
    """El inventario guardado y el plazo que trae. Los inventarios de antes del 25 de noviembre no
    encajan con el esquema actual: se mide sin desglose y con el plazo, si lo traen."""
    saved = record.get("inventory") or {}
    try:
        inventory = ScopeInventory.model_validate(upgrade_inventory(saved)) if saved else None
    except ValidationError:
        inventory = None
    if inventory is not None:
        return inventory, inventory.deadline_weeks
    deadline = saved.get("deadline")
    return None, Deadline.model_validate(deadline).weeks if deadline else None


def load_summary(folder: Path) -> Summary:
    """Lee una carpeta de resultados y vuelve a calcular cada borrador con el código actual."""
    config_path = folder / CONFIG_FILE
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    metrics: list[RunMetrics] = []
    failures: list[dict] = []
    for path in sorted(folder.glob(RUN_PATTERN)):
        record = json.loads(path.read_text(encoding="utf-8"))
        if not record.get("ok"):
            failures.append({
                "run": record["run"],
                "error": record.get("error", "sin detalle"),
                "cost_usd": record.get("estimated_cost_usd"),
            })
            continue
        try:
            draft = EstimationDraft.model_validate(record["draft"])
            # Los resultados anteriores al plazo no lo traen en el inventario: se miden sin plazo.
            inventory, deadline = _saved_inventory(record)
            metrics.append(
                measure(
                    record["run"],
                    draft,
                    deadline_weeks=deadline,
                    inventory=inventory,
                    cost_usd=record.get("estimated_cost_usd"),
                    latency_ms=record.get("latency_ms", 0),
                )
            )
        except (ValidationError, ValueError) as error:
            failures.append({"run": record["run"], "error": f"Python no pudo usar el borrador: {error}"})
    return Summary(
        label=config.get("label", folder.name),
        config=config,
        metrics=tuple(metrics),
        failures=tuple(failures),
    )


# ---------------------------------------------------------------------------
# Informes
# ---------------------------------------------------------------------------


def _num(value: float) -> str:
    return number(round(value))


def _pct(value: float | None, decimals: int = 0) -> str:
    return "—" if value is None else pct(value, decimals)


def render_report(summary: Summary) -> str:
    """El informe de una carpeta, en Markdown."""
    config = summary.config
    lines = [f"# Consistencia: {summary.label}", ""]
    if config:
        lines += [
            f"- Transcripción: `{config.get('transcription')}` (huella {config.get('transcription_fingerprint')})",
            f"- Cambios de alcance: {'sí, huella ' + config['scope_changes_fingerprint'] if config.get('scope_changes_fingerprint') else 'no'}",
            f"- Recorrido: {config.get('pipeline', 'directo')} · modelo: {config.get('model')} · system prompt {config.get('system_prompt_fingerprint')} · commit {config.get('git_commit')}",
            f"- Fecha: {config.get('started_at')}",
        ]
    cost = summary.total_cost_usd
    lines += [
        f"- Llamadas válidas: {len(summary.metrics)} de {summary.attempts}"
        + (f" · costo total {cost:.4f} USD" if cost is not None else ""),
        "",
    ]
    if len(summary.metrics) < 2:
        lines += ["Hacen falta al menos dos llamadas válidas para medir la variación.", ""]
        return "\n".join(lines + _failures(summary))

    lines += [
        "## Cifras",
        "",
        "| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for figure, name in FIGURES:
        spread = summary.spread(figure)
        lines.append(
            f"| {name} | {_num(spread.mean)} | {_num(spread.median)} | {_num(spread.minimum)} | "
            f"{_num(spread.maximum)} | {_pct(spread.amplitude)} | {_pct(spread.cv)} |"
        )
    lines += [
        "",
        "La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV "
        "(coeficiente de variación) es la desviación estándar dividida por la media: cuanto más "
        "bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.",
        "",
        "## Dónde está la variación: horas base por perfil",
        "",
        "Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.",
        "",
        "| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    roles = sorted(summary.roles, key=lambda role: summary.role_spread(role).stdev or 0, reverse=True)
    for role in roles:
        spread = summary.role_spread(role)
        lines.append(
            f"| {role} | {summary.role_presence(role)} de {len(summary.metrics)} | {_num(spread.mean)} | "
            f"{_num(spread.minimum)} | {_num(spread.maximum)} | {_num(spread.stdev or 0)} |"
        )
    lines += [
        "",
        "## Cada llamada",
        "",
        "| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for metrics in summary.metrics:
        lines.append(
            f"| {metrics.run} | {number(metrics.base_hours)} | {number(metrics.price)} | "
            f"{metrics.weeks} ({metrics.proposed_weeks}) | {metrics.requested_weeks or '—'} | {metrics.tasks} | "
            f"{len(metrics.open_scope_questions)} | {'sí' if metrics.moved_weeks else 'no'} | {metrics.adjustments} |"
        )
    lines += ["", *_industry_section(summary)]
    lines += [
        "",
        "## Puntos de alcance por confirmar",
        "",
        "En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con "
        "palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los "
        "requisitos opcionales o condicionados, con la descripción que les dio el modelo.",
        "",
    ]
    for metrics in summary.metrics:
        lines.append(f"**Llamada {metrics.run}**")
        lines += [f"- {question}" for question in metrics.open_scope_questions] or ["- Ninguno"]
        lines.append("")
    return "\n".join(lines + _failures(summary))


def _industry_section(summary: Summary) -> list[str]:
    """Cada llamada frente a los datos de QSM, con los mismos cálculos que el informe interno."""
    total = len(summary.metrics)
    lines = [
        "## Frente a proyectos terminados (QSM)",
        "",
        (
            "La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el "
            "descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y "
            f"diseño sale del inventario de alcance, y QSM recomienda al menos un {pct(MIN_ANALYSIS_DESIGN_SHARE, 0)}. "
            "Los avisos son los del informe interno de la consultora."
        ),
        "",
        f"- Cronograma comprimido: {summary.count(lambda m: m.compressed)} de {total} llamadas.",
        f"- Plazo del cliente por debajo del mínimo: {summary.count(lambda m: m.deadline_below_minimum)} de {total}.",
        (
            f"- Análisis y diseño por debajo del {pct(MIN_ANALYSIS_DESIGN_SHARE, 0)}: "
            f"{summary.count(_low_analysis_design)} de {total}."
        ),
        "",
        "| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in summary.metrics:
        lines.append(
            f"| {m.run} | {m.weeks} | {m.reference_weeks:.1f} | {m.minimum_weeks:.1f} | "
            f"{_pct(m.analysis_design_share, 1)} | {m.average_fte:.1f} | {m.peak_fte:.1f} | {len(m.warnings)} |"
        )
    return lines


def _failures(summary: Summary) -> list[str]:
    if not summary.failures:
        return []
    lines = ["## Llamadas que fallaron", ""]
    lines += [f"- Llamada {failure['run']}: {failure['error']}" for failure in summary.failures]
    return lines + [""]


def render_comparison(summaries: list[Summary]) -> str:
    """Varias carpetas lado a lado, por ejemplo la línea base y la versión con un cambio."""
    header = "| | " + " | ".join(summary.label for summary in summaries) + " |"
    lines = [
        "# Comparación de consistencia",
        "",
        header,
        "|---|" + "---:|" * len(summaries),
    ]

    def row(name: str, cell: Callable[[Summary], str]) -> None:
        lines.append(f"| {name} | " + " | ".join(cell(summary) for summary in summaries) + " |")

    def figure_cell(figure: str, stat: str) -> Callable[[Summary], str]:
        def cell(summary: Summary) -> str:
            if not summary.metrics:
                return "—"
            value = getattr(summary.spread(figure), stat)
            return _pct(value) if stat in ("amplitude", "cv") else _num(value)

        return cell

    row("Llamadas válidas", lambda s: f"{len(s.metrics)} de {s.attempts}")
    for figure, name in FIGURES:
        row(f"{name}: mediana", figure_cell(figure, "median"))
        row(f"{name}: amplitud", figure_cell(figure, "amplitude"))
        row(f"{name}: CV", figure_cell(figure, "cv"))
    row("Cronogramas con semanas movidas por Python", lambda s: f"{s.count(lambda m: m.moved_weeks)} de {len(s.metrics)}")
    row("Cronogramas alargados por Python", lambda s: f"{s.count(lambda m: m.adjustments > 0)} de {len(s.metrics)}")
    row("Referencia QSM (semanas): mediana", lambda s: f"{s.spread('reference_weeks').median:.1f}" if s.metrics else "—")
    row("Cronograma comprimido", lambda s: f"{s.count(lambda m: m.compressed)} de {len(s.metrics)}")
    row(
        "Análisis y diseño: mediana",
        lambda s: _pct(s.analysis_design.median, 1) if s.analysis_design else "—",
    )
    row(
        f"Análisis y diseño por debajo del {pct(MIN_ANALYSIS_DESIGN_SHARE, 0)}",
        lambda s: f"{s.count(_low_analysis_design)} de {len(s.metrics)}" if s.analysis_design else "—",
    )
    row("Avisos del informe por llamada", lambda s: _range([len(m.warnings) for m in s.metrics]))
    row("Perfiles que no salen en todas las llamadas", lambda s: str(len(s.partial_roles)))
    row("Puntos por confirmar por llamada", lambda s: _range([len(m.open_scope_questions) for m in s.metrics]))
    row(
        "Costo de las llamadas",
        lambda s: "—" if s.total_cost_usd is None else f"{s.total_cost_usd:.4f} USD",
    )
    return "\n".join(lines + [""])


def _range(values: list[int]) -> str:
    return f"{min(values)}-{max(values)}" if values else "—"


def write_report(folder: Path, summary: Summary) -> str:
    report = render_report(summary)
    (folder / REPORT_FILE).write_text(report, encoding="utf-8")
    (folder / SUMMARY_FILE).write_text(
        json.dumps(summary.as_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


# ---------------------------------------------------------------------------
# Línea de comandos
# ---------------------------------------------------------------------------


def _slug(text: str) -> str:
    """'Línea base' → 'linea-base', para el nombre de la carpeta."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "ejecucion"


def new_folder(label: str) -> Path:
    folder = RESULTS_DIR / f"{datetime.now():%Y-%m-%d_%H%M%S}_{_slug(label)}"
    folder.mkdir(parents=True)
    return folder


def _shown(folder: Path) -> str:
    try:
        return str(folder.relative_to(ROOT))
    except ValueError:
        return str(folder)


def command_run(args: argparse.Namespace) -> int:
    if args.runs < 2:
        print("Hacen falta al menos 2 llamadas para medir la variación.", file=sys.stderr)
        return 2
    if args.concurrency < 1:
        print("--concurrency tiene que ser 1 o más.", file=sys.stderr)
        return 2
    transcription = args.transcription.read_text(encoding="utf-8")
    scope_changes = args.scope_changes.read_text(encoding="utf-8") if args.scope_changes else None
    try:
        settings = get_settings()
    except ValidationError as error:
        print(f"La configuración no es válida: {error}", file=sys.stderr)
        return 2

    generate, prompts = PIPELINES[args.pipeline]
    label = args.label or f"{args.pipeline}-{args.transcription.stem}"
    folder = new_folder(label)
    config = {
        "label": label,
        "pipeline": args.pipeline,
        "transcription": str(args.transcription),
        "transcription_fingerprint": fingerprint(transcription),
        "scope_changes_fingerprint": fingerprint(scope_changes) if scope_changes else None,
        "model": settings.LLM_MODEL,
        "provider": settings.provider,
        "fallback_model": settings.fallback_model,
        "system_prompt_fingerprint": fingerprint("\n".join(prompts())),
        "git_commit": git_commit(),
        "runs": args.runs,
        "started_at": datetime.now().isoformat(timespec="seconds"),
    }
    (folder / CONFIG_FILE).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"{args.runs} estimaciones reales con {settings.LLM_MODEL}, recorrido {args.pipeline} "
        f"(unos {0.01 * args.runs:.2f} USD). "
        f"Resultados en {_shown(folder)}",
        flush=True,
    )
    asyncio.run(
        run_many(
            transcription,
            runs=args.runs,
            folder=folder,
            scope_changes=scope_changes,
            concurrency=args.concurrency,
            generate=generate,
        )
    )
    print()
    print(write_report(folder, load_summary(folder)))
    return 0


def command_report(args: argparse.Namespace) -> int:
    missing = [folder for folder in args.folders if not folder.is_dir()]
    if missing:
        print(f"No existe la carpeta: {', '.join(map(str, missing))}", file=sys.stderr)
        return 2
    if len(args.folders) == 1:
        (folder,) = args.folders
        print(write_report(folder, load_summary(folder)))
    else:
        print(render_comparison([load_summary(folder) for folder in args.folders]))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m evals.consistency",
        description="Mide cuánto cambia la estimación de una misma transcripción entre llamadas.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="lanza la transcripción varias veces contra el modelo real (cuesta dinero)")
    run.add_argument("transcription", type=Path, help="archivo .txt con la transcripción")
    run.add_argument("--runs", type=int, default=5, help="número de llamadas (5 por defecto)")
    run.add_argument("--label", help="nombre de la ejecución, por ejemplo linea-base")
    run.add_argument("--scope-changes", type=Path, help="archivo con los cambios de alcance de la consultora")
    run.add_argument("--concurrency", type=int, default=4, help="llamadas en paralelo después de la primera")
    run.add_argument(
        "--pipeline", choices=list(PIPELINES), default="inventario",
        help="inventario (dos llamadas, el del servicio) o directo (una llamada, la línea base)",
    )
    run.set_defaults(handler=command_run)

    report = commands.add_parser(
        "report", help="recalcula el informe de una carpeta, o compara varias, sin llamar al modelo",
    )
    report.add_argument("folders", type=Path, nargs="+", help="carpetas de evals/resultados/")
    report.set_defaults(handler=command_report)

    args = parser.parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
