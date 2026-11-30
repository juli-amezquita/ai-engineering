# Informe interno: Plataforma de incorporación y formación en seguridad para canteras

> [!warning] Confidencial
> Solo para la consultora: incluye costos, márgenes y tarifas internas. Al cliente se le envía la propuesta.

- **Tipo de proyecto:** Web instalable para tablet con sin conexión: incorporación, formación MSHA Parte 46, asistente de RR. HH. y seguridad, encuestas de seguimiento y analítica de personas
- **Cliente:** Productor de áridos del Valle Central de California, con unas 350 personas en nueve canteras y tres plantas de trituración y lavado, que contrata cada año unas 120 personas, sobre todo entre marzo y junio.

## 1. Resumen

| Concepto | Valor |
|---|---|
| Duración | 17 semanas (4 etapas) |
| Horas base / imprevistos / totales | 1,856 / 185.6 / 2,041.6 |
| Equipo | 11 profesionales, 3.0 personas a tiempo completo de media |
| Precio total | 276,224 USD |
| Honorarios / gastos reembolsables | 271,676 USD / 4,548 USD |
| Tarifa media (honorarios ÷ horas totales) | 133.07 USD/h |
| Costo del equipo | 139,274 USD |
| Utilidad neta / margen neto | 82,871 USD / 30.0 % |
| Recargo de rentabilidad sobre el costo | 45.3 % |
| Caja máxima que hay que adelantar | 53,846 USD |

**Alertas:**
- ⚠️ Solo un 18.6 % del esfuerzo va a análisis y diseño (descubrimiento, diseño de la interfaz y arquitectura). Según QSM, los proyectos que le dedican al menos un 20 % terminan antes, cuestan menos y tienen menos defectos.
- ⚠️ La reunión dejó 2 puntos de alcance sin decidir, que no están estimados (sección 2). Decide qué entra y vuelve a estimar indicando los cambios de alcance.

## 2. Alcance

Web instalable en tablets de las casetas, con funcionamiento sin conexión, que lleva a cada persona nueva por los módulos de formación de la Parte 46 de MSHA en inglés o español, registra en pantalla la formación de cada tarea con firma del supervisor, genera y guarda el certificado 5000-23 y avisa del reciclaje anual. Incluye un panel por cantera para inspecciones, un asistente con IA que responde solo con los manuales de seguridad citando la fuente y derivando al supervisor, encuestas a 30, 60 y 90 días cruzadas con la rotación, y lectura de empleados desde el HRIS. El alcance inicial es un piloto en dos canteras, con la integración de lectura del HRIS por API estándar. Riesgo principal: el plazo de 17 semanas es ajustado para el asistente de IA y la validación de los manuales, y el cliente pide precio cerrado.

**Puntos que la reunión dejó sin decidir.** No están estimados ni incluidos en la propuesta: decídelos y vuelve a estimar indicando los cambios de alcance.

- Piloto en dos canteras antes del despliegue completo: depende de algo que la reunión no decidió.
- Formación en riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**De dónde salen las horas.** Python las calcula con el catálogo de componentes a partir del inventario de alcance. El modelo solo pone las de los requisitos que el catálogo no cubre, marcadas «a revisar». Plataforma: Web (también instalable en tablets y móviles).

