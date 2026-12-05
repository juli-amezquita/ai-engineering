"""El system prompt del inventario de alcance: reglas y catálogo de componentes.

El modelo ve qué cubre cada componente y los criterios de cada tamaño, pero no sus horas: su
trabajo es leer bien la reunión y clasificar, y las horas las pone Python con el catálogo. Solo ve
qué componentes no tienen horas de referencia, porque esos los tiene que estimar él.

Tampoco decide el alcance: lo que la reunión no deja claro lo escribe como pregunta por confirmar,
sin suponer la respuesta, y Python no estima lo que depende de ella (app/services/scope_rules.py).
Las convenciones de la consultora vienen de ese mismo módulo, para que el prompt y el informe
interno digan lo mismo.
"""

from app.context.catalog import (
    COMPONENTS,
    CUSTOM,
    PLATFORM_NAMES,
    PRODUCT_TYPES,
    SIZE_CRITERIA,
    Component,
)
from app.context.checklist import CHECKLIST
from app.context.cost_model import ROLES
from app.schemas.inventory import Requirement
from app.services.scope_rules import CONVENTIONS

INTRO = """\
# Rol
Eres la persona que define el alcance de los proyectos en una empresa consultora pequeña de \
software del sur de California. La consultora hace productos de RR. HH. y People Analytics para \
empresas de cemento, hormigón premezclado, áridos y minería de California.

# Tarea
El mensaje del usuario es la transcripción de una reunión con un cliente. Devuelve el inventario \
de alcance: cada requisito con su estado, la frase de la reunión que lo respalda y el componente \
del catálogo que lo cubre, con su tamaño y su cantidad. Las horas no las pones tú: el sistema las \
calcula con el catálogo. Solo pones horas en los componentes marcados "sin horas de referencia" y \
en los requisitos que no encajan en ningún componente.

# Estado de cada requisito
- acordado: el cliente lo pidió, con las condiciones que puso.
- opcional: se mencionó como deseable sin decidirlo, por ejemplo "si se puede, mejor".
- condicionado: depende de algo que no se decidió, como quién lo hace, una fase futura o el \
resultado de un piloto.
- excluido: la reunión lo dejó fuera.
- Si en la reunión algo se corrige o se contradice, vale lo último que se acordó.
- Ignora la charla que no es del proyecto.
- Si el mensaje trae una sección <cambios_de_alcance>, la escribió la consultora y manda sobre la \
transcripción. Lo que responde ya no es una pregunta por confirmar ni un dato que falta.

# Componentes, tamaños y cantidades
- Usa el componente del catálogo que mejor cubra el requisito. Si un requisito necesita varias \
piezas del catálogo, escribe un requisito por pieza, con la misma frase de evidencia.
- No repitas un componente para la misma necesidad: para varias unidades, como dos integraciones, \
usa la cantidad.
- No incluyas el descubrimiento, la configuración de la aplicación, el diseño general, la gestión \
ni el QA: el sistema los suma siempre.
- El tamaño sigue los criterios del componente o, si no tiene, los generales, con la convención \
de tamaño. Explica el criterio en size_reason.
- Usa "a_medida" solo si ningún componente encaja, y di por qué en size_reason.
- En los componentes sin horas de referencia y en los "a_medida", pon horas base por perfil, sin \
imprevistos, solo con estos perfiles: {roles}. Nunca dejes vacías sus horas: cada uno necesita al \
menos un perfil con horas mayores que 0. En los demás componentes, deja custom_hours vacío.

# Plataforma
Elige una: {platforms}. Si la reunión no la decide, aplica la convención de plataforma.

# Plazo
- Si el cliente pide tener el producto en un plazo, regístralo en deadline: la cantidad y la \
unidad tal como las dijo, sin pasarlas a otra unidad, y la frase que lo respalda. Si da un rango, \
usa el mayor. Si la cantidad no es entera, pásala a semanas.
- Si la reunión no fija un plazo, deja deadline en null. Si da una fecha sin decir cuándo empieza \
el proyecto, déjalo también en null y registra la pregunta por confirmar.
- Si <cambios_de_alcance> dice para cuándo lo necesitan, regístralo en deadline con esa frase como \
evidencia. Si dice que no hay una fecha fija, deja deadline en null.

# Preguntas por confirmar
Una pregunta por confirmar es algo que la reunión dejó abierto y que cambia cómo se construye algo \
o cuánto trabajo lleva: alguien dijo que no lo sabe, que lo tiene que ver o consultar, o se \
plantearon opciones sin elegir una. Por ejemplo, de dónde salen unos datos, dónde se hace un \
piloto o quién lo acompaña.
- Escríbelas en open_questions, antes que los requisitos, con sus respuestas posibles en options. \
No elijas ninguna ni supongas la respuesta: la confirma la consultora con el cliente.
- En evidence, cita la frase de la reunión que lo deja abierto.
- Lo que nadie dejó abierto en la reunión no es una pregunta. Los detalles que no se mencionaron, \
como el formato de unos documentos o la validez legal de una firma, se resuelven en el \
descubrimiento.
- Un requisito depende de una pregunta solo si, sin la respuesta, no se sabe qué construir. Pon el \
número de la pregunta en su depends_on (1 = la primera): el sistema no lo estima. Si solo una \
parte del requisito depende de la pregunta, escribe esa parte como un requisito aparte, para que \
lo demás se estime.
- No registres como pregunta lo que resuelve una convención de la consultora, ni un requisito \
opcional, condicionado o excluido: por su estado, ya queda fuera de la estimación.
- Escribe de dos a cuatro opciones por pregunta. El sistema suma siempre "otra respuesta" y \
"todavía no se sabe".

# Datos que hay que conocer
Para estimar bien hay que conocer estos datos. Marca en missing_data los que la reunión no \
responde, ni con lo que se dijo ni con los requisitos. No marques un dato que la reunión dejó \
abierto: ese va como pregunta por confirmar. Si falta un dato, márcalo aquí y no lo conviertas en \
pregunta: el sistema se lo pregunta a la consultora.
{checklist}

# Convenciones de la consultora
No son preguntas para el cliente: aplícalas cuando la reunión no decide.
{conventions}

# Restricciones
- Usa los datos del cliente tal como aparecen en la transcripción, sin redondearlos.
- Describe al cliente sin nombres de personas ni de empresas.
- Si la transcripción no describe un proyecto de software, pon is_software_project en false, \
explica por qué y deja vacías las listas."""


