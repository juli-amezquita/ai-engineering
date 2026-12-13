# Informe interno: Plataforma de incorporación y formación MSHA Parte 46 para canteras

> [!warning] Confidencial
> Solo para la consultora: incluye costos, márgenes y tarifas internas. Al cliente se le envía la propuesta.

- **Tipo de proyecto:** Plataforma web instalable en tablets y móviles, con asistente de IA sobre documentos propios y paneles de seguimiento
- **Cliente:** Productor de áridos del Valle Central de California, con unas 350 personas en nueve canteras y tres plantas de trituración y lavado, y con unas 120 contrataciones al año, casi todas entre marzo y junio.

## 1. Resumen

| Concepto | Valor |
|---|---|
| Duración | 17 semanas (4 etapas) |
| Horas base / imprevistos / totales | 2,099 / 209.9 / 2,308.9 |
| Equipo | 11 profesionales, 3.4 personas a tiempo completo de media |
| Precio total | 305,556 USD |
| Honorarios / gastos reembolsables | 302,976 USD / 2,580 USD |
| Tarifa media (honorarios ÷ horas totales) | 131.22 USD/h |
| Costo del equipo | 155,888 USD |
| Utilidad neta / margen neto | 91,671 USD / 30.0 % |
| Recargo de rentabilidad sobre el costo | 44.8 % |
| Caja máxima que hay que adelantar | 59,635 USD |

**Alertas:**
- ⚠️ Solo un 17.3 % del esfuerzo va a análisis y diseño (descubrimiento, diseño de la interfaz y arquitectura). Según QSM, los proyectos que le dedican al menos un 20 % terminan antes, cuestan menos y tienen menos defectos.
- ⚠️ Quedan 4 puntos por confirmar (sección 2). Lo que depende de ellos no está estimado: confírmalos con el cliente y vuelve a estimar indicando los cambios de alcance.
- ⚠️ Un requisito estimado tiene una frase dudosa en la reunión, como «podríamos» (sección 2). Revisa que de verdad se haya acordado.

## 2. Alcance

Plataforma web instalable en tablets, que funciona sin conexión en las casetas, para la incorporación y la formación MSHA Parte 46 de cada persona nueva, con firma del supervisor en pantalla y generación del certificado 5000-23. Incluye un asistente de IA que responde solo con los unos 40 manuales del cliente, cita la fuente y deriva al supervisor cuando no hay respuesta, paneles de EHS por cantera y encuestas de seguimiento a 30, 60 y 90 días cruzadas con la rotación. Termina con un piloto en dos canteras antes de la próxima temporada de contratación, con un plazo de 17 semanas y un precio cerrado.

**Cambios de alcance indicados por la consultora**, que mandan sobre la transcripción:

> Respuestas de la consultora antes de estimar:
> - ¿Qué sistema de RR. HH. o de nómina usan? Respuesta: Uno con API estándar, como BambooHR, Rippling, Gusto o UKG.
> - ¿Qué datos hay que leer o escribir en ese sistema? Respuesta: Leer los empleados con su historial de altas, bajas y cambios de jefe.
> - ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Respuesta: El cliente los prepara durante el proyecto.
> - ¿Cómo entran los usuarios? Respuesta: La oficina entra con Microsoft 365 y las personas nuevas con un código en la tablet.
> - ¿Quién forma a los usuarios y acompaña el lanzamiento? Respuesta: La consultora.
> - ¿Qué datos personales guarda la aplicación? Respuesta: También documentos o fotos, como licencias o certificados.

**Puntos por confirmar.** Quedaron sin decidir en la reunión o faltan datos para cerrarlos. Lo que depende de ellos no está estimado: confírmalos con el cliente y vuelve a estimar indicando los cambios de alcance.

- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué fecha empieza la temporada de contratación de marzo, para fijar el piloto en dos canteras?
- ¿Qué dos canteras entran en el piloto y qué personas de cada una lo acompañarán?
- ¿Qué persona de su equipo aprueba los contenidos de formación y las respuestas del asistente antes de publicarlos?

**De dónde salen las horas.** Python las calcula con el catálogo de componentes a partir del inventario de alcance. El modelo solo pone las de los requisitos que el catálogo no cubre, marcadas «a revisar». Plataforma: Web (también instalable en tablets y móviles).

