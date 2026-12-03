# Consistencia del inventario: alcance-antes-canteras

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Modelo: claude-haiku-5-5 · prompt b92849651e4d · commit 6b97d10
- Fecha: 2026-12-02T19:33:24
- Llamadas válidas: 10 de 10 · costo total 0.0441 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,865 | 1,862 | 1,644 | 2,052 | 25 % | 7 % |
| Horas del catálogo | 921 | 922 | 808 | 1,052 | 30 % | 8 % |
| Horas a revisar (del modelo) | 142 | 136 | 87 | 240 | 176 % | 32 % |
| Requisitos estimados | 11 | 11 | 9 | 12 | 33 % | 9 % |
| Requisitos por confirmar | 2 | 2 | 1 | 3 | 200 % | 33 % |
| Preguntas por confirmar | 2 | 2 | 1 | 4 | 300 % | 52 % |
| Preguntas con una opción supuesta | 2 | 2 | 1 | 4 | 300 % | 52 % |
| Acordados que dependen de una pregunta | 0 | 0 | 0 | 0 | — | — |
| Estimados con una frase dudosa | 0 | 0 | 0 | 0 | — | — |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 17 semanas en 10 de 10.

**Horas que faltaban:** 3 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 8 de 10 | M ×4, S ×4 | 0-1 |
| Carga de archivos y multimedia | 3 de 10 | S ×3 | 0-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Panel de administración | 1 de 10 | M ×1 | 0-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Modo sin conexión y sincronización | 10 de 10 | M ×9, S ×1 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×10 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 6 de 10 | S ×6 | 0-1 |
| Paneles y reportes | 10 de 10 | M ×10 | 1-1 |
| Analítica de personas con historial | 10 de 10 | M ×10 | 1-1 |
| Encuestas a empleados | 10 de 10 | S ×10 | 1-1 |
| Asistente con IA sobre documentos propios (RAG) | 10 de 10 | M ×10 | 1-1 |
| Documentos generados y firmas en pantalla | 9 de 10 | M ×6, S ×3 | 0-1 |
| A medida | 1 de 10 | M ×1 | 0-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,644 | 808 | 91 | 9 | 2 | 0 | 1 | 1 | 0 | 0 |
| 2 | web | 1,883 | 968 | 108 | 11 | 2 | 0 | 2 | 2 | 0 | 0 |
| 3 | web | 1,834 | 916 | 124 | 11 | 3 | 0 | 1 | 1 | 0 | 0 |
| 4 | web | 2,007 | 928 | 240 | 11 | 2 | 0 | 2 | 2 | 0 | 0 |
| 5 | web | 1,747 | 888 | 87 | 10 | 1 | 0 | 2 | 2 | 0 | 0 |
| 6 | web | 1,840 | 876 | 168 | 11 | 3 | 0 | 3 | 3 | 0 | 0 |
| 7 | web | 1,969 | 968 | 172 | 11 | 2 | 0 | 1 | 1 | 0 | 0 |
| 8 | web | 2,052 | 1,052 | 149 | 12 | 2 | 0 | 2 | 2 | 0 | 0 |
| 9 | web | 1,740 | 848 | 122 | 10 | 2 | 0 | 1 | 1 | 0 | 0 |
| 10 | web | 1,934 | 956 | 158 | 12 | 1 | 0 | 4 | 4 | 0 | 0 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Pregunta 1: ¿El piloto en dos canteras sustituye al despliegue en las nueve canteras o es una fase previa? Opciones: piloto en dos canteras; todas las canteras. Se suponía: piloto en dos canteras.
- Por confirmar (condicionado): Piloto de la app en dos canteras con acompañamiento en sus sedes
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 2**
- Pregunta 1: ¿El proyecto arranca como piloto en dos canteras o en las nueve canteras? Opciones: piloto en dos canteras; despliegue en las nueve canteras. Se suponía: piloto en dos canteras.
- Pregunta 2: ¿Qué datos del HRIS se leen: solo empleados o también historial de puestos y de jefes? Opciones: solo empleados; historial de puestos y de jefes. Se suponía: solo empleados.
- Por confirmar (condicionado): Piloto en dos canteras con formación a usuarios y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 3**
- Pregunta 1: Qué datos de empleados se leen del HRIS para el cruce con rotación y cómo se obtienen Opciones: Integración con la API del HRIS; Carga manual de altas y bajas. Se suponía: Integración con la API del HRIS.
- Por confirmar (condicionado): Lectura de datos de empleados desde el HRIS con API para el cruce de rotación
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (opcional): Piloto en dos canteras con acompañamiento a la formación y preparación del despliegue

