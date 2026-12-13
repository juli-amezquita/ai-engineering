# Ejemplos de salida

Esta carpeta tiene la salida real de una estimación, para ver qué devuelve el estimador sin tener una API key. Usa la transcripción de prueba [`onboarding_seguridad_canteras.txt`](../../transcripciones/onboarding_seguridad_canteras.txt) y se generó el 2026-12-02 con `claude-haiku-5-5` y el código de esta versión, en los dos pasos de la API: primero las preguntas y después la estimación con las respuestas.

| Archivo | Qué es |
|---|---|
| [`preguntas.json`](preguntas.json) | La respuesta de `POST /api/v1/estimate/questions`: lo que el estimador pregunta antes de estimar |
| [`respuesta.json`](respuesta.json) | La respuesta completa de `POST /api/v1/estimate`, con las respuestas en `answers` |
| [`informe_interno.md`](informe_interno.md) | El campo `estimation`: el informe interno de la consultora, con los costos y los márgenes |
| [`propuesta_cliente.md`](propuesta_cliente.md) | El campo `client_proposal`: la propuesta de valor y de negocio para el cliente |

## Las preguntas

La revisión del alcance tardó 35 segundos y costó unos 0.004 USD. La reunión no dejó ninguna pregunta abierta, pero no responde seis datos de la lista: qué sistema de RR. HH. usan, qué datos hay que leer de él, quién prepara los contenidos, cómo entran los usuarios, quién forma a los usuarios y qué datos personales se guardan. Se respondieron con las respuestas fijas de [`evals/respuestas/onboarding_seguridad_canteras.txt`](../../evals/respuestas/onboarding_seguridad_canteras.txt), las mismas con las que se midió la estabilidad. Por ejemplo: un HRIS con API estándar, leer los empleados con su historial, el cliente prepara los contenidos y la consultora forma a los usuarios.

## La estimación

Con las respuestas, el inventario se repitió una vez y después vino el plan. La estimación tardó 90 segundos y costó unos 0.011 USD, así que todo el recorrido costó unos 0.016 USD.

El resultado es un proyecto de 17 semanas en 4 etapas, justo el plazo que pidió el cliente («en unos cuatro meses»), con 2,099 horas base y un precio de 305,556 USD, que deja un margen neto del 30.0 %. Backend no cabía en las etapas que propuso el modelo, así que Python movió semanas entre ellas sin pasar del plazo; el informe lo cuenta en el cronograma.

Las respuestas suman trabajo. Leer el historial de cada persona, que la consultora forme a los usuarios y guardar los certificados son partes que, sin respuesta, quedaban por confirmar. Por eso esta estimación tiene unas 280 horas más que la mediana de las que se hacen sin responder.

El resumen del informe interno tiene tres alertas, todas de esta reunión:
- solo un 17.3 % del esfuerzo va a análisis y diseño, por debajo del 20 % que recomienda QSM;
- quedan cuatro puntos por confirmar;
- un requisito estimado se apoya en una frase dudosa, «Podríamos empezar con un piloto en dos canteras». El modelo tomó el piloto como acordado y lo estimó, y el informe pide confirmar con el cliente que entra.

Los cuatro puntos por confirmar son la formación de los contratistas, que la reunión mencionó como deseable sin decidirla, y tres datos que le faltaron al plan, como qué dos canteras entran en el piloto. Esos tres no sacan nada de la estimación.

De las 2,099 horas, 228 las puso el modelo, porque el catálogo no tiene datos públicos para esos componentes, como el certificado firmado en la tablet, las encuestas de seguimiento o el análisis de la rotación con el historial. El informe las marca «a revisar».

La misma transcripción puede dar estimaciones algo distintas en cada llamada: en diez estimaciones con las mismas respuestas, las horas base fueron de 2,083 a 2,558. El detalle está en "Cómo se decide el alcance", en el [README del proyecto](../../README.md).
