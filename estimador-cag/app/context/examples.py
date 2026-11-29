"""Estimaciones de referencia: el conocimiento que se inyecta en cada llamada al LLM (CAG).

Son tres proyectos ficticios de RR. HH. y People Analytics para empresas de cemento,
hormigón premezclado, áridos y minería de California. Son de tipos distintos para que el
modelo vea variedad sin redundancia: una plataforma web con IA, una app móvil y una
integración de datos interna.

Cada referencia se arma igual que una estimación real, para que sus horas salgan de los mismos
datos públicos que usa el estimador:
- lo que pidió el cliente en la reunión;
- el inventario de alcance, escrito a mano: cada requisito con su componente del catálogo, su
  tamaño y la frase de la reunión que lo respalda. Las horas las calcula el catálogo
  (app/services/catalog_hours.py); solo los componentes sin horas públicas y los requisitos a
  medida llevan horas propias, que son las de la versión anterior de la referencia sin la
  gestión, el liderazgo técnico ni el DevOps, que ya cubren el 35 % transversal y la configuración;
- el plan: las etapas, en qué etapas va cada partida, los textos de la propuesta, los gastos
  reembolsables y los riesgos internos. Las semanas de cada etapa son las más cortas en las que
  nadie pasa de 40 horas por semana; las de la referencia 1 coinciden con la duración de un
  proyecto típico de QSM, y las otras dos quedan por encima porque una sola persona hace todo el
  trabajo de móvil o de backend.

El borrador (`draft`) une las tres partes con app/services/draft_assembly.py. Las referencias
no llevan tarifas, costos ni precios: los calcula Python con el modelo de costos
(app/context/cost_model.py). El porqué de este diseño está en la nota del vault "Datos de la
industria en el estimador (QSM)".

El texto que llega al prompt lo generan app/services/plan_prompt.py y app/services/prompt_builder.py.
"""

from dataclasses import dataclass
from functools import cached_property

from app.schemas.draft import (
    EstimationDraft,
    Expense,
    Phase,
    RoleHours,
    ValueProposition,
)
from app.schemas.inventory import OpenDecision, Requirement, ScopeInventory
from app.schemas.plan import PlanDraft, WorkAssignment
from app.services.catalog_hours import InventoryHours, inventory_hours
from app.services.draft_assembly import assemble_draft

IRS_MILEAGE_RATE_USD = 0.725  # tarifa de kilometraje del IRS, USD por milla


def _phase(name: str, weeks: int, *deliverables: str) -> Phase:
    return Phase(name=name, weeks=weeks, deliverables=list(deliverables))


def _expense(description: str, quantity: float, unit: str, unit_cost_usd: float) -> Expense:
    return Expense(description=description, quantity=quantity, unit=unit, unit_cost_usd=unit_cost_usd)


def _requirement(
    description: str,
    component: str,
    evidence: str,
    size_reason: str,
    size: str = "S",
    quantity: int = 1,
    status: str = "acordado",
    hours: dict[str, int] | None = None,
) -> Requirement:
    """Un requisito del inventario. `hours` solo en los componentes sin horas y en los a medida."""
    return Requirement(
        description=description,
        status=status,
        evidence=evidence,
        component=component,
        size=size,
        quantity=quantity,
        size_reason=size_reason,
        custom_hours=[RoleHours(role=role, hours=value) for role, value in (hours or {}).items()],
    )


def _inventory(
    product_types: list[str],
    platform: str,
    platform_reason: str,
    requirements: list[Requirement],
    open_decisions: list[OpenDecision],
) -> ScopeInventory:
    return ScopeInventory(
        is_software_project=True,
        not_software_reason="",
        product_types=product_types,
        platform=platform,
        platform_reason=platform_reason,
        requirements=requirements,
        open_decisions=open_decisions,
        deadline=None,
    )


def _assignments(*phases: tuple[int, int]) -> list[WorkAssignment]:
    """La etapa en que empieza y en la que termina cada partida, en el orden del inventario."""
    return [WorkAssignment(item=item, first_phase=first, last_phase=last) for item, (first, last) in enumerate(phases, start=1)]


PROPOSAL = "Propuesta de la consultora"  # lo que la consultora añade aunque la reunión no lo mencione