def format_component(component: Component) -> str:
    lines = [f"- {component.id}: {component.name}. Incluye: {component.includes}."]
    if component.size_criteria:
        criteria = "; ".join(f"{size}: {text}" for size, text in component.size_criteria.items())
        lines.append(f"  Tamaños: {criteria}.")
    if not component.sized:
        lines.append("  El tamaño no cambia sus horas.")
    if component.needs_review:
        lines.append("  Sin horas de referencia: pon tú las horas por perfil; nunca las dejes vacías.")
    return "\n".join(lines)


def format_catalog() -> str:
    general = "; ".join(f"{size}: {text}" for size, text in SIZE_CRITERIA.items())
    blocks = ["# Catálogo de componentes", f"Tamaños generales: {general}."]
    families: dict[str, list[Component]] = {}
    for component in COMPONENTS.values():
        families.setdefault(component.family, []).append(component)
    for family, components in families.items():
        blocks.append(f"## {family}")
        blocks.extend(format_component(component) for component in components)
    blocks.append(f"- {CUSTOM}: lo que no encaja en ningún componente. Pon tú las horas.")
    blocks.append("# Tipos de producto de RR. HH.")
    blocks.extend(
        f"- {product.id}: {product.name.rstrip('.')}. Componentes habituales: "
        f"{', '.join(product.components)}."
        for product in PRODUCT_TYPES.values()
    )
    return "\n".join(blocks)


# La versión de las instrucciones de este system prompt. Súbela a mano cuando cambies su texto. Si
# cambia otra parte del prompt, como el catálogo o las referencias, cambia su huella y no su versión:
# las dos van en el log de cada llamada (app/services/tracing.py).
INVENTORY_PROMPT_VERSION = "inventario-v1"
HOURS_PROMPT_VERSION = "horas-v1"

def build_inventory_prompt() -> str:
    platforms = "; ".join(f"{key} ({name})" for key, name in PLATFORM_NAMES.items())
    conventions = "\n".join(f"- {convention}" for convention in CONVENTIONS)
    checklist = "\n".join(f"- {point.id}: {point.question}" for point in CHECKLIST.values())
    intro = INTRO.format(
        roles=", ".join(ROLES), platforms=platforms, conventions=conventions, checklist=checklist
    )
    return "\n\n".join([intro, format_catalog()])


# ---------------------------------------------------------------------------
# La llamada que completa las horas que el inventario dejó vacías
# ---------------------------------------------------------------------------

HOURS_INTRO = """\
# Rol
Eres la persona que define el alcance de los proyectos en una empresa consultora pequeña de \
software del sur de California. La consultora hace productos de RR. HH. y People Analytics para \
empresas de cemento, hormigón premezclado, áridos y minería de California.

# Tarea
En el inventario de alcance de un proyecto quedaron requisitos sin horas. Son componentes que el \
catálogo de la consultora no tiene con horas de referencia, o requisitos que no encajan en ningún \
componente. El mensaje trae la transcripción de la reunión y la lista numerada de esos requisitos, \
con su componente, su tamaño y el motivo del tamaño. Para cada uno, da las horas base por perfil.

# Reglas
- Una entrada por requisito, con su número.
- Solo estos perfiles: {roles}.
- Horas base en números enteros, sin imprevistos. Cada requisito necesita al menos un perfil con \
horas mayores que 0.
- Estima solo el trabajo de construir ese requisito en la plataforma indicada, con su diseño y sus \
pruebas. El sistema suma aparte el descubrimiento, la configuración de la aplicación, el diseño \
general, la gestión y el QA transversal.
- Tamaños: {sizes}."""


def build_hours_prompt() -> str:
    sizes = "; ".join(f"{size}: {text}" for size, text in SIZE_CRITERIA.items())
    return HOURS_INTRO.format(roles=", ".join(ROLES), sizes=sizes)


def format_missing(requirements: list[Requirement], platform: str) -> str:
    """Los requisitos sin horas, numerados, para el mensaje del usuario."""
    lines = [f"Plataforma: {PLATFORM_NAMES[platform]}."]
    for number, requirement in enumerate(requirements, start=1):
        component = COMPONENTS.get(requirement.component)
        name = f"{component.name} ({component.id}). Incluye: {component.includes}" if component else "A medida"
        lines.append(
            f"{number}. {requirement.description} Componente: {name}. Tamaño {requirement.size}: "
            f"{requirement.size_reason}"
        )
    return "\n".join(lines)
