# Consistencia: estimacion-con-preguntas-acotadas

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: no
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 3fbfe6322c69 · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T20:02:48
- Llamadas válidas: 10 de 10 · costo total 0.0967 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,820 | 1,829 | 1,448 | 2,061 | 42 % | 9 % |
| Precio (USD) | 266,027 | 269,221 | 198,294 | 301,493 | 52 % | 11 % |
| Semanas | 17 | 17 | 17 | 17 | 0 % | 0 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| Backend | 10 de 10 | 377 | 317 | 456 | 51 |
| QA | 10 de 10 | 189 | 93 | 233 | 38 |
| IA / ML | 9 de 10 | 100 | 0 | 111 | 35 |
| Ingeniería de datos | 10 de 10 | 111 | 32 | 140 | 31 |
| Liderazgo técnico | 10 de 10 | 217 | 184 | 236 | 15 |
| Gestión de proyecto | 10 de 10 | 114 | 88 | 129 | 11 |
| Frontend | 10 de 10 | 282 | 258 | 295 | 11 |
| Consultoría de RR. HH. | 10 de 10 | 93 | 86 | 114 | 9 |
| Diseño UX/UI | 10 de 10 | 243 | 227 | 255 | 8 |
| Ciencia de datos | 8 de 10 | 12 | 0 | 18 | 7 |
| DevOps | 10 de 10 | 83 | 69 | 92 | 6 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,872 | 272,167 | 17 (17) | 17 | 14 | 3 | no | 0 |
| 2 | 1,786 | 266,275 | 17 (17) | 17 | 14 | 5 | sí | 0 |
| 3 | 1,735 | 253,402 | 17 (17) | 17 | 13 | 3 | no | 0 |
| 4 | 1,448 | 198,294 | 17 (17) | 17 | 15 | 3 | no | 0 |
| 5 | 1,905 | 278,391 | 17 (17) | 17 | 15 | 5 | sí | 0 |
| 6 | 1,756 | 258,075 | 17 (17) | 17 | 15 | 5 | no | 0 |
| 7 | 1,883 | 277,593 | 17 (17) | 17 | 15 | 4 | sí | 0 |
| 8 | 1,988 | 293,038 | 17 (17) | 17 | 15 | 4 | sí | 0 |
| 9 | 2,061 | 301,493 | 17 (17) | 17 | 15 | 4 | sí | 0 |
| 10 | 1,764 | 261,544 | 17 (17) | 17 | 14 | 5 | no | 0 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 8 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 17.5 | 13.2 | 19.6 % | 3.0 | 3.7 | 3 |
| 2 | 17 | 17.2 | 12.9 | 19.5 % | 2.9 | 3.6 | 2 |
| 3 | 17 | 17.1 | 12.8 | 20.6 % | 2.8 | 3.6 | 1 |
| 4 | 17 | 16.0 | 12.0 | 24.4 % | 2.3 | 2.7 | 2 |
| 5 | 17 | 17.6 | 13.2 | 18.7 % | 3.1 | 3.5 | 3 |
| 6 | 17 | 17.1 | 12.9 | 19.8 % | 2.8 | 3.4 | 2 |
| 7 | 17 | 17.6 | 13.2 | 18.7 % | 3.0 | 3.9 | 2 |
| 8 | 17 | 17.9 | 13.4 | 18.0 % | 3.2 | 3.7 | 3 |
| 9 | 17 | 18.1 | 13.6 | 17.6 % | 3.3 | 3.8 | 3 |
| 10 | 17 | 17.2 | 12.9 | 19.2 % | 2.9 | 3.2 | 3 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- ¿Qué sistema de RR. HH. o nómina usan, y qué datos hay que leer o escribir desde él? Opciones: solo leer datos de empleados; leer y escribir datos de empleados o estructura; leer datos de nómina; no integrar; carga manual. Hasta confirmarlo, no se estima: lectura de datos de empleados desde el sistema de RR. HH. para la incorporación.
- Formación de riesgos del lugar para contratistas que entran a las canteras, en el mismo módulo de formación: se mencionó como deseable, sin decidirlo.
- Piloto de la incorporación en dos canteras, con formación de usuarios y acompañamiento en sitio: depende de algo que la reunión no decidió.

**Llamada 2**
- Piloto en dos canteras antes del despliegue completo: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato y con qué fecha entregarán los unos 40 manuales de seguridad y procedimientos, y quién los aprueba antes de que el asistente los use?
- ¿Cuántas tablets y casetas de supervisor tiene cada cantera que usarán la aplicación?
- ¿Cuál es la fecha prevista de inicio del proyecto?

