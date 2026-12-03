# Consistencia del inventario: alcance-despues-premezclado

- Transcripción: `transcripciones/rotacion_conductores_premezclado.txt` (huella 95808e08f7d0)
- Modelo: claude-haiku-5-5 · prompt 440c94a33285 · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T19:49:01
- Llamadas válidas: 10 de 10 · costo total 0.0567 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,633 | 1,656 | 1,343 | 1,878 | 40 % | 12 % |
| Horas del catálogo | 799 | 820 | 654 | 916 | 40 % | 13 % |
| Horas a revisar (del modelo) | 92 | 75 | 22 | 192 | 773 % | 61 % |
| Requisitos estimados | 10 | 10 | 9 | 11 | 22 % | 9 % |
| Requisitos por confirmar | 4 | 4 | 3 | 6 | 100 % | 28 % |
| Preguntas por confirmar | 3 | 3 | 2 | 3 | 50 % | 20 % |
| Preguntas con una opción supuesta | 0 | 0 | 0 | 0 | — | — |
| Acordados que dependen de una pregunta | 1 | 2 | 0 | 3 | — | 95 % |
| Estimados con una frase dudosa | 0 | 0 | 0 | 1 | — | 316 % |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 13 semanas en 10 de 10.

**Horas que faltaban:** 0 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×10 | 1-1 |
| Inicio de sesión único (SSO) | 10 de 10 | S ×10 | 1-1 |
| Carga de archivos y multimedia | 10 de 10 | S ×10 | 1-1 |
| Notificaciones y recordatorios | 9 de 10 | S ×9 | 0-1 |
| Panel de administración | 10 de 10 | M ×8, S ×2 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×6, S ×4 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 10 de 10 | L ×10 | 1-1 |
| Paneles y reportes | 4 de 10 | M ×3, S ×1 | 0-1 |
| Analítica de personas con historial | 5 de 10 | M ×5 | 0-1 |
| Encuestas a empleados | 10 de 10 | M ×6, S ×4 | 1-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,705 | 892 | 52 | 9 | 5 | 3 | 3 | 0 | 2 | 0 |
| 2 | web | 1,608 | 820 | 52 | 9 | 6 | 2 | 2 | 0 | 2 | 0 |
| 3 | web | 1,826 | 916 | 118 | 11 | 3 | 3 | 3 | 0 | 0 | 0 |
| 4 | web | 1,473 | 724 | 48 | 9 | 6 | 3 | 3 | 0 | 2 | 1 |
| 5 | web | 1,343 | 654 | 22 | 9 | 6 | 2 | 3 | 0 | 3 | 0 |
| 6 | web | 1,797 | 820 | 192 | 10 | 3 | 4 | 2 | 0 | 0 | 0 |
| 7 | web | 1,470 | 724 | 46 | 9 | 5 | 2 | 3 | 0 | 2 | 0 |
| 8 | web | 1,446 | 654 | 98 | 10 | 4 | 2 | 3 | 0 | 1 | 0 |
| 9 | web | 1,878 | 916 | 156 | 11 | 3 | 2 | 2 | 0 | 0 | 0 |
| 10 | web | 1,780 | 868 | 132 | 11 | 4 | 3 | 2 | 0 | 0 | 0 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Pregunta 1: ¿De dónde sale el despachador de cada conductor, si el sistema de despacho queda fuera del alcance? Opciones: Supervisor registrado en ADP; Campo que carga RR. HH. a mano; Otra fuente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y forma a los supervisores: la consultora o el cliente? Opciones: La consultora; El cliente; Nadie, sin acompañamiento.
- Pregunta 3: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica, según la ley aplicable? Opciones: Lo que confirme el abogado del cliente; Se borran al vencer el documento.
- Por confirmar (depende de la pregunta 1): Historia de cada conductor (altas, bajas, cambios de puesto y de planta) con la rotación por despachador, cruzada con datos de ADP
- Por confirmar (depende de la pregunta 1): Aviso 60 días antes del vencimiento de la tarjeta médica, para el conductor, RR. HH. y su despachador
- Por confirmar (depende de la pregunta 3): Retención y borrado de la foto de la licencia y de la tarjeta médica según la ley
- Por confirmar (depende de la pregunta 2): Piloto acompañado en Riverside con formación de supervisores
- Por confirmar (opcional): Modelo que predice qué conductor tiene riesgo alto de irse, para una segunda etapa, con validación y revisión humana
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Escritura de datos en ADP
- Excluido: Integración con el sistema de despacho

