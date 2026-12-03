# Consistencia: estimacion-sin-supuestos

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: no
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 4e681d4b0232 · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T19:51:45
- Llamadas válidas: 10 de 10 · costo total 0.0941 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,512 | 1,704 | 944 | 1,797 | 90 % | 23 % |
| Precio (USD) | 217,539 | 249,990 | 126,198 | 260,454 | 106 % | 25 % |
| Semanas | 17 | 17 | 17 | 17 | 0 % | 0 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| Backend | 10 de 10 | 298 | 191 | 350 | 58 |
| QA | 10 de 10 | 151 | 58 | 201 | 56 |
| IA / ML | 7 de 10 | 78 | 0 | 111 | 54 |
| Frontend | 10 de 10 | 248 | 170 | 289 | 46 |
| Ingeniería de datos | 7 de 10 | 64 | 0 | 92 | 44 |
| Liderazgo técnico | 10 de 10 | 192 | 141 | 222 | 29 |
| Consultoría de RR. HH. | 10 de 10 | 78 | 40 | 114 | 24 |
| Gestión de proyecto | 10 de 10 | 95 | 55 | 120 | 22 |
| Diseño UX/UI | 10 de 10 | 231 | 195 | 253 | 20 |
| Full-stack | 1 de 10 | 4 | 0 | 44 | 14 |
| DevOps | 10 de 10 | 72 | 50 | 82 | 13 |
| Ciencia de datos | 1 de 10 | 1 | 0 | 8 | 3 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 944 | 126,198 | 17 (17) | 17 | 11 | 6 | no | 0 |
| 2 | 1,151 | 156,095 | 17 (17) | 17 | 12 | 4 | no | 0 |
| 3 | 1,789 | 260,101 | 17 (17) | 17 | 13 | 5 | sí | 0 |
| 4 | 1,691 | 248,807 | 17 (18) | 17 | 14 | 2 | sí | 0 |
| 5 | 1,718 | 251,174 | 17 (17) | 17 | 13 | 5 | no | 0 |
| 6 | 1,454 | 217,890 | 17 (17) | 17 | 12 | 6 | no | 0 |
| 7 | 1,038 | 142,217 | 17 (17) | 17 | 11 | 7 | no | 0 |
| 8 | 1,797 | 260,454 | 17 (17) | 17 | 13 | 6 | no | 0 |
| 9 | 1,793 | 259,250 | 17 (17) | 17 | 14 | 5 | no | 0 |
| 10 | 1,748 | 253,208 | 17 (17) | 17 | 13 | 5 | no | 0 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 1 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 13.6 | 10.2 | 32.4 % | 1.5 | 1.7 | 1 |
| 2 | 17 | 14.7 | 11.0 | 29.6 % | 1.9 | 2.1 | 1 |
| 3 | 17 | 17.3 | 12.9 | 20.3 % | 2.9 | 3.8 | 1 |
| 4 | 17 | 16.9 | 12.7 | 20.5 % | 2.7 | 4.1 | 2 |
| 5 | 17 | 17.0 | 12.8 | 20.4 % | 2.8 | 3.5 | 1 |
| 6 | 17 | 16.0 | 12.0 | 21.7 % | 2.4 | 2.5 | 1 |
| 7 | 17 | 14.1 | 10.6 | 31.0 % | 1.7 | 2.1 | 1 |
| 8 | 17 | 17.3 | 13.0 | 19.9 % | 2.9 | 3.3 | 2 |
| 9 | 17 | 17.3 | 12.9 | 20.1 % | 2.9 | 3.7 | 1 |
| 10 | 17 | 17.1 | 12.8 | 20.3 % | 2.8 | 3.1 | 1 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- ¿Qué sistema de RR. HH. usan y qué datos se pueden leer por su API: empleados, puestos, supervisor y fechas de alta y baja? Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro sistema. Hasta confirmarlo, no se estima: rotación por cantera y por supervisor, cruzada con los resultados de la encuesta; lectura de empleados y supervisores desde el HRIS por API.
- ¿El precio cerrado cubre solo el piloto en dos canteras, el despliegue en todas las canteras y plantas, o el piloto seguido del despliegue? Opciones: solo piloto en dos canteras; despliegue completo en nueve canteras y tres plantas; piloto y después despliegue completo. Hasta confirmarlo, no se estima: piloto en dos canteras con acompañamiento en sus sedes.
- ¿Quién prepara los módulos de formación de la Parte 46 y los videos cortos? Opciones: el cliente entrega sus contenidos listos; la consultora produce los contenidos; el cliente entrega material y la consultora lo adapta. Hasta confirmarlo, no se estima: módulos de la Parte 46 con videos cortos y cuestionarios para la persona nueva.
- ¿En qué formato e idioma están los unos 40 manuales y procedimientos de seguridad? Opciones: PDF digitales en español; PDF digitales en inglés; mezcla de español e inglés; escaneados sin texto. Hasta confirmarlo, no se estima: asistente en la tablet que responde solo a partir de los manuales, citando la fuente, y deriva al supervisor si no hay respuesta.
- ¿Dónde se registra hoy quién es el supervisor de cada persona? Opciones: en el HRIS; en una hoja de cálculo aparte; no hay un registro formal. Hasta confirmarlo, no se estima: rotación por cantera y por supervisor, cruzada con los resultados de la encuesta.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 2**
- ¿Qué sistema de RR. HH. usan y qué datos hay que leer o escribir en él? Opciones: solo leer datos básicos de empleados; leer y escribir altas, bajas y nómina; leer el historial de altas, bajas, cambios de puesto y de jefe; otra opción que indique el cliente. Hasta confirmarlo, no se estima: análisis de rotación por cantera y por supervisor, con historial de cada persona, cruzado con la encuesta; integración con el HRIS de la empresa para leer datos de empleados.
- ¿Los unos 40 documentos de seguridad y procedimientos están en formato digital y se pueden entregar para el asistente? Opciones: sí, en PDF o Word; parte en papel, habría que digitalizarla; no están disponibles todavía. Hasta confirmarlo, no se estima: asistente en la tablet que responde con los manuales de seguridad, cita la fuente y deriva al supervisor si no hay respuesta.
- ¿El piloto en dos canteras es la primera fase y después se extiende a las nueve canteras, o la primera versión ya cubre todas? Opciones: piloto en dos canteras y después extensión a todas; primera versión directamente en todas las canteras. Hasta confirmarlo, no se estima: acompañamiento del piloto en dos canteras: formación de supervisores y preparación del despliegue.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 3**
- ¿Qué sistema de RR. HH. usan y qué datos (empleados, supervisor, fechas de alta y baja, cambios de puesto) se pueden leer por su API? Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro. Hasta confirmarlo, no se estima: lectura de empleados, supervisor y fechas desde el sistema de RR. HH. confirmado; análisis de rotación de los nuevos por cantera y por supervisor, con historial de cambios de puesto y de jefe.
- ¿El piloto en dos canteras es una fase previa y el despliegue en el resto de canteras depende de sus resultados? Opciones: piloto en dos canteras y despliegue en el resto después; despliegue en todas las canteras desde el inicio; otra. Hasta confirmarlo, no se estima: piloto de la incorporación en dos canteras antes del despliegue, con formación de usuarios y acompañamiento en sedes.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los manuales de seguridad y procedimientos (PDF, Word, otro), y cuántos son realmente?
- ¿Quién valida el contenido de los módulos de la Parte 46 y de los manuales antes de publicarlos, y en qué plazo?