| Partida | Origen | Horas base | Referencia |
|---|---|---:|---|
| Descubrimiento | proyecto | 120 | UpBusinessCo: 1 semana con producto, diseño y desarrollo |
| Configuración, arquitectura y lanzamiento | proyecto | 140 | Innovation Insight: 140 h en web; reparto ISBSG |
| Diseño de la interfaz | proyecto | 90 | Innovation Insight: diseño personalizado, 90 h en web |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA con videos cortos y cuestionarios, para la formación previa al trabajo, la formación por tarea y el reciclaje anual de 8 horas, con seguimiento del avance de cada persona | catálogo | 192 | Innovation Insight: 96 h en una primera versión web (115 h en móvil ÷ 1.2) |
| Varios idiomas (S): Interfaz y contenidos en inglés y español | catálogo | 24 | Innovation Insight publica su costo (900-1,000 USD), en el mismo tramo que las notificaciones, que son 24 h; las horas se deducen de ese costo |
| A medida (M): El supervisor marca en la tablet la formación de cada tarea antes de que la persona la haga, con validación de que la formación está completa | a revisar | 48 | Horas del modelo: el catálogo no tiene referencia |
| Documentos generados y firmas en pantalla (M): Firma del supervisor en pantalla y generación automática y guardado del certificado 5000-23 | a revisar | 52 | Horas del modelo: el catálogo no tiene referencia |
| Notificaciones y recordatorios (S): Aviso antes de que venza el reciclaje anual de cada persona | catálogo | 24 | Innovation Insight: 24 h en una primera versión web (29 h en móvil ÷ 1.2) |
| Paneles y reportes (M): Panel por cantera para el gerente de EHS con quién está al día, quién tiene formación pendiente y qué vence este mes | catálogo | 96 | Innovation Insight: 48 h en una primera versión web (58 h en móvil ÷ 1.2). Rorix: 80-160 h; Brocoders: 40 h en un MVP real |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en la tablet que responde solo con los manuales y procedimientos de seguridad (unos 40 documentos), cita la fuente y deriva al supervisor cuando no hay respuesta | catálogo | 360 | Innovation Insight: 180 h en una primera versión web (su calculadora). Reparto con los puntos medios de Lumeor |
| Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación | a revisar | 32 | Horas del modelo: el catálogo no tiene referencia |
| Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor a partir del historial de altas, bajas y cambios de jefe de cada persona, cruzado con la encuesta de seguimiento | a revisar | 64 | Horas del modelo: el catálogo no tiene referencia |
| Integración con un sistema de RR. HH. o nómina (S): Lectura de empleados con su historial de altas, bajas y cambios de jefe desde el sistema de RR. HH. con API estándar | catálogo | 80 | S: 2 semanas de un ingeniero (Truto, 2-4 semanas); M: 4.5 semanas (Kombo, 4-5 semanas); L: 8 semanas (Integrate.io, 4-8 semanas). Semanas de 40 h |
| Modo sin conexión y sincronización (M): Uso sin conexión en las tablets de las casetas, con sincronización al recuperar la cobertura | catálogo | 112 | Innovation Insight: 56 h en una primera versión web (67 h en móvil ÷ 1.2) |
| Cuentas de usuario y roles (M): Acceso de la oficina con Microsoft 365 y de las personas nuevas con un código en la tablet, con roles para la persona nueva, el supervisor, el gerente de EHS y el superintendente | catálogo | 80 | Innovation Insight: 40 h en una primera versión web (48 h en móvil ÷ 1.2). Rorix da 40-80 h el inicio de sesión y 60-120 h los roles |
| Inicio de sesión único (SSO) (S): Inicio de sesión de la oficina con Microsoft 365 | catálogo | 12 | Innovation Insight: 12 h en una primera versión web (14 h en móvil ÷ 1.2) |
| Carga de archivos y multimedia (S): Carga de videos y documentos de formación y de procedimientos | catálogo | 28 | Innovation Insight: 28 h en una primera versión web (34 h en móvil ÷ 1.2) |
| Formación de usuarios y gestión del cambio (M): Piloto en dos canteras antes de la próxima temporada de contratación, con formación a usuarios y acompañamiento del despliegue | a revisar | 32 | Horas del modelo: el catálogo no tiene referencia |
| Gestión, liderazgo técnico, QA y lanzamiento | transversal | 513 | Innovation Insight: 35 % de gestión, QA y lanzamiento; reparto con las estimaciones de referencia de la consultora |
| **Total, sin imprevistos** | | **2,099** | |

**Convención de tamaños.** El modelo elige el tamaño de cada componente y Python calcula sus horas, porque así la estimación varía mucho menos que cuando el modelo ponía las horas.

- **S:** primera versión, solo lo esencial. Son las horas base.
- **M:** con variantes, configuración o varios tipos de usuario. El doble de S.
- **L:** producto completo, con casos límite y pulido. El triple de S.

**Convenciones de la consultora.** Se aplican cuando la reunión no decide y no son preguntas para el cliente:

- Si la reunión no decide la tecnología, el producto es web, porque una web instalable funciona en tablets y móviles, también sin conexión. Solo es una app nativa si la reunión pide algo que únicamente da una app, como usar el hardware del dispositivo.
- Cada componente es de tamaño S, salvo que la reunión pida claramente más que una primera versión.

**Horas que puso el modelo.** Revísalas antes de enviar la propuesta:

