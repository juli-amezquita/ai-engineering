# Consistencia del inventario: inventario-sin-ejemplos-por-tamano

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Modelo: claude-haiku-5-5 · prompt b92849651e4d · commit fe59a0d
- Fecha: 2026-11-28T19:04:32
- Llamadas válidas: 10 de 10 · costo total 0.0430 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,833 | 1,846 | 1,648 | 1,988 | 21 % | 6 % |
| Horas del catálogo | 898 | 888 | 792 | 1,028 | 30 % | 8 % |
| Horas a revisar (del modelo) | 141 | 117 | 84 | 306 | 264 % | 45 % |
| Requisitos acordados | 11 | 11 | 10 | 12 | 20 % | 6 % |
| Requisitos no acordados | 2 | 2 | 0 | 3 | — | 41 % |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 17 semanas en 10 de 10.

**Horas que faltaban:** 0 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes acordados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×5, S ×5 | 1-1 |
| Carga de archivos y multimedia | 1 de 10 | S ×1 | 0-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Modo sin conexión y sincronización | 10 de 10 | M ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×9, S ×1 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 4 de 10 | M ×1, S ×3 | 0-1 |
| Paneles y reportes | 10 de 10 | M ×9, S ×1 | 1-1 |
| Analítica de personas con historial | 10 de 10 | M ×9, S ×1 | 1-1 |
| Encuestas a empleados | 10 de 10 | S ×10 | 1-1 |
| Asistente con IA sobre documentos propios (RAG) | 10 de 10 | M ×10 | 1-1 |
| Documentos generados y firmas en pantalla | 10 de 10 | M ×8, S ×2 | 1-1 |
| Formación de usuarios y gestión del cambio | 1 de 10 | S ×1 | 0-1 |
| A medida | 2 de 10 | M ×1, S ×1 | 0-1 |

## Cada llamada

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Acordados | Opcionales | Condicionados | Excluidos | Decisiones abiertas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,779 | 848 | 151 | 11 | 1 | 1 | 0 | 3 |
| 2 | web | 1,783 | 888 | 114 | 10 | 1 | 2 | 0 | 2 |
| 3 | web | 1,988 | 848 | 306 | 11 | 1 | 2 | 0 | 3 |
| 4 | web | 1,978 | 1,028 | 118 | 11 | 1 | 1 | 0 | 1 |
| 5 | web | 1,903 | 968 | 123 | 11 | 0 | 0 | 0 | 2 |
| 6 | web | 1,648 | 792 | 110 | 11 | 1 | 1 | 0 | 1 |
| 7 | web | 1,870 | 888 | 178 | 10 | 1 | 1 | 0 | 1 |
| 8 | web | 1,867 | 948 | 116 | 12 | 1 | 1 | 0 | 1 |
| 9 | web | 1,826 | 928 | 106 | 11 | 1 | 1 | 0 | 3 |
| 10 | web | 1,689 | 848 | 84 | 10 | 1 | 1 | 0 | 2 |

## Lo que no se acordó y las decisiones abiertas

**Llamada 1**
- condicionado: Lectura de datos de empleados, puestos y jefes desde el HRIS de la empresa, para el cruce de rotación
- opcional: Acompañamiento de un piloto en dos canteras, con formación de usuarios y preparación del despliegue
- Decisión abierta: ¿Se incluye la formación de riesgos del lugar para contratistas? (se asume: No, fuera de esta fase)
- Decisión abierta: ¿Qué HRIS usan y qué datos se leen para el cruce de rotación? (se asume: Lectura de empleados, puestos y jefes)
- Decisión abierta: ¿El piloto cubre dos canteras o despliegue en todas? (se asume: Piloto en dos canteras)

**Llamada 2**
- condicionado: Lectura de datos de empleados desde el HRIS por API, si se decide
- condicionado: Acompañamiento de un piloto en dos canteras antes del despliegue completo
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras, en el mismo módulo
- Decisión abierta: Cómo llegan los datos de empleados al sistema (se asume: carga manual de listados)
- Decisión abierta: Alcance del primer despliegue (se asume: piloto en dos canteras)

**Llamada 3**
- condicionado: Lectura de datos de empleados desde el HRIS, que tiene API, para la analítica de rotación.
- condicionado: Acompañamiento del piloto en dos canteras y preparación del despliegue.
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras.
- Decisión abierta: ¿El despliegue inicial es un piloto en dos canteras o en todas las canteras? (se asume: piloto en dos canteras)
- Decisión abierta: ¿Se incluye la formación de riesgos del lugar para contratistas? (se asume: excluir)
- Decisión abierta: ¿Qué datos del HRIS se leen para la analítica de rotación? (se asume: solo lectura de empleados)

**Llamada 4**
- condicionado: Piloto de la aplicación en dos canteras, con formación de usuarios y acompañamiento en sus sedes.
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras.
- Decisión abierta: Qué uso se hace del HRIS de la empresa (se asume: Solo lectura de empleados)

**Llamada 5**
- Todo acordado
- Decisión abierta: Alcance de la integración con el HRIS: solo lectura o también escritura (se asume: solo lectura)
- Decisión abierta: Incluir la formación de riesgos del lugar para contratistas que entran a las canteras (se asume: no incluir)