# Partidas de la referencia 1: descubrimiento, configuración, diseño y los 14 requisitos acordados.
SKILLS_INVENTORY = _inventory(
    ["habilidades_sucesion"],
    "web",
    "La reunión no decide la tecnología y nada exige una app nativa: una web instalable funciona en las tablets de planta.",
    [
        _requirement(
            "Inicio de sesión con las cuentas de Microsoft 365", "inicio_sesion_unico", "Usan Microsoft 365",
            "Un solo proveedor de identidad, sin casos especiales",
        ),
        _requirement(
            "Cuentas y roles: cada empleado ve su perfil, RR. HH. busca candidatos y dirección ve las brechas",
            "cuentas_y_roles", "que cada empleado pueda revisar y corregir", "Tres roles fijos, sin administración avanzada",
        ),
        _requirement(
            "Leer los empleados del HRIS", "integracion_hris", "su HRIS tiene API",
            "S: API sencilla y solo lectura de empleados",
        ),
        _requirement(
            "Leer los cursos y certificaciones del sistema de formación y las órdenes de trabajo del sistema de mantenimiento",
            "integracion_servicio_externo", "el sistema de formación, las órdenes de trabajo de mantenimiento",
            "Una unidad por sistema; el tamaño no cambia las horas", quantity=2,
        ),
        _requirement(
            "Adaptar la taxonomía O*NET a unos 60 puestos de planta y cantera y mapear a ella las habilidades y certificaciones",
            "a_medida", "ver qué habilidades faltan por planta",
            "A medida: ningún componente cubre adaptar y mapear una taxonomía de habilidades",
            hours={"Consultoría de RR. HH.": 64, "IA / ML": 80},
        ),
        _requirement(
            "Extraer con un modelo de lenguaje las habilidades y certificaciones de los registros de formación y de las "
            "órdenes de trabajo, con un conjunto de evaluación y revisión humana",
            "a_medida", "a partir de su formación, sus certificaciones y su historial de trabajo",
            "A medida: el asistente con IA del catálogo es un chat, y aquí se extrae información de registros",
            hours={"IA / ML": 168},
        ),
        _requirement(
            "Perfil de habilidades que cada persona revisa y corrige", "a_medida", "que cada empleado pueda revisar y corregir",
            "A medida: ningún componente cubre un perfil de habilidades con validación por la persona",
            hours={"Frontend": 144},
        ),
        _requirement(
            "Buscador de candidatos internos para un puesto, con filtros por planta y certificación", "busqueda_y_filtros",
            "un buscador de candidatos internos para un puesto", "Primera versión: buscar y filtrar",
        ),
        _requirement(
            "Búsqueda de candidatos por el significado de sus habilidades, con un modelo de lenguaje", "a_medida",
            "un buscador de candidatos internos para un puesto",
            "A medida: la búsqueda por significado con IA va más allá de los filtros del catálogo",
            hours={"IA / ML": 96, "Backend": 24},
        ),
        _requirement(
            "Panel de las habilidades que faltan en cada planta", "paneles_y_reportes",
            "ver qué habilidades faltan por planta", "Primera versión: un panel con filtro por planta",
        ),
        _requirement(
            "Privacidad de los perfiles: aviso a los empleados y derechos de acceso y corrección de la CCPA/CPRA",
            "privacidad_datos", "que cada empleado pueda revisar y corregir", "El tamaño no cambia las horas",
        ),
        _requirement(
            "Prueba de sesgo del buscador de candidatos, con sus registros durante cuatro años", "prueba_de_sesgo",
            "un buscador de candidatos internos para un puesto", "Primera versión: una prueba antes del lanzamiento",
            hours={"IA / ML": 48, "Consultoría de RR. HH.": 16},
        ),
        _requirement(
            "Piloto en una planta con 50 perfiles y despliegue a toda la plantilla, con formación a RR. HH. y supervisores",
            "formacion_y_cambio", "unas 800 personas en dos plantas de cemento y cuatro canteras",
            "Un piloto en una planta y un despliegue",
            hours={"IA / ML": 40, "QA": 32, "Consultoría de RR. HH.": 24, "Frontend": 24, "Backend": 16},
        ),
        _requirement(
            "Acompañamiento en las semanas siguientes al lanzamiento", "acompanamiento_lanzamiento", PROPOSAL,
            "El tamaño no cambia las horas",
        ),
    ],
    [
        OpenDecision(
            question="¿El sistema de formación tiene API o solo exporta ficheros?",
            options=["Tiene API", "Solo exporta ficheros"],
            assumed="Tiene API, como el HRIS",
            evidence="su HRIS tiene API",
        ),
    ],
)

