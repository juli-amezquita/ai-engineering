# Consistencia: estimacion-hydrogen-con-pydantic-ai

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: sí, huella 2eb82c560966
- Recorrido: inventario · modelo: gemini-4-hydrogen · system prompt 62ef118716a7 · commit 8e29194 con cambios sin commit en app/
- Fecha: 2026-12-04T17:15:32
- Llamadas válidas: 9 de 10 · costo total 2.3998 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 2,196 | 2,207 | 2,140 | 2,248 | 5 % | 2 % |
| Precio (USD) | 304,767 | 305,066 | 296,394 | 314,902 | 6 % | 2 % |
| Semanas | 17 | 17 | 17 | 21 | 24 % | 8 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| QA | 9 de 9 | 291 | 274 | 310 | 14 |
| Backend | 9 de 9 | 540 | 527 | 555 | 10 |
| Consultoría de RR. HH. | 9 de 9 | 105 | 95 | 121 | 9 |
| Liderazgo técnico | 9 de 9 | 255 | 243 | 266 | 8 |
| Gestión de proyecto | 9 de 9 | 147 | 136 | 157 | 7 |
| Ingeniería de datos | 9 de 9 | 74 | 70 | 86 | 7 |
| Ciencia de datos | 3 de 9 | 4 | 0 | 16 | 7 |
| Diseño UX/UI | 9 de 9 | 272 | 264 | 278 | 5 |
| Frontend | 9 de 9 | 354 | 347 | 359 | 5 |
| DevOps | 9 de 9 | 98 | 95 | 100 | 2 |
| IA / ML | 9 de 9 | 55 | 55 | 55 | 0 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2,226 | 306,230 | 17 (17) | 17 | 22 | 4 | no | 0 |
| 2 | 2,207 | 305,066 | 17 (17) | 17 | 22 | 4 | no | 0 |
| 3 | 2,248 | 314,902 | 17 (17) | 17 | 22 | 4 | no | 0 |
| 4 | 2,221 | 311,130 | 17 (17) | 17 | 22 | 4 | no | 0 |
| 5 | 2,140 | 296,394 | 17 (17) | 17 | 22 | 6 | no | 0 |
| 7 | 2,221 | 307,598 | 21 (17) | 17 | 22 | 4 | no | 1 |
| 8 | 2,167 | 299,889 | 17 (17) | 17 | 22 | 6 | no | 0 |
| 9 | 2,167 | 303,729 | 17 (17) | 17 | 22 | 5 | no | 0 |
| 10 | 2,167 | 297,967 | 17 (17) | 17 | 22 | 4 | no | 0 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 9 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 9.
- Análisis y diseño por debajo del 20 %: 9 de 9.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 18.6 | 14.0 | 17.2 % | 3.6 | 4.1 | 2 |
| 2 | 17 | 18.6 | 13.9 | 17.3 % | 3.6 | 4.2 | 2 |
| 3 | 17 | 18.7 | 14.0 | 17.3 % | 3.6 | 4.2 | 2 |
| 4 | 17 | 18.6 | 14.0 | 17.5 % | 3.6 | 4.3 | 2 |
| 5 | 17 | 18.4 | 13.8 | 17.8 % | 3.5 | 4.2 | 2 |
| 7 | 21 | 18.6 | 14.0 | 17.5 % | 2.9 | 3.3 | 4 |
| 8 | 17 | 18.5 | 13.9 | 17.6 % | 3.5 | 4.2 | 2 |
| 9 | 17 | 18.5 | 13.9 | 17.3 % | 3.5 | 3.8 | 2 |
| 10 | 17 | 18.5 | 13.9 | 17.4 % | 3.5 | 4.5 | 2 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- Formación de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema operativo y modelo tienen las tablets instaladas en las casetas de las nueve canteras?
- ¿Los aproximadamente 40 manuales de seguridad y procedimientos están ya en formato digital y disponibles en inglés y en español, o solo en inglés?
- ¿En qué localidades del Valle Central están ubicadas las oficinas centrales y las dos canteras seleccionadas para el piloto?

**Llamada 2**
- Incluir la formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema operativo, modelo y antigüedad tienen las tablets actuales de las casetas de los supervisores?
- ¿En qué formato se encuentran los 40 manuales de seguridad y procedimientos (PDF digitales, documentos editables o archivos escaneados)?
- Las tres plantas de trituración y lavado mencionadas al inicio, ¿están ubicadas dentro de las nueve canteras o deben considerarse sedes adicionales en el despliegue?

