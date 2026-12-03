# Consistencia del inventario: alcance-preguntas-acotadas-canteras

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Modelo: claude-haiku-5-5 · prompt 450fc7a8066a · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T19:57:50
- Llamadas válidas: 10 de 10 · costo total 0.0480 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,842 | 1,837 | 1,713 | 1,961 | 14 % | 5 % |
| Horas del catálogo | 907 | 888 | 888 | 968 | 9 % | 4 % |
| Horas a revisar (del modelo) | 138 | 143 | 62 | 218 | 252 % | 34 % |
| Requisitos estimados | 10 | 10 | 9 | 11 | 22 % | 8 % |
| Requisitos por confirmar | 2 | 2 | 1 | 4 | 300 % | 36 % |
| Preguntas por confirmar | 1 | 1 | 0 | 2 | — | 82 % |
| Preguntas con una opción supuesta | 0 | 0 | 0 | 0 | — | — |
| Acordados que dependen de una pregunta | 0 | 0 | 0 | 1 | — | 161 % |
| Estimados con una frase dudosa | 0 | 0 | 0 | 0 | — | — |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 17 semanas en 10 de 10.

**Horas que faltaban:** 0 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×10 | 1-1 |
| Carga de archivos y multimedia | 1 de 10 | S ×1 | 0-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Modo sin conexión y sincronización | 10 de 10 | M ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×10 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 2 de 10 | S ×2 | 0-1 |
| Paneles y reportes | 10 de 10 | M ×10 | 1-1 |
| Analítica de personas con historial | 8 de 10 | M ×7, S ×1 | 0-1 |
| Encuestas a empleados | 10 de 10 | S ×10 | 1-1 |
| Asistente con IA sobre documentos propios (RAG) | 10 de 10 | M ×10 | 1-1 |
| Documentos generados y firmas en pantalla | 10 de 10 | M ×10 | 1-1 |
| A medida | 1 de 10 | M ×1 | 0-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,794 | 888 | 122 | 10 | 1 | 0 | 0 | 0 | 0 | 0 |
| 2 | web | 1,961 | 916 | 218 | 11 | 2 | 0 | 1 | 0 | 0 | 0 |
| 3 | web | 1,932 | 968 | 144 | 11 | 2 | 0 | 1 | 0 | 0 | 0 |
| 4 | web | 1,821 | 888 | 142 | 10 | 3 | 0 | 1 | 0 | 1 | 0 |
| 5 | web | 1,713 | 888 | 62 | 10 | 2 | 0 | 1 | 0 | 0 | 0 |
| 6 | web | 1,853 | 888 | 166 | 10 | 2 | 0 | 0 | 0 | 0 | 0 |
| 7 | web | 1,756 | 888 | 94 | 9 | 3 | 0 | 2 | 0 | 1 | 0 |
| 8 | web | 1,932 | 968 | 144 | 11 | 2 | 0 | 1 | 0 | 0 | 0 |
| 9 | web | 1,894 | 888 | 196 | 11 | 2 | 0 | 0 | 0 | 0 | 0 |
| 10 | web | 1,759 | 888 | 96 | 9 | 4 | 0 | 2 | 0 | 1 | 0 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 2**
- Pregunta 1: El despliegue inicial sera un piloto en dos canteras o empezara en las nueve canteras? Opciones: Piloto en dos canteras y luego el resto; Las nueve canteras desde el inicio.
- Por confirmar (depende de la pregunta 1): Piloto de la formacion y el cambio en dos canteras, con preparacion del despliegue, si el piloto se confirma
- Por confirmar (opcional): Formacion de riesgos del lugar para contratistas que entran a las canteras

**Llamada 3**
- Pregunta 1: ¿El piloto arranca en dos canteras o directamente en las nueve? Opciones: Piloto en dos canteras; Las nueve canteras desde el inicio.
- Por confirmar (depende de la pregunta 1): Acompañamiento del piloto en las canteras y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 4**
- Pregunta 1: ¿Qué sistema de RR. HH. o nómina usan para leer los datos de empleados, canteras y supervisores? Opciones: BambooHR; Rippling; Gusto; UKG; ADP; Workday; SAP SuccessFactors; Otro.
- Por confirmar (depende de la pregunta 1): Lectura de empleados, canteras y supervisores desde el HRIS de la empresa para cruzar la rotación
- Por confirmar (condicionado): Piloto de la aplicación y acompañamiento de la formación en dos canteras
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras, con módulos y cuestionario

**Llamada 5**
- Pregunta 1: ¿El despliegue empieza con un piloto en dos canteras o directo en todas las canteras? Si hay piloto, ¿en cuáles? Opciones: Piloto en dos canteras; Despliegue directo en todas las canteras.
- Por confirmar (depende de la pregunta 1): Piloto de implantación en dos canteras con acompañamiento de formación y cambio
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 6**
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (opcional): Acompañamiento de un piloto en dos canteras

**Llamada 7**
- Pregunta 1: ¿El despliegue empieza con un piloto en dos canteras o se pone en marcha en las nueve canteras a la vez? Opciones: Piloto en dos canteras antes de desplegar en el resto; Despliegue directo en las nueve canteras.
- Pregunta 2: ¿De qué sistema salen los datos de altas, bajas y cambios de supervisor para calcular la rotación? Opciones: API del HRIS actual; Exportación periódica del HRIS; Registros propios de la aplicación.
- Por confirmar (depende de la pregunta 2): Rotación por cantera y por supervisor, cruzada con las respuestas de la encuesta de seguimiento
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (depende de la pregunta 1): Preparar el piloto y formar a supervisores y personas nuevas en las dos canteras

