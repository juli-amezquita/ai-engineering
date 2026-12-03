# Consistencia del inventario: alcance-despues-canteras

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Modelo: claude-haiku-5-5 · prompt 440c94a33285 · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T19:46:37
- Llamadas válidas: 10 de 10 · costo total 0.0474 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,603 | 1,722 | 1,254 | 1,824 | 45 % | 13 % |
| Horas del catálogo | 771 | 888 | 488 | 888 | 82 % | 21 % |
| Horas a revisar (del modelo) | 98 | 98 | 60 | 144 | 140 % | 27 % |
| Requisitos estimados | 9 | 9 | 8 | 10 | 25 % | 6 % |
| Requisitos por confirmar | 4 | 4 | 3 | 5 | 67 % | 18 % |
| Preguntas por confirmar | 2 | 2 | 1 | 3 | 200 % | 42 % |
| Preguntas con una opción supuesta | 0 | 0 | 0 | 0 | — | — |
| Acordados que dependen de una pregunta | 1 | 1 | 0 | 2 | — | 52 % |
| Estimados con una frase dudosa | 0 | 0 | 0 | 1 | — | 316 % |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 17 semanas en 10 de 10.

**Horas que faltaban:** 0 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×8, S ×2 | 1-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Modo sin conexión y sincronización | 10 de 10 | M ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 9 de 10 | M ×9 | 0-1 |
| Paneles y reportes | 10 de 10 | M ×10 | 1-1 |
| Analítica de personas con historial | 2 de 10 | M ×2 | 0-1 |
| Encuestas a empleados | 10 de 10 | M ×2, S ×8 | 1-1 |
| Asistente con IA sobre documentos propios (RAG) | 8 de 10 | M ×7, S ×1 | 0-1 |
| Documentos generados y firmas en pantalla | 9 de 10 | M ×8, S ×1 | 0-1 |
| Formación de usuarios y gestión del cambio | 1 de 10 | M ×1 | 0-1 |
| A medida | 2 de 10 | M ×2 | 0-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,506 | 696 | 101 | 9 | 4 | 0 | 3 | 0 | 1 | 0 |
| 2 | web | 1,756 | 888 | 94 | 9 | 4 | 0 | 1 | 0 | 1 | 0 |
| 3 | web | 1,303 | 528 | 118 | 8 | 4 | 0 | 3 | 0 | 2 | 0 |
| 4 | web | 1,710 | 888 | 60 | 9 | 3 | 0 | 2 | 0 | 1 | 0 |
| 5 | web | 1,735 | 888 | 78 | 9 | 3 | 0 | 1 | 0 | 1 | 0 |
| 6 | web | 1,756 | 888 | 94 | 9 | 3 | 0 | 2 | 0 | 1 | 0 |
| 7 | web | 1,254 | 488 | 122 | 9 | 5 | 0 | 3 | 0 | 2 | 0 |
| 8 | web | 1,420 | 668 | 65 | 9 | 4 | 0 | 3 | 0 | 1 | 0 |
| 9 | web | 1,770 | 888 | 104 | 10 | 4 | 0 | 2 | 0 | 1 | 0 |
| 10 | web | 1,824 | 888 | 144 | 10 | 3 | 0 | 1 | 0 | 0 | 1 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Pregunta 1: ¿Qué datos del HRIS hay que leer y escribir para la incorporación (solo empleados, o también estructura y nómina)? Opciones: Solo leer datos de empleados; Leer y escribir datos de empleados; Leer también estructura y nómina; Otra combinación.
- Pregunta 2: ¿El alcance es solo el piloto en dos canteras o también el despliegue en las nueve canteras y las tres plantas? Opciones: Solo piloto en dos canteras; Piloto y después las nueve canteras y plantas; Piloto en dos canteras con despliegue a decidir después.
- Pregunta 3: ¿Quién produce los módulos de la Parte 46, los videos y los cuestionarios? Opciones: El cliente; La consultora; Un proveedor externo de formación MSHA; Entre cliente y consultora.
- Por confirmar (depende de la pregunta 3): Módulos de formación de la Parte 46 de MSHA en inglés y español, con videos cortos y cuestionarios para personas nuevas
- Por confirmar (depende de la pregunta 1): Lectura o escritura de datos de incorporación en el HRIS
- Por confirmar (depende de la pregunta 2): Piloto de la aplicación en dos canteras, con acompañamiento a los supervisores y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 2**
- Pregunta 1: ¿Qué datos del HRIS se pueden leer o escribir por su API? Opciones: Solo lectura de empleados; Lectura y escritura de empleados; Lectura y escritura de empleados y nómina; No conectar con el HRIS en esta fase.
- Por confirmar (depende de la pregunta 1): Cruce de la rotación por cantera y por supervisor para medir si la incorporación funciona
- Por confirmar (depende de la pregunta 1): Leer datos de empleados del HRIS para la incorporación, si se decide conectarlo
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (condicionado): Piloto en dos canteras antes del despliegue general