**Llamada 2**
- Pregunta 1: ¿Cuánto tiempo hay que conservar las fotos de la licencia comercial y de la tarjeta médica, y cuándo se borran? Opciones: El plazo que fije la ley, según confirme el abogado de la empresa; Un plazo distinto que defina la empresa después de consultar al abogado.
- Pregunta 2: ¿De dónde se toma el despachador de cada conductor para el panel de rotación? Opciones: El supervisor que figura en ADP, con excepciones que se revisan a mano; Una asignación manual de cada conductor a su despachador dentro del panel.
- Por confirmar (depende de la pregunta 2): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de planta y de supervisor) y el costo de reposición de 11.500 dólares por conductor visible en el panel
- Por confirmar (depende de la pregunta 2): Historia de cada persona y cálculo de rotación por mes, planta y despachador, a partir de los datos leídos de ADP
- Por confirmar (depende de la pregunta 1): Conservación y borrado de las fotos de documentos de los conductores según el plazo que confirme el abogado
- Por confirmar (condicionado): Acompañamiento del piloto en Riverside con formación de supervisores, si la consultora lo hace
- Por confirmar (opcional): Modelo predictivo de riesgo de salida por conductor, con validación y explicación, para una segunda etapa
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo, para comprobar que no trata distinto a grupos protegidos, si se hace el modelo
- Excluido: Chat dentro de la aplicación para avisar al conductor
- Excluido: Conexión con el sistema de despacho de pedidos y camiones

**Llamada 3**
- Pregunta 1: ¿El supervisor que aparece en ADP es el mismo despachador del sistema de despacho en todos los conductores, o hay que mapear excepciones? Opciones: Sí, en todos los casos; Sí, salvo excepciones que hay que mapear; No, hay que usar otra fuente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores: la consultora o el cliente? Opciones: La consultora lo acompaña en la planta; El cliente lo hace con sus propios medios; Se decide después según los horarios.
- Pregunta 3: ¿Cuánto tiempo hay que guardar la foto de la licencia y de la tarjeta médica, según la ley aplicable? Opciones: El plazo que fije la ley, a confirmar con el abogado del cliente; Un plazo fijo que defina el cliente.
- Por confirmar (depende de la pregunta 2): Acompañamiento del piloto en Riverside, con formación de los supervisores
- Por confirmar (depende de la pregunta 3): Guardar fecha de vencimiento y fotos de documentos personales con consentimiento, exportación, borrado y plazo de conservación
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Excluido: Integración con el sistema de despacho
- Excluido: Chat entre supervisores y conductores dentro de la aplicación
- Excluido: Escritura de datos de nómina o personas en ADP

**Llamada 4**
- Pregunta 1: ¿De dónde sale el despachador de cada conductor: del supervisor de ADP o de otra fuente? Opciones: El supervisor de ADP; Otra fuente que no es ADP.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: La consultora; El equipo de RR. HH. del cliente; Se decide después.
- Pregunta 3: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica? Opciones: El plazo que diga la ley de California, a confirmar por el abogado del cliente.
- Por confirmar (depende de la pregunta 1): Panel de rotación por planta, por despachador y por mes, con el costo de reponer un conductor (once mil quinientos dólares)
- Por confirmar (depende de la pregunta 1): Historia de cada persona (altas, bajas, cambios de puesto y de supervisor) con indicadores de rotación
- Por confirmar (depende de la pregunta 3): Retención de la foto de licencia y de la tarjeta médica según el plazo legal
- Por confirmar (depende de la pregunta 2): Acompañamiento del piloto en Riverside y formación de los supervisores
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con explicación para los usuarios
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo, si se construye
- Excluido: Integración con el sistema de despacho
- Excluido: Escribir datos de nómina en ADP
- Excluido: Chat entre supervisores y conductores dentro de la aplicación
- Frase dudosa («lo confirmo»): Lectura de datos de personas desde ADP (altas, bajas, puesto, planta, supervisor), solo lectura

