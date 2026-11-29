# Consistencia: estimacion-con-datos-de-qsm

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: no
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 12a6b077812d · commit b9f8ef4
- Fecha: 2026-11-28T21:19:54
- Llamadas válidas: 10 de 10 · costo total 0.0990 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,854 | 1,823 | 1,735 | 2,018 | 16 % | 5 % |
| Precio (USD) | 275,037 | 272,421 | 255,210 | 303,174 | 19 % | 5 % |
| Semanas | 18 | 17 | 17 | 19 | 12 % | 5 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| Backend | 10 de 10 | 377 | 320 | 497 | 53 |
| Frontend | 10 de 10 | 272 | 250 | 295 | 15 |
| Ingeniería de datos | 10 de 10 | 123 | 108 | 152 | 13 |
| QA | 10 de 10 | 200 | 183 | 222 | 12 |
| Ciencia de datos | 8 de 10 | 14 | 0 | 40 | 12 |
| Liderazgo técnico | 10 de 10 | 221 | 209 | 246 | 11 |
| Gestión de proyecto | 10 de 10 | 121 | 107 | 145 | 11 |
| Diseño UX/UI | 10 de 10 | 236 | 228 | 249 | 6 |
| Consultoría de RR. HH. | 10 de 10 | 93 | 86 | 100 | 6 |
| DevOps | 10 de 10 | 85 | 80 | 91 | 4 |
| Full-stack | 1 de 10 | 1 | 0 | 10 | 3 |
| IA / ML | 10 de 10 | 111 | 111 | 111 | 0 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2,018 | 298,779 | 19 (17) | 17 | 14 | 2 | 1 |
| 2 | 2,015 | 303,174 | 19 (17) | 17 | 16 | 2 | 1 |
| 3 | 1,833 | 273,964 | 19 (17) | 17 | 14 | 2 | 1 |
| 4 | 1,735 | 255,210 | 17 (17) | 17 | 14 | 3 | 0 |
| 5 | 1,802 | 267,760 | 17 (17) | 17 | 14 | 2 | 0 |
| 6 | 1,845 | 273,694 | 17 (17) | 17 | 15 | 2 | 0 |
| 7 | 1,806 | 265,602 | 17 (17) | 17 | 14 | 3 | 0 |
| 8 | 1,813 | 271,148 | 17 (17) | 17 | 15 | 2 | 0 |
| 9 | 1,793 | 265,744 | 17 (17) | 17 | 14 | 2 | 0 |
| 10 | 1,878 | 275,297 | 18 (17) | 17 | 14 | 3 | 1 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 10 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 19 | 18.0 | 13.5 | 17.1 % | 2.9 | 3.2 | 7 |
| 2 | 19 | 18.0 | 13.5 | 17.0 % | 2.9 | 3.5 | 7 |
| 3 | 19 | 17.4 | 13.1 | 18.5 % | 2.7 | 3.4 | 7 |
| 4 | 17 | 17.1 | 12.8 | 19.7 % | 2.8 | 3.9 | 5 |
| 5 | 17 | 17.3 | 13.0 | 19.5 % | 2.9 | 3.6 | 5 |
| 6 | 17 | 17.4 | 13.1 | 19.0 % | 3.0 | 3.6 | 5 |
| 7 | 17 | 17.3 | 13.0 | 19.0 % | 2.9 | 3.4 | 5 |
| 8 | 17 | 17.3 | 13.0 | 19.3 % | 2.9 | 3.8 | 5 |
| 9 | 17 | 17.3 | 12.9 | 19.0 % | 2.9 | 3.2 | 5 |
| 10 | 18 | 17.6 | 13.2 | 19.2 % | 2.9 | 4.0 | 7 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- Piloto en dos canteras con formación de los usuarios y preparación del despliegue: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 2**
- Piloto en dos canteras antes del despliegue en todas: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras, reutilizando el módulo de formación: se mencionó como deseable, sin decidirlo.

**Llamada 3**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de la incorporación en dos canteras antes del despliegue completo, con formación a usuarios y acompañamiento: depende de algo que la reunión no decidió.

**Llamada 4**
- Lectura de empleados, cantera y supervisor desde el HRIS de la empresa: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto del producto en dos canteras, con acompañamiento a supervisores y preparación del despliegue: se mencionó como deseable, sin decidirlo.

**Llamada 5**
- Piloto en dos canteras con formación de usuarios y acompañamiento en sus sedes: depende de algo que la reunión no decidió.
- Módulo de formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 6**
- Piloto de la incorporación en dos canteras antes del despliegue completo: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 7**
- Lectura de empleados y su historia desde el HRIS para calcular la rotación por cantera y supervisor: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de la aplicación en dos canteras, con formación a los usuarios y preparación del despliegue: depende de algo que la reunión no decidió.

**Llamada 8**
- Piloto de la aplicación en dos canteras antes del despliegue completo: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 9**
- Piloto en dos canteras con formación de usuarios y preparación del despliegue: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 10**
- Lectura de datos de empleados desde el HRIS de la empresa, cuyo proveedor no se identificó: depende de algo que la reunión no decidió.
- Piloto de formación y acompañamiento en dos canteras antes del despliegue completo: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras, como contenido adicional: se mencionó como deseable, sin decidirlo.