- ⚠️ A medida (M): El supervisor marca en la tablet la formación de cada tarea antes de que la persona la haga, con validación de que la formación está completa: 48 h.
- ⚠️ Documentos generados y firmas en pantalla (M): Firma del supervisor en pantalla y generación automática y guardado del certificado 5000-23: 52 h.
- ⚠️ Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación: 32 h.
- ⚠️ Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor a partir del historial de altas, bajas y cambios de jefe de cada persona, cruzado con la encuesta de seguimiento: 64 h.
- ⚠️ Formación de usuarios y gestión del cambio (M): Piloto en dos canteras antes de la próxima temporada de contratación, con formación a usuarios y acompañamiento del despliegue: 32 h.

**Requisitos estimados con una frase dudosa.** Revisa con la reunión que de verdad se hayan acordado:

- ⚠️ Piloto en dos canteras antes de la próxima temporada de contratación, con formación a usuarios y acompañamiento del despliegue: «Podríamos empezar con un piloto en dos canteras» (podríamos).

## 3. Cronograma por etapa

| Etapa | Semanas | Duración | Propuesta del modelo | Cronograma |
|---|---|---|---|---|
| 1. Descubrimiento y diseño | 1-3 | 3 semanas | igual | `███··············` |
| 2. Formación, firmas y tablet sin conexión | 4-8 | 5 semanas | 6 semanas | `···█████·········` |
| 3. Asistente, paneles y seguimiento | 9-15 | 7 semanas | 5 semanas | `········███████··` |
| 4. Piloto en dos canteras y lanzamiento | 16-17 | 2 semanas | 3 semanas | `···············██` |

- Plazo que pidió el cliente: 17 semanas («en unos cuatro meses»).
- Python movió semanas entre etapas para que Backend no pase de 40 horas por semana sin pasar del plazo: la etapa 2, «Formación, firmas y tablet sin conexión», pasa de 6 a 5 semanas, la 3, «Asistente, paneles y seguimiento», de 5 a 7 y la 4, «Piloto en dos canteras y lanzamiento», de 3 a 2.
- El cronograma cumple el plazo.

### Frente a proyectos terminados (QSM)

| Indicador | Esta estimación | Referencia |
|---|---|---|
| Duración | 17 semanas | unas 18 semanas para este esfuerzo; por debajo de 14 (75 %), comprimido |
| Análisis y diseño | 17.3 % del esfuerzo | al menos un 20 % |
| Equipo a tiempo completo | 3.4 de media; 3.7 en la semana de más carga | unas 3.0 personas para este esfuerzo |

La referencia es la mediana de QSM (proyectos terminados desde 2010, sobre todo de sistemas de negocio: 5.13 meses con 4.87 personas), ajustada a las 2,176.9 horas de esta estimación, sin las 132.0 del descubrimiento, que QSM no cuenta. Los avisos están en los controles de coherencia (sección 17).

## 4. Desglose de tareas

Horas base, sin imprevistos. Las horas de cada tarea se reparten por igual entre las semanas de sus etapas.

