"""Las reglas de alcance: qué se estima y qué queda por confirmar.

El modelo lee la reunión y clasifica; estas reglas deciden. Antes vivían en el prompt, que le pedía
al modelo suponer una opción en cada decisión abierta y "hacer un supuesto razonable" cuando faltaba
un dato. Una regla en el prompt es una instrucción que el modelo puede seguir o no; aquí se cumple
siempre y se prueba con tests. Es el mismo camino que siguieron las horas y el precio.

1. Lo que depende de una pregunta por confirmar no se estima: queda por confirmar, aunque el modelo
   lo haya dado por acordado. La consultora confirma la pregunta y vuelve a estimar con los cambios
   de alcance.
2. Un requisito estimado que tiene una frase dudosa en su evidencia, como "lo vemos" o "no sé
   todavía", se marca para que alguien lo revise. No cambia de estado: una lista de frases se
   equivoca, y primero hay que medir cuánto.
3. Si una etapa o un entregable del plan nombra algo que está por confirmar, el informe lo avisa,
   porque el cliente lo leería como incluido. Se buscan las palabras de lo que está por confirmar
   que no aparecen en nada de lo que se estima. El nombre de una etapa avisa si usa la palabra
   principal de un punto, la primera que lo distingue, como «piloto» en «Piloto en dos
   canteras»; un entregable, que es más largo, necesita dos palabras del mismo punto.

Las convenciones de la consultora (CONVENTIONS) no son preguntas para el cliente: se aplican cuando
la reunión no decide. El prompt del inventario y el informe interno usan el mismo texto.
"""

import re
import unicodedata
from collections.abc import Sequence

from app.context.checklist import CHECKLIST, DEADLINE
from app.schemas.draft import Phase
from app.schemas.inventory import OpenQuestion, Requirement, ScopeInventory

CONVENTIONS = (
    (
        "Si la reunión no decide la tecnología, el producto es web, porque una web instalable funciona "
        "en tablets y móviles, también sin conexión. Solo es una app nativa si la reunión pide algo que "
        "únicamente da una app, como usar el hardware del dispositivo."
    ),
    "Cada componente es de tamaño S, salvo que la reunión pida claramente más que una primera versión.",
)

# Cómo se presenta cada requisito que la reunión no dio por acordado y no depende de una pregunta.
PENDING = {
    "opcional": "se mencionó como deseable, sin decidirlo",
    "condicionado": "depende de algo que la reunión no decidió",
}

# Frases que suelen dejar algo sin decidir. Se comparan sin tildes ni mayúsculas.
DOUBTFUL_PHRASES = (
    "lo vemos",
    "lo vamos viendo",
    "ya veremos",
    "habría que ver",
    "no sé todavía",
    "todavía no sé",
    "no lo sé",
    "puede que",
    "a lo mejor",
    "quizás",
    "tal vez",
    "si se puede",
    "podríamos",
    "lo revisamos",
    "lo tengo que ver",
    "lo tengo que consultar",
    "lo confirmo",
)

# Palabras de cinco letras o más que no distinguen un punto por confirmar de otro, incluidas las del
# trabajo que el sistema suma siempre, como el diseño, las pruebas o el lanzamiento.
STOPWORDS = {
    "antes", "despues", "durante", "sobre", "entre", "desde", "hasta", "donde", "cuando", "cuanto",
    "porque", "todo", "toda", "otro", "otra", "puede", "pueden", "quien", "tiempo", "parte", "forma",
    "manera", "depende", "confirmar", "decidir", "opcion", "deseable", "alguna", "algun", "ningun",
    "ninguna", "segun", "tambien", "ademas", "mismo", "misma", "primera", "primer", "semana", "etapa",
    "proyecto", "cliente", "empresa", "consultora", "reunion", "sistema", "datos", "dato", "nuestro",
    "nuestra", "tienen", "tiene", "hacer", "hace", "dentro", "fuera", "mucho", "mucha", "persona",
    "usuario", "descubrimiento", "diseno", "construccion", "configuracion", "arquitectura", "prueba",
    "ajuste", "validacion", "lanzamiento", "acompanamiento", "seguimiento", "gestion",
}