| Partida | Origen | Horas base | Referencia |
|---|---|---:|---|
| Descubrimiento | proyecto | 120 | UpBusinessCo: 1 semana con producto, diseño y desarrollo |
| Configuración, arquitectura y lanzamiento | proyecto | 140 | Innovation Insight: 140 h en web; reparto ISBSG |
| Diseño de la interfaz | proyecto | 90 | Innovation Insight: diseño personalizado, 90 h en web |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA para personas nuevas (24 horas, con videos cortos y cuestionarios) con seguimiento del avance de cada persona | catálogo | 192 | Innovation Insight: 96 h en una primera versión web (115 h en móvil ÷ 1.2) |
| Varios idiomas (S): Interfaz y contenidos en inglés y en español | catálogo | 24 | Innovation Insight publica su costo (900-1,000 USD), en el mismo tramo que las notificaciones, que son 24 h; las horas se deducen de ese costo |
| Modo sin conexión y sincronización (M): Uso sin conexión en canteras con cobertura muy mala y sincronización de formación y firmas al recuperar la red | catálogo | 112 | Innovation Insight: 56 h en una primera versión web (67 h en móvil ÷ 1.2) |
| A medida (M): Registro en tablet de la formación de cada tarea, marcado por el supervisor antes de que la persona haga la tarea, y firma del supervisor en el mismo momento | a revisar | 50 | Horas del modelo: el catálogo no tiene referencia |
| Documentos generados y firmas en pantalla (S): Generación automática del certificado 5000-23 al completar la formación, guardado y firmado en pantalla | a revisar | 38 | Horas del modelo: el catálogo no tiene referencia |
| Notificaciones y recordatorios (S): Avisos antes de que venza el reciclaje anual de cada persona | catálogo | 24 | Innovation Insight: 24 h en una primera versión web (29 h en móvil ÷ 1.2) |
| Paneles y reportes (M): Panel por cantera con quién está al día, quién tiene formación pendiente y qué vence este mes, para mostrar en inspecciones | catálogo | 96 | Innovation Insight: 48 h en una primera versión web (58 h en móvil ÷ 1.2). Rorix: 80-160 h; Brocoders: 40 h en un MVP real |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en tablet que responde solo con los aproximadamente 40 manuales de seguridad y procedimientos, citando la fuente y derivando al supervisor cuando no hay respuesta | catálogo | 360 | Innovation Insight: 180 h en una primera versión web (su calculadora). Reparto con los puntos medios de Lumeor |
| Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación, con resultados agregados | a revisar | 24 | Horas del modelo: el catálogo no tiene referencia |
| Analítica de personas con historial (M): Cruce de los resultados de seguimiento con la rotación por cantera y por supervisor, con historial de altas y bajas | a revisar | 56 | Horas del modelo: el catálogo no tiene referencia |
| Integración con un sistema de RR. HH. o nómina (S): Conexión de lectura con el HRIS de la empresa para los datos de empleados | catálogo | 80 | S: 2 semanas de un ingeniero (Truto, 2-4 semanas); M: 4.5 semanas (Kombo, 4-5 semanas); L: 8 semanas (Integrate.io, 4-8 semanas). Semanas de 40 h |
| Gestión, liderazgo técnico, QA y lanzamiento | transversal | 450 | Innovation Insight: 35 % de gestión, QA y lanzamiento; reparto con las estimaciones de referencia de la consultora |
| **Total, sin imprevistos** | | **1,856** | |

**Convención de tamaños.** El modelo elige el tamaño de cada componente y Python calcula sus horas, porque así la estimación varía mucho menos que cuando el modelo ponía las horas.

- **S:** primera versión, solo lo esencial. Son las horas base.
- **M:** con variantes, configuración o varios tipos de usuario. El doble de S.
- **L:** producto completo, con casos límite y pulido. El triple de S.

**Horas que puso el modelo.** Revísalas antes de enviar la propuesta:

- ⚠️ A medida (M): Registro en tablet de la formación de cada tarea, marcado por el supervisor antes de que la persona haga la tarea, y firma del supervisor en el mismo momento: 50 h.
- ⚠️ Documentos generados y firmas en pantalla (S): Generación automática del certificado 5000-23 al completar la formación, guardado y firmado en pantalla: 38 h.
- ⚠️ Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación, con resultados agregados: 24 h.
- ⚠️ Analítica de personas con historial (M): Cruce de los resultados de seguimiento con la rotación por cantera y por supervisor, con historial de altas y bajas: 56 h.

**Decisiones abiertas, estimadas con un supuesto:**

- Qué datos y de qué sistema se leen del HRIS Se asume: Lectura de empleados por API estándar. Opciones: Lectura de empleados por API estándar; Lectura y escritura de datos de nómina.
- Alcance inicial del despliegue Se asume: Piloto en dos canteras. Opciones: Piloto en dos canteras; Despliegue en las nueve canteras.

