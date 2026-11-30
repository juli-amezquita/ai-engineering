# Ejemplos de salida

Esta carpeta tiene la salida real de una estimación, para ver qué devuelve el estimador sin tener una API key. Usa la transcripción de prueba [`onboarding_seguridad_canteras.txt`](../transcripciones/onboarding_seguridad_canteras.txt), sin `scope_changes`, y se generó el 2026-11-29 con `claude-haiku-5-5` y el código de esta versión: el inventario de alcance, las horas del catálogo, el plan en una segunda llamada y la comparación con QSM.

| Archivo | Qué es |
|---|---|
| [`respuesta.json`](respuesta.json) | La respuesta completa de `POST /api/v1/estimate` |
| [`informe_interno.md`](informe_interno.md) | El campo `estimation`: el informe interno de la consultora, con los costos y los márgenes |
| [`propuesta_cliente.md`](propuesta_cliente.md) | El campo `client_proposal`: la propuesta de valor y de negocio para el cliente |

Esta estimación hizo tres llamadas al modelo. El inventario tardó 35 segundos; después, una llamada corta de 2 segundos completó las horas de un requisito que el modelo había dejado sin horas, y el plan tardó 16. En total fueron 53 segundos, 11,632 tokens de salida, contando lo que el modelo razona antes de responder, y unos 0.010 USD.

El resultado es un proyecto de 17 semanas en 4 etapas, justo el plazo que pidió el cliente («en unos cuatro meses»), con 1,856 horas base y un precio de 276,224 USD, que deja un margen neto del 30.0 %. Backend no cabía en las etapas que propuso el modelo, así que Python movió una semana de la etapa 3 a la 2, sin pasar del plazo; el informe lo cuenta en el cronograma. Frente a QSM, el cronograma no está comprimido: un proyecto típico con este esfuerzo dura unas 17 semanas.

El resumen del informe interno tiene dos alertas, las dos de esta reunión: solo un 18.6 % del esfuerzo va a análisis y diseño, por debajo del 20 % que recomienda QSM, y quedaron dos puntos de alcance sin decidir. El margen del 30 %, el tope de 150 USD/h y las tarifas por perfil fuera del rango de las consultoras pequeñas no son alertas, porque son política de la empresa: aparecen como contexto en las secciones 6, 7 y 8. En la sección 2, debajo de la tabla de dónde salen las horas, está la convención de tamaños S, M y L.

De las 1,856 horas, 168 las puso el modelo, porque el catálogo no tiene datos públicos para esos componentes: el registro de la formación en la tablet, los documentos con firma, las encuestas de seguimiento y el cruce de la rotación con la cantera y el supervisor. El informe las marca «a revisar».

La reunión dejó dos puntos de alcance sin decidir. No están estimados, y la propuesta los muestra como "Puntos por confirmar":

- El piloto en dos canteras antes del despliegue completo, porque depende de algo que la reunión no decidió.
- La formación en riesgos del lugar para los contratistas que entran a las canteras, que se mencionó como deseable, pero no se decidió.

Aun así, el plan llamó «Piloto en dos canteras» a su tercera etapa. Tiene una explicación: el inventario dejó abierta la decisión sobre el alcance del despliegue y asumió un piloto en dos canteras, aunque el trabajo del piloto quedó sin estimar. Es el tipo de inconsistencia por la que la propuesta hay que revisarla antes de enviarla.

La misma transcripción puede dar estimaciones algo distintas en cada llamada: en diez estimaciones del 28 de noviembre, las horas base fueron de 1,735 a 2,018. El detalle está en "Qué tan estable es la estimación", en el [README del proyecto](../README.md).
