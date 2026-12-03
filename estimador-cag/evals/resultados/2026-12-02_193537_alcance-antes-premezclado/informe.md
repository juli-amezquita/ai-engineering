# Consistencia del inventario: alcance-antes-premezclado

- Transcripción: `transcripciones/rotacion_conductores_premezclado.txt` (huella 95808e08f7d0)
- Modelo: claude-haiku-5-5 · prompt b92849651e4d · commit 6b97d10
- Fecha: 2026-12-02T19:35:37
- Llamadas válidas: 10 de 10 · costo total 0.0547 USD

## Cifras

Las horas son base, sin el 10 % de imprevistos. Las del catálogo las calcula Python; las que quedan a revisar las pone el modelo.

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,750 | 1,734 | 1,492 | 1,932 | 29 % | 8 % |
| Horas del catálogo | 838 | 833 | 702 | 916 | 30 % | 9 % |
| Horas a revisar (del modelo) | 140 | 136 | 84 | 212 | 152 % | 31 % |
| Requisitos estimados | 11 | 11 | 11 | 11 | 0 % | 0 % |
| Requisitos por confirmar | 4 | 4 | 3 | 4 | 33 % | 11 % |
| Preguntas por confirmar | 3 | 3 | 2 | 3 | 50 % | 18 % |
| Preguntas con una opción supuesta | 3 | 3 | 2 | 3 | 50 % | 18 % |
| Acordados que dependen de una pregunta | 0 | 0 | 0 | 0 | — | — |
| Estimados con una frase dudosa | 0 | 0 | 0 | 1 | — | 316 % |

**Plataforma:** web en 10 de 10.

**Plazo pedido:** 13 semanas en 10 de 10.

**Horas que faltaban:** 3 de 10 inventarios necesitaron una segunda llamada para completar horas; quedan 0 partidas sin horas.

## Componentes estimados

| Componente | Llamadas en las que aparece | Tamaños | Unidades por llamada |
|---|---:|---|---:|
| Cuentas de usuario y roles | 10 de 10 | M ×10 | 1-1 |
| Inicio de sesión único (SSO) | 10 de 10 | S ×10 | 1-1 |
| Carga de archivos y multimedia | 10 de 10 | M ×1, S ×9 | 1-1 |
| Notificaciones y recordatorios | 10 de 10 | M ×1, S ×9 | 1-1 |
| Panel de administración | 10 de 10 | M ×7, S ×3 | 1-1 |
| Varios idiomas | 10 de 10 | S ×10 | 1-1 |
| Lecciones, cuestionarios y progreso | 10 de 10 | M ×5, S ×5 | 1-1 |
| Integración con un sistema de RR. HH. o nómina | 10 de 10 | L ×10 | 1-1 |
| Paneles y reportes | 10 de 10 | M ×7, S ×3 | 1-1 |
| Analítica de personas con historial | 10 de 10 | M ×9, S ×1 | 1-1 |
| Encuestas a empleados | 10 de 10 | M ×8, S ×2 | 1-1 |

## Cada llamada

Se estima lo acordado que no depende de ninguna pregunta por confirmar.

| Llamada | Plataforma | Horas base | Catálogo | A revisar | Estimados | Por confirmar | Excluidos | Preguntas | Con opción supuesta | Dependen de una pregunta | Con frase dudosa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | web | 1,872 | 892 | 176 | 11 | 4 | 3 | 3 | 3 | 0 | 0 |
| 2 | web | 1,932 | 916 | 196 | 11 | 3 | 2 | 2 | 2 | 0 | 0 |
| 3 | web | 1,926 | 896 | 212 | 11 | 4 | 2 | 3 | 3 | 0 | 0 |
| 4 | web | 1,808 | 916 | 104 | 11 | 4 | 2 | 3 | 3 | 0 | 0 |
| 5 | web | 1,492 | 702 | 84 | 11 | 3 | 1 | 3 | 3 | 0 | 0 |
| 6 | web | 1,726 | 820 | 140 | 11 | 4 | 2 | 3 | 3 | 0 | 0 |
| 7 | web | 1,675 | 820 | 102 | 11 | 4 | 2 | 3 | 3 | 0 | 0 |
| 8 | web | 1,710 | 846 | 102 | 11 | 4 | 2 | 3 | 3 | 0 | 0 |
| 9 | web | 1,743 | 820 | 152 | 11 | 4 | 2 | 2 | 2 | 0 | 0 |
| 10 | web | 1,621 | 750 | 132 | 11 | 4 | 2 | 2 | 2 | 0 | 1 |

## Lo que no se estima, las preguntas y las frases dudosas