## 3. Cronograma por etapa

| Etapa | Semanas | Duración | Propuesta del modelo | Cronograma |
|---|---|---|---|---|
| 1. Descubrimiento y diseño | 1-3 | 3 semanas | igual | `███··············` |
| 2. Construcción | 4-12 | 9 semanas | 8 semanas | `···█████████·····` |
| 3. Piloto en dos canteras | 13-14 | 2 semanas | 3 semanas | `············██···` |
| 4. Despliegue y acompañamiento | 15-17 | 3 semanas | igual | `··············███` |

- Plazo que pidió el cliente: 17 semanas («en unos cuatro meses»).
- Python movió semanas entre etapas para que Backend no pase de 40 horas por semana sin pasar del plazo: la etapa 2, «Construcción», pasa de 8 a 9 semanas y la 3, «Piloto en dos canteras», de 3 a 2.
- El cronograma cumple el plazo.

### Frente a proyectos terminados (QSM)

| Indicador | Esta estimación | Referencia |
|---|---|---|
| Duración | 17 semanas | unas 17 semanas para este esfuerzo; por debajo de 13 (75 %), comprimido |
| Análisis y diseño | 18.6 % del esfuerzo | al menos un 20 % |
| Equipo a tiempo completo | 3.0 de media; 3.6 en la semana de más carga | unas 2.7 personas para este esfuerzo |

La referencia es la mediana de QSM (proyectos terminados desde 2010, sobre todo de sistemas de negocio: 5.13 meses con 4.87 personas), ajustada a las 1,909.6 horas de esta estimación, sin las 132.0 del descubrimiento, que QSM no cuenta. Los avisos están en los controles de coherencia (sección 17).

## 4. Desglose de tareas

Horas base, sin imprevistos. Las horas de cada tarea se reparten por igual entre las semanas de sus etapas.