**Llamada 6**
- condicionado: Lectura de datos de empleados del HRIS de la empresa, que tiene API, para el cruce de rotación
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras, dentro de la misma app
- Decisión abierta: De dónde salen los datos de empleados (altas, bajas, cantera y supervisor) para calcular la rotación (se asume: Lectura por API del HRIS)

**Llamada 7**
- condicionado: Piloto en dos canteras con formación y acompañamiento de usuarios
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: Fuente de datos de plantilla para el seguimiento y la rotación (se asume: Carga periódica de archivo desde el HRIS)

**Llamada 8**
- condicionado: Piloto de incorporación en dos canteras
- opcional: Formación de riesgos del lugar para contratistas, si se puede incluir
- Decisión abierta: Alcance del despliegue inicial (se asume: piloto en dos canteras)

**Llamada 9**
- opcional: Curso corto de formación de riesgos del lugar para contratistas que entran a las canteras
- condicionado: Piloto de incorporación en dos canteras, con formación y acompañamiento en sitio
- Decisión abierta: ¿La aplicación de tablet es nativa o web instalable? (se asume: web instalable)
- Decisión abierta: ¿Se hace un piloto en dos canteras antes del despliegue completo? (se asume: piloto en dos canteras)
- Decisión abierta: ¿Qué datos del HRIS se leen o se escriben, y qué sistema es? (se asume: solo lectura de empleados)

**Llamada 10**
- condicionado: Piloto de la formación en dos canteras antes del despliegue completo
- opcional: Formación de riesgos del lugar para contratistas que entran a las canteras
- Decisión abierta: ¿La app necesita funciones del hardware de la tablet? (se asume: web instalable)
- Decisión abierta: ¿Se hace un piloto en dos canteras o el despliegue en todas las canteras? (se asume: piloto en dos canteras)

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 151 h
- A medida (S): Registro de la formación de cada tarea, marcado por el supervisor en la tablet y firmado en ese momento: 35 h
- Documentos generados y firmas en pantalla (S): Generación automática del certificado 5000-23 y firma en pantalla, con almacenamiento: 24 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días para medir la adaptación de los nuevos: 26 h
- Analítica de personas con historial (M): Análisis de rotación por cantera y por supervisor con historial de altas, bajas y cambios de jefe: 66 h

**Llamada 2:** 114 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla del supervisor para la formación de cada tarea, con generación y guardado automático del certificado 5000-23: 46 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 16 h
- Analítica de personas con historial (M): Cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor: 52 h

**Llamada 3:** 306 h
- A medida (M): Registro por el supervisor, en la tablet, de la formación de cada tarea antes de que la persona la haga.: 88 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla del supervisor y generación automática y guardado del certificado 5000-23.: 84 h
- Encuestas a empleados (S): Seguimiento a los 30, 60 y 90 días de la incorporación con una encuesta corta.: 50 h
- Analítica de personas con historial (M): Análisis de rotación de personal por cantera y por supervisor a partir del historial de personas.: 84 h

**Llamada 4:** 118 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo, y el certificado 5000-23 se genera solo y queda guardado.: 34 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días, con envío y resultados agregados por cantera y por supervisor.: 32 h
- Analítica de personas con historial (M): Cruce de la rotación de personal por cantera y por supervisor, con el historial de altas y bajas de cada persona.: 52 h

**Llamada 5:** 123 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla del supervisor y generación automática y guardado del certificado 5000-23: 36 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 31 h
- Analítica de personas con historial (M): Cruce de la rotación de personal por cantera y por supervisor con el historial de cada persona: 56 h

**Llamada 6:** 110 h
- Documentos generados y firmas en pantalla (S): Registro de la formación por tarea marcada por el supervisor y firma en la tablet; el certificado 5000-23 se genera automáticamente y queda guardado: 28 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada nuevo ingreso: 20 h
- Analítica de personas con historial (S): Cruce de la rotación de los nuevos ingresos por cantera y por supervisor, con historia de cada persona: 30 h
- Formación de usuarios y gestión del cambio (S): Piloto del producto en dos canteras, con acompañamiento a los supervisores y preparación del despliegue: 32 h

**Llamada 7:** 178 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y el certificado 5000-23 se genera solo y queda guardado: 56 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada incorporación: 36 h
- Analítica de personas con historial (M): Cruce del seguimiento de incorporaciones con la rotación por cantera y por supervisor: 86 h

**Llamada 8:** 116 h
- Documentos generados y firmas en pantalla (M): Supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y el certificado 5000-23 se genera solo y queda guardado: 40 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días: 28 h
- Analítica de personas con historial (M): Cruce de la rotación con el historial de personas por cantera y por supervisor: 48 h

**Llamada 9:** 106 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y el certificado 5000-23 se genera solo y queda guardado: 32 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días desde la contratación, con resultados agregados: 24 h
- Analítica de personas con historial (M): Cruce de la encuesta con la rotación por cantera y por supervisor, con historial de altas, bajas y cambios de jefe: 50 h

**Llamada 10:** 84 h
- Documentos generados y firmas en pantalla (M): Certificado 5000-23 generado automáticamente y firma del supervisor en pantalla, con registro guardado: 34 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días: 19 h
- Analítica de personas con historial (M): Cruce de la rotación con la cantera y el supervisor a partir del historial de cada persona: 31 h
