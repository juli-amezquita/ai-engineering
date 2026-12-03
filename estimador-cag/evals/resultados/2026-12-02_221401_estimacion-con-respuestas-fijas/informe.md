# Consistencia: estimacion-con-respuestas-fijas

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: sí, huella 2eb82c560966
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 59bb5d1f650c · commit 1c3de36 con cambios sin commit en app/
- Fecha: 2026-12-02T22:14:01
- Llamadas válidas: 10 de 10 · costo total 0.1185 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 2,205 | 2,160 | 2,083 | 2,558 | 23 % | 7 % |
| Precio (USD) | 321,736 | 317,574 | 303,953 | 365,080 | 20 % | 6 % |
| Semanas | 19 | 17 | 17 | 22 | 29 % | 11 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| Backend | 10 de 10 | 506 | 449 | 621 | 55 |
| QA | 10 de 10 | 242 | 203 | 336 | 48 |
| Frontend | 10 de 10 | 318 | 289 | 375 | 24 |
| Full-stack | 1 de 10 | 6 | 0 | 64 | 20 |
| Consultoría de RR. HH. | 10 de 10 | 129 | 94 | 146 | 16 |
| Liderazgo técnico | 10 de 10 | 251 | 238 | 279 | 13 |
| Gestión de proyecto | 10 de 10 | 142 | 130 | 161 | 13 |
| Ingeniería de datos | 10 de 10 | 125 | 116 | 132 | 7 |
| Diseño UX/UI | 10 de 10 | 258 | 248 | 270 | 6 |
| DevOps | 10 de 10 | 98 | 93 | 111 | 5 |
| Ciencia de datos | 10 de 10 | 18 | 16 | 24 | 4 |
| IA / ML | 10 de 10 | 111 | 111 | 111 | 0 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2,088 | 303,953 | 17 (17) | 17 | 18 | 4 | no | 0 |
| 2 | 2,177 | 319,201 | 17 (17) | 17 | 18 | 5 | sí | 0 |
| 3 | 2,129 | 314,267 | 17 (17) | 17 | 18 | 3 | no | 0 |
| 4 | 2,142 | 315,947 | 20 (17) | 17 | 18 | 3 | no | 1 |
| 5 | 2,253 | 331,752 | 21 (17) | 17 | 18 | 3 | no | 1 |
| 6 | 2,083 | 309,091 | 17 (17) | 17 | 18 | 4 | no | 0 |
| 7 | 2,277 | 325,113 | 17 (17) | 17 | 19 | 5 | no | 0 |
| 8 | 2,258 | 326,626 | 21 (17) | 17 | 17 | 3 | no | 2 |
| 9 | 2,558 | 365,080 | 22 (17) | 17 | 20 | 4 | no | 1 |
| 10 | 2,086 | 306,325 | 17 (17) | 17 | 19 | 5 | no | 0 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 10 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 18.2 | 13.7 | 17.7 % | 3.4 | 4.2 | 3 |
| 2 | 17 | 18.5 | 13.9 | 16.9 % | 3.5 | 4.1 | 2 |
| 3 | 17 | 18.4 | 13.8 | 17.5 % | 3.4 | 3.8 | 2 |
| 4 | 20 | 18.4 | 13.8 | 17.1 % | 2.9 | 3.3 | 4 |
| 5 | 21 | 18.7 | 14.0 | 16.2 % | 3.0 | 3.5 | 4 |
| 6 | 17 | 18.2 | 13.7 | 17.5 % | 3.4 | 4.0 | 2 |
| 7 | 17 | 18.8 | 14.1 | 15.8 % | 3.7 | 4.2 | 3 |
| 8 | 21 | 18.7 | 14.1 | 16.3 % | 3.0 | 3.4 | 5 |
| 9 | 22 | 19.6 | 14.7 | 14.9 % | 3.2 | 4.0 | 4 |
| 10 | 17 | 18.2 | 13.7 | 18.1 % | 3.4 | 3.7 | 3 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los unos 40 documentos de seguridad y procedimientos, en PDF, Word o páginas web, y en qué idioma?
- ¿Quién mantiene al día los manuales cuando cambian, y con qué frecuencia?
- ¿Las encuestas de seguimiento a los 30, 60 y 90 días son anónimas o identificadas?

**Llamada 2**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Cuál es el sistema de RR. HH. exacto que usan y podemos tener acceso de prueba a su API antes del descubrimiento?
- ¿Cuáles de los 40 documentos de seguridad están en formato digital, están actualizados y en qué idioma están?
- ¿Cuántas tablets hay en cada cantera, qué sistema operativo tienen y qué versión del navegador?
- ¿Cuánto tiempo deben conservarse los certificados 5000-23 y las licencias o fotos que cargue el personal?

**Llamada 3**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema operativo y versión tienen las tablets de las casetas de las canteras?
- ¿Cuántos supervisores y gerentes de EHS usarán la tablet y el panel en cada cantera?

**Llamada 4**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los 40 manuales de seguridad y procedimientos (PDF, Word u otro) y en qué idioma están escritos?
- ¿Cuántas personas tienen hoy formación MSHA registrada en papel que habría que cargar en la plataforma, y desde qué fecha tienen los registros?

**Llamada 5**
- Formación de riesgos del lugar para contratistas que entran a las canteras, en la misma app: se mencionó como deseable, sin decidirlo.
- ¿Cuáles dos canteras serán el piloto?
- ¿Quién en el cliente aprueba los contenidos de la Parte 46 y los manuales antes de publicarlos en la app?

**Llamada 6**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Cuántas tablets tiene cada cantera y qué sistema operativo usan?
- ¿En qué formato y en qué idioma están los unos 40 manuales de seguridad y procedimientos?
- ¿En qué semana del proyecto entregarán los contenidos de formación de las tareas del piloto?

**Llamada 7**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos (PDF, Word o páginas web), y en qué idioma están escritos?
- ¿Cuál es el sistema de RR. HH. que usan exactamente, para confirmar que su API permite leer altas, bajas y cambios de jefe?
- ¿Quién en su empresa aprueba los contenidos de formación antes de publicarlos, y en qué plazo puede hacerlo?
- ¿Con cuántos días de antelación quiere que la plataforma avise del vencimiento del reciclaje anual de cada persona?

**Llamada 8**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué dos canteras participarán en el piloto y en qué orden se pondrán en marcha las otras siete?
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos, y en qué idioma están escritos?

**Llamada 9**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Cuáles son las dos canteras del piloto?
- ¿Quién aprueba los contenidos de seguridad antes de que se publiquen a las personas nuevas?
- ¿Cuántas tablets hay en cada cantera y en cuántas casetas se usarán?

**Llamada 10**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿En qué formato están los 40 manuales de seguridad y procedimientos: PDF, Word, páginas web u otros?
- ¿Cuáles son las dos canteras del piloto?
- ¿Cuántas tablets hay en cada caseta, qué sistema operativo tienen y qué versión?
- ¿En qué fecha quieren empezar el proyecto?