| Tarea | Etapas | Semanas | Horas por perfil | Horas | Cronograma |
|---|---|---|---|---|---|
| Descubrimiento | 1 | 1-3 | Consultoría de RR. HH. 40, Diseño UX/UI 40, Liderazgo técnico 40 | 120 | `███··············` |
| Configuración, arquitectura y lanzamiento | 1-4 | 1-17 | Liderazgo técnico 31, Backend 49, Frontend 41, DevOps 19 | 140 | `█████████████████` |
| Diseño de la interfaz | 1-2 | 1-8 | Diseño UX/UI 90 | 90 | `████████·········` |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA con videos cortos y cuestionarios, para la formación previa al trabajo, la formación por tarea y el reciclaje anual de 8 horas, con seguimiento del avance de cada persona | 2-3 | 4-15 | Diseño UX/UI 38, Backend 84, Frontend 70 | 192 | `···████████████··` |
| Varios idiomas (S): Interfaz y contenidos en inglés y español | 2 | 4-8 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···█████·········` |
| A medida (M): El supervisor marca en la tablet la formación de cada tarea antes de que la persona la haga, con validación de que la formación está completa | 2-3 | 4-15 | Backend 24, Frontend 16, Diseño UX/UI 8 | 48 | `···████████████··` |
| Documentos generados y firmas en pantalla (M): Firma del supervisor en pantalla y generación automática y guardado del certificado 5000-23 | 2-3 | 4-15 | Backend 32, Frontend 20 | 52 | `···████████████··` |
| Notificaciones y recordatorios (S): Aviso antes de que venza el reciclaje anual de cada persona | 2 | 4-8 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···█████·········` |
| Paneles y reportes (M): Panel por cantera para el gerente de EHS con quién está al día, quién tiene formación pendiente y qué vence este mes | 3-4 | 9-17 | Diseño UX/UI 19, Backend 42, Frontend 35 | 96 | `········█████████` |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en la tablet que responde solo con los manuales y procedimientos de seguridad (unos 40 documentos), cita la fuente y deriva al supervisor cuando no hay respuesta | 2-4 | 4-17 | Consultoría de RR. HH. 46, Ingeniería de datos 92, IA / ML 111, QA 65, Backend 25, Frontend 21 | 360 | `···██████████████` |
| Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación | 3 | 9-15 | Frontend 12, Backend 16, Ciencia de datos 4 | 32 | `········███████··` |
| Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor a partir del historial de altas, bajas y cambios de jefe de cada persona, cruzado con la encuesta de seguimiento | 3-4 | 9-17 | Ingeniería de datos 24, Ciencia de datos 16, Backend 12, Frontend 12 | 64 | `········█████████` |
| Integración con un sistema de RR. HH. o nómina (S): Lectura de empleados con su historial de altas, bajas y cambios de jefe desde el sistema de RR. HH. con API estándar | 2-4 | 4-17 | Backend 80 | 80 | `···██████████████` |
| Modo sin conexión y sincronización (M): Uso sin conexión en las tablets de las casetas, con sincronización al recuperar la cobertura | 2-4 | 4-17 | Diseño UX/UI 22, Backend 49, Frontend 41 | 112 | `···██████████████` |
| Cuentas de usuario y roles (M): Acceso de la oficina con Microsoft 365 y de las personas nuevas con un código en la tablet, con roles para la persona nueva, el supervisor, el gerente de EHS y el superintendente | 1-3 | 1-15 | Diseño UX/UI 16, Backend 35, Frontend 29 | 80 | `███████████████··` |
| Inicio de sesión único (SSO) (S): Inicio de sesión de la oficina con Microsoft 365 | 2 | 4-8 | Diseño UX/UI 3, Backend 5, Frontend 4 | 12 | `···█████·········` |
| Carga de archivos y multimedia (S): Carga de videos y documentos de formación y de procedimientos | 2 | 4-8 | Diseño UX/UI 6, Backend 12, Frontend 10 | 28 | `···█████·········` |
| Formación de usuarios y gestión del cambio (M): Piloto en dos canteras antes de la próxima temporada de contratación, con formación a usuarios y acompañamiento del despliegue | 4 | 16-17 | Consultoría de RR. HH. 24, Gestión de proyecto 8 | 32 | `···············██` |
| Gestión, liderazgo técnico, QA y lanzamiento | 1-4 | 1-17 | Gestión de proyecto 131, Liderazgo técnico 168, QA 139, DevOps 75 | 513 | `█████████████████` |
| **Total, sin imprevistos** | | | | **2,099** | |

## 5. Costo por hora de cada perfil

| Perfil | Ubicación | Modalidad | Base del costo | Costo por hora |
|---|---|---|---|---|
| Gestión de proyecto | Los Ángeles | Plantilla W-2 | BLS LA, mediana 52.07 USD/h × 1.43 × 1,880 h ÷ 1,381 h facturables | 101.25 |
| Consultoría de RR. HH. | Los Ángeles | Plantilla W-2 | BLS LA, mediana 46.78 USD/h × 1.43 × 1,880 h ÷ 1,381 h facturables | 90.97 |
| Liderazgo técnico | Los Ángeles | Plantilla W-2 | BLS LA, mediana 77.37 USD/h × 1.43 × 1,880 h ÷ 1,381 h facturables | 150.45 |
| Backend | EE. UU. | Contratista por hora | KORE1, punto medio del pago al contratista: 65.00 USD/h | 65.00 |
| Ingeniería de datos | EE. UU. | Contratista por hora | KORE1, punto medio del pago al contratista: 97.50 USD/h | 97.50 |
| Ciencia de datos | EE. UU. | Contratista por hora | BLS nacional, mediana: 57.80 USD/h | 57.80 |
| IA / ML | EE. UU. | Contratista por hora | KORE1, punto medio del pago al contratista: 127.50 USD/h | 127.50 |
| DevOps | EE. UU. | Contratista por hora | KORE1, punto medio del pago al contratista: 77.50 USD/h | 77.50 |
| Diseño UX/UI | Latinoamérica | Contratista por hora | HiresLink, nivel medio: 3,200 USD/mes ÷ 173.3 h | 18.46 |
| Frontend | Latinoamérica | Contratista por hora | HiresLink, nivel medio: 4,000 USD/mes ÷ 173.3 h | 23.08 |
| QA | Latinoamérica | Contratista por hora | HiresLink, nivel medio: 3,400 USD/mes ÷ 173.3 h | 19.62 |

- **Plantilla de Los Ángeles:** el salario es el 70 % de la compensación total (BLS ECEC), y su costo se reparte entre las horas facturables del año (el 66.4 % de SPI).
- **Contratistas:** cobran solo las horas trabajadas, más 49 USD al mes de Deel.