| Tarea | Etapas | Semanas | Horas por perfil | Horas | Cronograma |
|---|---|---|---|---|---|
| Descubrimiento | 1 | 1-3 | Consultoría de RR. HH. 40, Diseño UX/UI 40, Liderazgo técnico 40 | 120 | `███··············` |
| Configuración, arquitectura y lanzamiento | 1-4 | 1-17 | Liderazgo técnico 31, Backend 49, Frontend 41, DevOps 19 | 140 | `█████████████████` |
| Diseño de la interfaz | 1-2 | 1-12 | Diseño UX/UI 90 | 90 | `████████████·····` |
| Lecciones, cuestionarios y progreso (M): Módulos de formación de la Parte 46 de MSHA para personas nuevas (24 horas, con videos cortos y cuestionarios) con seguimiento del avance de cada persona | 2-3 | 4-14 | Diseño UX/UI 38, Backend 84, Frontend 70 | 192 | `···███████████···` |
| Varios idiomas (S): Interfaz y contenidos en inglés y en español | 2 | 4-12 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···█████████·····` |
| Modo sin conexión y sincronización (M): Uso sin conexión en canteras con cobertura muy mala y sincronización de formación y firmas al recuperar la red | 2-3 | 4-14 | Diseño UX/UI 22, Backend 49, Frontend 41 | 112 | `···███████████···` |
| A medida (M): Registro en tablet de la formación de cada tarea, marcado por el supervisor antes de que la persona haga la tarea, y firma del supervisor en el mismo momento | 2-3 | 4-14 | Backend 20, Frontend 16, Diseño UX/UI 8, QA 6 | 50 | `···███████████···` |
| Documentos generados y firmas en pantalla (S): Generación automática del certificado 5000-23 al completar la formación, guardado y firmado en pantalla | 2-3 | 4-14 | Backend 16, Frontend 12, Diseño UX/UI 4, QA 6 | 38 | `···███████████···` |
| Notificaciones y recordatorios (S): Avisos antes de que venza el reciclaje anual de cada persona | 2 | 4-12 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···█████████·····` |
| Paneles y reportes (M): Panel por cantera con quién está al día, quién tiene formación pendiente y qué vence este mes, para mostrar en inspecciones | 2-3 | 4-14 | Diseño UX/UI 19, Backend 42, Frontend 35 | 96 | `···███████████···` |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en tablet que responde solo con los aproximadamente 40 manuales de seguridad y procedimientos, citando la fuente y derivando al supervisor cuando no hay respuesta | 1-3 | 1-14 | Consultoría de RR. HH. 46, Ingeniería de datos 92, IA / ML 111, QA 65, Backend 25, Frontend 21 | 360 | `██████████████···` |
| Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación, con resultados agregados | 2-4 | 4-17 | Backend 6, Frontend 8, Diseño UX/UI 4, Ciencia de datos 6 | 24 | `···██████████████` |
| Analítica de personas con historial (M): Cruce de los resultados de seguimiento con la rotación por cantera y por supervisor, con historial de altas y bajas | 2-4 | 4-17 | Ingeniería de datos 24, Ciencia de datos 16, Backend 8, Consultoría de RR. HH. 8 | 56 | `···██████████████` |
| Integración con un sistema de RR. HH. o nómina (S): Conexión de lectura con el HRIS de la empresa para los datos de empleados | 2 | 4-12 | Backend 80 | 80 | `···█████████·····` |
| Gestión, liderazgo técnico, QA y lanzamiento | 1-4 | 1-17 | Gestión de proyecto 115, Liderazgo técnico 148, QA 122, DevOps 65 | 450 | `█████████████████` |
| **Total, sin imprevistos** | | | | **1,856** | |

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
| Gestión de proyecto | Los Ángeles | 115 | 11.5 | 126.5 | 19 % | 19 % | 101.25 | 12,809 | 157.30 | 18,090 |
| Consultoría de RR. HH. | Los Ángeles | 94 | 9.4 | 103.4 | 15 % | 46 % | 90.97 | 9,406 | 141.32 | 13,284 |
| Liderazgo técnico | Los Ángeles | 219 | 21.9 | 240.9 | 35 % | 66 % | 150.45 | 36,244 | 233.73 | 51,187 |
| Backend | EE. UU. | 399 | 39.9 | 438.9 | 65 % | 99 % | 65.00 | 28,529 | 100.98 | 40,291 |
| Ingeniería de datos | EE. UU. | 116 | 11.6 | 127.6 | 19 % | 23 % | 97.50 | 12,441 | 151.47 | 17,571 |
| Ciencia de datos | EE. UU. | 22 | 2.2 | 24.2 | 4 % | 4 % | 57.80 | 1,399 | 89.79 | 1,975 |
| IA / ML | EE. UU. | 111 | 11.1 | 122.1 | 18 % | 22 % | 127.50 | 15,568 | 198.07 | 21,986 |
| DevOps | EE. UU. | 84 | 8.4 | 92.4 | 14 % | 14 % | 77.50 | 7,161 | 120.40 | 10,114 |
| Diseño UX/UI | Latinoamérica | 235 | 23.5 | 258.5 | 38 % | 57 % | 18.46 | 4,772 | 28.68 | 6,740 |
| Frontend | Latinoamérica | 262 | 26.2 | 288.2 | 42 % | 61 % | 23.08 | 6,651 | 35.85 | 9,393 |
| QA | Latinoamérica | 199 | 19.9 | 218.9 | 32 % | 36 % | 19.62 | 4,294 | 30.47 | 6,064 |
| **Total** | | **1,856** | **185.6** | **2,041.6** | | | **68.22** | **139,274** | | **196,695** |

El resto de los honorarios, 74,981 USD, es la línea de gastos generales de la propuesta (sección 9).

Quedan fuera del rango de 75 a 175 USD/h de las consultoras pequeñas (Cleveroad): Liderazgo técnico (233.73), IA / ML (198.07), Diseño UX/UI (28.68), Frontend (35.85), QA (30.47). Es así por el modelo de costos de la empresa, no por este proyecto. En la propuesta, las tarifas más bajas pueden dejar ver que ese perfil trabaja desde un país de menor costo, y las más altas invitan a negociar.

