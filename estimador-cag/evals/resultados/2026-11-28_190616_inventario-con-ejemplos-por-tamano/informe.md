# Consistencia del inventario: inventario-con-ejemplos-por-tamano

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Modelo: claude-haiku-5-5 · prompt 6c4946bd759a · commit fe59a0d con cambios sin commit en app/
- Fecha: 2026-11-28T19:06:16
- Llamadas válidas: 10 de 10 · costo total 0.0450 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,761 | 1,784 | 1,470 | 2,025 | 38 % | 9 % |
| Horas del catálogo | 849 | 864 | 660 | 1,068 | 62 % | 14 % |
| Horas a revisar (del modelo) | 136 | 130 | 102 | 192 | 88 % | 24 % |
| Requisitos acordados | 10 | 10 | 9 | 12 | 33 % | 8 % |
| Requisitos no acordados | 2 | 2 | 1 | 3 | 200 % | 27 % |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 17 semanas en 10 de 10.

**Horas que faltaban:** 1 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes acordados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 7 de 10 | M ×7 | 0-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Modo sin conexión y sincronización | 10 de 10 | M ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×10 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 6 de 10 | M ×2, S ×4 | 0-1 |
| Paneles y reportes | 10 de 10 | M ×4, S ×6 | 1-1 |
| Analítica de personas con historial | 10 de 10 | M ×8, S ×2 | 1-1 |
| Encuestas a empleados | 10 de 10 | S ×10 | 1-1 |
| Asistente con IA sobre documentos propios (RAG) | 10 de 10 | M ×7, S ×3 | 1-1 |
| Documentos generados y firmas en pantalla | 10 de 10 | M ×9, S ×2 | 1-2 |
| Formación de usuarios y gestión del cambio | 1 de 10 | M ×1 | 0-1 |

## Cada llamada

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Acordados | Opcionales | Condicionados | Excluidos | Decisiones abiertas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,705 | 840 | 104 | 11 | 1 | 1 | 0 | 3 |
| 2 | web | 2,025 | 1,068 | 113 | 11 | 1 | 1 | 0 | 2 |
| 3 | web | 1,810 | 920 | 102 | 11 | 1 | 1 | 0 | 4 |
| 4 | web | 1,856 | 888 | 168 | 11 | 1 | 1 | 0 | 4 |
| 5 | web | 1,932 | 920 | 192 | 12 | 1 | 0 | 0 | 1 |
| 6 | web | 1,586 | 708 | 148 | 10 | 1 | 1 | 0 | 2 |
| 7 | web | 1,778 | 888 | 110 | 10 | 2 | 1 | 0 | 2 |
| 8 | web | 1,789 | 840 | 166 | 10 | 1 | 1 | 0 | 3 |
| 9 | web | 1,656 | 760 | 148 | 9 | 1 | 1 | 0 | 1 |
| 10 | web | 1,470 | 660 | 110 | 10 | 1 | 2 | 0 | 3 |

## Lo que no se acordó y las decisiones abiertas

**Llamada 1**
- condicionado: Piloto de la incorporación en dos canteras, con formación de usuarios y preparación del despliegue
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Tecnología de la aplicación para tablet: web instalable o app nativa (se asume: web instalable)
- Decisión abierta: Datos que se leen del HRIS (se asume: empleados e historial de puestos y jefes)
- Decisión abierta: Alcance del primer despliegue (se asume: piloto en dos canteras)

**Llamada 2**
- condicionado: Piloto en dos canteras con formación y acompañamiento de los usuarios
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: ¿Qué HRIS usa el cliente y qué datos se leen para el análisis de rotación? (se asume: Leer empleados, cantera, supervisor y fechas de alta y baja)
- Decisión abierta: ¿Se despliega en las nueve canteras después del piloto en dos? (se asume: Piloto en dos canteras y después despliegue en las nueve)

**Llamada 3**
- condicionado: Acompañamiento de un piloto en dos canteras, con formación de usuarios y preparación del despliegue.
- opcional: Módulo de formación en riesgos del lugar para contratistas que entran a las canteras.
- Decisión abierta: Qué sistema HRIS usan y si la integración solo lee empleados o también escribe (se asume: solo lectura de empleados)
- Decisión abierta: Si la formación de riesgos del lugar para contratistas entra en la estimación (se asume: no)
- Decisión abierta: Si el asistente de manuales debe funcionar sin conexión (se asume: sí, con los manuales en la tablet)
- Decisión abierta: Si se empieza con un piloto en dos canteras o se pasa directo a todas (se asume: piloto en dos canteras)

**Llamada 4**
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- condicionado: Piloto en dos canteras con acompañamiento a la formación y al cambio
- Decisión abierta: Si el despliegue empieza con un piloto en dos canteras o en todas (se asume: despliegue en las nueve canteras)
- Decisión abierta: Si el contenido de formación de contratistas entra en el alcance (se asume: excluir formación de contratistas)
- Decisión abierta: Si el asistente de manuales funciona sin conexión en las canteras o solo con conexión (se asume: con conexión)
- Decisión abierta: Qué sistema HRIS usa el cliente y qué objetos expone su API (se asume: API estándar de solo lectura de empleados)

**Llamada 5**
- opcional: Formación en riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Alcance del despliegue tras el piloto (se asume: solo piloto en dos canteras)

**Llamada 6**
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- condicionado: Acompañamiento del piloto en dos canteras: formación de usuarios y preparación del despliegue
- Decisión abierta: Alcance del primer despliegue: piloto en dos canteras o en todas (se asume: piloto en dos canteras)
- Decisión abierta: Tipo de acceso al sistema de RR. HH. actual (se asume: API sencilla, solo lectura de empleados)