## 6. Costos laborales y facturación por profesional

Imprevistos del 10 % sobre las horas de cada profesional, como parte del 10 % sobre el costo del proyecto. La dedicación máxima es la de la semana más cargada, con un tope de 40 horas.

| Perfil | Ubicación | Horas base | Imprevistos | Horas totales | Dedicación media | Dedicación máxima | Costo/h | Costo | Tarifa al cliente | Facturado |
|---|---|---|---|---|---|---|---|---|---|---|
| Gestión de proyecto | Los Ángeles | 139 | 13.9 | 152.9 | 22 % | 32 % | 101.25 | 15,482 | 156.73 | 21,785 |
| Consultoría de RR. HH. | Los Ángeles | 110 | 11.0 | 121.0 | 18 % | 42 % | 90.97 | 11,007 | 140.81 | 15,489 |
| Liderazgo técnico | Los Ángeles | 239 | 23.9 | 262.9 | 39 % | 69 % | 150.45 | 39,554 | 232.88 | 55,658 |
| Backend | EE. UU. | 485 | 48.5 | 533.5 | 78 % | 99 % | 65.00 | 34,678 | 100.61 | 48,796 |
| Ingeniería de datos | EE. UU. | 116 | 11.6 | 127.6 | 19 % | 25 % | 97.50 | 12,441 | 150.92 | 17,507 |
| Ciencia de datos | EE. UU. | 20 | 2.0 | 22.0 | 3 % | 6 % | 57.80 | 1,272 | 89.47 | 1,789 |
| IA / ML | EE. UU. | 111 | 11.1 | 122.1 | 18 % | 22 % | 127.50 | 15,568 | 197.36 | 21,907 |
| DevOps | EE. UU. | 94 | 9.4 | 103.4 | 15 % | 15 % | 77.50 | 8,014 | 119.96 | 11,276 |
| Diseño UX/UI | Latinoamérica | 252 | 25.2 | 277.2 | 41 % | 71 % | 18.46 | 5,118 | 28.58 | 7,202 |
| Frontend | Latinoamérica | 329 | 32.9 | 361.9 | 53 % | 67 % | 23.08 | 8,352 | 35.72 | 11,752 |
| QA | Latinoamérica | 204 | 20.4 | 224.4 | 33 % | 35 % | 19.62 | 4,402 | 30.36 | 6,193 |
| **Total** | | **2,099** | **209.9** | **2,308.9** | | | **67.52** | **155,888** | | **219,354** |

El resto de los honorarios, 83,622 USD, es la línea de gastos generales de la propuesta (sección 9).

Quedan fuera del rango de 75 a 175 USD/h de las consultoras pequeñas (Cleveroad): Liderazgo técnico (232.88), IA / ML (197.36), Diseño UX/UI (28.58), Frontend (35.72), QA (30.36). Es así por el modelo de costos de la empresa, no por este proyecto. En la propuesta, las tarifas más bajas pueden dejar ver que ese perfil trabaja desde un país de menor costo, y las más altas invitan a negociar.

## 7. Estado de resultados del proyecto

| Concepto | USD | % del precio |
|---|---|---|
| Honorarios | 302,976 | 99.2 % |
| Gastos reembolsables, facturados a coste | 2,580 | 0.8 % |
| **Precio total** | **305,556** | **100.0 %** |
| − Costo del equipo | 155,888 | 51.0 % |
| − Plataforma de contratistas (8 × 4 meses × 49 USD, más un 10 % de imprevistos) | 1,725 | 0.6 % |
| − Gastos reembolsables | 2,580 | 0.8 % |
| **= Margen bruto** | **145,363** | **47.6 %** |
| − Gastos generales fijos (12.15 USD por hora del proyecto) | 28,058 | 9.2 % |
| − Marketing y ventas (8 % de los honorarios) | 24,238 | 7.9 % |
| **= Utilidad operativa** | **93,067** | **30.5 %** |
| − Impuesto de California para S corporation (1.5 %) | 1,396 | 0.5 % |
| **= Utilidad neta** | **91,671** | **30.0 %** |

El margen neto del 30 % es la política de la empresa para todas las estimaciones. Es más del doble de la media de las agencias pequeñas (12 %) y queda dentro del 25-40 % de las consultoras especializadas (Promethean, vía Haus Advisors). Es alcanzable sobre todo porque los contratistas solo cobran las horas trabajadas.

**Gastos reembolsables, a coste:**

| Gasto | Cantidad | Costo unitario | Importe |
|---|---|---|---|
| Viajes a las canteras de descubrimiento y del piloto: 4 viajes de 200 millas a la tarifa del IRS | 800 millas | 0.725 USD | 580 |
| API de modelos de lenguaje y embeddings durante el desarrollo y la evaluación del asistente | 1 global | 400 USD | 400 |
| Entornos de desarrollo y pruebas en la nube | 4 meses | 400 USD | 1,600 |
| **Total** | | | **2,580** |