## 7. Estado de resultados del proyecto

| Concepto | USD | % del precio |
|---|---|---|
| Honorarios | 271,676 | 98.4 % |
| Gastos reembolsables, facturados a coste | 4,548 | 1.6 % |
| **Precio total** | **276,224** | **100.0 %** |
| − Costo del equipo | 139,274 | 50.4 % |
| − Plataforma de contratistas (8 × 4 meses × 49 USD, más un 10 % de imprevistos) | 1,725 | 0.6 % |
| − Gastos reembolsables | 4,548 | 1.6 % |
| **= Margen bruto** | **130,677** | **47.3 %** |
| − Gastos generales fijos (12.15 USD por hora del proyecto) | 24,810 | 9.0 % |
| − Marketing y ventas (8 % de los honorarios) | 21,734 | 7.9 % |
| **= Utilidad operativa** | **84,133** | **30.5 %** |
| − Impuesto de California para S corporation (1.5 %) | 1,262 | 0.5 % |
| **= Utilidad neta** | **82,871** | **30.0 %** |

El margen neto del 30 % es la política de la empresa para todas las estimaciones. Es más del doble de la media de las agencias pequeñas (12 %) y queda dentro del 25-40 % de las consultoras especializadas (Promethean, vía Haus Advisors). Es alcanzable sobre todo porque los contratistas solo cobran las horas trabajadas.

**Gastos reembolsables, a coste:**

| Gasto | Cantidad | Costo unitario | Importe |
|---|---|---|---|
| Viajes a dos canteras en el descubrimiento y a las dos canteras del piloto: 4 viajes de 120 millas a la tarifa del IRS | 480 millas | 0.725 USD | 348 |
| Traducción profesional al español de los módulos de formación, los materiales y los manuales | 15,000 palabras | 0.14 USD | 2,100 |
| Entornos de desarrollo y pruebas en la nube | 4.25 meses | 400 USD | 1,700 |
| API de modelos de lenguaje y embeddings durante el desarrollo y la evaluación del asistente | 1 global | 400 USD | 400 |
| **Total** | | | **4,548** |

## 8. Precio frente al mercado

El precio sale del margen del 30 %, con un tope de 150 USD/h de tarifa media: lo que cobra una consultora pequeña, que la empresa no supera.

La tarifa media del proyecto es de 133.07 USD por hora con imprevistos, un 11.3 % por debajo del tope. Ese es el espacio que hay para subir el precio en una negociación sin pasar del tope:

| Concepto | Precio con margen del 30 % | Precio al tope (150 USD/h) |
|---|---|---|
| Precio total | 276,224 | 310,788 |
| Utilidad neta | 82,871 | 114,193 |
| Margen neto | 30.0 % | 36.7 % |

## 9. Conciliación con la propuesta al cliente

Cada concepto de la propuesta lleva su costo, un 10 % de imprevistos y un recargo de rentabilidad del 45.3 % sobre el costo, el que hace que el proyecto deje un margen neto del 30.0 % sobre el precio. Es decir, costo × 1.5535. El cliente solo ve el valor final de cada concepto.

| Concepto | Costo base | Imprevistos (10 %) | Rentabilidad (45.3 %) | Valor en la propuesta |
|---|---|---|---|---|
| Gestión de proyecto: 115 h × 157.30 USD/h | 11,644 | 1,164 | 5,282 | 18,090 |
| Consultoría de RR. HH.: 94 h × 141.32 USD/h | 8,551 | 855 | 3,878 | 13,284 |
| Liderazgo técnico: 219 h × 233.73 USD/h | 32,949 | 3,295 | 14,943 | 51,187 |
| Backend: 399 h × 100.98 USD/h | 25,935 | 2,594 | 11,762 | 40,291 |
| Ingeniería de datos: 116 h × 151.47 USD/h | 11,310 | 1,131 | 5,130 | 17,571 |
| Ciencia de datos: 22 h × 89.79 USD/h | 1,272 | 127 | 576 | 1,975 |
| IA / ML: 111 h × 198.07 USD/h | 14,152 | 1,415 | 6,419 | 21,986 |
| DevOps: 84 h × 120.40 USD/h | 6,510 | 651 | 2,953 | 10,114 |
| Diseño UX/UI: 235 h × 28.68 USD/h | 4,338 | 434 | 1,968 | 6,740 |
| Frontend: 262 h × 35.85 USD/h | 6,046 | 605 | 2,742 | 9,393 |
| QA: 199 h × 30.47 USD/h | 3,903 | 390 | 1,771 | 6,064 |
| Gastos generales del proyecto | 48,269 | 4,827 | 21,885 | 74,981 |
| Gastos reembolsables, a coste | 4,548 | 0 | 0 | 4,548 |
| **Total** | **179,427** | **17,488** | **79,309** | **276,224** |