**Llamada 4**
- Pregunta 1: Con qué sistema HRIS se integra la lectura de empleados, ya que la reunión no nombra el proveedor Opciones: Integración con el HRIS actual mediante su API; Carga manual de datos de empleados. Se suponía: Integración con el HRIS actual mediante su API.
- Pregunta 2: Si el despliegue empieza con un piloto en dos canteras o cubre las nueve canteras desde el inicio Opciones: Piloto en dos canteras; Despliegue en las nueve canteras. Se suponía: Piloto en dos canteras.
- Por confirmar (condicionado): Piloto en dos canteras antes del despliegue completo, con formación de usuarios y acompañamiento en sede
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 5**
- Pregunta 1: ¿Alcance del primer despliegue: piloto en dos canteras o todas las canteras? Opciones: piloto en dos canteras; todas las canteras. Se suponía: piloto en dos canteras.
- Pregunta 2: ¿Incluir en esta versión la formación de riesgos del lugar para contratistas? Opciones: sí; no. Se suponía: no.
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras, con el mismo sistema de módulos

**Llamada 6**
- Pregunta 1: Alcance de la integración con el HRIS Opciones: solo lectura de empleados y supervisores; lectura y escritura. Se suponía: solo lectura de empleados y supervisores.
- Pregunta 2: ¿Se incluye en esta fase la formación de riesgos del lugar para contratistas? Opciones: sí; no. Se suponía: no.
- Pregunta 3: ¿Se empieza con un piloto en dos canteras o con las nueve? Opciones: piloto en dos canteras; nueve canteras. Se suponía: piloto en dos canteras.
- Por confirmar (condicionado): Lectura de empleados y supervisores desde el HRIS con API para calcular la rotación
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (condicionado): Piloto en dos canteras con acompañamiento de los usuarios

**Llamada 7**
- Pregunta 1: ¿Se empieza con un piloto en dos canteras o con todas las canteras? Opciones: Piloto en dos canteras; Despliegue en todas las canteras. Se suponía: Piloto en dos canteras.
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (condicionado): Acompañamiento de un piloto en dos canteras antes del despliegue completo

**Llamada 8**
- Pregunta 1: ¿El asistente sobre los manuales debe funcionar sin conexión en las canteras? Opciones: Solo con conexión; Sin conexión, con copia local de los manuales. Se suponía: Solo con conexión.
- Pregunta 2: ¿La aplicación solo leerá datos del HRIS o también escribirá la formación y los certificados en él? Opciones: Solo lectura; Lectura y escritura. Se suponía: Solo lectura.
- Por confirmar (condicionado): Piloto de la aplicación en dos canteras antes del despliegue completo
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 9**
- Pregunta 1: ¿El piloto cubre solo dos canteras o se despliega en todas? Opciones: Piloto en dos canteras; Despliegue en las nueve canteras. Se suponía: Piloto en dos canteras.
- Por confirmar (condicionado): Piloto de la aplicación en dos canteras, con formación de usuarios y acompañamiento en sus sedes
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 10**
- Pregunta 1: ¿La app será una aplicación web instalable o una app nativa para tablet? Opciones: web instalable; app nativa. Se suponía: web instalable.
- Pregunta 2: ¿Qué HRIS usan y qué API tiene? Opciones: BambooHR; Rippling; Gusto; UKG; ADP; Workday; SAP SuccessFactors; otro. Se suponía: otro.
- Pregunta 3: ¿El piloto en dos canteras forma parte de este alcance o el despliegue es en las nueve canteras? Opciones: piloto en dos canteras; nueve canteras. Se suponía: piloto en dos canteras.
- Pregunta 4: ¿Se incluye la formación de riesgos del lugar para contratistas en esta entrega? Opciones: sí; no. Se suponía: no.
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 91 h
- A medida (M): El supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y se genera y guarda el certificado 5000-23: 38 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de la incorporación: 23 h
- Analítica de personas con historial (M): Cruce del seguimiento con la rotación por cantera y por supervisor: 30 h

