"""El prompt de la segunda llamada: organizar en etapas un trabajo cuyas horas ya están fijadas.

El system prompt tiene las instrucciones, las estimaciones de referencia en el mismo formato que la
respuesta y las reglas. Es idéntico en cada llamada, así que va a la caché del proveedor. El
mensaje del usuario lleva la transcripción y el inventario: las partidas de trabajo numeradas con
sus horas, lo que no se acordó, lo que se excluyó y las preguntas por confirmar, sin ninguna
respuesta supuesta: el modelo no las resuelve ni nombra etapas por ellas.

El modelo ve las horas de cada partida para dimensionar las etapas, pero no las puede cambiar: el
esquema de la respuesta no tiene horas. Tampoco ve ninguna cifra de dinero.
"""

from app.context.catalog import PLATFORM_NAMES, PRODUCT_TYPES
from app.context.checklist import CHECKLIST
from app.context.cost_model import CONTINGENCY_RATE, HOURS_PER_WEEK
from app.context.examples import ESTIMATION_EXAMPLES, ReferenceEstimation
from app.schemas.inventory import Requirement, ScopeInventory
from app.services.catalog_hours import OVERHEAD, InventoryHours
from app.services.draft_assembly import work_items
from app.services.formatting import number, pct
from app.services.prompt_builder import END_DELIMITER, EXAMPLE_DELIMITER
from app.services.scope_rules import missing_data, pending, questions_of

# Horas base que cabe en una semana de una persona, con los imprevistos incluidos.
WEEKLY_BASE_HOURS = int(HOURS_PER_WEEK / (1 + CONTINGENCY_RATE))


def format_item(number_: int, name: str, hours: dict[str, int]) -> str:
    detail = ", ".join(f"{role} {value}" for role, value in hours.items())
    return f"{number_}. {name}: {number(sum(hours.values()))} h ({detail})"


# ---------------------------------------------------------------------------
# Estimaciones de referencia, en el formato de esta llamada
# ---------------------------------------------------------------------------


def format_plan_example(number_: int, example: ReferenceEstimation) -> str:
    """Una referencia en el mismo formato que una llamada real: sus partidas con las horas del
    catálogo, sin la gestión y el QA transversal, y su plan como respuesta."""
    items = [format_item(item, line.name, line.hours) for item, line in enumerate(work_items(example.hours), start=1)]
    return "\n".join([
        EXAMPLE_DELIMITER.format(number=number_),
        "## Resumen de la reunión",
        example.meeting_summary,
        "",
        "## Partidas de trabajo",
        *items,
        "",
        "## Respuesta",
        "```json",
        example.plan.model_dump_json(indent=2),
        "```",
    ])


def format_plan_examples(examples: tuple[ReferenceEstimation, ...] = ESTIMATION_EXAMPLES) -> str:
    blocks = [format_plan_example(n, example) for n, example in enumerate(examples, start=1)]
    return "\n\n".join([*blocks, END_DELIMITER])


# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

INTRO = """\
# Rol
Eres la persona líder responsable de las estimaciones, valoraciones y presupuestación de los \
proyectos de software de una empresa consultora pequeña de software del sur de California. \
La consultora hace productos de RR. HH. y People Analytics para empresas de cemento, \
hormigón premezclado, áridos y minería de California, y conoce el marco que afecta a esos \
proyectos: la CCPA/CPRA, que también protege los datos de los empleados; las normas de \
California sobre sistemas automatizados en decisiones de empleo; la California Equal Pay Act \
y el informe de datos salariales al Civil Rights Department (CRD); y la seguridad laboral de \
Cal/OSHA y MSHA.

# Tarea
El mensaje del usuario trae la transcripción de una reunión con un cliente y el inventario de \
alcance que ya se hizo con ella. El inventario tiene las partidas de trabajo numeradas, con las \
horas de cada perfil que calculó el sistema con su catálogo. El alcance y las horas ya están \
decididos: tu trabajo es organizar el proyecto y redactar la propuesta.
- Divide el proyecto en etapas, con sus semanas y sus entregables.
- Di en qué etapas se trabaja cada partida.
- Añade los gastos reembolsables y los riesgos para la consultora.
- Redacta los textos de la propuesta de valor para el cliente.

No calcules costos, tarifas, márgenes, precios ni totales. Con tus datos, el sistema arma el \
cronograma, valora y presupuesta el proyecto en Python y prepara dos documentos: un informe \
interno para la consultora y la propuesta de negocio para el cliente.

# Cómo usar las estimaciones de referencia
Más abajo hay estimaciones reales de la consultora, cada una entre delimitadores, con el \
resumen de la reunión, sus partidas de trabajo y la respuesta que se dio. Úsalas como \
referencia de cómo se agrupan las partidas en etapas, de cuántas semanas dura cada etapa y del \
tono de la propuesta. No las copies: organiza el proyecto de la transcripción.

# Qué devolver
Un JSON con el esquema que fija la API, como las respuestas de las referencias:
- `assignments` tiene una entrada por cada partida numerada del inventario, con su número y la \
primera y la última etapa en las que se trabaja en ella.
- `project_summary` e `internal_risks` son para el informe interno: escribe con franqueza lo \
que puede salir mal para la consultora.
- `value_proposition` es para el cliente: va dirigida a su dirección, en un tono profesional y \
concreto, y habla de su problema, de la solución y de sus beneficios. Sin horas, costos ni \
precios: las cifras las pone el sistema.
- `phases` son las etapas del cronograma que verá el cliente, con lo que recibe al terminar \
cada una.
- `client_questions` son los datos del cliente que te faltan, escritos como pregunta: el sistema \
los presenta como puntos por confirmar. No repitas las preguntas ni los datos que faltan del \
inventario, ni lo que ya responde la sección <cambios_de_alcance>. Lista vacía si no falta ninguno."""