**Llamada 1**
- Pregunta 1: ¿El despachador se toma del supervisor de ADP o del sistema de despacho? Opciones: supervisor de ADP; sistema de despacho. Se suponía: supervisor de ADP.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: lo que diga la ley; plazo que defina el abogado del cliente. Se suponía: lo que diga la ley.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: la consultora; el equipo del cliente. Se suponía: la consultora.
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, para una segunda etapa
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, condicionada a que se haga
- Por confirmar (condicionado): Plazo de conservación de la foto de la licencia y de la tarjeta médica, por confirmar con el abogado
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de supervisores, quién lo acompaña por confirmar
- Excluido: Integración con el sistema de despacho
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Uso sin conexión de la aplicación

**Llamada 2**
- Pregunta 1: Quién acompaña el piloto en Riverside y forma a los supervisores Opciones: la consultora acompaña el piloto; Mezclas Arroyo Seco lo hace sin acompañamiento. Se suponía: la consultora acompaña el piloto.
- Pregunta 2: Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica Opciones: lo que diga la ley; otro plazo que defina el cliente. Se suponía: lo que diga la ley.
- Por confirmar (opcional): Modelo predictivo de riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, si se construye
- Por confirmar (condicionado): Piloto acompañado en Riverside con formación de supervisores
- Excluido: Integración con el sistema de despacho, que queda fuera del alcance
- Excluido: Chat entre supervisores y conductores dentro de la aplicación, que queda fuera

**Llamada 3**
- Pregunta 1: ¿El despachador se toma del supervisor de ADP o del sistema de despacho? Opciones: supervisor de ADP; sistema de despacho. Se suponía: supervisor de ADP.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: lo que diga la ley; otro plazo definido por el cliente. Se suponía: lo que diga la ley.
- Pregunta 3: ¿Quién acompaña el piloto en Riverside y la formación de supervisores? Opciones: nosotros; el cliente. Se suponía: nosotros.
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios; para una segunda etapa
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, si se hace, para demostrar que no trata distinto a grupos protegidos y que lo usa una persona
- Por confirmar (condicionado): Plazo de guarda de la foto de la licencia y de la tarjeta médica, pendiente de confirmar con el abogado del cliente
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación y acompañamiento de los supervisores, antes de desplegar en las otras cinco plantas
- Excluido: Sistema de despacho de pedidos y camiones fuera del alcance; no se conecta
- Excluido: Chat dentro de la aplicación para hablar con el conductor

**Llamada 4**
- Pregunta 1: Quién acompaña el piloto en la planta de Riverside Opciones: La consultora acompaña el piloto; RR. HH. lo hace sin acompañamiento de la consultora. Se suponía: La consultora acompaña el piloto.
- Pregunta 2: De dónde sale el despachador de cada conductor Opciones: Supervisor de la integración de RR. HH. y nómina; Sistema de despacho, que queda fuera. Se suponía: Supervisor de la integración de RR. HH. y nómina.
- Pregunta 3: Cuánto tiempo se guardan la licencia y la foto de la tarjeta médica Opciones: El plazo que fije la ley, confirmado con el abogado; Borrar al vencer la tarjeta. Se suponía: El plazo que fije la ley, confirmado con el abogado.
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, para una segunda etapa
- Por confirmar (condicionado): Prueba de que el modelo predictivo no trata distinto a grupos protegidos, con una persona que decide
- Por confirmar (condicionado): Plazo de conservación de la licencia y de la foto de la tarjeta médica, por confirmar con el abogado
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de supervisores, si lo acompaña la consultora
- Excluido: Conexión con el sistema de despacho, que queda fuera del alcance
- Excluido: Chat entre supervisores y conductores dentro de la aplicación, que queda fuera

**Llamada 5**
- Pregunta 1: ¿Quién forma a los supervisores y acompaña el piloto en Riverside? Opciones: La consultora; El cliente. Se suponía: La consultora.
- Pregunta 2: ¿Cuánto tiempo se conservan la foto de la licencia y la de la tarjeta médica? Opciones: Plazo legal confirmado por el cliente; Plazo a definir por la consultora. Se suponía: Plazo legal confirmado por el cliente.
- Pregunta 3: ¿Se incluye el modelo predictivo de rotación? Opciones: Segunda etapa, cotizado aparte; No incluir. Se suponía: No incluir.
- Por confirmar (opcional): Alerta de riesgo alto de irse por conductor, con validación y explicación para los usuarios
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de supervisores
- Por confirmar (condicionado): Plazo de conservación de la licencia y la tarjeta médica según la ley, por confirmar
- Excluido: Chat con el conductor para avisos