**Llamada 2:** 108 h
- Documentos generados y firmas en pantalla (M): Marcado de la formación de cada tarea y firma del supervisor en la tablet, con generación y guardado automático del certificado 5000-23: 38 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días desde la contratación, con resultados agregados: 22 h
- Analítica de personas con historial (M): Cruce de la rotación en los primeros 90 días por cantera y por supervisor con el historial de cada persona: 48 h

**Llamada 3:** 124 h
- Documentos generados y firmas en pantalla (S): Generación automática del certificado 5000-23 con firma en pantalla del supervisor y guardado del documento: 36 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada nueva contratación: 32 h
- Analítica de personas con historial (M): Cruce de los resultados de seguimiento con la rotación por cantera y por supervisor: 56 h

**Llamada 4:** 240 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y la firma en pantalla; el certificado 5000-23 se genera solo y queda guardado: 88 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días tras la contratación: 56 h
- Analítica de personas con historial (M): Cruce de la rotación por cantera y por supervisor con el historial de cada persona: 96 h
- Completada en una segunda llamada: Encuesta corta de seguimiento a los 30, 60 y 90 días tras la contratación

**Llamada 5:** 87 h
- Documentos generados y firmas en pantalla (S): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado: 24 h
- Encuestas a empleados (S): Seguimiento de la adaptación a los 30, 60 y 90 días con una encuesta corta: 20 h
- Analítica de personas con historial (M): Cruce del seguimiento con la rotación por cantera y por supervisor: 43 h

**Llamada 6:** 168 h
- Documentos generados y firmas en pantalla (M): Marcar en la tablet la formación de cada tarea, firma en pantalla del supervisor y generación automática y guardada del certificado 5000-23: 74 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 42 h
- Analítica de personas con historial (M): Seguimiento de la rotación por cantera y por supervisor, cruzado con los resultados de la encuesta: 52 h

**Llamada 7:** 172 h
- Documentos generados y firmas en pantalla (M): El supervisor registra la formación de cada tarea en la tablet, firma ahí mismo y el certificado 5000-23 se genera y guarda solo: 64 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 40 h
- Analítica de personas con historial (M): Cruce de la rotación con la historia de altas, bajas y cambios de cada persona, por cantera y por supervisor: 68 h

**Llamada 8:** 149 h
- Documentos generados y firmas en pantalla (M): Supervisor marca en la tablet la formación de cada tarea y firma ahí mismo, con generación automática y guardado del certificado 5000-23: 54 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona nueva: 35 h
- Analítica de personas con historial (M): Cruce de la encuesta de seguimiento con la rotación por cantera y por supervisor: 60 h
- Completada en una segunda llamada: Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona nueva

**Llamada 9:** 122 h
- Documentos generados y firmas en pantalla (S): Generar el certificado 5000-23 automáticamente y guardarlo, con firma del supervisor en pantalla: 32 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de la incorporación: 22 h
- Analítica de personas con historial (M): Cruce de los resultados de la encuesta con la rotación por cantera y por supervisor: 68 h

**Llamada 10:** 158 h
- Documentos generados y firmas en pantalla (M): Firma del supervisor en pantalla por tarea y generación y guardado automático del certificado 5000-23: 38 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días: 50 h
- Analítica de personas con historial (M): Rotación por cantera y por supervisor, cruzada con las respuestas de la encuesta de seguimiento: 70 h
- Completada en una segunda llamada: Encuesta corta de seguimiento a los 30, 60 y 90 días
