"""La lista de datos que hay que conocer para estimar cualquier proyecto.

No es lo que se construye, que es el catálogo de componentes (app/context/catalog.py), sino lo que
hay que saber para estimarlo bien. Cada dato trae su pregunta y sus opciones ya escritas: el modelo
no las redacta, solo marca en el inventario qué datos no responde la reunión
(`ScopeInventory.missing_data`). Como elige de una lista cerrada, no puede inventar dudas, igual
que no puede inventar componentes.

Un dato entra en la lista solo si su respuesta cambia las horas, el tamaño de un componente o si
algo se estima. La excepción es el plazo, que cambia el cronograma y no las horas: la autora lo
agregó el 2026-12-03 para que el formulario lo pregunte cuando la reunión no lo fija. Si el
inventario ya trae un plazo (`ScopeInventory.deadline`), Python no lo da por faltante aunque el
modelo lo marque (app/services/scope_rules.missing_data). Si la reunión no lo responde, se pregunta antes de estimar
(app/services/scope_questions.py); si queda sin responder, no saca nada de la estimación y pasa a
los puntos por confirmar. Lo que la reunión dejó abierto no va aquí: es una pregunta por confirmar,
con la regla estricta de app/services/scope_rules.py.

Fuera de la lista, a propósito: la plataforma y el tamaño, que son convenciones de la consultora;
cuánto tiempo se guardan los datos, que no cambia las horas; cuántas personas lo usan, que cambia
gastos y no horas, y los sistemas o funciones nuevas, que son requisitos. La lista la revisó la
autora el 2026-12-02 (nota del vault "Lista de datos para estimar"). Si cambia, sube
CHECKLIST_VERSION: la versión 2 agrega el plazo.
"""

from dataclasses import dataclass

CHECKLIST_VERSION = 2
DEADLINE = "plazo"


@dataclass(frozen=True)
class DataPoint:
    id: str
    question: str
    options: tuple[str, ...]
    changes: str  # qué cambia en la estimación según la respuesta


_POINTS = (
    DataPoint(
        "sistema_rrhh",
        "¿Qué sistema de RR. HH. o de nómina usan?",
        (
            "Uno con API estándar, como BambooHR, Rippling, Gusto o UKG",
            "ADP",
            "Workday o SAP SuccessFactors",
            "No hay que conectar ninguno",
        ),
        "El componente y su tamaño: ADP pide un acuerdo de partner y va en L; Workday y SAP son el HRIS empresarial",
    ),
    DataPoint(
        "datos_rrhh",
        "¿Qué datos hay que leer o escribir en ese sistema?",
        (
            "Solo leer los empleados",
            "Leer los empleados con su historial de altas, bajas y cambios de jefe",
            "Leer y escribir",
        ),
        "El tamaño de la integración, y si la analítica con historial tiene de dónde sacar sus datos",
    ),
    DataPoint(
        "contenidos",
        "¿Quién prepara los contenidos, como textos, videos y cuestionarios?",
        (
            "El cliente ya los tiene",
            "El cliente los prepara durante el proyecto",
            "Los produce la consultora",
            "Un proveedor externo",
        ),
        "Si la producción de contenidos entra en la estimación: el catálogo estima la plataforma, no los videos",
    ),
    DataPoint(
        "idiomas",
        "¿En qué idiomas tiene que estar?",
        ("Solo inglés", "Inglés y español", "Más idiomas"),
        "Si entra el componente de varios idiomas, y su tamaño",
    ),
    DataPoint(
        "tipos_de_usuario",
        "¿Qué tipos de usuario tiene y qué ve cada uno?",
        (
            "Uno solo",
            "Dos o tres, con permisos sencillos",
            "Varios, cada uno con lo suyo por sede o por equipo",
        ),
        "El tamaño de las cuentas y roles, y el de los paneles",
    ),
    DataPoint(
        "inicio_de_sesion",
        "¿Cómo entran los usuarios?",
        (
            "Con la cuenta corporativa, como Microsoft 365 o Google",
            "Con usuario y contraseña",
            "Con el teléfono y un código",
            "Distinto según el tipo de usuario",
        ),
        "Si entra el inicio de sesión único, y el tamaño de las cuentas",
    ),
    DataPoint(
        "sin_conexion",
        "¿Tiene que funcionar sin conexión?",
        ("No", "Sí, toda la aplicación", "Solo una parte, como los registros"),
        "Si entra el modo sin conexión, y su tamaño",
    ),
    DataPoint(
        "puesta_en_marcha",
        "¿Cómo se pone en marcha?",
        ("Todo de una vez", "Un piloto y después el resto", "Un piloto, y el resto se decide después"),
        "Las horas de formación y cambio, que incluyen acompañar el piloto y preparar el despliegue",
    ),
    DataPoint(
        "formacion",
        "¿Quién forma a los usuarios y acompaña el lanzamiento?",
        ("La consultora", "El cliente, con materiales de la consultora", "El cliente, por su cuenta"),
        "Si se estiman la formación de usuarios y el acompañamiento después del lanzamiento",
    ),
    DataPoint(
        "datos_personales",
        "¿Qué datos personales guarda la aplicación?",
        (
            "Solo datos de trabajo, como el nombre y el puesto",
            "También documentos o fotos, como licencias o certificados",
            "También datos de salud u otros sensibles",
        ),
        "Si entran el componente de privacidad y el de archivos",
    ),
    DataPoint(
        DEADLINE,
        "¿Para cuándo necesitan tenerlo?",
        ("En unos 3 meses", "En unos 4 meses", "En unos 6 meses", "No hay una fecha fija"),
        "El cronograma, no las horas: si hay un plazo, las etapas suman ese plazo",
    ),
)

CHECKLIST: dict[str, DataPoint] = {point.id: point for point in _POINTS}
