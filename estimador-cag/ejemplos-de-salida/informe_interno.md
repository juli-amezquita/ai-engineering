# Informe interno: Plataforma de incorporación y formación MSHA para canteras

> [!warning] Confidencial
> Solo para la consultora: incluye costos, márgenes y tarifas internas. Al cliente se le envía la propuesta.

- **Tipo de proyecto:** Plataforma web instalable en tablet, con panel para RR. HH. y Seguridad y Salud
- **Cliente:** Productor de áridos del Valle Central de California, con unas 350 personas en nueve canteras y tres plantas de trituración y lavado, que contrata cada año a unas 120 personas, sobre todo entre marzo y junio.

## 1. Resumen

| Concepto | Valor |
|---|---|
| Duración | 17 semanas (4 etapas) |
| Horas base / imprevistos / totales | 1,759 / 175.9 / 1,934.9 |
| Equipo | 11 profesionales, 2.8 personas a tiempo completo de media |
| Precio total | 260,239 USD |
| Honorarios / gastos reembolsables | 257,147 USD / 3,092 USD |
| Tarifa media (honorarios ÷ horas totales) | 132.90 USD/h |
| Costo del equipo | 132,073 USD |
| Utilidad neta / margen neto | 78,075 USD / 30.0 % |
| Recargo de rentabilidad sobre el costo | 45.0 % |
| Caja máxima que hay que adelantar | 37,132 USD |

**Alertas:**
- ⚠️ La tarifa media queda un 11.4 % por debajo del mercado. Cobrando 150 USD/h, la utilidad neta subiría a 108,059 USD (margen del 36.8 %): fijar el precio por el margen objetivo deja ese dinero en la mesa.
- ⚠️ Solo un 19.6 % del esfuerzo va a análisis y diseño (descubrimiento, diseño de la interfaz y arquitectura). Según QSM, los proyectos que le dedican al menos un 20 % terminan antes, cuestan menos y tienen menos defectos.
- ⚠️ La reunión dejó 3 puntos de alcance sin decidir, que no están estimados (sección 2). Decide qué entra y vuelve a estimar indicando los cambios de alcance.
- ⚠️ Tarifas fuera del rango de 75-175 USD/h de las consultoras pequeñas (Cleveroad): Liderazgo técnico 233.24, IA / ML 197.65, Diseño UX/UI 28.62, Frontend 35.77, QA 30.41. Las más bajas pueden dejar ver que ese perfil trabaja desde un país de menor costo; las más altas invitan a negociar.
- ⚠️ Un margen neto del 30 % es alto: más del doble de la media de las agencias pequeñas (12 %), aunque dentro del 25-40 % de las especializadas (Promethean, vía Haus Advisors). Es alcanzable sobre todo porque los contratistas solo cobran las horas trabajadas.

## 2. Alcance

Web instalable en tablet que guía a la persona nueva por los módulos de la Parte 46 de MSHA, registra la formación de cada tarea con firma del supervisor y genera el certificado 5000-23 guardado en el sistema. Incluye un asistente con IA que responde solo con los manuales propios del cliente, cita la fuente y deriva al supervisor, un panel por cantera para el gerente de EHS, encuestas a los 30, 60 y 90 días y uso sin conexión en las casetas. El plazo pedido es de 17 semanas y el alcance sigue las partidas acordadas; el piloto, el HRIS y la formación de contratistas quedan como puntos por confirmar.

**Puntos que la reunión dejó sin decidir.** No están estimados ni incluidos en la propuesta: decídelos y vuelve a estimar indicando los cambios de alcance.

- Intercambio de datos de empleados con el HRIS del cliente; sistema y alcance por confirmar: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto en dos canteras con formación a usuarios y acompañamiento en sedes, y preparación del despliegue: depende de algo que la reunión no decidió.

**De dónde salen las horas.** Python las calcula con el catálogo de componentes a partir del inventario de alcance. El modelo solo pone las de los requisitos que el catálogo no cubre, marcadas «a revisar». Plataforma: Web (también instalable en tablets y móviles).