**Llamada 3**
- Pregunta 1: ¿Cómo será el despliegue: piloto en dos canteras y luego el resto, o todas las canteras desde el inicio? Opciones: Piloto en dos canteras y luego el resto; Todas las canteras desde el inicio.
- Pregunta 2: ¿En qué formato e idioma están los unos 40 manuales y procedimientos de seguridad? Opciones: PDF con texto seleccionable en español; PDF con texto seleccionable en inglés; Mezcla de formatos o idiomas, incluidos documentos escaneados.
- Pregunta 3: ¿La firma en pantalla del supervisor en tablet es válida para el formulario MSHA 5000-23, o hace falta firma manuscrita? Opciones: Válida la firma electrónica en pantalla; Hace falta firma manuscrita; la app solo genera el documento.
- Por confirmar (depende de la pregunta 3): Certificado MSHA 5000-23 generado automáticamente, guardado, y firmado por el supervisor en pantalla
- Por confirmar (depende de la pregunta 2): Asistente en la tablet que responde a partir de los manuales y procedimientos de seguridad, citando el documento de origen y derivando al supervisor cuando no hay respuesta
- Por confirmar (depende de la pregunta 1): Piloto de la aplicación en dos canteras, con acompañamiento a supervisores y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 4**
- Pregunta 1: ¿Qué sistema de RR. HH. usan y qué datos de empleados, puestos y altas y bajas se pueden leer de él? Opciones: BambooHR; Rippling; Gusto; UKG; ADP; Workday; SAP SuccessFactors; Otro con API estándar; No se pueden leer datos del sistema.
- Pregunta 2: ¿El lanzamiento cubre las nueve canteras desde el inicio o empieza como piloto en dos canteras? Opciones: Piloto en dos canteras y luego ampliar a las nueve; Las nueve canteras desde el inicio.
- Por confirmar (depende de la pregunta 1): Cruce de los resultados de la encuesta y la rotación por cantera y por supervisor
- Por confirmar (depende de la pregunta 2): Piloto de la incorporación en dos canteras con acompañamiento de formación y gestión del cambio
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 5**
- Pregunta 1: ¿Qué sistema de RR. HH. o nómina usan, y qué datos de empleados hay que leer de su API? Opciones: BambooHR; Rippling; Gusto; UKG; ADP; Workday; SAP SuccessFactors; Otro.
- Por confirmar (depende de la pregunta 1): Cruce de la rotación con la historia de cada persona por cantera y por supervisor
- Por confirmar (condicionado): Piloto de la aplicación en dos canteras con acompañamiento en sus sedes
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 6**
- Pregunta 1: ¿Qué datos del HRIS se pueden leer para cruzar la rotación por cantera y por supervisor? Opciones: Solo empleados y cantera; Empleados más historial de altas, bajas y cambios de supervisor; Ninguno: los datos se cargan a mano.
- Pregunta 2: ¿El alcance inicial es el piloto en dos canteras o todas las canteras y plantas desde el principio? Opciones: Piloto en dos canteras y luego el resto; Todas las nueve canteras y tres plantas desde el inicio.
- Por confirmar (depende de la pregunta 1): Cruce de la rotación en los primeros 90 días por cantera y por supervisor
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (depende de la pregunta 2): Piloto en dos canteras con formación de usuarios y acompañamiento en sus sedes

**Llamada 7**
- Pregunta 1: ¿Qué sistema de RR. HH. o nómina usan como HRIS? Opciones: BambooHR; Rippling; Gusto; UKG; ADP; Workday; SAP SuccessFactors; Otro sistema con API estándar (indicar cuál).
- Pregunta 2: ¿El primer lanzamiento es un piloto en dos canteras o se despliega en las nueve canteras desde el inicio? Opciones: Piloto en dos canteras y después el resto; Todas las canteras desde el primer lanzamiento.
- Pregunta 3: ¿En qué formato están los unos 40 manuales de seguridad y procedimientos? Opciones: PDF con texto seleccionable; Word u otros documentos editables; PDF escaneado sin texto; Mezcla de formatos.
- Por confirmar (depende de la pregunta 3): Asistente en la tablet que responde solo con los manuales de seguridad y procedimientos, cita la fuente y deriva al supervisor cuando no hay respuesta
- Por confirmar (depende de la pregunta 1): Análisis de la rotación de personas nuevas por cantera y por supervisor, cruzado con las encuestas de seguimiento
- Por confirmar (depende de la pregunta 1): Conexión con el HRIS para leer los datos de las personas contratadas
- Por confirmar (depende de la pregunta 2): Piloto de la app en dos canteras con acompañamiento a supervisores y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 8**
- Pregunta 1: ¿Quién prepara los módulos de la Parte 46 y los videos cortos en inglés y español? Opciones: El cliente los aporta; La consultora los produce; Un proveedor externo los produce.
- Pregunta 2: ¿Qué datos del HRIS se pueden leer por API: altas, bajas, cambios de puesto y de jefe? Opciones: Todos: altas, bajas, cambios de puesto y de jefe; Solo altas y bajas; La API no guarda historial.
- Pregunta 3: ¿El piloto en dos canteras es una primera fase antes de desplegar en las nueve canteras? Opciones: Sí: piloto en dos canteras y después el resto; No: desplegar en las nueve canteras desde el inicio; Otra opción.
- Por confirmar (depende de la pregunta 2): Análisis de rotación por cantera y por supervisor a partir del historial de cada persona (altas, bajas, cambios de puesto y de jefe)
- Por confirmar (depende de la pregunta 2): Lectura de empleados, puestos e historial desde el HRIS por API para alimentar el análisis de rotación
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (depende de la pregunta 3): Piloto en dos canteras con formación de supervisores y preparación del despliegue