Los gastos generales del proyecto son la plataforma de contratistas (1,725), los gastos fijos asignados (24,810) y el marketing (21,734). Su valor en la propuesta absorbe el redondeo al dólar de las tarifas, para que todo sume exactamente el precio.

## 10. Margen de negociación

| Margen neto | Honorarios | Precio total | Descuento sobre el precio propuesto |
|---|---|---|---|
| 30.0 % (propuesta) | 271,676 | 276,224 | — |
| 25 % | 250,623 | 255,171 | 7.6 % |
| 20 % | 232,557 | 237,105 | 14.2 % |
| 10 % | 203,146 | 207,694 | 24.8 % |
| 0 % (equilibrio) | 180,227 | 184,775 | 33.1 % |

Por debajo de 184,775 USD, un descuento del 33.1 %, el proyecto pierde dinero.

## 11. Sensibilidad a las horas

El precio es cerrado: si se trabajan más horas, se pagan del margen. Los gastos fijos asignados crecen con las horas.

| Escenario | Horas | Costo del equipo | Utilidad neta | Margen neto |
|---|---|---|---|---|
| Sin usar los imprevistos | 1,856.0 | 126,613 | 97,718 | 35.4 % |
| Presupuesto, con todos los imprevistos | 2,041.6 | 139,274 | 82,871 | 30.0 % |
| Crecimiento típico (QSM): un 16 % más que las horas base | 2,153.0 | 146,871 | 74,055 | 26.8 % |
| Un 10 % más de horas que el presupuesto | 2,245.8 | 153,201 | 66,709 | 24.2 % |
| Un 20 % más de horas que el presupuesto | 2,449.9 | 167,129 | 50,546 | 18.3 % |

Si las horas superan el presupuesto en más de un 17.1 %, el margen baja del 20 %; con un 51.3 % más, la utilidad llega a cero.

El crecimiento típico es el que mide QSM en proyectos terminados: de media, el alcance crece un 15 %, el esfuerzo un 16 % y el plazo un 8 %. Los imprevistos cubren un 10 % de las horas; con ese crecimiento, el cronograma pasaría de 17 a unas 18 semanas.

## 12. Plan de facturación y cobro

| Hito | Momento | % de los honorarios | Importe | Mes en que se espera el cobro |
|---|---|---|---|---|
| 1 | A la firma del contrato | 25 % | 67,919 | 1 |
| 2 | Al terminar la etapa 1, «Descubrimiento y diseño» (semana 3) | 25 % | 67,919 | 3 |
| 3 | Al terminar la etapa 2, «Construcción» (semana 12) | 25 % | 67,919 | 5 |
| 4 | Al cierre del proyecto (semana 17) | 25 % | 67,919 | 6 |

El anticipo se cobra al firmar; el resto de los hitos y los gastos reembolsables, que se facturan a fin de mes, se cobran a 45 días.

## 13. Flujo de caja mensual

| Mes | Cobros | Pagos | Neto | Acumulado |
|---|---|---|---|---|
| 1 | 67,919 | 50,741 | 17,178 | 17,178 |
| 2 | 0 | 61,377 | -61,377 | -44,199 |
| 3 | 68,989 | 48,081 | 20,908 | -23,291 |
| 4 | 1,338 | 31,893 | -30,555 | -53,846 |
| 5 | 68,989 | 0 | 68,989 | 15,143 |
| 6 | 68,989 | 0 | 68,989 | 84,132 |
| **Caja máxima que hay que adelantar** | | | | **53,846** |