| Partida | Origen | Horas base | Referencia |
|---|---|---:|---|
| Descubrimiento | proyecto | 120 | UpBusinessCo: 1 semana con producto, diseño y desarrollo |
| Configuración, arquitectura y lanzamiento | proyecto | 140 | Innovation Insight: 140 h en web; reparto ISBSG |
| Diseño de la interfaz | proyecto | 90 | Innovation Insight: diseño personalizado, 90 h en web |
| Cuentas de usuario y roles (S): Acceso con cuentas y roles para nuevos empleados, supervisores y el gerente de EHS | catálogo | 40 | Innovation Insight: 40 h en una primera versión web (48 h en móvil ÷ 1.2). Rorix da 40-80 h el inicio de sesión y 60-120 h los roles |
| Lecciones, cuestionarios y progreso (M): Módulos de la Parte 46 de MSHA (24 h, 8 h antes de empezar, formación por tarea y reciclaje anual) con videos cortos, cuestionarios y seguimiento por persona | catálogo | 192 | Innovation Insight: 96 h en una primera versión web (115 h en móvil ÷ 1.2) |
| Varios idiomas (S): Módulos e interfaz en inglés y español | catálogo | 24 | Innovation Insight publica su costo (900-1,000 USD), en el mismo tramo que las notificaciones, que son 24 h; las horas se deducen de ese costo |
| Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado | a revisar | 48 | Horas del modelo: el catálogo no tiene referencia |
| Modo sin conexión y sincronización (M): Uso sin conexión en las tablets de las casetas y sincronización de los datos al recuperar cobertura | catálogo | 112 | Innovation Insight: 56 h en una primera versión web (67 h en móvil ÷ 1.2) |
| Notificaciones y recordatorios (S): Aviso antes de que venza el reciclaje anual de 8 horas de cada persona | catálogo | 24 | Innovation Insight: 24 h en una primera versión web (29 h en móvil ÷ 1.2) |
| Paneles y reportes (M): Panel por cantera con quién está al día, quién tiene formación pendiente y qué vence este mes | catálogo | 96 | Innovation Insight: 48 h en una primera versión web (58 h en móvil ÷ 1.2). Rorix: 80-160 h; Brocoders: 40 h en un MVP real |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en tablet que responde con unos 40 manuales de seguridad y procedimientos, cita la fuente y deriva al supervisor si no hay respuesta en los manuales | catálogo | 360 | Innovation Insight: 180 h en una primera versión web (su calculadora). Reparto con los puntos medios de Lumeor |
| Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados | a revisar | 32 | Horas del modelo: el catálogo no tiene referencia |
| Analítica de personas con historial (M): Cruce de la rotación con la cantera y el supervisor a partir del historial de cada persona | a revisar | 56 | Horas del modelo: el catálogo no tiene referencia |
| Gestión, liderazgo técnico, QA y lanzamiento | transversal | 425 | Innovation Insight: 35 % de gestión, QA y lanzamiento; reparto con las estimaciones de referencia de la consultora |
| **Total, sin imprevistos** | | **1,759** | |

**Horas que puso el modelo.** Revísalas antes de enviar la propuesta:

- ⚠️ Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado: 48 h.
- ⚠️ Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados: 32 h.
- ⚠️ Analítica de personas con historial (M): Cruce de la rotación con la cantera y el supervisor a partir del historial de cada persona: 56 h.

**Decisiones abiertas, estimadas con un supuesto:**

- Qué datos se intercambian con el HRIS y qué sistema es Se asume: Solo lectura de empleados. Opciones: Solo lectura de empleados; Lectura y escritura.
- Cuántas canteras entran en la primera versión Se asume: Dos canteras (piloto). Opciones: Dos canteras (piloto); Nueve canteras.

## 3. Cronograma por etapa