# Partidas de la referencia 2: descubrimiento, configuración, diseño y los 12 requisitos acordados.
LISTENING_INVENTORY = _inventory(
    ["encuestas"],
    "web_y_movil",
    "Piden una app para el móvil, con avisos según el turno y uso sin conexión en las canteras, y RR. HH. quiere un panel con los resultados.",
    [
        _requirement(
            "Acceso con el número de teléfono y un código por SMS", "cuentas_y_roles",
            "no tiene correo corporativo ni ordenador", "Un solo método de acceso y dos roles",
        ),
        _requirement(
            "Encuestas de pulso de tres preguntas a la semana, con preguntas validadas en inglés y español", "encuestas",
            "encuestas de pulso de tres preguntas a la semana", "Primera versión: una encuesta semanal fija",
            hours={"Consultoría de RR. HH.": 72, "Móvil": 160},
        ),
        _requirement(
            "Avisos para responder durante el turno, nunca en las pausas", "notificaciones",
            "cuándo pueden hacer sus pausas",
            "M: más que una primera versión, porque los envíos se programan según el turno de cada persona", size="M",
        ),
        _requirement(
            "Reconocimientos entre compañeros", "a_medida", "reconocimientos entre compañeros",
            "A medida: ningún componente cubre los reconocimientos", hours={"Móvil": 64},
        ),
        _requirement(
            "Canal anónimo para avisar de problemas, con los avisos de seguridad dirigidos a su responsable", "a_medida",
            "un canal anónimo para avisar de problemas, incluidos los de seguridad",
            "A medida: el chat del catálogo identifica a quien escribe", hours={"Móvil": 96, "Backend": 32},
        ),
        _requirement(
            "Anonimato: resultados solo en grupos de 10 respuestas o más, con las identidades separadas de las respuestas",
            "a_medida", "los jefes de planta no deben poder identificar a nadie",
            "A medida: el componente de privacidad cubre los derechos de la CCPA, no el anonimato de las respuestas",
            hours={"Backend": 48, "Liderazgo técnico": 16},
        ),
        _requirement(
            "Uso sin conexión en las canteras, con sincronización al recuperar la señal", "modo_sin_conexion",
            "personal de canteras", "Primera versión: responder sin conexión y sincronizar",
        ),
        _requirement(
            "La app en inglés y español", "varios_idiomas", "buena parte de la plantilla prefiere el español", "Dos idiomas",
        ),
        _requirement(
            "Panel web de RR. HH. con los resultados por planta", "paneles_y_reportes",
            "un panel con los resultados por planta", "Primera versión: resultados por planta",
        ),
        _requirement(
            "Alertas cuando una planta empeora varias semanas seguidas", "a_medida",
            "alertas cuando una planta empeore varias semanas seguidas",
            "A medida: detectar una tendencia en los datos va más allá de una notificación",
            hours={"Ingeniería de datos": 80},
        ),
        _requirement(
            "Conexión con el sistema de despacho para enviar la encuesta al terminar cada entrega",
            "integracion_servicio_externo", "les gustaría conectar la app con su sistema de despacho",
            "Una integración con una API", status="opcional",
        ),
        _requirement(
            "Piloto en 3 plantas y despliegue en las 30, con materiales en inglés y español y formación a jefes de planta y RR. HH.",
            "formacion_y_cambio", "sus 30 plantas", "Un piloto y un despliegue",
            hours={"Consultoría de RR. HH.": 40, "Móvil": 40, "Backend": 24, "Ingeniería de datos": 16},
        ),
        _requirement(
            "Acompañamiento en las semanas siguientes al lanzamiento", "acompanamiento_lanzamiento", PROPOSAL,
            "El tamaño no cambia las horas",
        ),
    ],
    [
        OpenDecision(
            question="¿La app se acuerda con los Teamsters antes del piloto?",
            options=["Sí, antes del piloto", "Después del piloto"],
            assumed="Sí, antes del piloto",
            evidence="Los conductores están representados por los Teamsters",
        ),
    ],
)

# Partidas de la referencia 3: descubrimiento, configuración, diseño y los 13 requisitos acordados.
PAY_EQUITY_INVENTORY = _inventory(
    ["compensacion"],
    "web",
    "La reunión no decide la tecnología y RR. HH. trabaja en el ordenador: basta una aplicación web.",
    [
        _requirement(
            "Leer los empleados y los puestos del HRIS", "integracion_hris", "repartidos entre el HRIS",
            "S: solo lectura en una API estándar",
        ),
        _requirement(
            "Leer los datos de las dos nóminas heredadas de adquisiciones", "integracion_hris",
            "dos sistemas de nómina heredados de adquisiciones",
            "M: datos de nómina, según los criterios del componente; una unidad por sistema", size="M", quantity=2,
        ),
        _requirement(
            "Cargar el Excel con la valoración de puestos", "archivos", "un Excel con la valoración de puestos",
            "Primera versión: un solo archivo",
        ),
        _requirement(
            "Unificar los datos cada mes: códigos de nómina, horas extra, pluses de turno y salario prevaleciente, con "
            "reglas de calidad y conciliación con la nómina",
            "analitica_de_personas", "unificar los datos cada mes",
            "M: tres fuentes con conceptos de pago distintos", size="M",
            hours={"Ingeniería de datos": 208, "Consultoría de RR. HH.": 32},
        ),
        _requirement(
            "Seudonimizar los datos personales", "privacidad_datos", "sin distinguir por sexo, raza o etnia",
            "El tamaño no cambia las horas",
        ),
        _requirement(
            "Permisos por rol: solo RR. HH. ve los salarios individuales", "cuentas_y_roles", "RR. HH. quiere además simular",
            "Primera versión: dos roles",
        ),
        _requirement(
            "Calcular la brecha por categoría de puesto y explicar qué parte se debe a factores legítimos", "modelo_predictivo",
            "explicar qué parte se debe a factores legítimos", "Primera versión: un modelo de brecha ajustada",
            hours={"Ciencia de datos": 160, "Consultoría de RR. HH.": 24},
        ),
        _requirement(
            "Generar los informes anuales para el CRD, incluido el de los trabajadores de agencias", "a_medida",
            "el informe de datos salariales al California Civil Rights Department (CRD)",
            "A medida: los informes siguen el formato fijo del CRD", hours={"Liderazgo técnico": 64, "Consultoría de RR. HH.": 16},
        ),
        _requirement(
            "Avisar cuando una brecha no explicada pase del 5 %", "notificaciones",
            "avisar cuando una brecha no explicada pase del 5 %", "Primera versión: un aviso con un umbral fijo",
        ),
        _requirement(
            "Simular cuánto costaría cerrar las brechas con un presupuesto dado", "a_medida",
            "simular cuánto costaría cerrar las brechas con un presupuesto dado",
            "A medida: ningún componente cubre un simulador", hours={"Ciencia de datos": 56, "Full-stack": 56},
        ),
        _requirement(
            "Dashboard de brechas para RR. HH.", "paneles_y_reportes", "calcular la brecha por categoría de puesto",
            "Primera versión: brechas por categoría",
        ),
        _requirement(
            "Primer cierre mensual en paralelo con el proceso manual, formación a RR. HH. y metodología documentada para la asesoría legal",
            "formacion_y_cambio", "Hoy el informe se hace a mano y lleva un mes", "Un cierre en paralelo",
            hours={"Ciencia de datos": 32, "Consultoría de RR. HH.": 16},
        ),
        _requirement(
            "Acompañamiento durante el primer cierre mensual", "acompanamiento_lanzamiento", PROPOSAL,
            "El tamaño no cambia las horas",
        ),
        _requirement(
            "Preparar la carta de ajuste salarial de cada persona", "documentos_y_firmas",
            "preparar la carta de ajuste salarial de cada persona", "Una carta por persona", status="condicionado",
        ),
    ],
    [
        OpenDecision(
            question="¿Qué puestos hacen un trabajo sustancialmente similar?",
            options=["Los define la asesoría legal del cliente", "Los propone la consultora y los valida la asesoría legal"],
            assumed="Los propone la consultora y los valida la asesoría legal",
            evidence="trabajo sustancialmente similar",
        ),
    ],
)