**Llamada 9**
- Pregunta 1: ¿Qué HRIS usan y qué datos de empleados (cantera, supervisor, historial de altas, bajas y cambios de supervisor) se pueden leer por su API? Opciones: Empleados activos y su cantera y supervisor actuales, sin historial; Empleados con historial de altas, bajas y cambios de supervisor; El HRIS no tiene esos datos y habría que cargarlos a mano.
- Pregunta 2: ¿El piloto se hace en dos canteras antes del despliegue en las nueve, y cuáles son esas dos canteras? Opciones: Piloto en dos canteras antes del despliegue en las nueve; Despliegue en las nueve canteras sin piloto; Piloto en dos canteras, que se elegirán más adelante.
- Por confirmar (depende de la pregunta 1): Cruce de la rotación por cantera y por supervisor con el historial de cada persona
- Por confirmar (depende de la pregunta 1): Lectura de empleados, cantera y supervisor desde el HRIS por API
- Por confirmar (depende de la pregunta 2): Piloto en dos canteras de la formación, la firma y el seguimiento, con acompañamiento a los supervisores
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 10**
- Pregunta 1: ¿Qué sistema de RR. HH. usan y qué datos hay que leer o escribir desde la app? Opciones: Solo lectura de empleados; Lectura y escritura de empleados; Datos de nómina; Estructura organizativa y puestos.
- Por confirmar (depende de la pregunta 1): Lectura de datos de empleados del HRIS para dar de alta a la persona nueva
- Por confirmar (depende de la pregunta 1): Cruce de la rotación de los nuevos por cantera y por supervisor con el historial de altas y bajas
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Frase dudosa («podríamos»): Piloto de la app en dos canteras

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 101 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y se genera y guarda el certificado 5000-23: 30 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada nueva persona: 21 h
- Analítica de personas con historial (M): Cruce de los resultados del seguimiento con la rotación por cantera y por supervisor: 50 h

**Llamada 2:** 94 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado: 64 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días desde la incorporación: 30 h

**Llamada 3:** 118 h
- Encuestas a empleados (M): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada nueva persona: 38 h
- Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor, cruzado con el seguimiento de las nuevas personas: 80 h

**Llamada 4:** 60 h
- Documentos generados y firmas en pantalla (M): Generación automática del certificado MSHA 5000-23 y firma del supervisor en pantalla, con almacenamiento del certificado: 36 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con resultados agregados: 24 h

**Llamada 5:** 78 h
- Documentos generados y firmas en pantalla (M): Certificado 5000-23 generado automáticamente, firmado en pantalla por el supervisor y guardado: 38 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días: 40 h

**Llamada 6:** 94 h
- Documentos generados y firmas en pantalla (M): Firma del supervisor en la tablet y generación automática y guardado del certificado 5000-23: 66 h
- Encuestas a empleados (M): Encuesta corta de seguimiento a los 30, 60 y 90 días con resultados agregados: 28 h

**Llamada 7:** 122 h
- A medida (M): Registro de la formación de cada tarea que el supervisor marca en la tablet antes de que la persona la haga: 46 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla del supervisor y generación automática y guardado del certificado 5000-23 de MSHA: 48 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de cada persona contratada: 28 h

**Llamada 8:** 65 h
- Documentos generados y firmas en pantalla (S): Generación automática del certificado de formación MSHA 5000-23 y firma del supervisor en la tablet, con almacenamiento del documento: 36 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona incorporada, con resultados agregados: 29 h

**Llamada 9:** 104 h
- Documentos generados y firmas en pantalla (M): Generación automática del certificado 5000-23 y su firma en pantalla por el supervisor, con almacenamiento: 40 h
- A medida (M): Registro en la tablet de la formación de cada tarea por parte del supervisor, con su firma: 26 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días desde la contratación: 38 h

**Llamada 10:** 144 h
- Documentos generados y firmas en pantalla (M): Marcado de la formación de cada tarea por el supervisor en la tablet, con firma en pantalla y certificado 5000-23 generado y guardado automáticamente: 70 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 34 h
- Formación de usuarios y gestión del cambio (M): Piloto de la app en dos canteras: 40 h