**Llamada 5**
- Pregunta 1: ¿De dónde sale el despachador de cada conductor: del supervisor de ADP o de otra fuente? Opciones: Supervisor de ADP; Otra fuente de datos.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores: la consultora o el equipo del cliente? Opciones: La consultora; El equipo del cliente.
- Pregunta 3: ¿Cuánto tiempo hay que guardar las fotos de la licencia y de la tarjeta médica? Opciones: Plazo que fije la ley, confirmado por el abogado del cliente.
- Por confirmar (depende de la pregunta 1): Panel de rotación por planta, por despachador y por mes, con el costo de reponer un conductor de once mil quinientos dólares
- Por confirmar (depende de la pregunta 1): Historia de cada persona (altas, bajas, cambios de puesto, planta y supervisor) con indicadores de rotación cruzados con los datos de ADP
- Por confirmar (depende de la pregunta 3): Conservación y borrado de las fotos de licencia y tarjeta médica, según el plazo que fije la ley
- Por confirmar (depende de la pregunta 2): Piloto acompañado en Riverside con formación de supervisores, si lo hace la consultora
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo para comprobar que no trata distinto a grupos protegidos
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho

**Llamada 6**
- Pregunta 1: ¿Cuánto tiempo se conservan la foto de la licencia comercial y la de la tarjeta médica, y cuándo se borran? Opciones: Lo que exija la ley de California, según confirme el abogado del cliente; Otro plazo que defina el cliente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y forma a los supervisores: la consultora, el equipo del cliente o ambos? Opciones: La consultora; El equipo del cliente; Ambos.
- Por confirmar (opcional): Modelo que estima qué conductor tiene riesgo alto de irse, con validación y explicación para los usuarios, usado siempre con una persona que decide
- Por confirmar (depende de la pregunta 1): Conservación y borrado de las fotos de licencia y tarjeta médica según la ley
- Por confirmar (depende de la pregunta 2): Acompañamiento del piloto en la planta de Riverside y formación de los supervisores
- Excluido: Escribir datos en ADP (nómina o personas)
- Excluido: Conectar con el sistema de despacho para leer despachadores y pedidos
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Uso de la aplicación sin cobertura con sincronización

**Llamada 7**
- Pregunta 1: ¿El supervisor que figura en ADP es el despachador de cada conductor, o hay que obtener el despachador de otra fuente? Opciones: El supervisor de ADP es el despachador de cada conductor; Hay que obtener el despachador de otra fuente, sin tocar el sistema de despacho.
- Pregunta 2: ¿Cuánto tiempo hay que guardar la foto de la licencia y la de la tarjeta médica? Opciones: Lo que fije la ley, a confirmar con el abogado de la clienta; Un plazo fijo que defina la clienta.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: La consultora acompaña el piloto y la formación; El equipo del cliente lo hace solo; Acompañamiento mixto entre la consultora y el equipo del cliente.
- Por confirmar (depende de la pregunta 1): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor) e indicadores de rotación
- Por confirmar (depende de la pregunta 1): Paneles con filtros por planta, despachador y mes, con el costo de reponer un conductor (11.500 dólares) visible
- Por confirmar (depende de la pregunta 2): Conservación y borrado de la foto de la licencia y de la tarjeta médica, según el plazo que fije la ley
- Por confirmar (opcional): Modelo predictivo de riesgo de rotación con validación y explicación para los usuarios, con una prueba de que no trata distinto a grupos protegidos
- Por confirmar (depende de la pregunta 3): Acompañamiento del piloto en Riverside y formación de los supervisores
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 8**
- Pregunta 1: ¿De dónde se toma el despachador de cada conductor, ya que no está en ADP? Opciones: El supervisor de ADP, que se toma como despachador en la mayoría de los casos; Un dato del sistema de despacho, que no se conecta; Un dato cargado a mano por el equipo de RR. HH..
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: El plazo que indique la ley aplicable, según confirme el abogado del cliente; Un plazo fijo que decida el cliente; Hasta que el conductor deje la empresa.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora; El equipo del cliente; Ambos.
- Por confirmar (depende de la pregunta 1): Panel de rotación por planta, por despachador y por mes, con el costo de reponer un conductor de 11.500 dólares
- Por confirmar (depende de la pregunta 2): Tratamiento de la licencia y de la foto de la tarjeta médica: retención y borrado según la ley
- Por confirmar (depende de la pregunta 3): Acompañamiento del piloto en Riverside con formación de supervisores
- Por confirmar (opcional): Modelo que predice qué conductores tienen riesgo alto de irse, para una segunda etapa
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Conexión con el sistema de despacho

