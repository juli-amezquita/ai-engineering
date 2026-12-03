# Informe interno: Plataforma de incorporación y formación MSHA para canteras de áridos

> [!warning] Confidencial
> Solo para la consultora: incluye costos, márgenes y tarifas internas. Al cliente se le envía la propuesta.

- **Tipo de proyecto:** Web instalable en tablets, con funcionamiento sin conexión, asistente de IA y paneles
- **Cliente:** Productor de áridos del Valle Central de California, con unas 350 personas en nueve canteras y tres plantas de trituración y lavado, que contrata cada año a un número importante de personas, sobre todo entre marzo y junio.

## 1. Resumen

| Concepto | Valor |
|---|---|
| Duración | 17 semanas (5 etapas) |
| Horas base / imprevistos / totales | 1,824 / 182.4 / 2,006.4 |
| Equipo | 11 profesionales, 3.0 personas a tiempo completo de media |
| Precio total | 269,510 USD |
| Honorarios / gastos reembolsables | 266,288 USD / 3,222 USD |
| Tarifa media (honorarios ÷ horas totales) | 132.72 USD/h |
| Costo del equipo | 136,799 USD |
| Utilidad neta / margen neto | 80,848 USD / 30.0 % |
| Recargo de rentabilidad sobre el costo | 45.0 % |
| Caja máxima que hay que adelantar | 43,390 USD |

**Alertas:**
- ⚠️ Solo un 19.4 % del esfuerzo va a análisis y diseño (descubrimiento, diseño de la interfaz y arquitectura). Según QSM, los proyectos que le dedican al menos un 20 % terminan antes, cuestan menos y tienen menos defectos.
- ⚠️ Quedan 2 puntos por confirmar (sección 2). Lo que depende de ellos no está estimado: confírmalos con el cliente y vuelve a estimar indicando los cambios de alcance.
- ⚠️ Un requisito estimado tiene una frase dudosa en la reunión, como «podríamos» (sección 2). Revisa que de verdad se haya acordado.

## 2. Alcance

Web instalable para tablets en las casetas de las canteras, que guía la incorporación de cada persona nueva con los módulos de la Parte 46 de MSHA en inglés o español, registra la formación de cada tarea con la firma del supervisor, genera y guarda el certificado 5000-23 y avisa antes de que venza el reciclaje anual. Incluye un asistente que responde solo con los unos 40 manuales y procedimientos del cliente, cita la fuente y deriva al supervisor cuando no hay respuesta, y un panel por cantera para el gerente de EHS. Funciona sin conexión con sincronización posterior. Termina con un piloto en dos canteras, un seguimiento de la incorporación a 30, 60 y 90 días cruzado con la rotación por cantera y por supervisor, y la preparación del despliegue. El plazo es de 17 semanas. Riesgo principal: el asistente debe ser fiable en seguridad.

**Puntos por confirmar.** Quedaron sin decidir en la reunión o faltan datos para cerrarlos. Lo que depende de ellos no está estimado: confírmalos con el cliente y vuelve a estimar indicando los cambios de alcance.

- ¿En qué dos de las nueve canteras se hace el piloto? Opciones: dos canteras a elegir por el cliente; otra configuración de piloto.
- Formación en riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**De dónde salen las horas.** Python las calcula con el catálogo de componentes a partir del inventario de alcance. El modelo solo pone las de los requisitos que el catálogo no cubre, marcadas «a revisar». Plataforma: Web (también instalable en tablets y móviles).