**Llamada 3**
- ¿Qué sistema HRIS usan y qué datos de empleados (altas, bajas, cambios de puesto y de supervisor) se pueden leer por API? Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro. Hasta confirmarlo, no se estima: cruce de la rotación por cantera y por supervisor con el historial de altas, bajas y cambios de supervisor, y con los resultados de las encuestas; lectura de empleados y de sus altas, bajas y cambios de supervisor desde el HRIS con API, para la incorporación y el cruce de rotación.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema HRIS usan y qué datos de empleados (altas, bajas, cambios de puesto y de supervisor) se pueden leer por API: BambooHR, Rippling, Gusto, UKG, ADP, Workday, SAP SuccessFactors u otro?

**Llamada 4**
- ¿Qué sistema de RR. HH. o nómina (HRIS) usan? Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro. Hasta confirmarlo, no se estima: lectura de empleados, cantera y supervisor desde el sistema de RR. HH. del cliente.
- ¿El asistente sobre los manuales debe responder sin conexión en las canteras? Opciones: sí, sin conexión, con los manuales guardados en la tablet; no, solo con conexión. Hasta confirmarlo, no se estima: asistente en la tablet que responde con los unos 40 manuales de seguridad y procedimientos, cita la fuente y deriva al supervisor si no hay respuesta en los documentos.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 5**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto en dos canteras con formación de usuarios y acompañamiento de su despliegue: depende de algo que la reunión no decidió.
- ¿Qué formato tienen los unos 40 manuales de seguridad y procedimientos: PDF digital, Word o escaneados?
- ¿Cuántas tablets hay en las casetas de cada cantera y qué sistema operativo tienen?
- ¿Cuántos supervisores firman formación en cada cantera y quién autoriza sus firmas?

**Llamada 6**
- ¿Qué sistema de RR. HH. o nómina usan (producto y versión)? Define si la integración es de solo lectura o con escritura, y si requiere acuerdo de partner. Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro. Hasta confirmarlo, no se estima: lectura de altas de personas desde el sistema de RR. HH. actual para la incorporación y el cruce de rotación.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto en dos canteras con acompañamiento a supervisores y preparación del despliegue: depende de algo que la reunión no decidió.
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos (PDF, Word u otro) y en qué idioma están redactados?
- ¿Quién en la empresa revisa y aprueba los contenidos de los módulos de la Parte 46 antes de publicarlos a las personas nuevas?

**Llamada 7**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de la incorporación en dos canteras, con formación y acompañamiento a los supervisores: depende de algo que la reunión no decidió.
- ¿Los 40 manuales de seguridad y procedimientos están en inglés, en español o en ambos idiomas, y quién los mantendrá actualizados después del lanzamiento?
- ¿Qué datos de personas guarda el HRIS para las altas y bajas, y desde qué fecha hay historial disponible para el análisis de rotación?

**Llamada 8**
- ¿El piloto se hace en dos canteras (cuáles) o en todas las canteras desde el inicio? Opciones: dos canteras (cuáles); todas las canteras desde el inicio. Hasta confirmarlo, no se estima: piloto en dos canteras con acompañamiento de los usuarios y preparación del despliegue.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formatos están los unos 40 manuales de seguridad y procedimientos (PDF, Word, Excel o imágenes escaneadas), y quién los mantiene al día?
- ¿Qué datos de cantera y de supervisor tiene el HRIS, y cómo se asigna hoy un supervisor a cada persona nueva?

**Llamada 9**
- Módulo de formación en riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de la incorporación en dos canteras, con formación de usuarios y acompañamiento en sede: depende de algo que la reunión no decidió.
- ¿Los 40 manuales de seguridad y procedimientos están en formato digital y en qué idioma están escritos?
- ¿Quién en la empresa valida el contenido de los módulos de la Parte 46 antes de que las personas nuevas los hagan?

**Llamada 10**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Los unos 40 documentos de seguridad y procedimientos existen en formato digital editable, y en qué idiomas están?
- ¿Qué modelo de tablet y qué sistema operativo usan hoy en las casetas de los supervisores?
- ¿Quién revisa y aprueba el contenido de los módulos de la Parte 46 antes de publicarlos?
- ¿Tienen registros de formación en papel de los últimos años que haya que incorporar al sistema?
