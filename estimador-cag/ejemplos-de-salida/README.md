# Ejemplos de salida

Esta carpeta tiene la salida real de una estimación, para ver qué devuelve el estimador sin tener una API key. Usa la transcripción de prueba [`onboarding_seguridad_canteras.txt`](../transcripciones/onboarding_seguridad_canteras.txt), sin `scope_changes`, y se generó el 2026-11-29 con `claude-haiku-5-5` y el código de esta versión: el inventario de alcance, las horas del catálogo, el plan en una segunda llamada y la comparación con QSM.

| Archivo | Qué es |
|---|---|
| [`respuesta.json`](respuesta.json) | La respuesta completa de `POST /api/v1/estimate` |
| [`informe_interno.md`](informe_interno.md) | El campo `estimation`: el informe interno de la consultora, con los costos y los márgenes |
| [`propuesta_cliente.md`](propuesta_cliente.md) | El campo `client_proposal`: la propuesta de valor y de negocio para el cliente |

La estimación hizo dos llamadas al modelo: el inventario tardó 38 segundos y el plan, 48. En total fueron 87 segundos, 20,330 tokens de salida, contando lo que el modelo razona antes de responder, y unos 0.014 USD.

El resultado es un proyecto de 17 semanas en 4 etapas, justo el plazo que pidió el cliente («en unos cuatro meses»), con 1,759 horas base y un precio de 260,239 USD, que deja un margen neto del 30.0 %. Python no tuvo que mover ni alargar ninguna etapa. Frente a QSM, el cronograma no está comprimido: un proyecto típico con este esfuerzo dura unas 17 semanas. El informe sí avisa que solo un 19.6 % del esfuerzo va a análisis y diseño, por debajo del 20 % que recomienda QSM.

De las 1,759 horas, 136 las puso el modelo, porque el catálogo no tiene datos públicos para esos componentes: los documentos con firma en la tablet, las encuestas de seguimiento y el cruce de la rotación con la cantera y el supervisor. El informe las marca «a revisar».

La reunión dejó tres puntos de alcance sin decidir. No están estimados, y la propuesta los muestra como "Puntos por confirmar":

- El intercambio de datos de empleados con el HRIS del cliente, porque no se confirmó el sistema ni el alcance.
- La formación de riesgos del lugar para los contratistas que entran a las canteras, que se mencionó como deseable, pero no se decidió.
- El piloto en dos canteras, con formación a los usuarios y acompañamiento en las sedes, que depende de algo que la reunión no decidió.

La misma transcripción puede dar estimaciones algo distintas en cada llamada: en diez estimaciones del 28 de noviembre, las horas base fueron de 1,735 a 2,018. El detalle está en "Qué tan estable es la estimación", en el [README del proyecto](../README.md).
