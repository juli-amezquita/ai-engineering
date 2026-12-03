# Consistencia del inventario: alcance-preguntas-acotadas-premezclado

- Transcripción: `transcripciones/rotacion_conductores_premezclado.txt` (huella 95808e08f7d0)
- Modelo: claude-haiku-5-5 · prompt 450fc7a8066a · commit 6b97d10 con cambios sin commit en app/
- Fecha: 2026-12-02T19:59:50
- Llamadas válidas: 10 de 10 · costo total 0.0622 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,750 | 1,756 | 1,578 | 1,924 | 22 % | 6 % |
| Horas del catálogo | 861 | 880 | 724 | 916 | 27 % | 8 % |
| Horas a revisar (del modelo) | 117 | 112 | 84 | 190 | 126 % | 27 % |
| Requisitos estimados | 11 | 11 | 10 | 12 | 20 % | 5 % |
| Requisitos por confirmar | 4 | 4 | 3 | 5 | 67 % | 17 % |
| Preguntas por confirmar | 2 | 2 | 2 | 3 | 50 % | 21 % |
| Preguntas con una opción supuesta | 0 | 0 | 0 | 0 | — | — |
| Acordados que dependen de una pregunta | 0 | 0 | 0 | 1 | — | 105 % |
| Estimados con una frase dudosa | 0 | 0 | 0 | 0 | — | — |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 13 semanas en 10 de 10.

**Horas que faltaban:** 1 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×10 | 1-1 |
| Inicio de sesión único (SSO) | 10 de 10 | S ×10 | 1-1 |
| Carga de archivos y multimedia | 10 de 10 | S ×10 | 1-1 |
| Notificaciones y recordatorios | 10 de 10 | S ×10 | 1-1 |
| Panel de administración | 10 de 10 | M ×10 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×6, S ×4 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 10 de 10 | L ×10 | 1-1 |
| Paneles y reportes | 8 de 10 | M ×8 | 0-1 |
| Analítica de personas con historial | 10 de 10 | M ×10 | 1-1 |
| Encuestas a empleados | 10 de 10 | M ×8, S ×2 | 1-1 |
| Privacidad de los datos personales | 1 de 10 | S ×1 | 0-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,578 | 724 | 126 | 10 | 5 | 2 | 3 | 0 | 1 | 0 |
| 2 | web | 1,813 | 916 | 108 | 11 | 4 | 3 | 2 | 0 | 0 | 0 |
| 3 | web | 1,924 | 916 | 190 | 11 | 3 | 2 | 2 | 0 | 0 | 0 |
| 4 | web | 1,797 | 916 | 96 | 11 | 4 | 2 | 3 | 0 | 0 | 0 |
| 5 | web | 1,672 | 820 | 100 | 11 | 3 | 2 | 2 | 0 | 1 | 0 |
| 6 | web | 1,786 | 916 | 88 | 11 | 5 | 2 | 3 | 0 | 1 | 0 |
| 7 | web | 1,726 | 820 | 140 | 10 | 4 | 2 | 3 | 0 | 1 | 0 |
| 8 | web | 1,683 | 844 | 84 | 12 | 4 | 2 | 2 | 0 | 0 | 0 |
| 9 | web | 1,700 | 820 | 120 | 11 | 4 | 3 | 3 | 0 | 0 | 0 |
| 10 | web | 1,824 | 916 | 116 | 11 | 4 | 2 | 2 | 0 | 1 | 0 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Pregunta 1: ¿El supervisor que figura en el sistema de RR. HH. es el despachador de cada conductor, o el despachador hay que tomarlo de otra fuente? Opciones: El supervisor del sistema de RR. HH. es el despachador; El despachador sale del sistema de despacho, que queda fuera del alcance; Mezcla: el supervisor, salvo excepciones que se listen.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica? Opciones: Lo que diga la ley, a confirmar con el abogado del cliente; Un plazo fijo que defina el cliente; Hasta el vencimiento del documento.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora; El cliente, sin apoyo de la consultora; Acompañamiento parcial de la consultora.
- Por confirmar (depende de la pregunta 1): Panel de rotación por planta, por despachador y por mes, con el costo de reponer un conductor, con filtros según el rol de quien entra
- Por confirmar (depende de la pregunta 2): Conservación y borrado de la foto de la licencia y de la foto de la tarjeta médica, con el plazo por confirmar
- Por confirmar (depende de la pregunta 3): Acompañar el piloto en Riverside y formar a los supervisores, con el responsable por confirmar
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (opcional): Prueba de que el modelo predictivo no trata distinto a grupos protegidos, si se hace
- Excluido: Conexión con el sistema de despacho de pedidos y camiones
- Excluido: Chat dentro de la aplicación para avisar al conductor