| Partida | Origen | Horas base | Referencia |
|---|---|---:|---|
| Descubrimiento | proyecto | 120 | UpBusinessCo: 1 semana con producto, diseño y desarrollo |
| Configuración, arquitectura y lanzamiento | proyecto | 140 | Innovation Insight: 140 h en web; reparto ISBSG |
| Diseño de la interfaz | proyecto | 90 | Innovation Insight: diseño personalizado, 90 h en web |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA para la persona nueva, con videos cortos y cuestionarios, y seguimiento del avance por persona, incluido el registro de la formación de cada tarea que marca el supervisor | catálogo | 192 | Innovation Insight: 96 h en una primera versión web (115 h en móvil ÷ 1.2) |
| Varios idiomas (S): Interfaz de la app de incorporación en inglés y en español | catálogo | 24 | Innovation Insight publica su costo (900-1,000 USD), en el mismo tramo que las notificaciones, que son 24 h; las horas se deducen de ese costo |
| Documentos generados y firmas en pantalla (M): Generar automáticamente el certificado de formación 5000-23 y guardarlo, con firma del supervisor en la tablet | a revisar | 38 | Horas del modelo: el catálogo no tiene referencia |
| Modo sin conexión y sincronización (M): Registro de formación por tarea y firma del supervisor que funcionan sin conexión, con sincronización al recuperar cobertura | catálogo | 112 | Innovation Insight: 56 h en una primera versión web (67 h en móvil ÷ 1.2) |
| Notificaciones y recordatorios (S): Avisos al empleado y al supervisor antes de que venza el reciclaje anual de cada persona | catálogo | 24 | Innovation Insight: 24 h en una primera versión web (29 h en móvil ÷ 1.2) |
| Cuentas de usuario y roles (M): Roles para la persona nueva, el supervisor, el gerente de EHS y RR. HH. con permisos distintos | catálogo | 80 | Innovation Insight: 40 h en una primera versión web (48 h en móvil ÷ 1.2). Rorix da 40-80 h el inicio de sesión y 60-120 h los roles |
| Paneles y reportes (M): Panel por cantera para el gerente de EHS con quién está al día, quién tiene formación pendiente y qué vence este mes | catálogo | 96 | Innovation Insight: 48 h en una primera versión web (58 h en móvil ÷ 1.2). Rorix: 80-160 h; Brocoders: 40 h en un MVP real |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en la tablet que responde con los manuales y procedimientos de seguridad (unos 40 documentos), cita la fuente y deriva al supervisor si no hay respuesta | catálogo | 360 | Innovation Insight: 180 h en una primera versión web (su calculadora). Reparto con los puntos medios de Lumeor |
| Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados | a revisar | 23 | Horas del modelo: el catálogo no tiene referencia |
| Analítica de personas con historial (M): Cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor, con historial de altas, bajas y cambios de supervisor | a revisar | 57 | Horas del modelo: el catálogo no tiene referencia |
| Formación de usuarios y gestión del cambio (M): Acompañamiento de la formación de usuarios y del piloto en dos canteras y preparación del despliegue | a revisar | 26 | Horas del modelo: el catálogo no tiene referencia |
| Gestión, liderazgo técnico, QA y lanzamiento | transversal | 442 | Innovation Insight: 35 % de gestión, QA y lanzamiento; reparto con las estimaciones de referencia de la consultora |
| **Total, sin imprevistos** | | **1,824** | |

**Convención de tamaños.** El modelo elige el tamaño de cada componente y Python calcula sus horas, porque así la estimación varía mucho menos que cuando el modelo ponía las horas.

- **S:** primera versión, solo lo esencial. Son las horas base.
- **M:** con variantes, configuración o varios tipos de usuario. El doble de S.
- **L:** producto completo, con casos límite y pulido. El triple de S.

**Convenciones de la consultora.** Se aplican cuando la reunión no decide y no son preguntas para el cliente:

- Si la reunión no decide la tecnología, el producto es web, porque una web instalable funciona en tablets y móviles, también sin conexión. Solo es una app nativa si la reunión pide algo que únicamente da una app, como usar el hardware del dispositivo.
- Cada componente es de tamaño S, salvo que la reunión pida claramente más que una primera versión.

**Horas que puso el modelo.** Revísalas antes de enviar la propuesta:

- ⚠️ Documentos generados y firmas en pantalla (M): Generar automáticamente el certificado de formación 5000-23 y guardarlo, con firma del supervisor en la tablet: 38 h.
- ⚠️ Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados: 23 h.
- ⚠️ Analítica de personas con historial (M): Cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor, con historial de altas, bajas y cambios de supervisor: 57 h.
- ⚠️ Formación de usuarios y gestión del cambio (M): Acompañamiento de la formación de usuarios y del piloto en dos canteras y preparación del despliegue: 26 h.