**Llamada 9**
- Pregunta 1: ¿Cuánto tiempo se guardan la foto de la licencia comercial y la foto de la tarjeta médica, y quién lo confirma? Opciones: El plazo que exija la ley de California, confirmado por el abogado de la empresa; Un plazo fijo que defina RR. HH.; Borrarlas al terminar la relación con el conductor.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside con la formación de los supervisores? Opciones: La consultora, en la planta; El equipo de RR. HH. del cliente; Nadie de fuera: el piloto sin acompañamiento.
- Por confirmar (depende de la pregunta 1): Conservación de la foto de la licencia y de la tarjeta médica según lo que exija la ley
- Por confirmar (depende de la pregunta 2): Acompañamiento de la formación de supervisores en el piloto de Riverside
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 10**
- Pregunta 1: ¿Cuánto tiempo hay que guardar la foto de la licencia comercial y la foto de la tarjeta médica de los conductores? Opciones: Lo que indique la ley de California, confirmado por el abogado del cliente; Un plazo fijo que defina el cliente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: La consultora; El equipo del cliente (RR. HH. u operaciones); Ambos.
- Por confirmar (depende de la pregunta 1): Conservación y borrado de fotos de documentos y datos personales de conductores según la ley de California
- Por confirmar (opcional): Modelo predictivo de riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, si se construye
- Por confirmar (depende de la pregunta 2): Piloto en la planta de Riverside con formación de supervisores, antes de desplegar en las otras cinco plantas
- Excluido: Escritura de datos en ADP
- Excluido: Integración con el sistema de despacho de pedidos y camiones
- Excluido: Chat entre supervisores y conductores dentro de la aplicación

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 52 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar, y una de salida, en el celular y en dos idiomas, con resultados agregados: 52 h

**Llamada 2:** 52 h
- Encuestas a empleados (M): Encuesta corta, anónima y en el celular a los 30 días y a los 90 días de entrar, y encuesta de salida, con tres preguntas y resultados agregados: 52 h

**Llamada 3:** 118 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, puesto, planta, supervisor), leyendo de ADP: 88 h
- Encuestas a empleados (S): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar y una de salida, en el celular y en dos idiomas: 30 h

**Llamada 4:** 48 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar, y de salida al irse, con resultados agregados: 48 h

**Llamada 5:** 22 h
- Encuestas a empleados (S): Encuestas anónimas de tres preguntas a los 30 y a los 90 días de entrar, y una de salida, con resultados agregados: 22 h

**Llamada 6:** 192 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, puesto, planta y supervisor) y el costo de reponer un conductor: 136 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar y una de salida, en español e inglés, con resultados agregados: 56 h

**Llamada 7:** 46 h
- Encuestas a empleados (M): Encuestas anónimas a los treinta y a los noventa días de entrar, y encuesta de salida, de tres preguntas cada una, en el celular: 46 h

**Llamada 8:** 98 h
- Analítica de personas con historial (M): Análisis de rotación de conductores con la historia de cada persona (altas, bajas, cambios de puesto, planta y supervisor), leyendo datos de ADP, por mes: 72 h
- Encuestas a empleados (S): Encuestas cortas de tres preguntas, anónimas y en celular, a los treinta y a los noventa días de ingreso, y una encuesta de salida, en inglés y en español: 26 h

**Llamada 9:** 156 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de jefe): 104 h
- Encuestas a empleados (S): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar, y encuesta de salida, con resultados agregados: 52 h

**Llamada 10:** 132 h
- Analítica de personas con historial (M): Historia de cada conductor (alta, planta, supervisor, bajas y cambios) con indicadores de rotación por planta, despachador y mes, leyendo los datos de ADP: 80 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas a los 30 y a los 90 días de entrar y al salir, en el celular y en dos idiomas: 52 h
