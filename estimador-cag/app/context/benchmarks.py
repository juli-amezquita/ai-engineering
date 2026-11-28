"""Datos de la industria para comparar cada estimación con proyectos de software terminados.

Son controles, no reglas: no cambian ni las horas ni el precio. Avisan cuando el cronograma, el
esfuerzo en análisis y diseño o el equipo se alejan de lo que muestran los datos de proyectos
terminados, y dan un escenario de crecimiento para la sensibilidad. El porqué de cada decisión
está en la nota del vault "Datos de la industria en el estimador (QSM)".

- La duración de referencia es la mediana del proyecto típico de QSM (proyectos terminados desde
  2010, sobre todo sistemas de negocio), ajustada al esfuerzo de cada estimación con la raíz
  cúbica. Es el exponente que comparten COCOMO II (0.318 con los factores nominales) y McConnell
  (1/3); el ajuste es nuestro, porque QSM ya no publica sus tablas por tamaño de proyecto.
- Un cronograma por debajo del 75 % de esa referencia está comprimido: es el calendario más
  corto que acepta COCOMO II, y la primera y la segunda ley de QSM dicen que hay un tiempo mínimo y
  que acortar el plazo sube el costo y los defectos más de lo que ahorra.
- QSM mide desde los requisitos y el diseño hasta la entrada en producción: el descubrimiento,
  que equivale a su fase de definición del concepto, se deja fuera de la comparación.
"""

from app.context.catalog import Source

# ---- El proyecto típico de QSM (medianas, de los requisitos a la implantación)
QSM_TYPICAL_MONTHS = 5.13
QSM_TYPICAL_PERSON_MONTHS = 25.84
QSM_TYPICAL_FTE = 4.87

# ---- Cómo se ajusta al esfuerzo de cada estimación
HOURS_PER_PERSON_MONTH = 152  # COCOMO II; QSM no dice cuántas usa, y con 160 el resultado apenas cambia
SCHEDULE_EXPONENT = 1 / 3  # McConnell; COCOMO II da 0.318 con los factores de escala nominales
WEEKS_PER_MONTH = 52 / 12

# ---- Umbrales y escenarios
MIN_SCHEDULE_SHARE = 0.75  # COCOMO II: el calendario más comprimido que acepta (SCED muy bajo)
MIN_ANALYSIS_DESIGN_SHARE = 0.20  # QSM, ley 5: al menos un 20 % del esfuerzo en análisis y diseño
TYPICAL_GROWTH = {"alcance": 0.15, "esfuerzo": 0.16, "plazo": 0.08}  # QSM, ley 3: crecimiento medio

SOURCES: dict[str, Source] = {
    "qsm_typical": Source(
        "QSM (Donald Beckett)",
        "What Does a \"Typical\" Software Project Look Like?",
        "https://qsm.com/blog/2025/what-does-%E2%80%9Ctypical%E2%80%9D-software-project-look",
        "2021-12-16",
        "datos independientes",
        "Medianas de los proyectos validados terminados desde 2010, cerca del 80 % de sistemas de "
        "negocio: 5.13 meses del diseño a la implantación, 25.84 personas-mes y 4.87 personas a "
        "tiempo completo. El 75 % de los proyectos termina en 8.4 meses o menos.",
    ),
    "qsm_trends": Source(
        "QSM",
        "Long Term Trends in Software Development: A 45-Year Perspective",
        "https://qsm.com/sites/default/files/qsm/Long%20Term%20Trends%2045%20Year%20Perspective%202024.pdf",
        "2024",
        "datos independientes",
        "Más de 10,000 proyectos de negocio desde 1980. Promedio de 2010 a 2020: 7.3 meses, 9,213 "
        "horas y 6.9 personas, de los requisitos al despliegue. El esfuerzo incluye la gestión.",
    ),
    "qsm_almanac": Source(
        "QSM",
        "QSM Software Almanac, Spring 2019 Edition",
        "https://www.qsm.com",
        "2019",
        "datos independientes",
        "Cinco leyes (pp. 89-92): tiempo mínimo de desarrollo; plazo y costo no se compensan por "
        "igual; los proyectos crecen (+15 % alcance, +16 % esfuerzo, +8 % plazo de media); los "
        "equipos pequeños son mejores; al menos un 20 % del esfuerzo en análisis y diseño. "
        "Ecuación de producción: tamaño = productividad × tiempo^4/3 × esfuerzo^1/3 (p. 35).",
    ),
    "cocomo": Source(
        "USC Center for Software Engineering (Barry Boehm)",
        "COCOMO II Model Definition Manual",
        "https://www.cs.montana.edu/courses/spring2004/352/public/cocomo/modelman.pdf",
        "2000",
        "estándar",
        "Calendario de COCOMO II.2000: 3.67 × esfuerzo^0.318 con los factores nominales, calibrado "
        "con 161 proyectos. El calendario más comprimido que acepta es el 75 % del nominal.",
    ),
    "mcconnell": Source(
        "Steve McConnell",
        "Rapid Development, ecuación 8-1",
        "https://www.oreilly.com/library/view/rapid-development-taming/9780735634725/ch08s05.html",
        "1996",
        "estándar",
        "Duración óptima en meses = 3.0 × esfuerzo en personas-mes elevado a 1/3.",
    ),
}