**Requisitos estimados con una frase dudosa.** Revisa con la reunión que de verdad se hayan acordado:

- ⚠️ Acompañamiento de la formación de usuarios y del piloto en dos canteras y preparación del despliegue: «Podríamos empezar con un piloto en dos canteras» (podríamos).

## 3. Cronograma por etapa

| Etapa | Semanas | Duración | Propuesta del modelo | Cronograma |
|---|---|---|---|---|
| 1. Descubrimiento y diseño | 1-3 | 3 semanas | igual | `███··············` |
| 2. Construcción de la app y de la formación | 4-10 | 7 semanas | igual | `···███████·······` |
| 3. Asistente y paneles | 11-13 | 3 semanas | igual | `··········███····` |
| 4. Piloto en dos canteras | 14-15 | 2 semanas | igual | `·············██··` |
| 5. Despliegue y acompañamiento | 16-17 | 2 semanas | igual | `···············██` |

- Plazo que pidió el cliente: 17 semanas («en unos cuatro meses»).
- El cronograma cumple el plazo.

### Frente a proyectos terminados (QSM)

| Indicador | Esta estimación | Referencia |
|---|---|---|
| Duración | 17 semanas | unas 17 semanas para este esfuerzo; por debajo de 13 (75 %), comprimido |
| Análisis y diseño | 19.4 % del esfuerzo | al menos un 20 % |
| Equipo a tiempo completo | 3.0 de media; 3.6 en la semana de más carga | unas 2.7 personas para este esfuerzo |

La referencia es la mediana de QSM (proyectos terminados desde 2010, sobre todo de sistemas de negocio: 5.13 meses con 4.87 personas), ajustada a las 1,874.4 horas de esta estimación, sin las 132.0 del descubrimiento, que QSM no cuenta. Los avisos están en los controles de coherencia (sección 17).

## 4. Desglose de tareas

Horas base, sin imprevistos. Las horas de cada tarea se reparten por igual entre las semanas de sus etapas.