- **Pagos:** el equipo se paga según el cronograma semanal (sección 14); la plataforma, los gastos fijos, el marketing y los gastos reembolsables, por igual cada semana.
- **Impuesto:** el de California se paga una vez al año y no entra en el flujo mensual.

## 14. Línea base de seguimiento semanal

Horas planificadas de cada perfil, con imprevistos, y costo acumulado del equipo. Sirve para comparar cada semana lo real con lo previsto.

| Semana | Etapa | Gestión de proyecto | Consultoría de RR. HH. | Liderazgo técnico | Backend | Ingeniería de datos | Ciencia de datos | IA / ML | DevOps | Diseño UX/UI | Frontend | QA | Horas | Costo del equipo | Acumulado | % del costo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 7.4 | 18.3 | 26.2 | 5.1 | 7.2 | 0.0 | 8.7 | 5.4 | 22.9 | 4.3 | 13.0 | 118.7 | 9,715 | 9,715 | 7 % |
| 2 | 1 | 7.4 | 18.3 | 26.2 | 5.1 | 7.2 | 0.0 | 8.7 | 5.4 | 22.9 | 4.3 | 13.0 | 118.7 | 9,715 | 19,430 | 14 % |
| 3 | 1 | 7.4 | 18.3 | 26.2 | 5.1 | 7.2 | 0.0 | 8.7 | 5.4 | 22.9 | 4.3 | 13.0 | 118.7 | 9,715 | 29,145 | 21 % |
| 4 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 38,313 | 28 % |
| 5 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 47,482 | 34 % |
| 6 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 56,650 | 41 % |
| 7 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 65,818 | 47 % |
| 8 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 74,987 | 54 % |
| 9 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 84,155 | 60 % |
| 10 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 93,324 | 67 % |
| 11 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 102,492 | 74 % |
| 12 | 2 | 7.4 | 4.2 | 11.6 | 39.6 | 9.1 | 1.7 | 8.7 | 5.4 | 18.9 | 24.5 | 14.2 | 145.4 | 9,168 | 111,661 | 80 % |
| 13 | 3 | 7.4 | 4.2 | 11.6 | 27.3 | 9.1 | 1.7 | 8.7 | 5.4 | 9.4 | 22.3 | 14.2 | 121.5 | 8,148 | 119,809 | 86 % |
| 14 | 3 | 7.4 | 4.2 | 11.6 | 27.3 | 9.1 | 1.7 | 8.7 | 5.4 | 9.4 | 22.3 | 14.2 | 121.5 | 8,148 | 127,957 | 92 % |
| 15 | 4 | 7.4 | 0.6 | 11.6 | 4.3 | 1.9 | 1.7 | 0.0 | 5.4 | 0.3 | 3.3 | 7.9 | 44.5 | 3,772 | 131,730 | 95 % |
| 16 | 4 | 7.4 | 0.6 | 11.6 | 4.3 | 1.9 | 1.7 | 0.0 | 5.4 | 0.3 | 3.3 | 7.9 | 44.5 | 3,772 | 135,502 | 97 % |
| 17 | 4 | 7.4 | 0.6 | 11.6 | 4.3 | 1.9 | 1.7 | 0.0 | 5.4 | 0.3 | 3.3 | 7.9 | 44.5 | 3,772 | 139,274 | 100 % |

## 15. Alertas para el seguimiento

- **Reserva de imprevistos:** 185.6 horas, unos 12,661 USD de costo. Si en la semana 9 ya se ha consumido más de la mitad, hay que revisar el alcance con el cliente.
- **Horas por perfil:** avisar cuando un perfil supere sus horas base (sección 6): desde ahí consume imprevistos, y al pasar sus horas totales consume margen.
- **Costo acumulado:** si el costo real supera en más de un 5 % al de la línea base dos semanas seguidas, hay que replanificar.
- **Margen:** con un 17.1 % más de horas que el presupuesto, el margen baja del 20 %; con un 51.3 % más, el proyecto pierde dinero.
- **Cobros:** si un hito no se cobra a los 45 días, la caja que hay que adelantar crece en su importe.
- **Perfiles críticos:** Backend (99 %) llegan casi a tiempo completo en su semana más cargada: una baja o un retraso mueven el calendario.