**Llamada 3**
- Incluir la formación de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema operativo, modelo y capacidad de almacenamiento tienen las tablets instaladas actualmente en las casetas de las canteras?
- ¿En qué formato se encuentran los aproximadamente 40 manuales y procedimientos de seguridad y si ya existen versiones oficiales en inglés y en español?
- ¿En qué zonas concretas del Valle Central de California están ubicadas las canteras piloto y las plantas para confirmar la logística de visitas?

**Llamada 4**
- Incluir la formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema operativo y modelo tienen las tablets actuales de las casetas de los supervisores (iOS, Android o Windows) y son dispositivos compartidos entre turnos?
- ¿Los aproximadamente 40 manuales y procedimientos de seguridad están digitalizados en formato legible (PDF o Word) y disponibles tanto en inglés como en español?
- ¿En qué dos canteras del Valle Central se llevará a cabo el piloto inicial y en qué fecha exacta necesitan iniciar las incorporaciones de la temporada de marzo?

**Llamada 5**
- Incluir formación de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué modelo, sistema operativo y capacidad de almacenamiento tienen las tablets actuales de las casetas de las canteras?
- ¿En qué formato se encuentran los cerca de 40 manuales de seguridad y procedimientos (PDF digitales, Word o documentos escaneados) y si ya cuentan con versión en español?
- ¿Cuál es la fecha prevista de inicio del proyecto para alinear las 17 semanas con el arranque de la temporada de contratación?
- Para las alertas de reciclaje anual de la Parte 46, ¿se necesita cargar un histórico inicial de fechas vigentes de la plantilla actual o el registro comienza únicamente con las nuevas incorporaciones?
- ¿Por qué canal responderán las personas nuevas las encuestas de los 30, 60 y 90 días (en la tablet de la cantera con su código o mediante un enlace en su propio teléfono)?

**Llamada 7**
- Incluir la formación específica de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué modelo y sistema operativo tienen las tablets actuales de las casetas de los supervisores?
- ¿En qué formato e idiomas se encuentran los 40 manuales de seguridad y procedimientos, y contarán ya con versión en español durante el proyecto?
- ¿En qué localidades del Valle Central están ubicadas las dos canteras previstas para el piloto y la sede principal para las visitas presenciales?

**Llamada 8**
- Incluir la formación de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué marca, modelo, sistema operativo y almacenamiento libre tienen las tablets actuales de las casetas?
- ¿Cuál es el proveedor exacto de su HRIS y cuándo podrán facilitar credenciales de prueba para la API?
- ¿En qué formato digital están los aproximadamente 40 manuales de seguridad (PDF con texto seleccionable, Word o documentos escaneados) y si ya existen en inglés y español?
- ¿En qué fechas estiman entregar los videos cortos, textos y cuestionarios de formación de la Parte 46 durante el proyecto?
- ¿En qué zonas del Valle Central están ubicadas las nueve canteras y tres plantas para planificar los desplazamientos del piloto y la formación?

**Llamada 9**
- Incluir módulos de formación de riesgos del lugar para los contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato (PDF con texto, Word, documentos escaneados) e idiomas se encuentran actualmente los cerca de 40 manuales de seguridad y procedimientos?
- ¿Qué modelos, sistemas operativos y capacidad de almacenamiento tienen las tablets actuales de las casetas en las canteras?
- ¿Las tres plantas de trituración y lavado están ubicadas dentro de las nueve canteras o requieren una gestión y despliegue independientes?
- ¿Qué dos canteras participarán en el piloto y en qué fecha exacta arranca la próxima temporada de contratación?

**Llamada 10**
- Formación específica sobre riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué marca, modelo y sistema operativo tienen las tablets instaladas actualmente en las casetas de las canteras?
- ¿Cuál es el sistema concreto de RR. HH. que utilizan y disponen de un entorno de pruebas para validar la integración de solo lectura?
- ¿En qué formato digital se encuentran los aproximadamente 40 manuales de seguridad y procedimientos, y si existen ya versiones en inglés y en español?

## Llamadas que fallaron

- Llamada 6: ResponseCutError: La respuesta se cortó al llegar a max_tokens (32000)