**Llamada 2**
- Pregunta 1: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica de los conductores, y cuándo se borran? Opciones: Lo que indique la ley aplicable, según confirme el abogado del cliente; Un plazo fijo que defina el cliente tras consultar al abogado.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora; Personal del cliente (RR. HH. u operaciones).
- Por confirmar (depende de la pregunta 1): Plazo de conservación y borrado de la foto de la licencia y de la tarjeta médica, según lo que confirme el abogado.
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación. Para una segunda etapa, cotizado aparte.
- Por confirmar (opcional): Prueba de que el modelo predictivo no trata distinto a grupos protegidos, si se construye.
- Por confirmar (depende de la pregunta 2): Piloto acompañado en Riverside, con formación de supervisores, y despliegue después en las otras cinco plantas.
- Excluido: Chat dentro de la aplicación entre supervisores y conductores.
- Excluido: Conexión con el sistema de despacho.
- Excluido: Uso de la aplicación sin cobertura y sincronización posterior.

**Llamada 3**
- Pregunta 1: ¿Quién acompaña el piloto en Riverside, incluida la formación de los supervisores: la consultora o el cliente? Opciones: La consultora acompaña el piloto en la planta; El cliente lo hace sin la consultora.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica? Opciones: El plazo que fije la ley aplicable, según confirme el abogado del cliente; Un plazo fijo que decida el cliente.
- Por confirmar (opcional): Modelo predictivo que alerte del riesgo de que un conductor se vaya, con validación y explicación, para una segunda etapa
- Por confirmar (depende de la pregunta 1): Acompañamiento del piloto en Riverside con la formación de los supervisores, si la consultora lo hace
- Por confirmar (depende de la pregunta 2): Retención y borrado de la foto de la licencia y de la tarjeta médica según la ley aplicable
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 4**
- Pregunta 1: ¿El supervisor de ADP es el despachador del conductor, o hay que traer el despachador de otra fuente? Opciones: El supervisor de ADP es el despachador; Hay que traer el despachador de otra fuente; Depende del caso y se revisa.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica? Opciones: Lo que indique la ley, según confirme el abogado; Un plazo fijo que defina el cliente.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora; El equipo del cliente; Se decide después con Luis.
- Por confirmar (depende de la pregunta 2): Conservación y borrado de la foto de la licencia y de la foto de la tarjeta médica, según lo que indique la ley
- Por confirmar (depende de la pregunta 3): Acompañamiento del piloto en Riverside y formación de los supervisores, si lo hace la consultora
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo de riesgo de salida, solo si se construye
- Por confirmar (opcional): Modelo predictivo que indique qué conductor tiene riesgo alto de irse, con validación y explicación, para una segunda etapa
- Excluido: Conexión con el sistema de despacho
- Excluido: Chat dentro de la aplicación entre supervisores y conductores

