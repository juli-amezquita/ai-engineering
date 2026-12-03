# Ejemplos de salida

Esta carpeta tiene la salida real de una estimación, para ver qué devuelve el estimador sin tener una API key. Usa la transcripción de prueba [`onboarding_seguridad_canteras.txt`](../transcripciones/onboarding_seguridad_canteras.txt), sin `scope_changes`, y se generó el 2026-12-02 con `claude-haiku-5-5` y el código de esta versión: el inventario de alcance con sus preguntas por confirmar, las horas del catálogo, el plan en una segunda llamada y la comparación con QSM.

| Archivo | Qué es |
|---|---|
| [`respuesta.json`](respuesta.json) | La respuesta completa de `POST /api/v1/estimate` |
| [`informe_interno.md`](informe_interno.md) | El campo `estimation`: el informe interno de la consultora, con los costos y los márgenes |
| [`propuesta_cliente.md`](propuesta_cliente.md) | El campo `client_proposal`: la propuesta de valor y de negocio para el cliente |

Esta estimación hizo dos llamadas al modelo, el inventario y el plan, que tardaron 70 segundos en total. Escribieron 16,117 tokens de salida, contando lo que el modelo razona antes de responder, y costaron unos 0.009 USD.

El resultado es un proyecto de 17 semanas en 5 etapas, justo el plazo que pidió el cliente («en unos cuatro meses»), con 1,824 horas base y un precio de 269,510 USD, que deja un margen neto del 30.0 %. Frente a QSM, el cronograma no está comprimido: un proyecto típico con este esfuerzo dura unas 17 semanas.

El resumen del informe interno tiene tres alertas, todas de esta reunión: solo un 19.4 % del esfuerzo va a análisis y diseño, por debajo del 20 % que recomienda QSM; quedan dos puntos por confirmar, y un requisito estimado se apoya en una frase dudosa. El margen del 30 %, el tope de 150 USD/h y las tarifas por perfil fuera del rango de las consultoras pequeñas no son alertas, porque son política de la empresa: aparecen como contexto en las secciones 6, 7 y 8. En la sección 2 están la convención de tamaños S, M y L y las convenciones de la consultora.

De las 1,824 horas, 144 las puso el modelo, porque el catálogo no tiene datos públicos para esos componentes: el certificado con la firma en la tablet, las encuestas de seguimiento, el cruce de la rotación con la cantera y el supervisor, y el acompañamiento del piloto. El informe las marca «a revisar».

La reunión dejó dos puntos por confirmar, y la propuesta los muestra en su sección 10:

- En qué dos de las nueve canteras se hace el piloto. Es una pregunta sin ninguna respuesta supuesta.
- La formación en riesgos del lugar para los contratistas que entran a las canteras, que se mencionó como deseable, pero no se decidió. No está estimada.

El piloto sí está estimado. La directora de RR. HH. dijo «Podríamos empezar con un piloto en dos canteras», y el modelo lo tomó como acordado, así que la etapa 4 se llama «Piloto en dos canteras». Como la frase tiene «podríamos», el informe interno lo marca para revisar: antes de enviar la propuesta, hay que confirmar con el cliente que el piloto entra. El estimador no cambia el estado por su cuenta, porque una lista de palabras se equivoca. En el ejemplo anterior, del 29 de noviembre, el mismo piloto aparecía a la vez como punto por confirmar, como supuesto, como nombre de una etapa y en los supuestos de la propuesta. El porqué del cambio está en "Cómo se decide el alcance", en el [README del proyecto](../README.md).

La misma transcripción puede dar estimaciones algo distintas en cada llamada: en diez estimaciones del 2 de diciembre, las horas base fueron de 1,448 a 2,061. El detalle está en "Qué tan estable es la estimación", en el README del proyecto.