**Llamada 7**
- condicionado: Integracion con el HRIS existente para leer los datos de empleados
- opcional: Piloto de acompanamiento en dos canteras antes del despliegue
- opcional: Formacion de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Que sistema HRIS se usa y que datos se leen o escriben desde la aplicacion (se asume: Lectura de empleados por API estandar)
- Decisión abierta: Si el despliegue sera un piloto en dos canteras o en las nueve canteras (se asume: Despliegue en nueve canteras)

**Llamada 8**
- condicionado: Acompañamiento de un piloto en dos canteras: formación de supervisores y preparación del despliegue
- opcional: Formación en riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Tecnología de la app para tablet: web instalable o app nativa (se asume: web instalable)
- Decisión abierta: Cómo llegan las altas y bajas de personal a la app y al análisis de rotación (se asume: Carga manual de altas y bajas)
- Decisión abierta: Alcance del despliegue: piloto en dos canteras o todas las canteras desde el inicio (se asume: Piloto en dos canteras)

**Llamada 9**
- condicionado: Piloto de la aplicación en dos canteras, con formación de usuarios y acompañamiento en sus sedes
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Alcance del despliegue de la aplicación de incorporación (se asume: Las nueve canteras)

**Llamada 10**
- condicionado: Leer empleados y sus altas y bajas desde el HRIS de la empresa, que tiene API
- condicionado: Piloto de la app en dos de las nueve canteras, con acompañamiento y formación de usuarios
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras, en el mismo tipo de curso
- Decisión abierta: Qué HRIS usa el cliente y si se lee desde la app (se asume: Leer el HRIS actual por su API)
- Decisión abierta: Alcance del despliegue tras el piloto (se asume: Piloto en dos canteras)
- Decisión abierta: Incluir la formación de riesgos para contratistas en la primera versión (se asume: No, en una fase posterior)

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 104 h
- Documentos generados y firmas en pantalla (M): Generar el certificado 5000-23 automáticamente, guardarlo y permitir que el supervisor firme en la tablet: 26 h
- Encuestas a empleados (S): Seguimiento a los 30, 60 y 90 días de la incorporación con una encuesta corta: 24 h
- Analítica de personas con historial (M): Cruzar los resultados del seguimiento con la rotación por cantera y por supervisor, con historial de altas, bajas y cambios de jefe: 54 h

**Llamada 2:** 113 h
- Documentos generados y firmas en pantalla (M): Generar el certificado 5000-23 automáticamente, firmarlo en pantalla y guardarlo: 42 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona nueva, con resultados agregados: 21 h
- Analítica de personas con historial (M): Historial de altas y bajas con indicadores de rotación por cantera y por supervisor: 50 h

**Llamada 3:** 102 h
- Documentos generados y firmas en pantalla (M): Certificado 5000-23 generado automáticamente, firmado en la tablet por el supervisor y guardado.: 32 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días, con resultados agregados.: 22 h
- Analítica de personas con historial (M): Cruce de la rotación por cantera y por supervisor, con la historia de altas y bajas de cada persona.: 48 h

**Llamada 4:** 168 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo: 64 h
- Documentos generados y firmas en pantalla (M): Generación automática y guardado del certificado 5000-23: 16 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 36 h
- Analítica de personas con historial (M): Cruce de la encuesta y la rotación por cantera y por supervisor, con historia de altas y bajas: 52 h

**Llamada 5:** 192 h
- Documentos generados y firmas en pantalla (M): Certificado 5000-23 generado automáticamente, guardado y firmado en pantalla por el supervisor: 56 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona contratada: 28 h
- Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor con el historial de altas y bajas: 76 h
- Formación de usuarios y gestión del cambio (M): Acompañamiento del piloto en dos canteras y formación de supervisores para el despliegue: 32 h

**Llamada 6:** 148 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla por el supervisor y generación automática del certificado 5000-23, guardado en el sistema: 60 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de cada persona nueva: 24 h
- Analítica de personas con historial (M): Cruce de la rotación por cantera y por supervisor con la historia de altas y bajas de cada persona: 64 h
- Completada en una segunda llamada: Firma en pantalla por el supervisor y generación automática del certificado 5000-23, guardado en el sistema

**Llamada 7:** 110 h
- Documentos generados y firmas en pantalla (S): Certificado 5000-23 generado automaticamente, guardado y firmado por el supervisor en la pantalla de la tablet: 26 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 dias, con resultados agregados: 20 h
- Analítica de personas con historial (M): Cruce de la rotacion con el historial de cada persona por cantera y por supervisor: 64 h

**Llamada 8:** 166 h
- Documentos generados y firmas en pantalla (S): Marcado de la formación de cada tarea y firma del supervisor en la tablet, con generación y guardado automático del certificado 5000-23: 58 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días, con envío programado y resultados agregados: 44 h
- Analítica de personas con historial (S): Análisis de la rotación por cantera y por supervisor a partir de la historia de altas y bajas de cada persona, cruzado con las encuestas de seguimiento: 64 h

**Llamada 9:** 148 h
- Documentos generados y firmas en pantalla (M): Firma del supervisor en la tablet y generación automática del certificado MSHA 5000-23, guardado en el sistema: 44 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días desde la contratación: 26 h
- Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor, a partir del historial de altas, bajas y cambios de jefe: 78 h

**Llamada 10:** 110 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado: 34 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días, con resultados agregados: 22 h
- Analítica de personas con historial (S): Cruce de la rotación por cantera y por supervisor con el historial de altas y bajas: 54 h
