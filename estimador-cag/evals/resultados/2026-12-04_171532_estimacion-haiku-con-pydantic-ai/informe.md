# Consistencia: estimacion-haiku-con-pydantic-ai

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: sí, huella 2eb82c560966
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 62ef118716a7 · commit 8e29194 con cambios sin commit en app/
- Fecha: 2026-12-04T17:15:32
- Llamadas válidas: 10 de 10 · costo total 0.1219 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 2,296 | 2,308 | 2,064 | 2,510 | 22 % | 7 % |
| Precio (USD) | 336,638 | 331,350 | 302,566 | 377,974 | 25 % | 8 % |
| Semanas | 20 | 20 | 17 | 24 | 41 % | 12 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| QA | 10 de 10 | 254 | 207 | 340 | 51 |
| Backend | 10 de 10 | 522 | 463 | 607 | 48 |
| Ingeniería de datos | 10 de 10 | 136 | 108 | 179 | 30 |
| IA / ML | 10 de 10 | 128 | 111 | 166 | 27 |
| Consultoría de RR. HH. | 10 de 10 | 141 | 110 | 189 | 26 |
| Frontend | 10 de 10 | 326 | 285 | 371 | 25 |
| Gestión de proyecto | 10 de 10 | 150 | 134 | 181 | 14 |
| Liderazgo técnico | 10 de 10 | 257 | 236 | 274 | 13 |
| Diseño UX/UI | 10 de 10 | 264 | 252 | 284 | 10 |
| Full-stack | 2 de 10 | 4 | 0 | 24 | 9 |
| DevOps | 10 de 10 | 102 | 93 | 110 | 6 |
| Ciencia de datos | 10 de 10 | 12 | 6 | 16 | 4 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2,423 | 340,279 | 19 (17) | 17 | 21 | 4 | no | 2 |
| 2 | 2,145 | 313,411 | 17 (17) | 17 | 19 | 5 | sí | 0 |
| 3 | 2,158 | 319,146 | 24 (17) | 17 | 18 | 4 | no | 2 |
| 4 | 2,383 | 358,571 | 21 (17) | 17 | 19 | 4 | no | 1 |
| 5 | 2,064 | 302,566 | 17 (17) | 17 | 19 | 3 | sí | 0 |
| 6 | 2,510 | 377,524 | 20 (17) | 17 | 18 | 5 | no | 1 |
| 7 | 2,234 | 322,421 | 20 (17) | 17 | 19 | 5 | no | 1 |
| 8 | 2,496 | 377,974 | 17 (17) | 17 | 18 | 4 | no | 0 |
| 9 | 2,404 | 342,957 | 23 (17) | 17 | 20 | 4 | no | 1 |
| 10 | 2,140 | 311,531 | 20 (17) | 17 | 19 | 3 | no | 1 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 10 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 19 | 19.2 | 14.4 | 15.9 % | 3.5 | 4.4 | 5 |
| 2 | 17 | 18.4 | 13.8 | 17.7 % | 3.5 | 3.9 | 2 |
| 3 | 24 | 18.4 | 13.8 | 17.2 % | 2.5 | 2.8 | 6 |
| 4 | 21 | 19.1 | 14.3 | 15.7 % | 3.1 | 3.9 | 4 |
| 5 | 17 | 18.2 | 13.6 | 17.6 % | 3.3 | 3.8 | 2 |
| 6 | 20 | 19.4 | 14.6 | 14.6 % | 3.5 | 5.1 | 4 |
| 7 | 20 | 18.7 | 14.0 | 17.7 % | 3.1 | 3.6 | 4 |
| 8 | 17 | 19.4 | 14.6 | 14.8 % | 4.0 | 4.8 | 2 |
| 9 | 23 | 19.2 | 14.4 | 15.1 % | 2.9 | 3.1 | 4 |
| 10 | 20 | 18.4 | 13.8 | 17.9 % | 2.9 | 3.6 | 4 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Los 40 manuales de seguridad y procedimientos están en inglés, en español o en los dos idiomas?
- ¿Cuáles son las dos canteras del piloto?
- ¿Quién en la empresa revisa y aprueba los contenidos de formación antes de publicarlos?

**Llamada 2**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los unos 40 documentos de seguridad y procedimientos: PDF con texto, Word o escaneados?
- ¿En qué idioma están hoy los manuales: español, inglés o ambos?
- ¿Cuáles son las dos canteras del piloto?
- ¿Cuántas tablets hay en cada cantera y cuántos supervisores las usarán?

**Llamada 3**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos: PDF, Word, escaneados o en otro formato?
- ¿Qué dos canteras harán el piloto y con qué criterio se eligen?
- ¿En qué ciudades están las nueve canteras y las oficinas, para planificar las visitas de descubrimiento, piloto y despliegue?

**Llamada 4**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué dos canteras forman el piloto?
- ¿En qué formato están los 40 manuales de seguridad y procedimientos, y quién confirma que son la versión vigente?
- ¿Quién traduce al español los contenidos de formación y los textos del asistente, y quién revisa esa traducción?

**Llamada 5**
- Módulo de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos: PDF, Word, páginas web o una mezcla?
- ¿Qué sistema operativo y qué versión tienen las tablets de las casetas de los supervisores?

**Llamada 6**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los 40 manuales y procedimientos de seguridad, y quién los entrega?
- ¿Qué modelo y sistema operativo tienen las tablets de las casetas de los supervisores?
- ¿Quién en la empresa aprueba los contenidos de formación y de seguridad antes de publicarlos?
- ¿Los videos y cuestionarios se preparan en inglés y en español, o hay que traducir alguno?

**Llamada 7**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿A qué distancia de la oficina del equipo de la consultora están las nueve canteras y las tres plantas, y cuántas visitas presenciales espera el cliente durante el piloto y el despliegue?
- ¿En qué formato están los manuales de seguridad y procedimientos (PDF, Word u otros) y en qué idioma están escritos?
- ¿Qué dos canteras harán el piloto?
- ¿Los datos de las encuestas de seguimiento deben ser identificables por persona, o basta con resultados agregados?

**Llamada 8**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Cuántos supervisores usarían una tablet en cada cantera?
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos, y quién los entrega al equipo?
- ¿Su equipo de cumplimiento acepta la firma electrónica en la tablet para el certificado 5000-23, o necesita firma en papel?

**Llamada 9**
- Módulo de formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué idioma están los 40 documentos de seguridad y procedimientos, y cuántos de ellos son videos, fotos o PDF escaneados?
- ¿Cuántas tablets hay en cada cantera, y qué sistema operativo y versión tienen?
- ¿Cuáles serán las dos canteras del piloto?

**Llamada 10**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Cuál es el nombre exacto del sistema de RR. HH. que usan, para confirmar que su API permite leer el historial de altas, bajas y cambios de jefe?
- ¿Cuántos años de historial de altas, bajas y cambios de jefe hay que leer del sistema de RR. HH.?