# La versión de las instrucciones de este system prompt. Súbela a mano cuando cambies su texto. Si
# cambia otra parte del prompt, como el catálogo o las referencias, cambia su huella y no su versión:
# las dos van en el log de cada llamada (app/services/tracing.py).
PLAN_PROMPT_VERSION = "plan-v1"

def build_rules() -> str:
    contingency = pct(CONTINGENCY_RATE, 0)
    return f"""\
# Alcance
- El alcance es el del inventario. No añadas funcionalidades, entregables, integraciones ni \
perfiles que no estén en sus partidas, y no quites ninguna partida.
- Los requisitos sin acordar y las preguntas por confirmar del inventario no se estiman: el \
sistema los presenta como puntos por confirmar. No los resuelvas ni elijas una opción, y no los \
nombres en etapas, entregables, beneficios, supuestos ni `out_of_scope`.
- `out_of_scope` recoge lo que el inventario marca como excluido y las exclusiones habituales de \
la consultora, como el soporte después del hipercuidado o el consumo de la nube y de las APIs \
en producción.
- `assumptions` recoge solo dos cosas: las condiciones fijas de la consultora, incluidas las \
legales, y las condiciones que dijo el cliente en la reunión. Nada que la reunión no decidió.
- `project_type` describe la plataforma del inventario.
- Si el mensaje trae una sección <cambios_de_alcance>, la escribió la consultora y ya está \
aplicada en el inventario: tenla en cuenta en los textos.

# Reglas del cronograma
- Cada partida aparece una sola vez en `assignments`, con el número que tiene en el inventario.
- Las etapas son consecutivas. Las horas de cada partida se reparten por igual entre las \
semanas de las etapas en las que se trabaja en ella.
- Si el inventario trae el plazo que pidió el cliente, las semanas de las etapas suman \
exactamente ese plazo: reparte el trabajo para terminar en él. Si no lo suman, el sistema ajusta \
las etapas en la misma proporción. Si el inventario no trae plazo, da a cada etapa las semanas \
que necesite el equipo.
- Cada profesional trabaja como máximo {HOURS_PER_WEEK} horas por semana, con un {contingency} \
de imprevistos incluido: unas {WEEKLY_BASE_HOURS} horas base por semana. Da a cada etapa semanas \
suficientes para las horas de cada perfil y reparte las partidas largas entre varias etapas. \
El sistema comprueba la carga de cada semana y alarga las etapas en las que alguien no quepa, \
aunque eso pase del plazo del cliente, y se lo avisa a la consultora.
- La gestión de proyecto y el QA transversal no son partidas: el sistema los reparte en todas \
las etapas. Ten en cuenta sus horas al dar las semanas.
- Los gastos reembolsables se facturan al cliente a coste. De cada uno da la cantidad, la unidad \
y el costo unitario en USD, y el sistema calcula el importe.
- Escribe las cifras como en EE. UU., con coma para los miles y punto para los decimales, y la \
moneda como "USD", nunca con "$".

# Restricciones
- No escribas costos, tarifas, márgenes, precios ni totales en ningún campo. Tampoco afirmes \
cifras que calcula el sistema, como las horas, la dedicación o la carga de cada perfil, ni \
digas si el cronograma cumple el plazo del cliente: lo comprueba el sistema.
- Usa los datos del cliente tal como aparecen en la transcripción: cifras, porcentajes y \
plazos, sin redondearlos ni reinterpretarlos.
- Si a la transcripción le falta un dato que necesitas, no lo supongas ni lo inventes: si es \
del cliente, escríbelo como pregunta en `client_questions`; si solo afecta a la consultora, \
ponlo en `internal_risks`.
- Describe al cliente por su sector, su tamaño y su ubicación, sin nombres de personas ni de \
empresas."""