**Llamada 4**
- ¿Qué sistema de RR. HH. o nómina usan y qué datos se pueden leer o escribir por su API? Opciones: bambooHR; rippling; gusto; UKG; ADP; workday; SAP SuccessFactors; otro. Hasta confirmarlo, no se estima: análisis de rotación por cantera y por supervisor, cruzado con los resultados de la encuesta; lectura de empleados desde el HRIS con API para alimentar la incorporación y el análisis de rotación.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.

**Llamada 5**
- ¿El historial de altas, bajas y cambios de puesto y de supervisor se puede leer del HRIS por API, o hay que cargarlo de otra forma? Opciones: sí, leer del HRIS por API; no, carga manual o desde archivos; parcialmente, solo algunos campos. Hasta confirmarlo, no se estima: cruce del seguimiento de la encuesta con la rotación por cantera y por supervisor, a partir del historial de altas y bajas; lectura del historial de empleados desde el HRIS para calcular la rotación.
- ¿El piloto en dos canteras es la primera fase y luego se despliega en las nueve, o se hace en las nueve desde el inicio? Opciones: piloto en dos canteras y luego las nueve; las nueve canteras desde el inicio; solo el piloto en dos canteras. Hasta confirmarlo, no se estima: piloto en dos canteras y preparación del despliegue en las demás.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Los unos 40 documentos de seguridad y procedimientos están escritos en inglés, en español o en ambos idiomas?
- ¿Quién aprueba la versión vigente de cada manual y en qué plazo se actualiza el asistente cuando un documento cambie?

**Llamada 6**
- ¿Quién produce los contenidos de los módulos de formación de la Parte 46 (videos cortos y cuestionarios)? Opciones: el cliente entrega los contenidos; la consultora los produce; parte la produce el cliente y parte la consultora. Hasta confirmarlo, no se estima: módulos de formación de la Parte 46 de MSHA (24 horas, 8 antes de empezar, formación por tarea y reciclaje anual de 8 horas) con videos cortos, cuestionarios y seguimiento del avance de cada persona.
- ¿El precio cerrado cubre solo el piloto en dos canteras o el despliegue en las nueve canteras y las tres plantas? Opciones: solo el piloto en dos canteras; las nueve canteras y las tres plantas; piloto primero y despliegue completo con presupuesto aparte. Hasta confirmarlo, no se estima: piloto en dos canteras con preparación del despliegue y acompañamiento de los supervisores.
- ¿De qué sistema salen los datos de cantera, supervisor y fecha de contratación de cada persona para el seguimiento y la rotación? Opciones: el HRIS que tiene API; otro sistema del cliente; carga manual por parte del cliente. Hasta confirmarlo, no se estima: análisis de rotación por cantera y por supervisor con historial de cada persona, cruzado con las encuestas de seguimiento; conexión con el HRIS para leer los datos de empleados, cantera y supervisor.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Los unos 40 manuales de seguridad y procedimientos están en formato digital y pueden entregarse a la consultora?
- ¿En qué idioma están los manuales y quién los mantiene cuando cambian?