**Llamada 5**
- Pregunta 1: ¿Cuánto tiempo se guardan la foto de la licencia comercial y la foto de la tarjeta médica de los conductores? Opciones: El plazo que exija la ley de California, a confirmar con el abogado del cliente; Un plazo fijo que defina el cliente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: La consultora acompaña el piloto y forma a los supervisores; El equipo de RR. HH. del cliente lo acompaña sin la consultora.
- Por confirmar (depende de la pregunta 1): Conservación y borrado de la foto de la licencia y de la tarjeta médica según lo que exija la ley
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (depende de la pregunta 2): Acompañamiento del piloto en Riverside y formación de los supervisores
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 6**
- Pregunta 1: ¿El despachador de cada conductor se toma del supervisor que figura en ADP o del sistema de despacho? Opciones: El supervisor que figura en ADP; El despachador que figura en el sistema de despacho.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y forma a los supervisores: la consultora o el cliente? Opciones: La consultora acompaña el piloto y forma a los supervisores; El cliente lo hace sin acompañamiento de la consultora.
- Pregunta 3: ¿Cuánto tiempo hay que conservar la foto de la licencia y la de la tarjeta médica? Opciones: El plazo que fije la ley aplicable; El plazo que defina el cliente.
- Por confirmar (depende de la pregunta 1): Corte de la rotación por despachador
- Por confirmar (depende de la pregunta 3): Tratamiento de datos personales de los conductores: consentimiento, exportación, borrado y conservación de la foto de la licencia y de la tarjeta médica
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación, para una segunda etapa
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo, para comprobar que no trata distinto a grupos protegidos
- Por confirmar (depende de la pregunta 2): Piloto en la planta de Riverside con formación y acompañamiento de supervisores, antes de las otras cinco plantas
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 7**
- Pregunta 1: ¿Cuánto tiempo se guardan las fotos de la licencia y de la tarjeta médica? Opciones: Plazo legal confirmado por el abogado del cliente; Otro plazo que decida el cliente.
- Pregunta 2: ¿De dónde sale el despachador de cada conductor? Opciones: El supervisor de ADP; Otra fuente que confirme el cliente.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora; El equipo del cliente.
- Por confirmar (depende de la pregunta 2): Rotación del panel también por despachador
- Por confirmar (opcional): Modelo que prediga qué conductor tiene riesgo alto de irse, como segunda etapa cotizada aparte
- Por confirmar (depende de la pregunta 1): Conservar y borrar las fotos de la licencia y de la tarjeta médica según el plazo que confirme el abogado
- Por confirmar (depende de la pregunta 3): Acompañar el piloto en Riverside y formar a los supervisores
- Excluido: Chat con el conductor (excluido)
- Excluido: Integración con el sistema de despacho (excluida)

**Llamada 8**
- Pregunta 1: ¿Cuánto tiempo hay que conservar las fotos de la licencia comercial y de la tarjeta médica de los conductores? Opciones: El plazo que fije la ley, a confirmar con el abogado del cliente; Otro plazo que defina el cliente.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: La consultora acompaña el piloto en la planta; El equipo del cliente lo acompaña.
- Por confirmar (depende de la pregunta 1): Conservación y borrado de las fotos de licencia y tarjeta médica según el plazo que fije la ley
- Por confirmar (depende de la pregunta 2): Acompañamiento del piloto en Riverside y formación de los supervisores
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, para una segunda etapa
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo, si se construye
- Excluido: Integración con el sistema de despacho
- Excluido: Chat entre supervisores y conductores dentro de la aplicación

**Llamada 9**
- Pregunta 1: ¿Quién acompaña el piloto en Riverside con la formación de los supervisores? Opciones: La consultora; El cliente con su equipo; Se decide después con Luis según los horarios.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: El plazo que fije la ley de California, a confirmar por el abogado del cliente; Un plazo propio que defina el cliente.
- Pregunta 3: ¿De dónde sale el despachador de cada conductor, si el sistema de despacho queda fuera? Opciones: El supervisor de ADP, que es el despachador en la mayoría de los casos; Otra fuente a definir.
- Por confirmar (depende de la pregunta 1): Formación de supervisores y acompañamiento del piloto en Riverside
- Por confirmar (depende de la pregunta 2): Conservación de la foto de la licencia y de la tarjeta médica según el plazo legal
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (opcional): Prueba de sesgo del modelo predictivo para verificar que no trata distinto a grupos protegidos
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones
- Excluido: Uso de la aplicación sin cobertura con sincronización posterior