@dataclass(frozen=True)
class ReferenceEstimation:
    """Una estimación pasada: lo que pidió el cliente, su inventario de alcance y el plan."""

    meeting_summary: str
    inventory: ScopeInventory
    plan: PlanDraft

    @cached_property
    def hours(self) -> InventoryHours:
        """Las horas de cada partida, calculadas con el catálogo."""
        return inventory_hours(self.inventory)

    @cached_property
    def draft(self) -> EstimationDraft:
        """El borrador, armado como el de una estimación real."""
        return assemble_draft(self.inventory, self.hours, self.plan)


ESTIMATION_EXAMPLES: tuple[ReferenceEstimation, ...] = (
    ReferenceEstimation(
        meeting_summary=(
            "Un productor de cemento y áridos con unas 800 personas en dos plantas de cemento y "
            "cuatro canteras de California quiere cubrir sus puestos críticos con talento interno "
            "antes de contratar fuera: en los próximos cinco años se jubila buena parte de sus "
            "operadores de horno y técnicos de mantenimiento. Hoy las habilidades y certificaciones "
            "están repartidas entre el sistema de formación, las órdenes de trabajo de mantenimiento "
            "y la memoria de los supervisores, y RR. HH. tarda semanas en encontrar a alguien con un "
            "perfil concreto. Piden una plataforma que construya el perfil de habilidades de cada "
            "persona a partir de su formación, sus certificaciones y su historial de trabajo, que "
            "cada empleado pueda revisar y corregir, y un buscador de candidatos internos para un "
            "puesto. Dirección quiere además ver qué habilidades faltan por planta para orientar la "
            "formación. Usan Microsoft 365 y su HRIS tiene API."
        ),
        inventory=SKILLS_INVENTORY,
        plan=PlanDraft(
            project_name="Plataforma de inteligencia de habilidades para movilidad interna",
            project_type="Plataforma web SaaS con IA",
            project_summary=(
                "Plataforma web, usable en tablet en planta, que extrae habilidades y certificaciones "
                "de los registros de formación y de las órdenes de trabajo con un LLM, las mapea a la "
                "taxonomía O*NET del Departamento de Trabajo de EE. UU. y permite buscar candidatos "
                "internos para puestos críticos. Cada persona valida su perfil, RR. HH. ve las brechas "
                "por planta y el buscador se prueba contra sesgos. Termina con un piloto en una planta, "
                "el despliegue a toda la plantilla y el acompañamiento de las semanas siguientes al lanzamiento."
            ),
            value_proposition=ValueProposition(
                client_profile=(
                    "Productor de cemento y áridos de California, con unas 800 personas en dos "
                    "plantas de cemento y cuatro canteras."
                ),
                current_situation=(
                    "En los próximos cinco años se jubila buena parte de los operadores de horno y de "
                    "los técnicos de mantenimiento. Las habilidades y certificaciones de la plantilla "
                    "están repartidas entre el sistema de formación, las órdenes de trabajo de "
                    "mantenimiento y la memoria de los supervisores, y RR. HH. tarda semanas en "
                    "encontrar a alguien con un perfil concreto para un puesto crítico."
                ),
                objectives=[
                    "Cubrir los puestos críticos con talento interno antes de buscar fuera.",
                    "Tener un perfil de habilidades y certificaciones actualizado de cada persona, revisado por ella misma.",
                    "Saber qué habilidades faltan en cada planta para orientar la formación.",
                ],
                solution=(
                    "Una plataforma web, usable en tablet en planta, que construye el perfil de "
                    "habilidades de cada persona a partir de sus registros de formación, sus "
                    "certificaciones y sus órdenes de trabajo, con un modelo de lenguaje y la "
                    "taxonomía O*NET del Departamento de Trabajo de EE. UU. Cada persona revisa y "
                    "corrige su perfil, RR. HH. busca candidatos internos para cada puesto y dirección "
                    "ve las brechas de habilidades por planta."
                ),
                benefits=[
                    "Encontrar candidatos internos en minutos en lugar de semanas.",
                    "Preparar con tiempo el relevo de las jubilaciones, sabiendo quién puede cubrir cada puesto crítico.",
                    "Orientar el presupuesto de formación a las brechas reales de cada planta.",
                    "Un buscador probado contra sesgos, con registros que permiten demostrar que no discrimina, como exige California a los sistemas automatizados en decisiones de empleo.",
                ],
                out_of_scope=[
                    "El soporte y el mantenimiento después del acompañamiento que sigue al lanzamiento, que se presupuestan aparte.",
                    "El consumo de la API del modelo de lenguaje y de la nube en producción.",
                    "La formación de seguridad que MSHA exige a los visitantes de la cantera, que imparte el cliente.",
                ],
                assumptions=[
                    "El HRIS y el sistema de formación exponen una API. Si solo exportan ficheros, se revisan el alcance y la inversión.",
                    "Los perfiles de habilidades son información personal protegida por la CCPA/CPRA, que en California también cubre a los empleados: cada persona ve y corrige el suyo, y RR. HH. solo ve agregados por planta salvo consentimiento.",
                    "La formación de seguridad MSHA (Parte 46, que cubre el cemento y los áridos) incluye un reciclaje anual: la plataforma muestra su vigencia, pero la fuente oficial sigue siendo el sistema de formación.",
                    "Si las plantas están sindicadas, las vacantes y las promociones siguen el convenio colectivo: el buscador sugiere candidatos y orienta la formación, pero no sustituye ese proceso.",
                ],
            ),
            phases=[
                _phase(
                    "Descubrimiento y diseño", 3,
                    "Mapa de las fuentes de datos y de los unos 60 puestos críticos de planta y cantera",
                    "Taxonomía O*NET adaptada a los puestos del cliente",
                    "Primeros prototipos del perfil y del buscador, revisados con usuarios",
                ),
                _phase(
                    "Construcción", 9,
                    "Integración con el HRIS, el sistema de formación y las órdenes de trabajo",
                    "Extracción de habilidades con IA, con su conjunto de evaluación",
                    "Perfil con validación por la persona, buscador de candidatos y panel de brechas",
                    "Pruebas de sesgo del buscador",
                ),
                _phase(
                    "Piloto en una planta", 2,
                    "Extracción validada con 50 perfiles reales",
                    "Ajustes a partir de lo aprendido en el piloto",
                ),
                _phase(
                    "Despliegue y acompañamiento", 5,
                    "Plataforma en producción para toda la plantilla",
                    "Formación a RR. HH. y supervisores, documentación y traspaso",
                    "Acompañamiento después del lanzamiento",
                ),
            ],
            assignments=_assignments((1, 1), (1, 4), (1, 2), (2, 2), (2, 2), (2, 2), (2, 3), (1, 2), (1, 2), (2, 2), (2, 2), (2, 2), (2, 3), (2, 3), (2, 3), (3, 4), (4, 4)),
            expenses=[
                _expense("Viajes a una planta, una cantera y la planta piloto: 3 viajes de 240 millas a la tarifa del IRS", 720, "millas", IRS_MILEAGE_RATE_USD),
                _expense("API de modelos de lenguaje y embeddings durante el desarrollo y la evaluación", 1, "global", 400),
                _expense("Entornos de desarrollo y pruebas en la nube", 4.5, "meses", 400),
            ],
            internal_risks=[
                "Muchos operadores no tienen un CV actualizado: la fuente principal son los registros de formación y las órdenes de trabajo. Si la extracción no llega a la calidad esperada en el piloto con 50 perfiles, hay que dedicar más horas de IA/ML antes de procesar toda la plantilla.",
                "Si el HRIS y el sistema de formación solo exportan ficheros, hacen falta unas 40 horas más de backend.",
                "Las integraciones con el HRIS, el sistema de formación y el de mantenimiento dependen de que el cliente dé acceso a tiempo: un retraso mueve todo el calendario.",
                "Existen plataformas SaaS de habilidades. El desarrollo se justifica si las fuentes propias del sector (órdenes de trabajo y registros de MSHA) pesan más que lo que ofrece una plataforma estándar: conviene compararlo en el descubrimiento para no perder el proyecto más adelante.",
            ],
        ),
    ),
    ReferenceEstimation(
        meeting_summary=(
            "Una concretera del sur de California, con unas 1,200 personas entre conductores de "
            "camiones hormigonera (la mayoría, con unos 500 camiones), operadores de sus 30 plantas "
            "y personal de canteras, quiere saber cómo está su plantilla antes de que la rotación se "
            "dispare: le cuesta mucho retener conductores, que se quejan de los horarios irregulares "
            "y de cuándo pueden hacer sus pausas. Este personal no tiene correo corporativo ni "
            "ordenador, así que las encuestas anuales apenas llegan. Piden una app para el móvil con "
            "encuestas de pulso de tres preguntas a la semana, reconocimientos entre compañeros y un "
            "canal anónimo para avisar de problemas, incluidos los de seguridad. RR. HH. quiere un "
            "panel con los resultados por planta y alertas cuando una planta empeore varias semanas "
            "seguidas. Les preocupa mucho el anonimato: los jefes de planta no deben poder "
            "identificar a nadie. Los conductores están representados por los Teamsters, y buena "
            "parte de la plantilla prefiere el español. Mencionaron que más adelante les gustaría "
            "conectar la app con su sistema de despacho, para enviar la encuesta al terminar cada "
            "entrega, pero no lo decidieron."
        ),
        inventory=LISTENING_INVENTORY,
        plan=PlanDraft(
            project_name="App de escucha continua para conductores y personal de planta",
            project_type="App móvil (iOS y Android) con panel web",
            project_summary=(
                "App móvil multiplataforma con encuestas de pulso semanales, reconocimientos y un canal "
                "anónimo para avisos de seguridad y otros problemas, en inglés y español, con acceso "
                "por número de teléfono y modo sin conexión para canteras sin cobertura. Un panel "
                "web muestra a RR. HH. los resultados por planta, solo en grupos de 10 respuestas o "
                "más, y alerta de tendencias de desgaste y fatiga. Incluye un piloto en 3 plantas, el "
                "despliegue en las 30 y el acompañamiento de las semanas siguientes al lanzamiento."
            ),
            value_proposition=ValueProposition(
                client_profile=(
                    "Concretera del sur de California con unas 1,200 personas: conductores de camiones "
                    "hormigonera, la mayoría, operadores de 30 plantas y personal de canteras."
                ),
                current_situation=(
                    "La rotación de conductores es alta, y se quejan de los horarios irregulares y de "
                    "cuándo pueden hacer sus pausas. La plantilla no tiene correo corporativo ni "
                    "ordenador, así que las encuestas anuales apenas llegan y la empresa se entera de "
                    "los problemas cuando la persona ya se ha ido. Buena parte de la plantilla "
                    "prefiere el español."
                ),
                objectives=[
                    "Saber cada semana cómo está la plantilla de cada planta.",
                    "Detectar a tiempo las plantas en las que empeoran el desgaste y la fatiga.",
                    "Dar a conductores y operadores un canal anónimo para avisar de problemas, también de seguridad.",
                    "Reconocer el buen trabajo entre compañeros.",
                ],
                solution=(
                    "Una app para iOS y Android, en inglés y español, con encuestas de pulso de tres "
                    "preguntas a la semana, reconocimientos entre compañeros y un canal anónimo. Se "
                    "entra con el número de teléfono, funciona sin conexión en las canteras y solo "
                    "envía encuestas durante el turno. Un panel web muestra a RR. HH. los resultados "
                    "por planta, siempre en grupos de 10 respuestas o más, y avisa cuando una planta "
                    "empeora varias semanas seguidas."
                ),
                benefits=[
                    "Llegar a toda la plantilla, también a quien no tiene correo ni ordenador.",
                    "Actuar sobre la rotación antes de perder conductores.",
                    "Anonimato garantizado: ningún jefe de planta puede identificar a nadie.",
                    "Avisos de seguridad que llegan a su responsable, con plazos de respuesta.",
                ],
                out_of_scope=[
                    "El costo de los SMS y de la nube en producción.",
                    "El soporte y el mantenimiento después del acompañamiento que sigue al lanzamiento, que se presupuestan aparte.",
                    "Las cuentas de desarrollador de Apple (99 USD al año) y Google Play (25 USD), que se abren a nombre del cliente porque es quien publica la app.",
                ],
                assumptions=[
                    "Las encuestas se responden durante el turno y nunca en las pausas de comida o descanso, que en California deben quedar libres de toda tarea. Los conductores solo responden con el camión detenido, porque la ley prohíbe usar el móvil en la mano al conducir.",
                    "Las respuestas sobre bienestar y fatiga pueden ser información personal sensible según la CPRA: se usan solo de forma agregada y se declaran en el aviso de privacidad para empleados.",
                    "El canal anónimo no sustituye los procedimientos formales ante Cal/OSHA o MSHA, y el cliente define quién atiende los avisos y en qué plazo.",
                    "La app afecta a las condiciones de trabajo de conductores representados por los Teamsters: conviene acordarla con el sindicato antes del piloto, y el calendario puede ajustarse.",
                    "Los SMS a números de EE. UU. exigen registrar la marca y la campaña (10DLC), lo que lleva unas semanas.",
                ],
            ),
            phases=[
                _phase(
                    "Descubrimiento y diseño", 3,
                    "Mapa de turnos, pausas y canales de comunicación por tipo de puesto",
                    "Encuestas de pulso validadas, en inglés y español",
                    "Primeros prototipos de la app y del panel",
                ),
                _phase(
                    "Construcción", 13,
                    "App para iOS y Android con encuestas, reconocimientos y canal anónimo, también sin conexión",
                    "Acceso por número de teléfono y notificaciones según el turno",
                    "Panel web de RR. HH. con alertas de desgaste y fatiga",
                ),
                _phase("Revisión en las tiendas de apps", 1, "App publicada en App Store y Google Play"),
                _phase(
                    "Piloto en 3 plantas", 3,
                    "Análisis de la participación en el piloto",
                    "Ajustes a partir de lo aprendido",
                ),
                _phase(
                    "Despliegue y acompañamiento", 4,
                    "App en las 30 plantas, con materiales en inglés y español",
                    "Formación a jefes de planta y RR. HH.",
                    "Acompañamiento después del lanzamiento",
                ),
            ],
            assignments=_assignments((1, 1), (1, 3), (1, 2), (2, 2), (1, 2), (2, 3), (2, 3), (2, 3), (2, 2), (2, 3), (2, 3), (2, 2), (2, 2), (4, 5), (5, 5)),
            expenses=[
                _expense("Viajes a 2 plantas en el descubrimiento y a 3 en el piloto: 5 viajes de 120 millas a la tarifa del IRS", 600, "millas", IRS_MILEAGE_RATE_USD),
                _expense("Traducción profesional al español de la app, las encuestas y los materiales", 12_000, "palabras", 0.14),
                _expense("Registro de la marca y la campaña de SMS (10DLC) y cuota de la campaña durante el proyecto", 1, "global", 101),
                _expense("Dispositivos de prueba: dos Android de gama baja y uno resistente", 3, "dispositivos", 300),
                _expense("Entornos de desarrollo y pruebas en la nube", 5.5, "meses", 400),
            ],
            internal_risks=[
                "Si la empresa no acuerda la app con los Teamsters antes del piloto, el calendario se alarga y el precio cerrado no cubre las semanas de más.",
                "La revisión en las tiendas de apps puede rechazar la primera versión y retrasar el piloto.",
                "Los Android de gama baja pueden dar problemas de rendimiento que solo aparecen en el piloto, cuando ya no queda holgura en el calendario.",
                "Existen plataformas SaaS de escucha al empleado. El desarrollo se justifica por el acceso sin correo corporativo, el modo sin conexión y el acuerdo con el sindicato: conviene compararlo en el descubrimiento.",
            ],
        ),
    ),
    ReferenceEstimation(
        meeting_summary=(
            "Un grupo de materiales de construcción (cemento, áridos y hormigón premezclado) con "
            "unas 2,500 personas en California, repartidas en dos cementeras, una docena de canteras "
            "y unas 40 plantas de hormigón, presenta cada año el informe de datos salariales al "
            "California Civil Rights Department (CRD), además del informe aparte de los trabajadores "
            "que contrata a través de agencias. Quiere adelantarse a reclamaciones bajo la "
            "California Equal Pay Act, que exige igual salario por trabajo sustancialmente similar "
            "sin distinguir por sexo, raza o etnia. Los datos están repartidos entre el HRIS, dos "
            "sistemas de nómina heredados de adquisiciones y un Excel con la valoración de puestos. "
            "Buena parte de la plantilla de planta y transporte tiene convenio colectivo, y la paga "
            "incluye muchas horas extra, pluses de turno y el salario prevaleciente de los "
            "conductores que entregan en obra pública. Hoy el informe se hace a mano y lleva un mes. "
            "Piden automatizarlo: unificar los datos cada mes, calcular la brecha por categoría de "
            "puesto, explicar qué parte se debe a factores legítimos como la antigüedad o las "
            "escalas del convenio y avisar cuando una brecha no explicada pase del 5 %. RR. HH. "
            "quiere además simular cuánto costaría cerrar las brechas con un presupuesto dado. "
            "También preguntaron si el sistema podría preparar la carta de ajuste salarial de cada "
            "persona, pero quedaron en confirmarlo con su asesoría legal."
        ),
        inventory=PAY_EQUITY_INVENTORY,
        plan=PlanDraft(
            project_name="Pipeline de equidad salarial y reporte al CRD de California",
            project_type="Integración de datos interna con dashboard",
            project_summary=(
                "Pipeline mensual que une HRIS, nóminas y valoración de puestos en un almacén de datos, "
                "con los datos personales seudonimizados. Separa horas extra, pluses y salario "
                "prevaleciente; calcula la brecha bruta y ajustada por categoría, sexo y raza o etnia; "
                "genera los informes anuales para el CRD; avisa de las brechas no explicadas por encima "
                "del 5 % y ofrece un simulador de ajustes con presupuesto. La puesta en marcha incluye "
                "un primer cierre mensual en paralelo con el proceso manual."
            ),
            value_proposition=ValueProposition(
                client_profile=(
                    "Grupo de materiales de construcción de California (cemento, áridos y hormigón "
                    "premezclado) con unas 2,500 personas en dos cementeras, una docena de canteras y "
                    "unas 40 plantas de hormigón."
                ),
                current_situation=(
                    "Cada año la empresa presenta al California Civil Rights Department (CRD) el informe "
                    "de datos salariales y el de los trabajadores contratados por agencias. Hoy lo "
                    "prepara a mano en un mes, con datos repartidos entre el HRIS, dos nóminas heredadas "
                    "de adquisiciones y un Excel con la valoración de puestos. La paga incluye muchas "
                    "horas extra, pluses de turno y el salario prevaleciente de los conductores de obra "
                    "pública, y buena parte de la plantilla tiene convenio colectivo."
                ),
                objectives=[
                    "Automatizar los informes anuales para el CRD.",
                    "Adelantarse a reclamaciones bajo la California Equal Pay Act.",
                    "Separar las brechas que explican factores legítimos, como la antigüedad o las escalas del convenio, de las que no.",
                    "Saber cuánto costaría cerrar las brechas con un presupuesto dado.",
                ],
                solution=(
                    "Un pipeline mensual que une el HRIS, las dos nóminas y la valoración de puestos en "
                    "un almacén de datos, con los datos personales seudonimizados. Separa horas extra, "
                    "pluses y salario prevaleciente; calcula la brecha bruta y ajustada por categoría de "
                    "puesto, sexo y raza o etnia; genera los informes para el CRD; avisa cuando una "
                    "brecha no explicada supera el 5 %, y ofrece a RR. HH. un dashboard y un simulador "
                    "de ajustes salariales."
                ),
                benefits=[
                    "Pasar de un mes de trabajo manual a unos informes que se generan solos.",
                    "Ver las brechas cada mes, en lugar de una vez al año.",
                    "Decidir los ajustes salariales sabiendo cuánto cuestan.",
                    "Una metodología documentada que la asesoría legal puede revisar.",
                ],
                out_of_scope=[
                    "Las licencias del almacén de datos.",
                    "La adaptación a una nueva plantilla del informe si el CRD la cambia.",
                    "El soporte después del primer cierre mensual, que se presupuesta aparte.",
                ],
                assumptions=[
                    "Qué puestos hacen un trabajo sustancialmente similar lo decide el cliente con su asesoría legal: el proyecto lo implementa, no lo decide. El análisis se hace bajo la dirección de esa asesoría, para proteger la confidencialidad entre abogado y cliente.",
                    "Se trabaja con un máximo de tres años de histórico de nómina.",
                    "Desde 2016 (ley AB 219), los conductores que entregan hormigón en obra pública cobran salario prevaleciente según la ubicación de la planta: se separa del salario base para no confundirlo con una brecha.",
                    "Hay pocas mujeres en planta, cantera y transporte, así que muchas categorías tienen grupos pequeños: los resultados se muestran con un tamaño mínimo de grupo y se interpretan con cautela.",
                    "Los datos de los trabajadores de agencias dependen de que las agencias los entreguen a tiempo.",
                    "Los salarios individuales solo los ve RR. HH., con permisos por rol.",
                ],
            ),
            phases=[
                _phase(
                    "Descubrimiento y modelo de datos", 3,
                    "Inventario de las fuentes y de los códigos de nómina",
                    "Propuesta de categorías de trabajo similar para la asesoría legal",
                    "Modelo de datos del almacén",
                ),
                _phase(
                    "Construcción", 14,
                    "Conectores con el HRIS y las dos nóminas, con los datos personales seudonimizados",
                    "Modelo de brecha ajustada y alertas por encima del 5 %",
                    "Informes anuales para el CRD, simulador de ajustes y dashboard",
                ),
                _phase("Validación", 2, "Cifras validadas contra la nómina"),
                _phase(
                    "Primer cierre mensual en paralelo", 4,
                    "Primer cierre mensual en paralelo con el proceso manual",
                    "Formación a RR. HH. y metodología documentada para la asesoría legal",
                ),
            ],
            assignments=_assignments((1, 1), (1, 3), (1, 2), (1, 2), (2, 3), (2, 2), (1, 3), (2, 2), (2, 2), (2, 3), (2, 2), (2, 2), (2, 2), (2, 2), (4, 4), (4, 4)),
            expenses=[
                _expense("Viajes a las oficinas centrales: 2 viajes de 100 millas a la tarifa del IRS", 200, "millas", IRS_MILEAGE_RATE_USD),
                _expense("Entorno de datos de desarrollo y pruebas en la nube", 5.5, "meses", 500),
            ],
            internal_risks=[
                "Los dos sistemas de nómina usan códigos de concepto distintos: con más de tres años de histórico la limpieza crece, y el precio cerrado no la cubre.",
                "En los puestos con convenio, el salario base lo fija la escala por categoría y antigüedad, así que las brechas suelen aparecer en el reparto de horas extra y en los puestos fuera de convenio. Si el modelo no los analiza por separado, el resultado pierde credibilidad ante la asesoría legal.",
                "El acceso a las dos nóminas heredadas depende de sus proveedores: un retraso en las credenciales o en las exportaciones mueve todo el calendario.",
                "Existen plataformas SaaS de equidad salarial. El desarrollo se justifica por las dos nóminas heredadas, los convenios y el salario prevaleciente: conviene compararlo en el descubrimiento.",
            ],
        ),
    ),
)