| Etapa | Semanas | Duración | Propuesta del modelo | Cronograma |
|---|---|---|---|---|
| 1. Descubrimiento y diseño | 1-3 | 3 semanas | igual | `███··············` |
| 2. Construcción de la incorporación y la formación | 4-10 | 7 semanas | igual | `···███████·······` |
| 3. Asistente, panel y encuestas | 11-15 | 5 semanas | igual | `··········█████··` |
| 4. Puesta en producción | 16-17 | 2 semanas | igual | `···············██` |

- Plazo que pidió el cliente: 17 semanas («en unos cuatro meses»).
- El cronograma cumple el plazo.

### Frente a proyectos terminados (QSM)

| Indicador | Esta estimación | Referencia |
|---|---|---|
| Duración | 17 semanas | unas 17 semanas para este esfuerzo; por debajo de 13 (75 %), comprimido |
| Análisis y diseño | 19.6 % del esfuerzo | al menos un 20 % |
| Equipo a tiempo completo | 2.8 de media; 3.7 en la semana de más carga | unas 2.6 personas para este esfuerzo |

La referencia es la mediana de QSM (proyectos terminados desde 2010, sobre todo de sistemas de negocio: 5.13 meses con 4.87 personas), ajustada a las 1,802.9 horas de esta estimación, sin las 132.0 del descubrimiento, que QSM no cuenta. Los avisos están en los controles de coherencia (sección 17).

## 4. Desglose de tareas

Horas base, sin imprevistos. Las horas de cada tarea se reparten por igual entre las semanas de sus etapas.