## 8. Precio frente al mercado

El precio sale del margen del 30 %, con un tope de 150 USD/h de tarifa media: lo que cobra una consultora pequeña, que la empresa no supera.

La tarifa media del proyecto es de 131.22 USD por hora con imprevistos, un 12.5 % por debajo del tope. Ese es el espacio que hay para subir el precio en una negociación sin pasar del tope:

| Concepto | Precio con margen del 30 % | Precio al tope (150 USD/h) |
|---|---|---|
| Precio total | 305,556 | 348,915 |
| Utilidad neta | 91,671 | 130,963 |
| Margen neto | 30.0 % | 37.5 % |

## 9. Conciliación con la propuesta al cliente

Cada concepto de la propuesta lleva su costo, un 10 % de imprevistos y un recargo de rentabilidad del 44.8 % sobre el costo, el que hace que el proyecto deje un margen neto del 30.0 % sobre el precio. Es decir, costo × 1.5479. El cliente solo ve el valor final de cada concepto.

| Concepto | Costo base | Imprevistos (10 %) | Rentabilidad (44.8 %) | Valor en la propuesta |
|---|---|---|---|---|
| Gestión de proyecto: 139 h × 156.73 USD/h | 14,074 | 1,407 | 6,304 | 21,785 |
| Consultoría de RR. HH.: 110 h × 140.81 USD/h | 10,006 | 1,001 | 4,482 | 15,489 |
| Liderazgo técnico: 239 h × 232.88 USD/h | 35,958 | 3,596 | 16,104 | 55,658 |
| Backend: 485 h × 100.61 USD/h | 31,525 | 3,152 | 14,119 | 48,796 |
| Ingeniería de datos: 116 h × 150.92 USD/h | 11,310 | 1,131 | 5,066 | 17,507 |
| Ciencia de datos: 20 h × 89.47 USD/h | 1,156 | 116 | 517 | 1,789 |
| IA / ML: 111 h × 197.36 USD/h | 14,152 | 1,415 | 6,340 | 21,907 |
| DevOps: 94 h × 119.96 USD/h | 7,285 | 728 | 3,263 | 11,276 |
| Diseño UX/UI: 252 h × 28.58 USD/h | 4,652 | 465 | 2,085 | 7,202 |
| Frontend: 329 h × 35.72 USD/h | 7,592 | 759 | 3,401 | 11,752 |
| QA: 204 h × 30.36 USD/h | 4,002 | 400 | 1,791 | 6,193 |
| Gastos generales del proyecto | 54,021 | 5,402 | 24,199 | 83,622 |
| Gastos reembolsables, a coste | 2,580 | 0 | 0 | 2,580 |
| **Total** | **198,313** | **19,572** | **87,671** | **305,556** |

Los gastos generales del proyecto son la plataforma de contratistas (1,725), los gastos fijos asignados (28,058) y el marketing (24,238). Su valor en la propuesta absorbe el redondeo al dólar de las tarifas, para que todo sume exactamente el precio.

## 10. Margen de negociación

| Margen neto | Honorarios | Precio total | Descuento sobre el precio propuesto |
|---|---|---|---|
| 30.0 % (propuesta) | 302,976 | 305,556 | — |
| 25 % | 279,687 | 282,267 | 7.6 % |
| 20 % | 259,703 | 262,283 | 14.2 % |
| 10 % | 227,169 | 229,749 | 24.8 % |
| 0 % (equilibrio) | 201,816 | 204,396 | 33.1 % |

Por debajo de 204,396 USD, un descuento del 33.1 %, el proyecto pierde dinero.

## 11. Sensibilidad a las horas

El precio es cerrado: si se trabajan más horas, se pagan del margen. Los gastos fijos asignados crecen con las horas.

| Escenario | Horas | Costo del equipo | Utilidad neta | Margen neto |
|---|---|---|---|---|
| Sin usar los imprevistos | 2,099.0 | 141,716 | 108,298 | 35.4 % |
| Presupuesto, con todos los imprevistos | 2,308.9 | 155,888 | 91,671 | 30.0 % |
| Crecimiento típico (QSM): un 16 % más que las horas base | 2,434.8 | 164,391 | 81,788 | 26.8 % |
| Un 10 % más de horas que el presupuesto | 2,539.8 | 171,477 | 73,552 | 24.1 % |
| Un 20 % más de horas que el presupuesto | 2,770.7 | 187,066 | 55,433 | 18.1 % |

Si las horas superan el presupuesto en más de un 16.9 %, el margen baja del 20 %; con un 50.6 % más, la utilidad llega a cero.

El crecimiento típico es el que mide QSM en proyectos terminados: de media, el alcance crece un 15 %, el esfuerzo un 16 % y el plazo un 8 %. Los imprevistos cubren un 10 % de las horas; con ese crecimiento, el cronograma pasaría de 17 a unas 18 semanas.