**Llamada 7**
- ¿Quién produce los videos cortos y los cuestionarios de los módulos de la Parte 46, en inglés y en español? Opciones: los produce el cliente y los entrega a la consultora; los produce la consultora; se usa contenido de MSHA o de un proveedor ya existente, adaptado por la consultora; una combinación de lo anterior, por módulo. Hasta confirmarlo, no se estima: módulos de la Parte 46 de MSHA con videos cortos, cuestionarios y seguimiento del avance de cada persona nueva.
- ¿Qué sistema HRIS usan y qué datos de empleados se pueden leer desde su API? Opciones: bambooHR; rippling; gusto; UKG; ADP; otro HRIS con API estándar; otro HRIS sin API pública documentada. Hasta confirmarlo, no se estima: cruzar la rotación de los primeros 90 días por cantera y por supervisor, con el historial de cada persona; leer datos de empleados del HRIS para crear el perfil de la persona nueva y cruzar la rotación.
- ¿Los unos 40 manuales y procedimientos de seguridad están en formato digital y el cliente puede entregarlos para el asistente? Opciones: sí, todos en PDF o Word; parte en PDF o Word y parte en papel o escaneados; no, se tienen que digitalizar antes; solo algunos, los vigentes. Hasta confirmarlo, no se estima: asistente en la tablet que responde solo con los manuales de seguridad, cita la fuente y deriva al supervisor cuando no hay respuesta.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de la aplicación en dos canteras con acompañamiento a supervisores y personal: depende de algo que la reunión no decidió.
- ¿Cuántos supervisores hay en cada cantera y quién administrará sus cuentas en Microsoft 365?
- ¿Qué fecha exacta de inicio tiene la próxima temporada de contratación, y cuántas personas nuevas entrarían en la primera semana?

**Llamada 8**
- ¿Qué sistema HRIS usan y qué datos necesita leer o escribir la aplicación? Opciones: solo lectura de empleados desde un HRIS con API sencilla; lectura de empleados, puestos y estructura desde un HRIS con API estándar; lectura y escritura de empleados y datos de nómina; no hace falta integrar el HRIS. Hasta confirmarlo, no se estima: cruzar la rotación de los primeros 90 días por cantera y por supervisor; lectura de datos de empleados desde el HRIS de la empresa.
- ¿El piloto en dos canteras es la primera fase antes de desplegar en las nueve canteras, o el despliegue es completo desde el inicio? Opciones: piloto en dos canteras y después el resto de canteras; despliegue en las nueve canteras desde el inicio. Hasta confirmarlo, no se estima: piloto de incorporación en dos canteras, con acompañamiento en sus sedes y preparación del despliegue.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué idioma están los manuales de seguridad y procedimientos, y cuántos están solo en papel o como PDF escaneado?
- ¿Cuántas tablets hay en cada cantera y qué sistema operativo y navegador usan?
- ¿Cuántas palabras tienen los materiales que hay que tener en inglés y en español?

**Llamada 9**
- ¿El piloto cubre solo dos canteras o todas las nueve desde el inicio? Opciones: piloto en dos canteras; todas las nueve canteras desde el inicio.
- ¿Qué datos de personas se leen o escriben en el HRIS? Opciones: no se integra con el HRIS: alta manual; solo lectura de empleados; lectura y escritura de empleados y datos de nómina. Hasta confirmarlo, no se estima: cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor.
- Formación en riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué idioma están los 40 manuales de seguridad y procedimientos: inglés, español o ambos?
- ¿Los 40 manuales y procedimientos pueden entregarse en formato digital, como PDF o Word, y están vigentes?

**Llamada 10**
- ¿Qué datos del HRIS se pueden leer por API? Opciones: solo empleados y su supervisor; empleados, supervisor, altas, bajas e historial de puestos; otros datos, a confirmar con el proveedor del HRIS. Hasta confirmarlo, no se estima: cruce de la rotación por cantera y por supervisor con el seguimiento de la incorporación; lectura de empleados, supervisor y estructura desde el HRIS.
- ¿En qué dos canteras se hace el piloto y cuándo empieza? Opciones: dos canteras elegidas por el cliente, antes de la temporada de contratación; dos canteras elegidas por la consultora, antes de la temporada de contratación; piloto aplazado a después de la temporada. Hasta confirmarlo, no se estima: piloto en dos canteras con acompañamiento a los usuarios y preparación del despliegue.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué idioma están los unos 40 manuales y procedimientos de seguridad, y están actualizados?
- ¿Quién prepara los videos y los cuestionarios de los módulos de la Parte 46: el equipo del cliente o la consultora a partir de su material?