**Llamada 8**
- Pregunta 1: ¿El despliegue empieza con un piloto en dos canteras o en las nueve canteras desde el inicio? Opciones: Piloto en dos canteras; Las nueve canteras desde el inicio.
- Por confirmar (opcional): Módulo corto de formación en riesgos del lugar para contratistas que entran a las canteras
- Por confirmar (depende de la pregunta 1): Piloto en dos canteras: formación de supervisores y acompañamiento en sitio antes de extender el producto al resto

**Llamada 9**
- Por confirmar (condicionado): Piloto de la app en dos canteras, con acompañamiento de los usuarios
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras

**Llamada 10**
- Pregunta 1: ¿Los datos de altas y bajas para cruzar la rotación por cantera y por supervisor se obtienen del HRIS por integración o se cargan a mano? Opciones: Integración con el HRIS por API; Carga manual de altas y bajas.
- Pregunta 2: ¿El piloto cubre solo dos canteras o el despliegue llega a las nueve canteras? Opciones: Piloto en dos canteras y despliegue después; Despliegue directo en las nueve canteras.
- Por confirmar (depende de la pregunta 1): Análisis de rotación por cantera y por supervisor, cruzado con los resultados de la encuesta de seguimiento
- Por confirmar (depende de la pregunta 1): Lectura de empleados, estructura y puesto del HRIS que ya tienen, con API, para la incorporación y la rotación
- Por confirmar (depende de la pregunta 2): Formación de usuarios y gestión del cambio en las canteras del piloto y preparación del despliegue
- Por confirmar (opcional): Formación de riesgos del lugar para contratistas que entran a las canteras, en la misma aplicación

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 122 h
- Documentos generados y firmas en pantalla (M): Firma del supervisor en la tablet y generación automática del certificado 5000-23, guardado para cada persona: 46 h
- Encuestas a empleados (S): Seguimiento de la incorporación a los 30, 60 y 90 días con encuesta corta: 28 h
- Analítica de personas con historial (M): Cruce de los resultados de incorporación y la rotación por cantera y por supervisor, con historia de altas, bajas y cambios de supervisor: 48 h

**Llamada 2:** 218 h
- Documentos generados y firmas en pantalla (M): El supervisor firma en la tablet la formacion de cada tarea y el certificado 5000-23 se genera solo y queda guardado: 92 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 dias de la incorporacion, con resultados agregados: 38 h
- Analítica de personas con historial (M): Modelo de datos con la historia de cada persona para calcular la rotacion por cantera y por supervisor: 88 h

**Llamada 3:** 144 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma en pantalla; el certificado 5000-23 se genera automáticamente y queda guardado: 46 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con resultados agregados: 30 h
- Analítica de personas con historial (M): Historia de cada persona (altas, bajas, cambios de jefe) y rotación cruzada por cantera y por supervisor: 68 h

**Llamada 4:** 142 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera automáticamente y queda guardado: 44 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada nueva persona, con resultados agregados: 34 h
- Analítica de personas con historial (M): Análisis de la historia de altas, bajas y cambios de supervisor por cantera y por supervisor, cruzado con los resultados de la encuesta: 64 h

**Llamada 5:** 62 h
- Documentos generados y firmas en pantalla (M): Firma en la tablet y generación automática del certificado 5000-23, guardado en el sistema: 32 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación: 14 h
- Analítica de personas con historial (S): Cruce de los resultados de la incorporación con la rotación por cantera y por supervisor: 16 h

**Llamada 6:** 166 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea, firma ahí mismo y el certificado 5000-23 se genera y guarda solo: 52 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona contratada: 34 h
- Analítica de personas con historial (M): Cruce de los resultados de seguimiento con la rotación por cantera y por supervisor: 80 h

**Llamada 7:** 94 h
- Documentos generados y firmas en pantalla (M): El supervisor marca en la tablet la formación de cada tarea y firma ahí mismo; el certificado 5000-23 se genera solo y queda guardado: 50 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la contratación, con resultados agregados: 44 h

**Llamada 8:** 144 h
- Documentos generados y firmas en pantalla (M): Generar el certificado 5000-23 automáticamente, guardarlo y que el supervisor lo firme en la tablet: 34 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días, con resultados agregados: 30 h
- Analítica de personas con historial (M): Historial de altas y bajas por cantera y supervisor, con cálculo de rotación, cruzado con los resultados de la encuesta: 80 h

**Llamada 9:** 196 h
- A medida (M): Supervisor marca en la tablet la formación de cada tarea antes de realizarla y firma ahí mismo: 52 h
- Documentos generados y firmas en pantalla (M): Firma en pantalla y generación automática del certificado 5000-23, guardado en el sistema: 56 h
- Encuestas a empleados (S): Encuesta corta a los 30, 60 y 90 días de la incorporación, con resultados agregados: 26 h
- Analítica de personas con historial (M): Cruce de los resultados del seguimiento con la rotación por cantera y por supervisor: 62 h

**Llamada 10:** 96 h
- Documentos generados y firmas en pantalla (M): Registro en tablet, por tarea, de la formación del supervisor y firma en pantalla; generación automática del certificado 5000-23 guardado en el sistema: 56 h
- Encuestas a empleados (S): Encuesta corta de seguimiento a los 30, 60 y 90 días de cada persona nueva, con resultados agregados sin identificar: 40 h