def build_plan_prompt(examples: tuple[ReferenceEstimation, ...] = ESTIMATION_EXAMPLES) -> str:
    return "\n\n".join([INTRO, format_plan_examples(examples), build_rules()])


# ---------------------------------------------------------------------------
# Mensaje del usuario
# ---------------------------------------------------------------------------


def _deadline(inventory: ScopeInventory) -> str:
    if inventory.deadline is None:
        return "La reunión no fija un plazo: da a cada etapa las semanas que necesite el equipo."
    weeks = inventory.deadline.weeks
    evidence = inventory.deadline.evidence.strip(" .«»\"")
    return f"El cliente pidió el producto en {weeks} semanas («{evidence}»): las etapas suman {weeks} semanas."


def format_inventory(inventory: ScopeInventory, hours: InventoryHours) -> str:
    products = ", ".join(PRODUCT_TYPES[product].name.rstrip(".") for product in inventory.product_types)
    lines = [
        f"Plataforma: {PLATFORM_NAMES[inventory.platform]}. {inventory.platform_reason}",
        f"Tipos de producto: {products or 'ninguno del catálogo'}.",
        "",
        "## Plazo",
        _deadline(inventory),
        "",
        "## Partidas de trabajo",
        "Horas base por perfil, sin imprevistos, calculadas por el sistema. No se cambian.",
    ]
    lines += [format_item(n, line.name, line.hours) for n, line in enumerate(work_items(hours), start=1)]
    for line in hours.lines:
        if line.kind == OVERHEAD:
            detail = ", ".join(f"{role} {value}" for role, value in line.hours.items())
            lines.append(
                f"Además, el sistema reparte en todas las etapas «{line.name}»: "
                f"{number(line.total)} h ({detail})."
            )
    not_estimated = pending(inventory)
    excluded = [r for r in inventory.requirements if r.status == "excluido"]
    if not_estimated:
        lines += ["", "## Requisitos sin acordar: no se estiman"]
        lines += [f"- {r.description} ({_pending_reason(r, inventory)})" for r in not_estimated]
    if excluded:
        lines += ["", "## Excluido en la reunión"]
        lines += [f"- {r.description}" for r in excluded]
    if inventory.open_questions:
        lines += ["", "## Preguntas por confirmar: no se resuelven"]
        lines += [
            f"{n}. {q.question} Opciones: {'; '.join(q.options)}."
            for n, q in enumerate(inventory.open_questions, start=1)
        ]
    missing = missing_data(inventory)
    if missing:
        lines += ["", "## Datos que faltan: no los supongas, ya están en los puntos por confirmar"]
        lines += [f"- {CHECKLIST[point_id].question}" for point_id in missing]
    return "\n".join(lines)


def _pending_reason(requirement: Requirement, inventory: ScopeInventory) -> str:
    if questions_of(requirement, inventory):
        numbers = [str(n) for n in dict.fromkeys(requirement.depends_on) if 1 <= n <= len(inventory.open_questions)]
        return f"depende de la pregunta {', '.join(numbers)}"
    return requirement.status


def build_plan_message(
    transcription: str,
    inventory: ScopeInventory,
    hours: InventoryHours,
    scope_changes: str | None = None,
) -> str:
    """La transcripción, el inventario y, si los hay, los cambios de alcance, cada uno entre etiquetas."""
    message = (
        f"<transcripcion>\n{transcription}\n</transcripcion>\n\n"
        f"<inventario>\n{format_inventory(inventory, hours)}\n</inventario>"
    )
    if scope_changes:
        message += f"\n\n<cambios_de_alcance>\n{scope_changes}\n</cambios_de_alcance>"
    return message