| Tarea | Etapas | Semanas | Horas por perfil | Horas | Cronograma |
|---|---|---|---|---|---|
| Descubrimiento | 1 | 1-3 | Consultoría de RR. HH. 40, Diseño UX/UI 40, Liderazgo técnico 40 | 120 | `███··············` |
| Configuración, arquitectura y lanzamiento | 1-4 | 1-17 | Liderazgo técnico 31, Backend 49, Frontend 41, DevOps 19 | 140 | `█████████████████` |
| Diseño de la interfaz | 1-2 | 1-10 | Diseño UX/UI 90 | 90 | `██████████·······` |
| Cuentas de usuario y roles (S): Acceso con cuentas y roles para nuevos empleados, supervisores y el gerente de EHS | 2 | 4-10 | Diseño UX/UI 8, Backend 17, Frontend 15 | 40 | `···███████·······` |
| Lecciones, cuestionarios y progreso (M): Módulos de la Parte 46 de MSHA (24 h, 8 h antes de empezar, formación por tarea y reciclaje anual) con videos cortos, cuestionarios y seguimiento por persona | 2 | 4-10 | Diseño UX/UI 38, Backend 84, Frontend 70 | 192 | `···███████·······` |
| Varios idiomas (S): Módulos e interfaz en inglés y español | 2 | 4-10 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···███████·······` |
| Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado | 2 | 4-10 | Backend 24, Frontend 16, Diseño UX/UI 4, QA 4 | 48 | `···███████·······` |
| Modo sin conexión y sincronización (M): Uso sin conexión en las tablets de las casetas y sincronización de los datos al recuperar cobertura | 2 | 4-10 | Diseño UX/UI 22, Backend 49, Frontend 41 | 112 | `···███████·······` |
| Notificaciones y recordatorios (S): Aviso antes de que venza el reciclaje anual de 8 horas de cada persona | 2 | 4-10 | Diseño UX/UI 5, Backend 10, Frontend 9 | 24 | `···███████·······` |
| Paneles y reportes (M): Panel por cantera con quién está al día, quién tiene formación pendiente y qué vence este mes | 3 | 11-15 | Diseño UX/UI 19, Backend 42, Frontend 35 | 96 | `··········█████··` |
| Asistente con IA sobre documentos propios (RAG) (M): Asistente en tablet que responde con unos 40 manuales de seguridad y procedimientos, cita la fuente y deriva al supervisor si no hay respuesta en los manuales | 2-3 | 4-15 | Consultoría de RR. HH. 46, Ingeniería de datos 92, IA / ML 111, QA 65, Backend 25, Frontend 21 | 360 | `···████████████··` |
| Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con envío programado y resultados agregados | 3 | 11-15 | Backend 14, Frontend 8, Diseño UX/UI 3, Consultoría de RR. HH. 4, QA 3 | 32 | `··········█████··` |
| Analítica de personas con historial (M): Cruce de la rotación con la cantera y el supervisor a partir del historial de cada persona | 3 | 11-15 | Ingeniería de datos 30, Ciencia de datos 12, Backend 8, Consultoría de RR. HH. 6 | 56 | `··········█████··` |
| Gestión, liderazgo técnico, QA y lanzamiento | 1-4 | 1-17 | Gestión de proyecto 109, Liderazgo técnico 139, QA 115, DevOps 62 | 425 | `█████████████████` |
| **Total, sin imprevistos** | | | | **1,759** | |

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
| Gestión de proyecto | Los Ángeles | 109 | 10.9 | 119.9 | 18 % | 18 % | 101.25 | 12,140 | 156.97 | 17,110 |
| Consultoría de RR. HH. | Los Ángeles | 96 | 9.6 | 105.6 | 16 % | 37 % | 90.97 | 9,606 | 141.02 | 13,538 |
| Liderazgo técnico | Los Ángeles | 210 | 21.0 | 231.0 | 34 % | 64 % | 150.45 | 34,755 | 233.24 | 48,980 |
| Backend | EE. UU. | 332 | 33.2 | 365.2 | 54 % | 90 % | 65.00 | 23,738 | 100.76 | 33,452 |
| Ingeniería de datos | EE. UU. | 122 | 12.2 | 134.2 | 20 % | 38 % | 97.50 | 13,084 | 151.15 | 18,440 |
| Ciencia de datos | EE. UU. | 12 | 1.2 | 13.2 | 2 % | 7 % | 57.80 | 763 | 89.60 | 1,075 |
| IA / ML | EE. UU. | 111 | 11.1 | 122.1 | 18 % | 25 % | 127.50 | 15,568 | 197.65 | 21,939 |
| DevOps | EE. UU. | 81 | 8.1 | 89.1 | 13 % | 13 % | 77.50 | 6,905 | 120.14 | 9,731 |
| Diseño UX/UI | Latinoamérica | 234 | 23.4 | 257.4 | 38 % | 61 % | 18.46 | 4,752 | 28.62 | 6,697 |
| Frontend | Latinoamérica | 265 | 26.5 | 291.5 | 43 % | 74 % | 23.08 | 6,727 | 35.77 | 9,479 |
| QA | Latinoamérica | 187 | 18.7 | 205.7 | 30 % | 35 % | 19.62 | 4,035 | 30.41 | 5,687 |
| **Total** | | **1,759** | **175.9** | **1,934.9** | | | **68.26** | **132,073** | | **186,128** |

El resto de los honorarios, 71,019 USD, es la línea de gastos generales de la propuesta (sección 9).

## 7. Estado de resultados del proyecto

| Concepto | USD | % del precio |
|---|---|---|
| Honorarios | 257,147 | 98.8 % |
| Gastos reembolsables, facturados a coste | 3,092 | 1.2 % |
| **Precio total** | **260,239** | **100.0 %** |
| − Costo del equipo | 132,073 | 50.8 % |
| − Plataforma de contratistas (8 × 4 meses × 49 USD, más un 10 % de imprevistos) | 1,725 | 0.7 % |
| − Gastos reembolsables | 3,092 | 1.2 % |
| **= Margen bruto** | **123,349** | **47.4 %** |
| − Gastos generales fijos (12.15 USD por hora del proyecto) | 23,513 | 9.0 % |
| − Marketing y ventas (8 % de los honorarios) | 20,572 | 7.9 % |
| **= Utilidad operativa** | **79,264** | **30.5 %** |
| − Impuesto de California para S corporation (1.5 %) | 1,189 | 0.5 % |
| **= Utilidad neta** | **78,075** | **30.0 %** |

**Gastos reembolsables, a coste:**

| Gasto | Cantidad | Costo unitario | Importe |
|---|---|---|---|
| Viajes a las canteras para el descubrimiento: 3 viajes de 180 millas a la tarifa del IRS | 540 millas | 0.725 USD | 392 |
| API de modelos de lenguaje y embeddings durante el desarrollo y la evaluación del asistente | 1 global | 500 USD | 500 |
| Entornos de desarrollo y pruebas en la nube | 4 meses | 400 USD | 1,600 |
| Tablets de prueba para verificar el uso sin conexión y la sincronización | 2 dispositivos | 300 USD | 600 |
| **Total** | | | **3,092** |

## 8. Precio frente al mercado

La tarifa media del proyecto es de 132.90 USD por hora con imprevistos, un 11.4 % por debajo de los 150 USD/h que cobra una consultora pequeña.

| Concepto | Precio con margen del 30 % | Precio de mercado (150 USD/h) |
|---|---|---|
| Precio total | 260,239 | 293,327 |
| Utilidad neta | 78,075 | 108,059 |
| Margen neto | 30.0 % | 36.8 % |

## 9. Conciliación con la propuesta al cliente

Cada concepto de la propuesta lleva su costo, un 10 % de imprevistos y un recargo de rentabilidad del 45.0 % sobre el costo, el que hace que el proyecto deje un margen neto del 30.0 % sobre el precio. Es decir, costo × 1.5502. El cliente solo ve el valor final de cada concepto.

| Concepto | Costo base | Imprevistos (10 %) | Rentabilidad (45.0 %) | Valor en la propuesta |
|---|---|---|---|---|
| Gestión de proyecto: 109 h × 156.97 USD/h | 11,037 | 1,104 | 4,969 | 17,110 |
| Consultoría de RR. HH.: 96 h × 141.02 USD/h | 8,733 | 873 | 3,932 | 13,538 |
| Liderazgo técnico: 210 h × 233.24 USD/h | 31,595 | 3,160 | 14,225 | 48,980 |
| Backend: 332 h × 100.76 USD/h | 21,580 | 2,158 | 9,714 | 33,452 |
| Ingeniería de datos: 122 h × 151.15 USD/h | 11,895 | 1,190 | 5,355 | 18,440 |
| Ciencia de datos: 12 h × 89.60 USD/h | 694 | 69 | 312 | 1,075 |
| IA / ML: 111 h × 197.65 USD/h | 14,152 | 1,415 | 6,372 | 21,939 |
| DevOps: 81 h × 120.14 USD/h | 6,278 | 628 | 2,825 | 9,731 |
| Diseño UX/UI: 234 h × 28.62 USD/h | 4,320 | 432 | 1,945 | 6,697 |
| Frontend: 265 h × 35.77 USD/h | 6,115 | 612 | 2,752 | 9,479 |
| QA: 187 h × 30.41 USD/h | 3,668 | 367 | 1,652 | 5,687 |
| Gastos generales del proyecto | 45,810 | 4,581 | 20,628 | 71,019 |
| Gastos reembolsables, a coste | 3,092 | 0 | 0 | 3,092 |
| **Total** | **168,969** | **16,589** | **74,681** | **260,239** |

Los gastos generales del proyecto son la plataforma de contratistas (1,725), los gastos fijos asignados (23,513) y el marketing (20,572). Su valor en la propuesta absorbe el redondeo al dólar de las tarifas, para que todo sume exactamente el precio.

## 10. Margen de negociación

| Margen neto | Honorarios | Precio total | Descuento sobre el precio propuesto |
|---|---|---|---|
| 30.0 % (propuesta) | 257,147 | 260,239 | — |
| 25 % | 237,312 | 240,404 | 7.6 % |
| 20 % | 220,291 | 223,383 | 14.2 % |
| 10 % | 192,583 | 195,675 | 24.8 % |
| 0 % (equilibrio) | 170,990 | 174,082 | 33.1 % |

Por debajo de 174,082 USD, un descuento del 33.1 %, el proyecto pierde dinero.

## 11. Sensibilidad a las horas

El precio es cerrado: si se trabajan más horas, se pagan del margen. Los gastos fijos asignados crecen con las horas.

| Escenario | Horas | Costo del equipo | Utilidad neta | Margen neto |
|---|---|---|---|---|
| Sin usar los imprevistos | 1,759.0 | 120,066 | 92,163 | 35.4 % |
| Presupuesto, con todos los imprevistos | 1,934.9 | 132,073 | 78,075 | 30.0 % |
| Crecimiento típico (QSM): un 16 % más que las horas base | 2,040.4 | 139,277 | 69,715 | 26.8 % |
| Un 10 % más de horas que el presupuesto | 2,128.4 | 145,280 | 62,750 | 24.1 % |
| Un 20 % más de horas que el presupuesto | 2,321.9 | 158,488 | 47,424 | 18.2 % |

Si las horas superan el presupuesto en más de un 17.0 %, el margen baja del 20 %; con un 50.9 % más, la utilidad llega a cero.

El crecimiento típico es el que mide QSM en proyectos terminados: de media, el alcance crece un 15 %, el esfuerzo un 16 % y el plazo un 8 %. Los imprevistos cubren un 10 % de las horas; con ese crecimiento, el cronograma pasaría de 17 a unas 18 semanas.

## 12. Plan de facturación y cobro

| Hito | Momento | % de los honorarios | Importe | Mes en que se espera el cobro |
|---|---|---|---|---|
| 1 | A la firma del contrato | 25 % | 64,287 | 1 |
| 2 | Al terminar la etapa 1, «Descubrimiento y diseño» (semana 3) | 25 % | 64,287 | 3 |
| 3 | Al terminar la etapa 2, «Construcción de la incorporación y la formación» (semana 10) | 25 % | 64,287 | 4 |
| 4 | Al cierre del proyecto (semana 17) | 25 % | 64,286 | 6 |

El anticipo se cobra al firmar; el resto de los hitos y los gastos reembolsables, que se facturan a fin de mes, se cobran a 45 días.

## 13. Flujo de caja mensual

| Mes | Cobros | Pagos | Neto | Acumulado |
|---|---|---|---|---|
| 1 | 64,287 | 42,052 | 22,235 | 22,235 |
| 2 | 0 | 59,367 | -59,367 | -37,132 |
| 3 | 65,015 | 45,205 | 19,810 | -17,322 |
| 4 | 65,196 | 34,351 | 30,845 | 13,523 |
| 5 | 728 | 0 | 728 | 14,251 |
| 6 | 65,014 | 0 | 65,014 | 79,265 |
| **Caja máxima que hay que adelantar** | | | | **37,132** |

- **Pagos:** el equipo se paga según el cronograma semanal (sección 14); la plataforma, los gastos fijos, el marketing y los gastos reembolsables, por igual cada semana.
- **Impuesto:** el de California se paga una vez al año y no entra en el flujo mensual.

## 14. Línea base de seguimiento semanal

Horas planificadas de cada perfil, con imprevistos, y costo acumulado del equipo. Sirve para comparar cada semana lo real con lo previsto.

| Semana | Etapa | Gestión de proyecto | Consultoría de RR. HH. | Liderazgo técnico | Backend | Ingeniería de datos | Ciencia de datos | IA / ML | DevOps | Diseño UX/UI | Frontend | QA | Horas | Costo del equipo | Acumulado | % del costo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 7.1 | 14.7 | 25.7 | 3.2 | 0.0 | 0.0 | 0.0 | 5.2 | 24.6 | 2.7 | 7.4 | 90.5 | 7,183 | 7,183 | 5 % |
| 2 | 1 | 7.1 | 14.7 | 25.7 | 3.2 | 0.0 | 0.0 | 0.0 | 5.2 | 24.6 | 2.7 | 7.4 | 90.5 | 7,183 | 14,366 | 11 % |
| 3 | 1 | 7.1 | 14.7 | 25.7 | 3.2 | 0.0 | 0.0 | 0.0 | 5.2 | 24.6 | 2.7 | 7.4 | 90.5 | 7,183 | 21,549 | 16 % |
| 4 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 30,546 | 23 % |
| 5 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 39,542 | 30 % |
| 6 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 48,539 | 37 % |
| 7 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 57,536 | 44 % |
| 8 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 66,532 | 50 % |
| 9 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 75,529 | 57 % |
| 10 | 2 | 7.1 | 4.2 | 11.0 | 35.9 | 8.4 | 0.0 | 10.2 | 5.2 | 22.8 | 29.7 | 14.0 | 148.6 | 8,997 | 84,526 | 64 % |
| 11 | 3 | 7.1 | 6.4 | 11.0 | 19.5 | 15.0 | 2.6 | 10.2 | 5.2 | 4.8 | 14.0 | 14.1 | 110.0 | 8,234 | 92,760 | 70 % |
| 12 | 3 | 7.1 | 6.4 | 11.0 | 19.5 | 15.0 | 2.6 | 10.2 | 5.2 | 4.8 | 14.0 | 14.1 | 110.0 | 8,234 | 100,994 | 76 % |
| 13 | 3 | 7.1 | 6.4 | 11.0 | 19.5 | 15.0 | 2.6 | 10.2 | 5.2 | 4.8 | 14.0 | 14.1 | 110.0 | 8,234 | 109,228 | 83 % |
| 14 | 3 | 7.1 | 6.4 | 11.0 | 19.5 | 15.0 | 2.6 | 10.2 | 5.2 | 4.8 | 14.0 | 14.1 | 110.0 | 8,234 | 117,462 | 89 % |
| 15 | 3 | 7.1 | 6.4 | 11.0 | 19.5 | 15.0 | 2.6 | 10.2 | 5.2 | 4.8 | 14.0 | 14.1 | 110.0 | 8,234 | 125,696 | 95 % |
| 16 | 4 | 7.1 | 0.0 | 11.0 | 3.2 | 0.0 | 0.0 | 0.0 | 5.2 | 0.0 | 2.7 | 7.4 | 36.6 | 3,189 | 128,884 | 98 % |
| 17 | 4 | 7.1 | 0.0 | 11.0 | 3.2 | 0.0 | 0.0 | 0.0 | 5.2 | 0.0 | 2.7 | 7.4 | 36.6 | 3,189 | 132,073 | 100 % |

## 15. Alertas para el seguimiento

- **Reserva de imprevistos:** 175.9 horas, unos 12,007 USD de costo. Si en la semana 9 ya se ha consumido más de la mitad, hay que revisar el alcance con el cliente.
- **Horas por perfil:** avisar cuando un perfil supere sus horas base (sección 6): desde ahí consume imprevistos, y al pasar sus horas totales consume margen.
- **Costo acumulado:** si el costo real supera en más de un 5 % al de la línea base dos semanas seguidas, hay que replanificar.
- **Margen:** con un 17.0 % más de horas que el presupuesto, el margen baja del 20 %; con un 50.9 % más, el proyecto pierde dinero.
- **Cobros:** si un hito no se cobra a los 45 días, la caja que hay que adelantar crece en su importe.

## 16. Peso del proyecto en la empresa

| Concepto | Proyecto | Empresa en un año | % |
|---|---|---|---|
| Horas facturables | 1,934.9 | 22,098 | 8.8 % |
| Gastos generales fijos absorbidos | 23,513 | 268,534 | 8.8 % |
| Honorarios | 257,147 | 2,947,421 | 8.7 % |

**Mezcla del equipo por ubicación:**

| Ubicación | Horas totales | % de las horas | Costo | % del costo |
|---|---|---|---|---|
| Los Ángeles | 456.5 | 23.6 % | 56,501 | 42.8 % |
| EE. UU. | 723.8 | 37.4 % | 60,058 | 45.5 % |
| Latinoamérica | 754.6 | 39.0 % | 15,514 | 11.7 % |

## 17. Controles de coherencia

- ✅ El margen neto es del 30.0 %, el objetivo de la empresa.
- ✅ La tarifa media, 132.90 USD por hora con imprevistos, no pasa de 150 USD/h.
- ⚠️ La tarifa media queda un 11.4 % por debajo del mercado. Cobrando 150 USD/h, la utilidad neta subiría a 108,059 USD (margen del 36.8 %): fijar el precio por el margen objetivo deja ese dinero en la mesa.
- ✅ Nadie pasa del 100 % de dedicación en ninguna semana. La más alta es la de Backend, con un 90 %.
- ✅ El cronograma cumple el plazo que pidió el cliente: 17 semanas.
- ✅ El cronograma de 17 semanas no está comprimido: con este esfuerzo, un proyecto típico dura unas 17 semanas según QSM, y por debajo de 13 (el 75 %) el calendario queda comprimido.
- ⚠️ Solo un 19.6 % del esfuerzo va a análisis y diseño (descubrimiento, diseño de la interfaz y arquitectura). Según QSM, los proyectos que le dedican al menos un 20 % terminan antes, cuestan menos y tienen menos defectos.
- ⚠️ La reunión dejó 3 puntos de alcance sin decidir, que no están estimados (sección 2). Decide qué entra y vuelve a estimar indicando los cambios de alcance.
- ✅ La propuesta al cliente suma exactamente el precio total: 260,239 USD.
- ✅ Los cuatro hitos de pago suman exactamente los honorarios.
- ✅ Todas las tarifas al cliente cubren el costo de su perfil y sus imprevistos.
- ⚠️ Tarifas fuera del rango de 75-175 USD/h de las consultoras pequeñas (Cleveroad): Liderazgo técnico 233.24, IA / ML 197.65, Diseño UX/UI 28.62, Frontend 35.77, QA 30.41. Las más bajas pueden dejar ver que ese perfil trabaja desde un país de menor costo; las más altas invitan a negociar.
- ⚠️ Un margen neto del 30 % es alto: más del doble de la media de las agencias pequeñas (12 %), aunque dentro del 25-40 % de las especializadas (Promethean, vía Haus Advisors). Es alcanzable sobre todo porque los contratistas solo cobran las horas trabajadas.
- ℹ️ La empresa adelanta hasta 37,132 USD de caja antes de cobrar los hitos que faltan.

## 18. Riesgos para la consultora

- El asistente puede dar una respuesta incorrecta en un tema de seguridad. Hay que probarlo con un conjunto de preguntas revisado por el gerente de EHS y dejar claro en la interfaz que no sustituye al supervisor, con más horas de IA/ML si la evaluación no llega al nivel esperado.
- Los 40 manuales pueden estar desactualizados, en otro idioma o en formatos difíciles de leer. Si la calidad es baja, el asistente y la búsqueda sufren, y la limpieza no está en el precio cerrado.
- La producción de videos y de los módulos en dos idiomas puede retrasar la fase de construcción si el cliente no entrega el contenido a tiempo. La traducción profesional, si se encarga a la consultora, es un gasto aparte.
- La sincronización sin conexión en tablets de cobertura irregular puede generar conflictos de datos, por ejemplo una formación firmada en dos sitios. Hay que probarla con tablets reales en las casetas.
- El plazo de 17 semanas no deja holgura. Si el cliente pide el HRIS, la formación de contratistas o el piloto en dos canteras durante el proyecto, el calendario y el precio cerrado no los cubren.
- La Parte 46 de MSHA puede cambiar y el cumplimiento depende del cliente. Conviene dejar claro en el contrato quién revisa el contenido.
- Existen plataformas SaaS de formación y cumplimiento para minería. El desarrollo se justifica por el asistente sobre los manuales propios, el uso sin conexión y el panel por cantera: conviene compararlo en el descubrimiento.