| Tarea | Etapas | Semanas | Horas por perfil | Horas | Cronograma |
|---|---|---|---|---|---|
| Descubrimiento | 1 | 1-3 | Consultoría de RR. HH. 40, Diseño UX/UI 40, Liderazgo técnico 40 | 120 | `███··············` |
| Configuración, arquitectura y lanzamiento | 1-2 | 1-10 | Liderazgo técnico 31, Backend 49, Frontend 41, DevOps 19 | 140 | `██████████·······` |
| Diseño de la interfaz | 1-2 | 1-10 | Diseño UX/UI 90 | 90 | `██████████·······` |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA para la persona nueva, con videos cortos y cuestionarios, y seguimiento del avance por persona, incluido el registro de la formación de cada tarea que marca el supervisor | 2-3 | 4-13 | Diseño UX/UI 38, Backend 84, Frontend 70 | 192 | `···██████████····` |
| Varios idiomas (S): Interfaz de la app de incorporación en inglés y en español | 2-3 | 4-13 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···██████████····` |
| Documentos generados y firmas en pantalla (M): Generar automáticamente el certificado de formación 5000-23 y guardarlo, con firma del supervisor en la tablet | 2-3 | 4-13 | Gestión de proyecto 2, Backend 16, Frontend 12, Diseño UX/UI 4, QA 4 | 38 | `···██████████····` |
| Modo sin conexión y sincronización (M): Registro de formación por tarea y firma del supervisor que funcionan sin conexión, con sincronización al recuperar cobertura | 2-3 | 4-13 | Diseño UX/UI 22, Backend 49, Frontend 41 | 112 | `···██████████····` |
| Notificaciones y recordatorios (S): Avisos al empleado y al supervisor antes de que venza el reciclaje anual de cada persona | 3 | 11-13 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `··········███····` |
| Cuentas de usuario y roles (M): Roles para la persona nueva, el supervisor, el gerente de EHS y RR. HH. con permisos distintos | 2 | 4-10 | Diseño UX/UI 16, Backend 35, Frontend 29 | 80 | `···███████·······` |
| Paneles y reportes (M): Panel por cantera para el gerente de EHS con quién está al día, quién tiene formación pendiente y qué vence este mes | 3 | 11-13 | Diseño UX/UI 19, Backend 42, Frontend 35 | 96 | `··········███····` |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en la tablet que responde con los manuales y procedimientos de seguridad (unos 40 documentos), cita la fuente y deriva al supervisor si no hay respuesta | 1-3 | 1-13 | Consultoría de RR. HH. 46, Ingeniería de datos 92, IA / ML 111, QA 65, Backend 25, Frontend 21 | 360 | `█████████████····` |
| Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados | 4-5 | 14-17 | Gestión de proyecto 1, Consultoría de RR. HH. 3, Backend 8, Frontend 6, Diseño UX/UI 3, QA 2 | 23 | `·············████` |
| Analítica de personas con historial (M): Cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor, con historial de altas, bajas y cambios de supervisor | 4-5 | 14-17 | Gestión de proyecto 3, Consultoría de RR. HH. 4, Ingeniería de datos 24, Ciencia de datos 8, Backend 8, Frontend 6, QA 4 | 57 | `·············████` |
| Formación de usuarios y gestión del cambio (M): Acompañamiento de la formación de usuarios y del piloto en dos canteras y preparación del despliegue | 4-5 | 14-17 | Gestión de proyecto 6, Consultoría de RR. HH. 20 | 26 | `·············████` |
| Gestión, liderazgo técnico, QA y lanzamiento | 1-5 | 1-17 | Gestión de proyecto 113, Liderazgo técnico 145, QA 120, DevOps 64 | 442 | `█████████████████` |
| **Total, sin imprevistos** | | | | **1,824** | |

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
| Gestión de proyecto | Los Ángeles | 125 | 12.5 | 137.5 | 20 % | 25 % | 101.25 | 13,923 | 156.97 | 19,621 |
| Consultoría de RR. HH. | Los Ángeles | 113 | 11.3 | 124.3 | 18 % | 46 % | 90.97 | 11,307 | 141.02 | 15,935 |
| Liderazgo técnico | Los Ángeles | 216 | 21.6 | 237.6 | 35 % | 69 % | 150.45 | 35,748 | 233.24 | 50,380 |
| Backend | EE. UU. | 336 | 33.6 | 369.6 | 54 % | 97 % | 65.00 | 24,024 | 100.77 | 33,859 |
| Ingeniería de datos | EE. UU. | 116 | 11.6 | 127.6 | 19 % | 19 % | 97.50 | 12,441 | 151.15 | 17,533 |
| Ciencia de datos | EE. UU. | 8 | 0.8 | 8.8 | 1 % | 6 % | 57.80 | 509 | 89.60 | 717 |
| IA / ML | EE. UU. | 111 | 11.1 | 122.1 | 18 % | 23 % | 127.50 | 15,568 | 197.65 | 21,939 |
| DevOps | EE. UU. | 83 | 8.3 | 91.3 | 13 % | 16 % | 77.50 | 7,076 | 120.14 | 9,972 |
| Diseño UX/UI | Latinoamérica | 242 | 24.2 | 266.2 | 39 % | 61 % | 18.46 | 4,914 | 28.62 | 6,926 |
| Frontend | Latinoamérica | 279 | 27.9 | 306.9 | 45 % | 81 % | 23.08 | 7,082 | 35.77 | 9,980 |
| QA | Latinoamérica | 195 | 19.5 | 214.5 | 32 % | 34 % | 19.62 | 4,207 | 30.41 | 5,930 |
| **Total** | | **1,824** | **182.4** | **2,006.4** | | | **68.18** | **136,799** | | **192,792** |

El resto de los honorarios, 73,496 USD, es la línea de gastos generales de la propuesta (sección 9).

Quedan fuera del rango de 75 a 175 USD/h de las consultoras pequeñas (Cleveroad): Liderazgo técnico (233.24), IA / ML (197.65), Diseño UX/UI (28.62), Frontend (35.77), QA (30.41). Es así por el modelo de costos de la empresa, no por este proyecto. En la propuesta, las tarifas más bajas pueden dejar ver que ese perfil trabaja desde un país de menor costo, y las más altas invitan a negociar.

## 7. Estado de resultados del proyecto

| Concepto | USD | % del precio |
|---|---|---|
| Honorarios | 266,288 | 98.8 % |
| Gastos reembolsables, facturados a coste | 3,222 | 1.2 % |
| **Precio total** | **269,510** | **100.0 %** |
| − Costo del equipo | 136,799 | 50.8 % |
| − Plataforma de contratistas (8 × 4 meses × 49 USD, más un 10 % de imprevistos) | 1,725 | 0.6 % |
| − Gastos reembolsables | 3,222 | 1.2 % |
| **= Margen bruto** | **127,764** | **47.4 %** |
| − Gastos generales fijos (12.15 USD por hora del proyecto) | 24,382 | 9.0 % |
| − Marketing y ventas (8 % de los honorarios) | 21,303 | 7.9 % |
| **= Utilidad operativa** | **82,079** | **30.5 %** |
| − Impuesto de California para S corporation (1.5 %) | 1,231 | 0.5 % |
| **= Utilidad neta** | **80,848** | **30.0 %** |

El margen neto del 30 % es la política de la empresa para todas las estimaciones. Es más del doble de la media de las agencias pequeñas (12 %) y queda dentro del 25-40 % de las consultoras especializadas (Promethean, vía Haus Advisors). Es alcanzable sobre todo porque los contratistas solo cobran las horas trabajadas.

**Gastos reembolsables, a coste:**

| Gasto | Cantidad | Costo unitario | Importe |
|---|---|---|---|
| Viajes a las canteras y plantas para el descubrimiento y el piloto: 3 viajes de 240 millas a la tarifa del IRS | 720 millas | 0.725 USD | 522 |
| API de modelos de lenguaje y embeddings durante el desarrollo y la evaluación del asistente | 1 global | 400 USD | 400 |
| Entornos de desarrollo y pruebas en la nube | 4 meses | 400 USD | 1,600 |
| Tablets resistentes de prueba para el piloto | 2 dispositivos | 350 USD | 700 |
| **Total** | | | **3,222** |

## 8. Precio frente al mercado

El precio sale del margen del 30 %, con un tope de 150 USD/h de tarifa media: lo que cobra una consultora pequeña, que la empresa no supera.

La tarifa media del proyecto es de 132.72 USD por hora con imprevistos, un 11.5 % por debajo del tope. Ese es el espacio que hay para subir el precio en una negociación sin pasar del tope:

| Concepto | Precio con margen del 30 % | Precio al tope (150 USD/h) |
|---|---|---|
| Precio total | 269,510 | 304,182 |
| Utilidad neta | 80,848 | 112,267 |
| Margen neto | 30.0 % | 36.9 % |

## 9. Conciliación con la propuesta al cliente

Cada concepto de la propuesta lleva su costo, un 10 % de imprevistos y un recargo de rentabilidad del 45.0 % sobre el costo, el que hace que el proyecto deje un margen neto del 30.0 % sobre el precio. Es decir, costo × 1.5502. El cliente solo ve el valor final de cada concepto.

| Concepto | Costo base | Imprevistos (10 %) | Rentabilidad (45.0 %) | Valor en la propuesta |
|---|---|---|---|---|
| Gestión de proyecto: 125 h × 156.97 USD/h | 12,657 | 1,266 | 5,698 | 19,621 |
| Consultoría de RR. HH.: 113 h × 141.02 USD/h | 10,279 | 1,028 | 4,628 | 15,935 |
| Liderazgo técnico: 216 h × 233.24 USD/h | 32,498 | 3,250 | 14,632 | 50,380 |
| Backend: 336 h × 100.77 USD/h | 21,840 | 2,184 | 9,835 | 33,859 |
| Ingeniería de datos: 116 h × 151.15 USD/h | 11,310 | 1,131 | 5,092 | 17,533 |
| Ciencia de datos: 8 h × 89.60 USD/h | 462 | 46 | 209 | 717 |
| IA / ML: 111 h × 197.65 USD/h | 14,152 | 1,415 | 6,372 | 21,939 |
| DevOps: 83 h × 120.14 USD/h | 6,432 | 643 | 2,897 | 9,972 |
| Diseño UX/UI: 242 h × 28.62 USD/h | 4,468 | 447 | 2,011 | 6,926 |
| Frontend: 279 h × 35.77 USD/h | 6,438 | 644 | 2,898 | 9,980 |
| QA: 195 h × 30.41 USD/h | 3,825 | 382 | 1,723 | 5,930 |
| Gastos generales del proyecto | 47,410 | 4,741 | 21,345 | 73,496 |
| Gastos reembolsables, a coste | 3,222 | 0 | 0 | 3,222 |
| **Total** | **174,993** | **17,177** | **77,340** | **269,510** |

Los gastos generales del proyecto son la plataforma de contratistas (1,725), los gastos fijos asignados (24,382) y el marketing (21,303). Su valor en la propuesta absorbe el redondeo al dólar de las tarifas, para que todo sume exactamente el precio.

## 10. Margen de negociación

| Margen neto | Honorarios | Precio total | Descuento sobre el precio propuesto |
|---|---|---|---|
| 30.0 % (propuesta) | 266,288 | 269,510 | — |
| 25 % | 245,760 | 248,982 | 7.6 % |
| 20 % | 228,132 | 231,354 | 14.2 % |
| 10 % | 199,435 | 202,657 | 24.8 % |
| 0 % (equilibrio) | 177,072 | 180,294 | 33.1 % |

Por debajo de 180,294 USD, un descuento del 33.1 %, el proyecto pierde dinero.

## 11. Sensibilidad a las horas

El precio es cerrado: si se trabajan más horas, se pagan del margen. Los gastos fijos asignados crecen con las horas.

| Escenario | Horas | Costo del equipo | Utilidad neta | Margen neto |
|---|---|---|---|---|
| Sin usar los imprevistos | 1,824.0 | 124,363 | 95,436 | 35.4 % |
| Presupuesto, con todos los imprevistos | 2,006.4 | 136,799 | 80,848 | 30.0 % |
| Crecimiento típico (QSM): un 16 % más que las horas base | 2,115.8 | 144,261 | 72,188 | 26.8 % |
| Un 10 % más de horas que el presupuesto | 2,207.0 | 150,479 | 64,972 | 24.1 % |
| Un 20 % más de horas que el presupuesto | 2,407.7 | 164,159 | 49,095 | 18.2 % |

Si las horas superan el presupuesto en más de un 17.0 %, el margen baja del 20 %; con un 50.9 % más, la utilidad llega a cero.

El crecimiento típico es el que mide QSM en proyectos terminados: de media, el alcance crece un 15 %, el esfuerzo un 16 % y el plazo un 8 %. Los imprevistos cubren un 10 % de las horas; con ese crecimiento, el cronograma pasaría de 17 a unas 18 semanas.

## 12. Plan de facturación y cobro

| Hito | Momento | % de los honorarios | Importe | Mes en que se espera el cobro |
|---|---|---|---|---|
| 1 | A la firma del contrato | 25 % | 66,572 | 1 |
| 2 | Al terminar la etapa 1, «Descubrimiento y diseño» (semana 3) | 25 % | 66,572 | 3 |
| 3 | Al terminar la etapa 2, «Construcción de la app y de la formación» (semana 10) | 25 % | 66,572 | 4 |
| 4 | Al cierre del proyecto (semana 17) | 25 % | 66,572 | 6 |

El anticipo se cobra al firmar; el resto de los hitos y los gastos reembolsables, que se facturan a fin de mes, se cobran a 45 días.

## 13. Flujo de caja mensual

| Mes | Cobros | Pagos | Neto | Acumulado |
|---|---|---|---|---|
| 1 | 66,572 | 51,638 | 14,934 | 14,934 |
| 2 | 0 | 58,324 | -58,324 | -43,390 |
| 3 | 67,330 | 46,518 | 20,812 | -22,578 |
| 4 | 67,520 | 30,951 | 36,569 | 13,991 |
| 5 | 758 | 0 | 758 | 14,749 |
| 6 | 67,330 | 0 | 67,330 | 82,079 |
| **Caja máxima que hay que adelantar** | | | | **43,390** |

- **Pagos:** el equipo se paga según el cronograma semanal (sección 14); la plataforma, los gastos fijos, el marketing y los gastos reembolsables, por igual cada semana.
- **Impuesto:** el de California se paga una vez al año y no entra en el flujo mensual.

## 14. Línea base de seguimiento semanal

Horas planificadas de cada perfil, con imprevistos, y costo acumulado del equipo. Sirve para comparar cada semana lo real con lo previsto.

| Semana | Etapa | Gestión de proyecto | Consultoría de RR. HH. | Liderazgo técnico | Backend | Ingeniería de datos | Ciencia de datos | IA / ML | DevOps | Diseño UX/UI | Frontend | QA | Horas | Costo del equipo | Acumulado | % del costo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 7.3 | 18.6 | 27.5 | 7.5 | 7.8 | 0.0 | 9.4 | 6.2 | 24.6 | 6.3 | 13.3 | 128.4 | 10,346 | 10,346 | 8 % |
| 2 | 1 | 7.3 | 18.6 | 27.5 | 7.5 | 7.8 | 0.0 | 9.4 | 6.2 | 24.6 | 6.3 | 13.3 | 128.4 | 10,346 | 20,692 | 15 % |
| 3 | 1 | 7.3 | 18.6 | 27.5 | 7.5 | 7.8 | 0.0 | 9.4 | 6.2 | 24.6 | 6.3 | 13.3 | 128.4 | 10,346 | 31,038 | 23 % |
| 4 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 39,725 | 29 % |
| 5 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 48,411 | 35 % |
| 6 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 57,097 | 42 % |
| 7 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 65,784 | 48 % |
| 8 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 74,470 | 54 % |
| 9 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 83,157 | 61 % |
| 10 | 2 | 7.5 | 3.9 | 12.8 | 30.5 | 7.8 | 0.0 | 9.4 | 6.2 | 20.0 | 25.4 | 13.7 | 137.2 | 8,686 | 91,843 | 67 % |
| 11 | 3 | 7.5 | 3.9 | 9.4 | 38.7 | 7.8 | 0.0 | 9.4 | 4.1 | 16.4 | 32.4 | 13.7 | 143.3 | 8,639 | 100,482 | 73 % |
| 12 | 3 | 7.5 | 3.9 | 9.4 | 38.7 | 7.8 | 0.0 | 9.4 | 4.1 | 16.4 | 32.4 | 13.7 | 143.3 | 8,639 | 109,122 | 80 % |
| 13 | 3 | 7.5 | 3.9 | 9.4 | 38.7 | 7.8 | 0.0 | 9.4 | 4.1 | 16.4 | 32.4 | 13.7 | 143.3 | 8,639 | 117,761 | 86 % |
| 14 | 4 | 10.1 | 7.4 | 9.4 | 4.4 | 6.6 | 2.2 | 0.0 | 4.1 | 0.8 | 3.3 | 9.4 | 57.8 | 4,760 | 122,520 | 90 % |
| 15 | 4 | 10.1 | 7.4 | 9.4 | 4.4 | 6.6 | 2.2 | 0.0 | 4.1 | 0.8 | 3.3 | 9.4 | 57.8 | 4,760 | 127,280 | 93 % |
| 16 | 5 | 10.1 | 7.4 | 9.4 | 4.4 | 6.6 | 2.2 | 0.0 | 4.1 | 0.8 | 3.3 | 9.4 | 57.8 | 4,760 | 132,039 | 97 % |
| 17 | 5 | 10.1 | 7.4 | 9.4 | 4.4 | 6.6 | 2.2 | 0.0 | 4.1 | 0.8 | 3.3 | 9.4 | 57.8 | 4,760 | 136,799 | 100 % |

## 15. Alertas para el seguimiento

- **Reserva de imprevistos:** 182.4 horas, unos 12,436 USD de costo. Si en la semana 9 ya se ha consumido más de la mitad, hay que revisar el alcance con el cliente.
- **Horas por perfil:** avisar cuando un perfil supere sus horas base (sección 6): desde ahí consume imprevistos, y al pasar sus horas totales consume margen.
- **Costo acumulado:** si el costo real supera en más de un 5 % al de la línea base dos semanas seguidas, hay que replanificar.
- **Margen:** con un 17.0 % más de horas que el presupuesto, el margen baja del 20 %; con un 50.9 % más, el proyecto pierde dinero.
- **Cobros:** si un hito no se cobra a los 45 días, la caja que hay que adelantar crece en su importe.
- **Perfiles críticos:** Backend (97 %) llegan casi a tiempo completo en su semana más cargada: una baja o un retraso mueven el calendario.

## 16. Peso del proyecto en la empresa

| Concepto | Proyecto | Empresa en un año | % |
|---|---|---|---|
| Horas facturables | 2,006.4 | 22,098 | 9.1 % |
| Gastos generales fijos absorbidos | 24,382 | 268,534 | 9.1 % |
| Honorarios | 266,288 | 2,947,421 | 9.0 % |

**Mezcla del equipo por ubicación:**

| Ubicación | Horas totales | % de las horas | Costo | % del costo |
|---|---|---|---|---|
| Los Ángeles | 499.4 | 24.9 % | 60,978 | 44.6 % |
| EE. UU. | 719.4 | 35.9 % | 59,618 | 43.6 % |
| Latinoamérica | 787.6 | 39.3 % | 16,203 | 11.8 % |

## 17. Controles de coherencia

Las alertas están en el resumen (sección 1). Estos son los controles que pasaron y los datos informativos:

- ✅ El margen neto es del 30.0 %, el objetivo de la empresa.
- ✅ La tarifa media, 132.72 USD por hora con imprevistos, no pasa del tope de 150 USD/h que cobra una consultora pequeña.
- ✅ Nadie pasa del 100 % de dedicación en ninguna semana. La más alta es la de Backend, con un 97 %.
- ✅ El cronograma cumple el plazo que pidió el cliente: 17 semanas.
- ✅ El cronograma de 17 semanas no está comprimido: con este esfuerzo, un proyecto típico dura unas 17 semanas según QSM, y por debajo de 13 (el 75 %) el calendario queda comprimido.
- ✅ La propuesta al cliente suma exactamente el precio total: 269,510 USD.
- ✅ Los cuatro hitos de pago suman exactamente los honorarios.
- ✅ Todas las tarifas al cliente cubren el costo de su perfil y sus imprevistos.
- ℹ️ La empresa adelanta hasta 43,390 USD de caja antes de cobrar los hitos que faltan.

## 18. Riesgos para la consultora

- El asistente de seguridad puede dar respuestas erróneas o incompletas si los manuales están desactualizados, se contradicen o no cubren la pregunta. Hay que acordar con el cliente quién revisa los 40 documentos antes de la evaluación, y el cliente debe entender que la respuesta es de apoyo y no sustituye al supervisor.
- La evaluación del asistente exige un conjunto de preguntas revisado por el gerente de EHS. Si esa revisión se retrasa, el asistente llega tarde al piloto.
- El plazo de 17 semanas tiene poco margen: el trabajo de gestión, liderazgo técnico, QA y lanzamiento se reparte en todas las etapas y consume horas de todo el equipo.
- La sincronización sin conexión puede generar conflictos de registro si un supervisor y la persona nueva editan el mismo dato. Hay que definir la regla de prioridad en el descubrimiento.
- Los módulos de la Parte 46 en dos idiomas duplican el trabajo de revisión de contenido, y el cliente debe validar ambas versiones antes de publicarlas.
- Los cambios de MSHA en la Parte 46 pueden obligar a rehacer módulos y cuestionarios después del lanzamiento, fuera de este presupuesto.
- Existen plataformas SaaS de incorporación y formación para la minería. El desarrollo se justifica por el registro MSHA integrado, el funcionamiento sin conexión y el asistente sobre los manuales propios: conviene compararlo en el descubrimiento.