def _plain(text: str) -> str:
    """Minúsculas, sin tildes y sin signos, para comparar frases."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(character for character in text if not unicodedata.combining(character))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def _stem(word: str) -> str:
    """El singular aproximado: «canteras» y «cantera», o «integraciones» e «integración», cuentan igual."""
    if word.endswith("es") and len(word) > 5 and word[-3] in "lnrdzj":
        return word[:-2]
    return word.removesuffix("s")


def _stems(text: str) -> dict[str, str]:
    """Las palabras de cinco letras o más del texto, por su raíz, con la palabra tal como aparece."""
    stems: dict[str, str] = {}
    for word in re.findall(r"\w+", text.lower()):
        plain = _plain(word)
        if len(plain) < 5:
            continue
        stem = _stem(plain)
        if stem not in _STOPWORD_STEMS:
            stems.setdefault(stem, word)
    return stems


_STOPWORD_STEMS = {_stem(word) for word in STOPWORDS}


# Nombres propios que pueden abrir una opción y no se pasan a minúscula. Las siglas, como ADP o
# HRIS, ya se respetan porque su segunda letra es mayúscula.
PROPER_NOUNS = {"Workday", "Microsoft", "Google", "Rippling", "Gusto", "Teamsters", "Riverside"}


def _clause(text: str) -> str:
    """El texto sin el punto final y, si empieza con mayúscula de oración, en minúscula."""
    text = text.strip().rstrip(". ")
    first_word = text.split(" ", 1)[0].strip(",;:")
    if len(text) > 1 and text[0].isupper() and text[1].islower() and first_word not in PROPER_NOUNS:
        return text[0].lower() + text[1:]
    return text


# ---------------------------------------------------------------------------
# Regla 1: lo que depende de una pregunta por confirmar no se estima
# ---------------------------------------------------------------------------


def questions_of(requirement: Requirement, inventory: ScopeInventory) -> list[OpenQuestion]:
    """Las preguntas de las que depende el requisito. Un número que no existe no cuenta."""
    questions = inventory.open_questions
    numbers = dict.fromkeys(requirement.depends_on)
    return [questions[number - 1] for number in numbers if 1 <= number <= len(questions)]


def is_estimated(requirement: Requirement, inventory: ScopeInventory) -> bool:
    """Se estima lo acordado que no depende de ninguna pregunta por confirmar."""
    return requirement.status == "acordado" and not questions_of(requirement, inventory)


def estimated(inventory: ScopeInventory) -> list[Requirement]:
    return [requirement for requirement in inventory.requirements if is_estimated(requirement, inventory)]


def pending(inventory: ScopeInventory) -> list[Requirement]:
    """Lo que no se estima y no se excluyó: queda por confirmar."""
    return [
        requirement
        for requirement in inventory.requirements
        if requirement.status != "excluido" and not is_estimated(requirement, inventory)
    ]


def depends_on_question(inventory: ScopeInventory) -> list[Requirement]:
    """Lo que el modelo dio por acordado, pero depende de una pregunta: la regla lo deja fuera."""
    return [
        requirement
        for requirement in inventory.requirements
        if requirement.status == "acordado" and questions_of(requirement, inventory)
    ]


def missing_data(inventory: ScopeInventory) -> list[str]:
    """Los datos de la lista que la reunión no responde, sin repetir y en el orden de la lista.

    Si el inventario ya trae un plazo, el plazo no falta, aunque el modelo lo haya marcado.
    """
    marked = set(inventory.missing_data)
    if inventory.deadline is not None:
        marked.discard(DEADLINE)
    return [point_id for point_id in CHECKLIST if point_id in marked]


def pending_points(inventory: ScopeInventory) -> list[str]:
    """Los puntos por confirmar, para el informe interno y la propuesta.

    Primero cada pregunta, con sus opciones y lo que no se estima hasta confirmarla. Después los
    requisitos opcionales o condicionados que no dependen de ninguna pregunta. Al final, los datos
    de la lista que faltan: no sacan nada de la estimación, pero hay que confirmarlos.
    """
    points = []
    not_estimated = pending(inventory)
    for number, question in enumerate(inventory.open_questions, start=1):
        text = question.question.strip()
        if text and text[-1] not in ".?!":
            text += "."
        options = [_clause(option) for option in question.options if option.strip()]
        if options:
            text += f" Opciones: {'; '.join(options)}."
        dependents = [_clause(r.description) for r in not_estimated if number in r.depends_on]
        if dependents:
            text += f" Hasta confirmarlo, no se estima: {'; '.join(dependents)}."
        points.append(text)
    for requirement in not_estimated:
        if not questions_of(requirement, inventory):
            points.append(f"{requirement.description.strip().rstrip('. ')}: {PENDING[requirement.status]}.")
    for point_id in missing_data(inventory):
        point = CHECKLIST[point_id]
        points.append(f"{point.question} Opciones: {'; '.join(_clause(option) for option in point.options)}.")
    return points


# ---------------------------------------------------------------------------
# Regla 2: frases dudosas en lo que sí se estima
# ---------------------------------------------------------------------------


def doubtful(inventory: ScopeInventory) -> list[tuple[Requirement, str]]:
    """Los requisitos estimados cuya evidencia tiene una frase dudosa, con la frase."""
    found = []
    for requirement in estimated(inventory):
        evidence = f" {_plain(requirement.evidence)} "
        phrase = next((p for p in DOUBTFUL_PHRASES if f" {_plain(p)} " in evidence), None)
        if phrase is not None:
            found.append((requirement, phrase))
    return found


# ---------------------------------------------------------------------------
# Regla 3: el plan no nombra lo que está por confirmar
# ---------------------------------------------------------------------------


def pending_words(inventory: ScopeInventory) -> list[list[str]]:
    """Por cada punto por confirmar, las raíces de sus palabras que no aparecen en lo que se estima,
    en el orden del texto: la primera es la palabra principal.

    Así «piloto» cuenta si el piloto está por confirmar, pero «formación» no, si también se estima
    una formación.
    """
    covered: set[str] = set()
    for requirement in estimated(inventory):
        covered |= _stems(requirement.description).keys()
    texts = [question.question for question in inventory.open_questions]
    texts += [requirement.description for requirement in pending(inventory)]
    points = [[stem for stem in _stems(text) if stem not in covered] for text in texts]
    return [words for words in points if words]


def named_pending(inventory: ScopeInventory, phases: Sequence[Phase]) -> list[str]:
    """Las etapas y los entregables que nombran algo por confirmar, con las palabras que lo nombran."""
    points = pending_words(inventory)
    found = []
    for number, phase in enumerate(phases, start=1):
        stems = _stems(phase.name)
        hits = [stems[words[0]] for words in points if words[0] in stems]
        if hits:
            found.append(f"la etapa {number}, «{phase.name.strip().rstrip('.')}» («{hits[0]}»)")
        for deliverable in phase.deliverables:
            stems = _stems(deliverable)
            shared = next((set(words) & stems.keys() for words in points if len(set(words) & stems.keys()) >= 2), None)
            if shared:
                named = ", ".join(f"«{stems[stem]}»" for stem in sorted(shared, key=list(stems).index))
                found.append(f"un entregable de la etapa {number}, «{deliverable.strip().rstrip('.')}» ({named})")
    return found


def scope_warnings(inventory: ScopeInventory, phases: Sequence[Phase]) -> list[str]:
    """Las alertas de alcance para el resumen del informe interno: una por regla, si aplica."""
    warnings = []
    named = named_pending(inventory, phases)
    if named:
        warnings.append(
            "El plan nombra algo que está por confirmar: " + "; ".join(named) + ". Cámbialo antes de "
            "enviar la propuesta, porque el cliente lo leería como incluido."
        )
    marked = doubtful(inventory)
    if marked:
        what = (
            "Un requisito estimado tiene" if len(marked) == 1 else f"{len(marked)} requisitos estimados tienen"
        )
        warnings.append(
            f"{what} una frase dudosa en la reunión, como «{marked[0][1]}» (sección 2). Revisa que de "
            "verdad se haya acordado."
        )
    return warnings