**Llamada 6**
- Pregunta 1: ¿Quién acompaña el piloto en Riverside y forma a los supervisores? Opciones: La consultora lo acompaña; Lo hace el cliente. Se suponía: La consultora lo acompaña.
- Pregunta 2: ¿Cuánto tiempo se guardan la licencia y la foto de la tarjeta médica? Opciones: Plazo que fije la ley; Plazo que defina el cliente tras consultar a su abogado. Se suponía: Plazo que fije la ley.
- Pregunta 3: ¿De dónde sale el despachador de cada conductor? Opciones: Supervisor de ADP; Sistema de despacho (fuera de alcance). Se suponía: Supervisor de ADP.
- Por confirmar (condicionado): Conservación de la licencia y la foto de la tarjeta médica, plazo según lo que diga la ley, por confirmar
- Por confirmar (opcional): Modelo predictivo de quién se va a ir, como alerta de riesgo, para una segunda etapa y cotizado aparte
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, solo si se hace
- Por confirmar (condicionado): Acompañar el piloto en Riverside y formar a los supervisores, por confirmar
- Excluido: Conexión con el sistema de despacho
- Excluido: Chat entre supervisores y conductores

**Llamada 7**
- Pregunta 1: De dónde sale el despachador de cada conductor Opciones: supervisor de ADP; sistema de despacho. Se suponía: supervisor de ADP.
- Pregunta 2: Plazo de conservación de la foto de la licencia y de la tarjeta médica Opciones: el plazo que diga la ley; otro plazo. Se suponía: el plazo que diga la ley.
- Pregunta 3: Quién acompaña el piloto y forma a los supervisores Opciones: lo hace la consultora; lo hace el cliente. Se suponía: lo hace el cliente.
- Por confirmar (condicionado): Plazo de conservación de la foto de la licencia y de la tarjeta médica, por confirmar con el abogado según la ley
- Por confirmar (opcional): Modelo predictivo de riesgo de que un conductor se vaya, con alerta, para una segunda etapa y cotización aparte
- Por confirmar (condicionado): Prueba de que el modelo predictivo no trata distinto a grupos protegidos, y uso con revisión humana
- Por confirmar (condicionado): Formación de supervisores y acompañamiento del piloto en Riverside, antes de desplegar en las otras cinco plantas, por confirmar quién lo hace
- Excluido: Chat dentro de la aplicación entre supervisores y conductores
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 8**
- Pregunta 1: ¿Qué sistema define el despachador de cada conductor? Opciones: supervisor de ADP; sistema de despacho. Se suponía: supervisor de ADP.
- Pregunta 2: ¿Quién acompaña el piloto en Riverside y la formación de supervisores? Opciones: la consultora; el cliente. Se suponía: la consultora.
- Pregunta 3: ¿Cuánto tiempo se guardan la licencia y la tarjeta médica? Opciones: lo que diga la ley; plazo a confirmar con el abogado. Se suponía: lo que diga la ley.
- Por confirmar (condicionado): Plazo de conservación de la licencia y la tarjeta médica, por confirmar con el abogado del cliente
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, para una segunda etapa
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, con una persona que tome la decisión final
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de supervisores, según horarios
- Excluido: Chat entre supervisores y conductores dentro de la aplicación
- Excluido: Integración con el sistema de despacho de pedidos y camiones

**Llamada 9**
- Pregunta 1: ¿Quién acompaña el piloto de Riverside y la formación de los supervisores? Opciones: lo acompaña la consultora; lo hace el cliente. Se suponía: lo hace el cliente.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: lo que diga la ley (por confirmar); otro plazo que defina el cliente. Se suponía: lo que diga la ley (por confirmar).
- Por confirmar (condicionado): Retención y borrado de la foto de la licencia y de la tarjeta médica según la ley, por confirmar
- Por confirmar (opcional): Modelo que predice el riesgo de que un conductor se vaya, con validación y explicación para los usuarios
- Por confirmar (condicionado): Prueba de que el modelo predictivo no trata distinto a grupos protegidos, con documentación
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de los supervisores, antes de desplegar en las otras cinco plantas
- Excluido: Integración con el sistema de despacho
- Excluido: Chat entre supervisores y conductores dentro de la aplicación

**Llamada 10**
- Pregunta 1: ¿Quién acompaña el piloto en Riverside y la formación de supervisores? Opciones: Lo acompaña la consultora; Lo hace RR. HH. sin la consultora. Se suponía: Lo acompaña la consultora.
- Pregunta 2: ¿Cuánto tiempo se guardan la foto de la licencia y la de la tarjeta médica? Opciones: Plazo que fija la ley de California; Plazo que defina el abogado del cliente. Se suponía: Plazo que fija la ley de California.
- Por confirmar (condicionado): Guardar solo la fecha de vencimiento y la foto de la tarjeta médica, sin datos del examen, con criterio de conservación de datos de salud pendiente de confirmar
- Por confirmar (opcional): Modelo predictivo de riesgo de que un conductor se vaya, como segunda etapa y cotizado aparte
- Por confirmar (condicionado): Prueba de sesgo del modelo predictivo, solo si se construye
- Por confirmar (condicionado): Piloto en la planta de Riverside con formación de supervisores, antes de desplegar en las otras cinco plantas; quién lo acompaña queda por definir
- Excluido: Integración con el sistema de despacho: excluida, no se toca
- Excluido: Chat entre supervisores y conductores: excluido, ya usan WhatsApp
- Frase dudosa («lo confirmo»): Integración de solo lectura con ADP para leer altas, bajas, puesto, planta y supervisor de las personas; sin escribir en ADP ni tocar la nómina