## 12. Plan de facturación y cobro

| Hito | Momento | % de los honorarios | Importe | Mes en que se espera el cobro |
|---|---|---|---|---|
| 1 | A la firma del contrato | 25 % | 75,744 | 1 |
| 2 | Al terminar la etapa 1, «Descubrimiento y diseño» (semana 3) | 25 % | 75,744 | 3 |
| 3 | Al terminar la etapa 3, «Asistente, paneles y seguimiento» (semana 15) | 25 % | 75,744 | 5 |
| 4 | Al cierre del proyecto (semana 17) | 25 % | 75,744 | 6 |

El anticipo se cobra al firmar; el resto de los hitos y los gastos reembolsables, que se facturan a fin de mes, se cobran a 45 días.

## 13. Flujo de caja mensual

| Mes | Cobros | Pagos | Neto | Acumulado |
|---|---|---|---|---|
| 1 | 75,744 | 46,542 | 29,202 | 29,202 |
| 2 | 0 | 63,189 | -63,189 | -33,987 |
| 3 | 76,351 | 51,350 | 25,001 | -8,986 |
| 4 | 759 | 51,408 | -50,649 | -59,635 |
| 5 | 76,351 | 0 | 76,351 | 16,716 |
| 6 | 76,351 | 0 | 76,351 | 93,067 |
| **Caja máxima que hay que adelantar** | | | | **59,635** |

- **Pagos:** el equipo se paga según el cronograma semanal (sección 14); la plataforma, los gastos fijos, el marketing y los gastos reembolsables, por igual cada semana.
- **Impuesto:** el de California se paga una vez al año y no entra en el flujo mensual.

## 14. Línea base de seguimiento semanal

Horas planificadas de cada perfil, con imprevistos, y costo acumulado del equipo. Sirve para comparar cada semana lo real con lo previsto.

| Semana | Etapa | Gestión de proyecto | Consultoría de RR. HH. | Liderazgo técnico | Backend | Ingeniería de datos | Ciencia de datos | IA / ML | DevOps | Diseño UX/UI | Frontend | QA | Horas | Costo del equipo | Acumulado | % del costo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 8.5 | 14.7 | 27.5 | 5.7 | 0.0 | 0.0 | 0.0 | 6.1 | 28.2 | 4.8 | 9.0 | 104.5 | 7,988 | 7,988 | 5 % |
| 2 | 1 | 8.5 | 14.7 | 27.5 | 5.7 | 0.0 | 0.0 | 0.0 | 6.1 | 28.2 | 4.8 | 9.0 | 104.5 | 7,988 | 15,977 | 10 % |
| 3 | 1 | 8.5 | 14.7 | 27.5 | 5.7 | 0.0 | 0.0 | 0.0 | 6.1 | 28.2 | 4.8 | 9.0 | 104.5 | 7,988 | 23,965 | 15 % |
| 4 | 2 | 8.5 | 3.6 | 12.9 | 38.8 | 7.2 | 0.0 | 8.7 | 6.1 | 23.7 | 26.4 | 14.1 | 150.0 | 9,258 | 33,224 | 21 % |
| 5 | 2 | 8.5 | 3.6 | 12.9 | 38.8 | 7.2 | 0.0 | 8.7 | 6.1 | 23.7 | 26.4 | 14.1 | 150.0 | 9,258 | 42,482 | 27 % |
| 6 | 2 | 8.5 | 3.6 | 12.9 | 38.8 | 7.2 | 0.0 | 8.7 | 6.1 | 23.7 | 26.4 | 14.1 | 150.0 | 9,258 | 51,741 | 33 % |
| 7 | 2 | 8.5 | 3.6 | 12.9 | 38.8 | 7.2 | 0.0 | 8.7 | 6.1 | 23.7 | 26.4 | 14.1 | 150.0 | 9,258 | 60,999 | 39 % |
| 8 | 2 | 8.5 | 3.6 | 12.9 | 38.8 | 7.2 | 0.0 | 8.7 | 6.1 | 23.7 | 26.4 | 14.1 | 150.0 | 9,258 | 70,258 | 45 % |
| 9 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 79,766 | 51 % |
| 10 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 89,274 | 57 % |
| 11 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 98,782 | 63 % |
| 12 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 108,290 | 69 % |
| 13 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 117,798 | 76 % |
| 14 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 127,306 | 82 % |
| 15 | 3 | 8.5 | 3.6 | 12.9 | 39.8 | 10.2 | 2.6 | 8.7 | 6.1 | 9.4 | 27.0 | 14.1 | 142.8 | 9,508 | 136,814 | 88 % |
| 16 | 4 | 12.9 | 16.8 | 12.9 | 21.9 | 10.2 | 2.0 | 8.7 | 6.1 | 4.1 | 13.3 | 14.1 | 122.8 | 9,537 | 146,351 | 94 % |
| 17 | 4 | 12.9 | 16.8 | 12.9 | 21.9 | 10.2 | 2.0 | 8.7 | 6.1 | 4.1 | 13.3 | 14.1 | 122.8 | 9,537 | 155,888 | 100 % |