**Llamada 10**
- Pregunta 1: ¿Quién acompaña el piloto en Riverside y la formación de los supervisores? Opciones: Lo acompaña la consultora; Lo hace el equipo de RR. HH. del cliente.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la foto de la tarjeta médica? Opciones: El plazo que fije la ley aplicable; Un plazo que defina el cliente.
- Por confirmar (depende de la pregunta 2): Manejo de datos personales de conductores: consentimiento, exportación y borrado, con el plazo de conservación pendiente
- Por confirmar (depende de la pregunta 1): Acompañamiento del piloto en Riverside y formación de los supervisores
- Por confirmar (opcional): Modelo predictivo de quién se va a ir, con alerta de riesgo y validación
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, si se hace
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 126 h
- Analítica de personas con historial (M): Historia de cada persona (altas, bajas, cambios de puesto y de supervisor) con indicadores de rotación por mes, por planta y por despachador: 76 h
- Encuestas a empleados (M): Encuestas anónimas en el celular a los treinta días, a los noventa días y a la salida, de tres preguntas cada una, con resultados agregados: 50 h

**Llamada 2:** 108 h
- Analítica de personas con historial (M): Historia de cada persona (altas, bajas, cambios de puesto, planta y supervisor) con indicadores de rotación, leyendo de ADP.: 72 h
- Encuestas a empleados (M): Encuesta de tres preguntas, anónima, a los 30 y 90 días de ingreso y al salir, en el celular.: 36 h

**Llamada 3:** 190 h
- Analítica de personas con historial (M): Historial de cada persona (altas, bajas, cambios de supervisor y de planta) con indicadores de rotación por planta, por despachador y por mes, cruzados con el supervisor como despachador: 62 h
- Encuestas a empleados (M): Encuestas anónimas al conductor a los 30 días, a los 90 días y al salir, de tres preguntas cada una, en español e inglés: 128 h
- Completada en una segunda llamada: Encuestas anónimas al conductor a los 30 días, a los 90 días y al salir, de tres preguntas cada una, en español e inglés

**Llamada 4:** 96 h
- Analítica de personas con historial (M): Modelo con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor) para calcular la rotación por planta, despachador y mes: 58 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas a los 30 y 90 días de entrar, y una encuesta de salida, en el celular, en inglés y español, con resultados agregados: 38 h

**Llamada 5:** 100 h
- Analítica de personas con historial (M): Historia de cada persona (altas, bajas, cambios de puesto y de supervisor) con indicadores de rotación por planta, despachador y mes: 64 h
- Encuestas a empleados (M): Encuestas anónimas cortas de tres preguntas a los 30 días, a los 90 días y a la salida, con resultados agregados: 36 h

**Llamada 6:** 88 h
- Analítica de personas con historial (M): Historia de cada persona leída de ADP (altas, bajas, cambios de planta y de supervisor) para calcular la rotación: 56 h
- Encuestas a empleados (S): Encuestas anónimas a los 30 y 90 días de entrar y de salida, de tres preguntas, en el celular, con resultados agregados: 32 h

**Llamada 7:** 140 h
- Analítica de personas con historial (M): Panel de rotación por planta y por mes, con la historia de cada persona (altas, bajas, cambios de supervisor) y el costo de reponer un conductor de 11.500 dólares: 92 h
- Encuestas a empleados (M): Encuesta anónima de tres preguntas a los 30 y a los 90 días de entrar, y encuesta de salida, con resultados agregados: 48 h

**Llamada 8:** 84 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de jefe): 56 h
- Encuestas a empleados (S): Encuesta corta de tres preguntas a los 30 y a los 90 días de entrar, y encuesta de salida, anónimas, en el celular: 28 h

**Llamada 9:** 120 h
- Analítica de personas con historial (M): Modelo de datos con la historia de cada persona (altas, bajas, cambios de planta y de supervisor) para calcular la rotación por planta, por despachador y por mes: 64 h
- Encuestas a empleados (M): Encuestas anónimas a los treinta y a los noventa días de ingreso, y encuesta de salida, de tres preguntas, en el celular, con resultados agregados: 56 h

**Llamada 10:** 116 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, puesto, planta y supervisor): 68 h
- Encuestas a empleados (M): Encuestas anónimas a los 30 días, a los 90 días y de salida, de tres preguntas, con resultados agregados: 48 h