## Horas que puso el modelo

Son las que hay que revisar: el catálogo no tiene referencia.

**Llamada 1:** 176 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor) e indicadores de rotación: 144 h
- Encuestas a empleados (M): Encuestas anónimas al conductor a los 30 y 90 días de entrar, y encuesta de salida, de tres preguntas, en celular y en dos idiomas: 32 h
- Completada en una segunda llamada: Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor) e indicadores de rotación

**Llamada 2:** 196 h
- Analítica de personas con historial (M): Modelo de datos con la historia de cada conductor (altas, bajas, cambios de planta y de supervisor) e indicadores de rotación por planta, por despachador y por mes: 78 h
- Encuestas a empleados (M): Encuestas anónimas a los 30 y a los 90 días de entrar, y encuesta de salida, con resultados agregados: 118 h
- Completada en una segunda llamada: Encuestas anónimas a los 30 y a los 90 días de entrar, y encuesta de salida, con resultados agregados

**Llamada 3:** 212 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de jefe) e indicadores de rotación: 124 h
- Encuestas a empleados (M): Encuestas anónimas al conductor a los 30 y 90 días de entrar, y encuesta de salida, de tres preguntas, con resultados agregados: 88 h
- Completada en una segunda llamada: Encuestas anónimas al conductor a los 30 y 90 días de entrar, y encuesta de salida, de tres preguntas, con resultados agregados

**Llamada 4:** 104 h
- Analítica de personas con historial (M): Historial de cada persona (altas, bajas, cambios de planta, puesto y supervisor) para calcular la rotación por mes: 68 h
- Encuestas a empleados (M): Encuestas anónimas a los 30 y a los 90 días de entrar, y una de salida, con resultados agregados: 36 h

**Llamada 5:** 84 h
- Analítica de personas con historial (S): Historia de cada persona (altas, bajas, cambios de planta, puesto y supervisor) para calcular la rotación por mes, por planta y por despachador: 44 h
- Encuestas a empleados (S): Encuesta corta anónima a los treinta y a los noventa días de entrar, y encuesta de salida de tres preguntas, en el celular y en inglés y español: 40 h

**Llamada 6:** 140 h
- Analítica de personas con historial (M): Historial de cada persona (altas, bajas, cambios de puesto y de supervisor) con indicadores de rotación por planta, por despachador (supervisor de ADP) y por mes: 92 h
- Encuestas a empleados (M): Tres encuestas anónimas de tres preguntas en el celular: a los 30 días, a los 90 días y de salida: 48 h

**Llamada 7:** 102 h
- Analítica de personas con historial (M): Panel de rotación por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor), leyendo los datos de ADP: 64 h
- Encuestas a empleados (M): Encuestas anónimas de tres preguntas en el celular a los 30 y 90 días de entrar, y una de salida: 38 h

**Llamada 8:** 102 h
- Analítica de personas con historial (M): Historial de cada persona (altas, bajas, cambios de puesto, planta y supervisor) con indicadores de rotación, leyendo los datos de ADP: 64 h
- Encuestas a empleados (M): Encuesta corta de tres preguntas a los 30 y 90 días de ingreso y en la salida, anónima, con resultados agregados: 38 h

**Llamada 9:** 152 h
- Analítica de personas con historial (M): Panel de rotación de conductores por planta, por despachador y por mes, con la historia de cada persona (altas, bajas, cambios de puesto y de supervisor) y quién se fue y cuándo había entrado: 104 h
- Encuestas a empleados (S): Encuestas anónimas y cortas de tres preguntas a los 30 días, a los 90 días y de salida, con resultados agregados: 48 h

**Llamada 10:** 132 h
- Analítica de personas con historial (M): Analítica de personas con la historia de cada conductor (altas, bajas, cambios de planta, puesto y supervisor) para calcular la rotación, leyendo los datos de ADP: 90 h
- Encuestas a empleados (M): Encuestas anónimas a conductores a los 30 y a los 90 días de entrar, y encuesta de salida; tres preguntas cada una, en el celular y en dos idiomas: 42 h