## 15. Alertas para el seguimiento

- **Reserva de imprevistos:** 209.9 horas, unos 14,172 USD de costo. Si en la semana 9 ya se ha consumido más de la mitad, hay que revisar el alcance con el cliente.
- **Horas por perfil:** avisar cuando un perfil supere sus horas base (sección 6): desde ahí consume imprevistos, y al pasar sus horas totales consume margen.
- **Costo acumulado:** si el costo real supera en más de un 5 % al de la línea base dos semanas seguidas, hay que replanificar.
- **Margen:** con un 16.9 % más de horas que el presupuesto, el margen baja del 20 %; con un 50.6 % más, el proyecto pierde dinero.
- **Cobros:** si un hito no se cobra a los 45 días, la caja que hay que adelantar crece en su importe.
- **Perfiles críticos:** Backend (99 %) llegan casi a tiempo completo en su semana más cargada: una baja o un retraso mueven el calendario.

## 16. Peso del proyecto en la empresa

| Concepto | Proyecto | Empresa en un año | % |
|---|---|---|---|
| Horas facturables | 2,308.9 | 22,098 | 10.4 % |
| Gastos generales fijos absorbidos | 28,058 | 268,534 | 10.4 % |
| Honorarios | 302,976 | 2,947,421 | 10.3 % |

**Mezcla del equipo por ubicación:**

| Ubicación | Horas totales | % de las horas | Costo | % del costo |
|---|---|---|---|---|
| Los Ángeles | 536.8 | 23.2 % | 66,043 | 42.4 % |
| EE. UU. | 908.6 | 39.4 % | 71,973 | 46.2 % |
| Latinoamérica | 863.5 | 37.4 % | 17,872 | 11.5 % |

## 17. Controles de coherencia

Las alertas están en el resumen (sección 1). Estos son los controles que pasaron y los datos informativos:

- ✅ El margen neto es del 30.0 %, el objetivo de la empresa.
- ✅ La tarifa media, 131.22 USD por hora con imprevistos, no pasa del tope de 150 USD/h que cobra una consultora pequeña.
- ✅ Nadie pasa del 100 % de dedicación en ninguna semana. La más alta es la de Backend, con un 99 %.
- ℹ️ Python movió semanas entre etapas para que Backend no pase de 40 horas por semana sin pasar del plazo: la etapa 2, «Formación, firmas y tablet sin conexión», pasa de 6 a 5 semanas, la 3, «Asistente, paneles y seguimiento», de 5 a 7 y la 4, «Piloto en dos canteras y lanzamiento», de 3 a 2. Revisa que cada etapa tenga tiempo para sus entregables.
- ✅ El cronograma cumple el plazo que pidió el cliente: 17 semanas.
- ✅ El cronograma de 17 semanas no está comprimido: con este esfuerzo, un proyecto típico dura unas 18 semanas según QSM, y por debajo de 14 (el 75 %) el calendario queda comprimido.
- ✅ La propuesta al cliente suma exactamente el precio total: 305,556 USD.
- ✅ Los cuatro hitos de pago suman exactamente los honorarios.
- ✅ Todas las tarifas al cliente cubren el costo de su perfil y sus imprevistos.
- ℹ️ La empresa adelanta hasta 59,635 USD de caja antes de cobrar los hitos que faltan.

## 18. Riesgos para la consultora

- El cliente prepara los contenidos durante el proyecto: si los videos, los cuestionarios o los manuales llegan tarde, todo el calendario de 17 semanas se mueve, y el piloto tiene poca holgura antes de la temporada.
- La calidad del asistente sobre 40 documentos heterogéneos puede no llegar a lo esperado. Hace falta un conjunto de evaluación y revisión humana; si no basta, las horas de IA/ML y de QA crecen, y el precio cerrado no las cubre.
- Hay que confirmar en el descubrimiento que MSHA acepta el certificado 5000-23 generado por la plataforma en ese formato.
- El cliente pidió precio cerrado para presentarlo al comité: los cambios de alcance que lleguen después se cobran aparte o absorbe la consultora.
- La plataforma es web y debe funcionar sin conexión en las casetas: la sincronización y los conflictos de datos son más complejos que en una app nativa y pueden alargar el piloto.
- Hay requisitos pendientes de acordar que no están estimados y que pueden cambiar el alcance si entran.
- Existen plataformas SaaS de formación MSHA y de incorporación. El desarrollo se justifica por el asistente sobre los manuales propios, el sin conexión y el certificado generado: conviene compararlo en el descubrimiento.