## 16. Peso del proyecto en la empresa

| Concepto | Proyecto | Empresa en un año | % |
|---|---|---|---|
| Horas facturables | 2,041.6 | 22,098 | 9.2 % |
| Gastos generales fijos absorbidos | 24,810 | 268,534 | 9.2 % |
| Honorarios | 271,676 | 2,947,421 | 9.2 % |

**Mezcla del equipo por ubicación:**

| Ubicación | Horas totales | % de las horas | Costo | % del costo |
|---|---|---|---|---|
| Los Ángeles | 470.8 | 23.1 % | 58,459 | 42.0 % |
| EE. UU. | 805.2 | 39.4 % | 65,098 | 46.7 % |
| Latinoamérica | 765.6 | 37.5 % | 15,717 | 11.3 % |

## 17. Controles de coherencia

Las alertas están en el resumen (sección 1). Estos son los controles que pasaron y los datos informativos:

- ✅ El margen neto es del 30.0 %, el objetivo de la empresa.
- ✅ La tarifa media, 133.07 USD por hora con imprevistos, no pasa del tope de 150 USD/h que cobra una consultora pequeña.
- ✅ Nadie pasa del 100 % de dedicación en ninguna semana. La más alta es la de Backend, con un 99 %.
- ℹ️ Python movió semanas entre etapas para que Backend no pase de 40 horas por semana sin pasar del plazo: la etapa 2, «Construcción», pasa de 8 a 9 semanas y la 3, «Piloto en dos canteras», de 3 a 2. Revisa que cada etapa tenga tiempo para sus entregables.
- ✅ El cronograma cumple el plazo que pidió el cliente: 17 semanas.
- ✅ El cronograma de 17 semanas no está comprimido: con este esfuerzo, un proyecto típico dura unas 17 semanas según QSM, y por debajo de 13 (el 75 %) el calendario queda comprimido.
- ✅ La propuesta al cliente suma exactamente el precio total: 276,224 USD.
- ✅ Los cuatro hitos de pago suman exactamente los honorarios.
- ✅ Todas las tarifas al cliente cubren el costo de su perfil y sus imprevistos.
- ℹ️ La empresa adelanta hasta 53,846 USD de caja antes de cobrar los hitos que faltan.

## 18. Riesgos para la consultora

- El asistente con IA es la partida más grande y la más expuesta: con 40 manuales, la extracción y la validación de respuestas pueden exigir más horas de IA/ML y QA, y el plazo de 17 semanas no tiene holgura para ello. Conviene fijar en el descubrimiento qué preguntas debe responder y con qué precisión.
- El cliente pide precio cerrado y el plazo de 17 semanas es el que pidió. Si el cronograma no cabe en ese plazo sin superar la carga semanal de cada perfil, el sistema alarga las etapas y hay que negociar el plazo con el comité.
- Los manuales pueden estar desactualizados, incompletos o solo en papel. Si hay que digitalizarlos o traducirlos, el trabajo no está en el inventario y puede agotar el margen.
- Las canteras con mala cobertura pueden dar problemas de sincronización que solo aparecen en el piloto, cuando ya no queda holgura en el calendario.
- La formación MSHA es materia regulada: si el contenido no coincide con la Parte 46 vigente, la citación puede repetirse. Hay que confirmar el contenido con el gerente de seguridad y, si hace falta, con MSHA.
- Los requisitos de piloto y de formación de contratistas no están acordados: si el cliente los exige en el alcance, habrá que estimarlos aparte.
- Existen plataformas SaaS de formación MSHA y de incorporación. El desarrollo se justifica por los manuales propios, la firma en tablet sin conexión y la integración con los registros del cliente: conviene compararlo en el descubrimiento.
