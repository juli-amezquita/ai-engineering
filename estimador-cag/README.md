# Estimador CAG

El estimador lee la transcripción de una reunión con un cliente y devuelve dos documentos: un informe interno para la consultora, con las horas, los costos y los márgenes, y una propuesta de negocio para el cliente. Usa una arquitectura CAG (*Cache-Augmented Generation*): en lugar de buscar información en una base de datos, cada llamada al modelo lleva en su system prompt, las instrucciones fijas que el modelo recibe siempre, el catálogo de componentes y tres estimaciones de referencia de la consultora.

Es mi versión del proyecto guía del Máster en AI Engineering de LIDR. La sesión 2 armó el servicio, la sesión 3 sumó la interfaz con Streamlit, streaming y panel lateral de contexto CAG, y la sesión 4 añadió plantillas Jinja2 versionadas (`v1/` y `v2/`), preferencias tipadas (`detail_level` y `output_format`) y guardrails locales. **Esta rama (sesión 5)** evoluciona el estimador hacia sesiones conversacionales multi-turno (`POST /sessions`, `GET /sessions/{session_id}` y `POST /sessions/{session_id}/estimate` en `multipart/form-data`) con ventana deslizante (`MAX_TURNS = 6`), memoria estructurada `ProjectMetadata` separada del historial y actualizada con un enfoque híbrido de tres capas, extracción local de adjuntos PDF y Word (Camino B con guardrails) y panel visible de memoria en Streamlit con botón "Nueva conversación". La consultora, los clientes y las cifras son ficticios: una consultora pequeña del sur de California que hace productos de RR. HH. y People Analytics para empresas de cemento, hormigón premezclado, áridos y minería.

## Cómo funciona

Una estimación pasa por dos llamadas al modelo y por varios cálculos en Python. El modelo hace lo que exige leer y redactar, y Python pone todas las cifras, así que las cuentas siempre cuadran. La interfaz guiada y la API usan exactamente el mismo servicio, y la API guarda cada estimación en PostgreSQL.

```mermaid
flowchart TD
    UI["Interfaz guiada<br/>(Streamlit)"] --> S
    API["API<br/>/estimate/questions y /estimate"] --> S
    S["Transcripción de la reunión"] --> M1["Llamada 1 al modelo<br/>inventario de alcance:<br/>qué pidió el cliente y con qué componente"]
    M1 --> Q["Preguntas a la consultora<br/>lo que la reunión dejó abierto<br/>y los datos que faltan, con opciones"]
    Q -->|con respuestas| M1b["Llamada 1 otra vez<br/>el inventario con las respuestas"]
    Q -->|sin preguntas o sin respuestas| P1
    M1b --> P1["Python<br/>horas de cada partida con el catálogo<br/>y plazo en semanas"]
    P1 --> M2["Llamada 2 al modelo<br/>plan: etapas, entregables y textos,<br/>sin poder tocar las horas"]
    M2 --> P2["Python<br/>cronograma semana a semana,<br/>costos, precio y controles"]
    P2 --> R1["Informe interno<br/>para la consultora"]
    P2 --> R2["Propuesta<br/>para el cliente"]
```

1. **El modelo arma el inventario de alcance.** Lee la transcripción y el catálogo, y devuelve la lista de requisitos de la reunión. De cada requisito dice si quedó acordado, si es opcional, si depende de algo que no se decidió o si se excluyó. También cita la frase de la reunión que lo respalda y elige el componente del catálogo que lo cubre, con su tamaño (S, M o L). Además devuelve la plataforma, el plazo que pidió el cliente, con las palabras que usó, las preguntas que la reunión dejó sin responder, sin suponer ninguna respuesta, y qué datos de una lista fija no da la reunión. La respuesta llega en JSON gracias a *structured outputs*, una función de la API que obliga al modelo a seguir un esquema fijo (`app/schemas/inventory.py`).
2. **El estimador pregunta lo que falta.** Antes de seguir, muestra lo que la reunión dejó abierto y los datos de una lista fija que la reunión no dio, cada uno con sus opciones. La consultora responde lo que sabe, o estima sin responder. Python escribe las respuestas como cambios de alcance y el inventario se repite una vez con ellas (ver **Cómo se decide el alcance**).
3. **Python pone las horas y el plazo.** Calcula las horas de cada requisito con el catálogo (`app/context/catalog.py`), según el componente, el tamaño, la cantidad y la plataforma, y pasa el plazo a semanas: «en unos cuatro meses» son 17. El modelo solo pone horas a lo que el catálogo no cubre, y esas partidas quedan marcadas para que alguien las revise.
4. **El modelo organiza el proyecto y redacta.** En la segunda llamada recibe la transcripción y las partidas con sus horas, y devuelve el plan (`app/schemas/plan.py`). El plan trae las etapas con sus semanas y sus entregables, en qué etapas se trabaja cada partida, los gastos reembolsables, la propuesta de valor y los riesgos para la consultora. El esquema del plan no tiene campos de horas, así que el modelo no las puede cambiar.
5. **Python arma el cronograma y el precio.** Suma un 10 % de imprevistos sobre el costo del proyecto, reparte las horas semana a semana y comprueba que nadie pase de 40 horas por semana (ver **Cómo se arma el cronograma**). Después calcula el precio que deja un 30 % de utilidad neta, sin pasar de 150 USD por hora, junto con el estado de resultados, la caja, el margen de negociación, la sensibilidad y los controles.
6. **Python escribe los dos documentos en Markdown.** El informe interno es confidencial: trae los costos, los márgenes, las alertas, la comparación con proyectos terminados y de dónde sale cada hora. La propuesta para el cliente trae la propuesta de valor, el cronograma por etapa, la inversión y la forma de pago. Cada tarifa de la propuesta ya incluye su costo, sus imprevistos y la rentabilidad, así que esas partes nunca se ven por separado, y todo suma el precio exacto, al dólar.

Tres principios de alcance guían todo el recorrido. Solo se estima lo que la reunión dejó acordado, sin añadir ni quitar nada. Lo que quedó sin decidir no se estima, no se supone y aparece en los dos documentos como un punto por confirmar. Y el alcance solo lo cambia la consultora, con el campo `scope_changes`.

## Cómo probarlo

### Lo que necesitas

- Git, Python 3.11 y [uv](https://docs.astral.sh/uv/), el gestor de dependencias del proyecto.
- Una API key de Anthropic.
- Si quieres el respaldo, una API key de Gemini, creada en Google AI Studio en un proyecto con facturación. El nivel gratuito usa los datos para mejorar los productos de Google, y las transcripciones traen datos de empleados.
- Para guardar las estimaciones, Docker, que levanta PostgreSQL. Sin él, la API las guarda en memoria y se pierden al apagar el servidor.

### Instalación

Esta versión está en la rama `entregable-session-5` y en `pre-session-05`, que apunta al mismo commit para la entrega de la sesión 5. Si clonas el repositorio sin indicar la rama, git descarga `mis-entregables`, que tiene la última versión ya fusionada. Por eso hay que pedir la rama al clonar:

```bash
git clone -b pre-session-05 https://github.com/juli-amezquita/ai-engineering.git
cd ai-engineering/estimador-cag
uv sync
cp .env.example .env
```

Después escribe tu clave en `ANTHROPIC_API_KEY`, dentro de `.env`, y la de Gemini en `GEMINI_API_KEY` si quieres el respaldo.

Para guardar las estimaciones, arranca PostgreSQL con Docker. Escucha solo en tu equipo (`127.0.0.1:5432`), y la primera vez crea dos bases: `estimations`, la de la API, y `estimations_test`, la de los tests:

```bash
docker compose up -d
```

Y agrega al `.env` la URL de esa base:

```bash
DATABASE_URL=postgresql+asyncpg://estimator:estimator_dev@127.0.0.1:5432/estimations
```

El usuario y la contraseña son los de desarrollo que trae `docker-compose.yml`. Con `docker compose down` se para, y las estimaciones quedan en el volumen `postgres_data`. Las demás variables ya tienen un valor por defecto:

| Variable | Por defecto | Para qué sirve |
|---|---|---|
| `LLM_MODEL` | `claude-haiku-5-5` | El modelo principal. El proveedor sale del nombre: `claude-*` es Anthropic y `gemini-*` es Google |
| `LLM_FALLBACK_MODEL` | `gemini-4-hydrogen` | El respaldo, que responde si el principal falla. Solo se activa si tiene su clave, y con `none` se apaga |
| `ANTHROPIC_API_KEY` | Obligatoria con un modelo `claude-*` | La clave de Anthropic |
| `GEMINI_API_KEY` | Vacía | La clave de Gemini. Sin ella no hay respaldo |
| `LLM_TIMEOUT_SECONDS` | `180` | Cuántos segundos sin recibir datos del proveedor se esperan antes de dar la llamada por colgada |
| `USE_VERTEX_AI` | `false` | Con `true`, los dos modelos se piden a través de Vertex AI, con las credenciales de Google Cloud de la máquina en lugar de las claves |
| `GCP_PROJECT_ID`, `GCP_LOCATION` | Vacías | El proyecto y la región de Google Cloud, obligatorios con Vertex AI |
| `DATABASE_URL` | Vacía | La PostgreSQL donde se guardan las estimaciones. Sin ella, se guardan en memoria y se pierden al apagar; en producción es obligatoria |
| `RETENTION_DAYS` | `90` | Los días que se guarda cada estimación antes de borrarse sola, porque la transcripción trae datos de empleados |
| `TEST_DATABASE_URL` | Vacía | Solo para los tests de integración, que vacían la tabla, así que el nombre de la base tiene que terminar en `_test` |
| `RESPONSE_CACHE` | `false` | Con `true`, una llamada al modelo que ya se hizo se responde con lo guardado, sin llamar al modelo. Con ella, la misma reunión da siempre la primera estimación |
| `RESPONSE_CACHE_TTL_HOURS` | `24` | Las horas que dura cada respuesta guardada. No pueden pasar de `RETENTION_DAYS`, porque la respuesta puede citar frases de la reunión |
| `PII_GUARDRAIL_MODE` | `redact` | Política local del guardrail de datos personales en entrada: `redact` (reemplaza correos, teléfonos, SSN e IBAN en local), `log_only` (solo registra conteos) o `block` (aborta con 400) |
| `SESSION_MAX_TURNS` | `6` | Máximo de pares `(usuario, asistente)` que conserva la ventana deslizante del historial en una sesión multi-turno |
| `SESSION_TTL_HOURS` | `24` | Horas de inactividad antes de expirar una sesión conversacional en memoria (Política 2 de olvido) |
| `ESTIMATOR_API_URL` | `http://127.0.0.1:8000` | Dónde encuentra la interfaz a la API. Solo la lee la interfaz |
| `APP_ENV` | `development` | El entorno: `development`, `staging` o `production` |
| `LOG_LEVEL` | `DEBUG` | Cuánto detalle muestran los logs de la aplicación |

El `.env` nunca entra en git. Si falta la clave del modelo principal, el servidor no arranca; si falta la del respaldo, arranca sin respaldo y lo avisa en el log. Lo mismo con la base de datos: si hay `DATABASE_URL` y PostgreSQL no responde, el servidor no arranca, y sin `DATABASE_URL` arranca en memoria y lo avisa.

### La interfaz

La interfaz es un cliente de la API, así que primero arranca la API, en una terminal:

```bash
uv run uvicorn app.main:app
```

Y después la interfaz, en otra:

```bash
uv run streamlit run streamlit_app.py
```

Se abre en <http://localhost:8501> y busca la API en `http://127.0.0.1:8000`; si corre en otra dirección, ponla en `ESTIMATOR_API_URL`. Si no encuentra la API, lo dice y no sigue. Es un formulario guiado, no un chat, y funciona en dos pasos:

![Recorrido por la interfaz guiada del estimador](docs/demo-interfaz.gif)

1. **Pegas la transcripción y pulsas «Revisar el alcance».** Si quieres, le das un nombre para encontrarla en el historial. Un recuadro de estado muestra los requisitos que el modelo va encontrando en la reunión, cada uno con su estado. Tarda unos 40 segundos.
2. **Respondes lo que falta y eliges cómo quieres la salida.** Este paso es siempre un formulario (`st.form`), incluso cuando la reunión no dejó preguntas abiertas. Si faltan datos o decisiones, aparecen juntas las preguntas que la reunión dejó abiertas y los datos que faltan, cada una con sus opciones como botones, más «Otra respuesta» y «Todavía no se sabe», con un aviso de qué no se estima si quedan sin responder. Al pie del formulario eliges dos preferencias tipadas: **Nivel de detalle** (`Resumen`, `Medio` o `Detallado`) y **Formato de salida** (`Tabla por fases`, `Desglose por partidas` o `Narrativo`). Después pulsas «Estimar con estas respuestas», «Estimar sin responder» o «Estimar» si no había preguntas.

La estimación se va escribiendo en pantalla: el recuadro de estado muestra el resumen del proyecto y la propuesta de valor mientras el modelo los escribe, y los pasos que hace Python, como el total de horas del catálogo. Al terminar aparecen dos pestañas: el informe interno y la propuesta para el cliente. Sin respuestas, la estimación usa el inventario de la revisión y no hace otra llamada; con respuestas, repite el inventario una vez. En la reunión de las canteras, con seis respuestas, todo tardó unos dos minutos.

Todo queda guardado en el historial de la API. El selector «Estimaciones guardadas» abre cualquiera, también las de otra sesión o las que se hicieron con la API, y lo que se ve depende de su estado: si falta estimar, sus preguntas y preferencias; si está completa, los informes, con la transcripción, las respuestas, la versión del prompt (`prompt_version`) y las preferencias usadas en desplegables; y si falló, el error y un botón para reintentar desde donde falló.

#### Sesión conversacional multi-turno y adjuntos (Sesión 5)

Debajo del flujo guiado, la sección **Sesión conversacional multi-turno y adjuntos (PDF / Word)** permite refinar una estimación en varios turnos (`POST /sessions/{session_id}/estimate` con `multipart/form-data`), subir documentos complementarios (`.pdf`, `.docx`, `.txt`, `.md`) extraídos en local con guardrails, ver en el panel lateral cómo evoluciona `project_metadata` separado de la ventana deslizante (`N/6`), y reiniciar limpiamente con el botón **Nueva conversación**:

![Demo de sesión multi-turno, adjunto PDF, memoria project_metadata y reset](docs/demo-sesion-5.gif)

El panel lateral muestra lo que recibe el modelo, de solo lectura. Arriba están los tres system prompts renderizados desde las plantillas Jinja2 (el del inventario, el del plan y el corto que completa las horas que faltan), con su versión y su huella, y las tres estimaciones de referencia, tal como entran al prompt del plan. Los da `GET /api/v1/context`, que sale del mismo `app/prompts/loader.py` que usa el servicio, así que son exactamente los que se envían. Abajo están las métricas de la estimación abierta: el modelo y, para cada llamada y en total, los tokens de entrada y de salida y el tiempo, además del costo estimado. Los tokens de entrada incluyen el system prompt que se escribe en la caché del proveedor o se lee de ella, porque Anthropic los cuenta aparte, y sin ellos el inventario parecería tener 1,656 tokens de entrada cuando su system prompt solo ya tiene unos 7,900.

La interfaz no importa ningún servicio: pide todo a la API con `api_client.py` y lee las respuestas con los esquemas de la API, que son el contrato. Por eso no necesita las claves, que solo lee el servidor. Antes de mandar la transcripción, la valida con las mismas reglas que la API, entre 50 y 200,000 caracteres, y explica los errores con el mensaje que da la API.

Por seguridad, `.streamlit/config.toml` hace que la interfaz solo responda en tu propio equipo (`localhost`), para que nadie de tu red pueda usarla para estimar con tu clave, y apaga las estadísticas de uso de Streamlit.

### La API

```bash
uv run uvicorn app.main:app --reload
```

La documentación interactiva de la API, Swagger, queda en <http://localhost:8000/docs>, y la misma documentación en formato ReDoc, en `/redoc`. El estado del servicio se consulta con `GET /health`.

Una estimación se hace en dos pasos, como en la interfaz. Para estimar con la transcripción de prueba del repositorio, que describe un productor ficticio de áridos que quiere una app de incorporación y de formación en seguridad MSHA (la agencia de seguridad minera de EE. UU.) para sus canteras:

```bash
curl -s http://localhost:8000/health
```

Primero, las preguntas. `POST /api/v1/estimate/questions` hace solo el inventario, en unos 40 segundos, guarda la estimación y devuelve su `estimation_id` con lo que hay que preguntar:

```bash
python3 -c 'import json; print(json.dumps({"name": "Canteras", "transcription": open("transcripciones/onboarding_seguridad_canteras.txt", encoding="utf-8").read()}))' | curl -s -X POST http://localhost:8000/api/v1/estimate/questions -H "Content-Type: application/json" --data-binary @- -o preguntas.json
```

Después, la estimación. `POST /api/v1/estimate` recibe ese `estimation_id`, las respuestas en `answers` (con la pregunta tal como llegó y una de sus opciones o el texto de «Otra respuesta») y, opcionalmente, `detail_level` y `output_format`. La transcripción no se vuelve a mandar, porque ya está guardada:

```bash
python3 -c 'import json; print(json.dumps({"estimation_id": json.load(open("preguntas.json"))["estimation_id"], "answers": [{"question": "¿Quién prepara los contenidos, como textos, videos y cuestionarios?", "answer": "El cliente ya los tiene"}], "detail_level": "medium", "output_format": "phases_table"}))' | curl -s -X POST http://localhost:8000/api/v1/estimate -H "Content-Type: application/json" --data-binary @- -o respuesta.json
```

Python escribe las respuestas como cambios de alcance. «Todavía no se sabe» no se escribe, así que esa pregunta sigue por confirmar. Sin respuestas, la estimación usa el inventario guardado y solo pide el plan; con respuestas, repite el inventario una vez con ellas. Todo el recorrido tarda entre uno y dos minutos y cuesta unos 0.02 USD.

Si quieres cambiar o aclarar el alcance con tus propias palabras, agrega `scope_changes` al body de las preguntas. Lo que diga ese campo manda sobre la transcripción:

```json
{"transcription": "...", "scope_changes": "Incluir la producción de los contenidos de la Parte 46 en inglés y español."}
```

Cada estimación queda guardada, y se puede volver a ella:

```bash
curl -s http://localhost:8000/api/v1/estimates
```

```bash
curl -s http://localhost:8000/api/v1/estimates/<estimation_id>
```

Si una estimación falla, por ejemplo porque el proveedor no respondió, queda guardada como `fallida`, y se reintenta desde donde falló con `POST /api/v1/estimates/<estimation_id>/retry`. Con `DELETE /api/v1/estimates/<estimation_id>` se borra, con su transcripción.

Los dos pasos tienen también una versión en streaming, que es la que usa la interfaz: `POST /api/v1/estimate/questions/stream` y `POST /api/v1/estimate/stream`. Reciben el mismo cuerpo y responden con Server-Sent Events: el avance mientras el modelo escribe y, al final, el mismo resultado. Con `-N`, curl los muestra a medida que llegan:

```bash
python3 -c 'import json; print(json.dumps({"transcription": open("transcripciones/onboarding_seguridad_canteras.txt", encoding="utf-8").read()}))' | curl -sN -X POST http://localhost:8000/api/v1/estimate/questions/stream -H "Content-Type: application/json" --data-binary @-
```

Y el contexto CAG que recibe el modelo, de solo lectura:

```bash
curl -s http://localhost:8000/api/v1/context
```

Para guardar los dos documentos en archivos:

```bash
python3 -c 'import json; r = json.load(open("respuesta.json")); open("informe_interno.md", "w").write(r["estimation"]); open("propuesta.md", "w").write(r["client_proposal"]); print(r["summary"])'
```

Si no tienes una API key, en [`docs/ejemplos-de-salida/`](docs/ejemplos-de-salida/) está la salida real de los dos pasos, del 2026-12-02 y con el código de esta versión: las preguntas, la respuesta completa de la estimación con las respuestas, el informe interno y la propuesta. Salió de 17 semanas, 2,099 horas base y 305,556 USD, con tres alertas, todas de esa reunión.

### Qué recibe y qué devuelve la API

Los endpoints:

| Endpoint | Qué hace |
|---|---|
| `POST /api/v1/estimate/questions` | Hace el inventario, guarda la estimación y devuelve su `estimation_id` con las preguntas |
| `POST /api/v1/estimate` | Estima una estimación revisada, con las respuestas |
| `GET /api/v1/estimates` | El historial, de la más reciente a la más antigua, sin las transcripciones ni los informes. Con `limit`, hasta 200 (por defecto, 50) |
| `GET /api/v1/estimates/{estimation_id}` | Una estimación completa: la transcripción, las preguntas, las respuestas y el resultado |
| `POST /api/v1/estimates/{estimation_id}/retry` | Reintenta una estimación que falló, con las mismas respuestas |
| `DELETE /api/v1/estimates/{estimation_id}` | Borra una estimación, con su transcripción |
| `POST /api/v1/estimate/questions/stream` | Lo mismo que las preguntas, con el avance en Server-Sent Events |
| `POST /api/v1/estimate/stream` | Lo mismo que la estimación, con el avance en Server-Sent Events |
| `GET /api/v1/context` | Los system prompts y las estimaciones de referencia que recibe el modelo, de solo lectura |

`POST /api/v1/estimate/questions` recibe:

| Campo | Qué lleva |
|---|---|
| `transcription` | La transcripción de la reunión, de 50 a 200,000 caracteres. Es obligatoria |
| `scope_changes` | Los cambios o aclaraciones de alcance que decide la consultora, hasta 20,000 caracteres. Es opcional y manda sobre la transcripción |
| `name` | Un nombre para reconocer la estimación en el historial, hasta 200 caracteres. Es opcional |

Y devuelve `estimation_id` y `questions`, con `id`, `kind` (`reunion` si la dejó abierta la reunión, `dato` si es un dato que falta), `question`, `options` y `not_estimated_until_answered`, además del modelo, los tokens, el costo y el tiempo de esa llamada, y su detalle en `calls`.

`POST /api/v1/estimate` (y `POST /api/v1/estimate/stream`) también acepta el parámetro de consulta opcional `?prompt_version=v1` (por defecto `v1`, disponible `v2`). Recibe en el cuerpo:

| Campo | Qué lleva |
|---|---|
| `estimation_id` | El que devolvió `POST /api/v1/estimate/questions`. Es obligatorio |
| `answers` | Las respuestas a sus preguntas: hasta 40, cada una con `question` y `answer`. Es opcional; Python las escribe como cambios de alcance |
| `detail_level` | Nivel de detalle de la salida: `summary`, `medium` (por defecto) o `detailed`. Es opcional |
| `output_format` | Formato preferido de la salida: `phases_table` (por defecto), `line_items` o `narrative`. Es opcional |

`POST /api/v1/estimate` devuelve:

| Campo | Qué lleva |
|---|---|
| `estimation_id` | El identificador de la estimación: la clave con la que se guarda y la que une en los logs todas sus llamadas al modelo |
| `estimation` | El informe interno, en Markdown. Es confidencial y no se envía al cliente |
| `client_proposal` | La propuesta de valor y de negocio para el cliente, en Markdown |
| `model`, `provider` | El modelo y el proveedor que respondieron |
| `prompt_version` | La versión de plantilla de prompt usada para estimar (por defecto, `"v1"`) |
| `detail_level`, `output_format` | El nivel de detalle y el formato de salida aplicados en la estimación |
| `summary` | Las cifras clave que calcula Python (precio, honorarios, gastos, tarifa media, margen y caja); las semanas del cronograma y las que pidió el cliente (`requested_weeks`); los cambios que Python hizo en las etapas (`schedule_adjustments`); los puntos de alcance sin decidir; las alertas; y las horas que puso el modelo, que hay que revisar (`review_hours` y `review_items`) |
| `usage` | Los tokens de todas las llamadas: de entrada, los que se escribieron y se leyeron de la caché del prompt del proveedor, y de salida. Con la caché de respuestas encendida, también cuántas llamadas salieron de ella (`cached_responses`), que no suman tokens ni costo |
| `estimated_cost_usd` | El costo estimado de todas las llamadas al modelo |
| `latency_ms`, `created_at` | Cuánto tardaron las llamadas y cuándo se hizo la estimación |
| `calls` | Cada llamada al modelo, en orden, con las de las preguntas: quién respondió, los tokens, el tiempo, el costo, si se reintentó, si respondió el respaldo y si salió de la caché de respuestas |

Cada estimación del historial tiene un estado: `revisada` (tiene las preguntas y falta estimar), `estimando`, `completa` o `fallida`, con el error. También dice cuánto costó, contando los intentos que fallaron, y cuándo se borra (`expires_at`).

Si algo falla, responde con uno de estos códigos:

| Código | Cuándo |
|---|---|
| 200 | La estimación o las preguntas se generaron |
| 400 | Entrada bloqueada por guardrail de entrada: intento de *prompt injection* o PII con `PII_GUARDRAIL_MODE=block` |
| 404 | No existe la estimación, o ya se borró |
| 409 | La estimación está en curso, ya está completa, o se pidió reintentar una que no falló |
| 422 | La transcripción falta, mide menos de 50 o más de 200,000 caracteres, o no describe un proyecto de software; el `estimation_id` no es un UUID; `detail_level` / `output_format` salen de su enum; o `prompt_version` no existe |
| 500 | La API key no es válida. No se dan más detalles |
| 502 | El modelo devolvió algo que no sirve como estimación, o el proveedor rechazó la petición |
| 503 | El proveedor está saturado o no hay conexión, y el respaldo tampoco respondió |
| 504 | El proveedor tardó demasiado |

Antes de responder con un error, el estimador intenta con el respaldo, como explica "El respaldo de otro proveedor", en las decisiones de diseño.

En los endpoints en streaming, la respuesta ya salió con 200 cuando empieza el stream. Por eso el 422 de un cuerpo inválido y, en la estimación, el 404 y el 409 se responden antes de abrirlo, como código HTTP. Lo que falla después llega como un evento `error`, con el código y el mensaje que tendría la versión normal. Los eventos son:

| Evento | Cuándo |
|---|---|
| `step_started` | Empieza un paso: el inventario, las horas que faltan, las horas, el plan o el precio |
| `step_done` | Termina un paso, con una frase que lo resume |
| `requirements` | El modelo escribió más requisitos del inventario. Trae todos los escritos hasta ahora, con su estado |
| `proposal` | El modelo escribió más del resumen o de la propuesta de valor. Trae todo lo escrito hasta ahora |
| `result` | El último evento si todo salió bien: lo mismo que devuelve la versión normal |
| `error` | El último evento si algo falló, con `status_code` y `detail` |

## Cómo está organizado el código

```
estimador-cag/
├── app/
│   ├── main.py                    # la app FastAPI, /health, Swagger y la configuración al arrancar
│   ├── config.py                  # las variables de entorno, con Pydantic BaseSettings
│   ├── logging_config.py          # los logs en JSON, una línea por evento, sin el texto de las transcripciones
│   ├── routers/
│   │   └── estimations.py         # los endpoints de las preguntas, la estimación, el historial, el streaming y el contexto, y sus códigos de error
│   ├── adapters/
│   │   ├── pydantic_ai_llm.py     # el único que habla con los proveedores: PydanticAI, Claude y el respaldo de Gemini
│   │   ├── postgres_repository.py # el repositorio en PostgreSQL: la tabla estimation_runs y el bloqueo
│   │   ├── memory_repository.py   # el repositorio en memoria, para los tests y para correr sin base de datos
│   │   ├── postgres_response_cache.py # la caché de respuestas en PostgreSQL: la tabla llm_response_cache
│   │   └── memory_response_cache.py   # la caché de respuestas en memoria
│   ├── schemas/
│   │   ├── estimation.py          # lo que recibe y devuelve la API
│   │   ├── inventory.py           # el inventario de alcance: requisitos, componentes y tamaños
│   │   ├── plan.py                # el plan de la segunda llamada: etapas y partidas, sin horas
│   │   ├── draft.py               # el borrador de la estimación, con sus tareas y horas
│   │   ├── stream.py              # los eventos de los endpoints en streaming
│   │   ├── context.py             # la respuesta de /api/v1/context
│   │   └── health.py              # la respuesta de /health
│   ├── prompts/
│   │   ├── loader.py              # cargador Jinja2 único (`StrictUndefined`), valida versión y registra `prompt.rendered` sin PII
│   │   ├── estimation/v1/         # `system.j2`, `user.j2` y `examples.j2` (referencias calculadas en Python)
│   │   ├── estimation/v2/         # variación versionada con bloque `<scope>` de alcance y privacidad (`?prompt_version=v2`)
│   │   ├── inventory/v1/          # `system.j2` y `user.j2` del inventario de alcance
│   │   └── missing_hours/v1/      # `system.j2` y `user.j2` de la llamada corta para horas faltantes
│   ├── services/
│   │   ├── guardrails.py          # guardrails locales de entrada (anti-inyección y PII) y filtro de salida (`filter`)
│   │   ├── estimation_runs.py     # el historial: guarda cada estimación, la bloquea mientras se estima y la reintenta
│   │   ├── repository_port.py     # el puerto del repositorio: la estimación guardada, sus estados y sus operaciones
│   │   ├── response_cache.py      # la caché de respuestas: busca antes de cada llamada al modelo y guarda después
│   │   ├── response_cache_port.py # el puerto de la caché: la respuesta guardada y sus operaciones
│   │   ├── documents.py           # cómo se guarda en JSON cada parte de una estimación
│   │   ├── responses.py           # las respuestas de la API, las mismas que se guardan
│   │   ├── estimation_service.py  # encadena el modelo, el cronograma, el precio y los informes
│   │   ├── llm_port.py            # el puerto del LLM: la llamada, sus errores, sus precios y su registro
│   │   ├── tracing.py             # el identificador que une las llamadas de una estimación y la huella de cada prompt
│   │   ├── llm_service.py         # la llamada estructurada que usan los servicios, a través del puerto
│   │   ├── inventory_service.py   # la primera llamada: el inventario de alcance
│   │   ├── inventory_prompt.py    # fachada de compatibilidad hacia `app/prompts/loader.py` para el inventario
│   │   ├── scope_rules.py         # las reglas de alcance: qué se estima y qué queda por confirmar
│   │   ├── scope_questions.py     # las preguntas antes de estimar y las respuestas como cambios de alcance
│   │   ├── catalog_hours.py       # las horas del inventario, calculadas con el catálogo
│   │   ├── plan_service.py        # la segunda llamada: el plan
│   │   ├── plan_prompt.py         # formateadores de dominio del inventario y fachada hacia `app/prompts/loader.py`
│   │   ├── draft_assembly.py      # une el inventario, las horas y el plan en el borrador
│   │   ├── prompt_builder.py      # el system prompt de la estimación en una sola llamada (línea base heredada del evaluador)
│   │   ├── planning.py            # valida el borrador y arma el cronograma semana a semana
│   │   ├── pricing.py             # costos, precio, márgenes, caja, sensibilidad y controles
│   │   ├── industry.py            # la comparación con los proyectos terminados de QSM
│   │   ├── report_builder.py      # el informe interno y la propuesta para el cliente
│   │   ├── progress.py            # el avance de una estimación, leído del JSON del modelo mientras llega
│   │   └── formatting.py          # el formato de las cifras
│   └── context/
│       ├── catalog.py             # el catálogo de componentes: de aquí salen las horas
│       ├── checklist.py           # la lista de datos que hay que conocer para estimar
│       ├── examples.py            # las tres estimaciones de referencia (el contexto CAG)
│       ├── cost_model.py          # los costos por perfil, los gastos generales y la política comercial
│       └── benchmarks.py          # los datos de QSM y COCOMO, con sus fuentes
├── evals/
│   ├── consistency.py             # el evaluador de consistencia: la misma transcripción varias veces
│   ├── inventory_consistency.py   # lo mismo para el inventario: componentes y horas del catálogo
│   ├── respuestas/                # respuestas fijas, para medir como si la consultora respondiera
│   └── resultados/                # cada tanda medida
├── tests/                         # pytest: estructura, plantillas (`tests/prompts/`), guardrails (`tests/test_guardrails.py`), cálculos, LLM, API, historial, evaluadores e interfaz
├── docker/postgres-init/          # crea la base de los tests la primera vez que arranca PostgreSQL
├── docker-compose.yml             # PostgreSQL, solo en 127.0.0.1
├── transcripciones/               # las transcripciones de prueba
├── docs/
│   ├── demo-interfaz.gif          # recorrido en GIF por la interfaz guiada de Streamlit
│   └── ejemplos-de-salida/        # la respuesta, el informe interno y la propuesta de una llamada real
├── streamlit_app.py               # la interfaz guiada, un cliente de la API: las preguntas, la estimación y el historial
├── api_client.py                  # el cliente HTTP de la interfaz: lo único que sabe del servidor
├── .streamlit/config.toml         # la interfaz solo responde en localhost y sin estadísticas de uso
├── .env.example
└── pyproject.toml / uv.lock
```

## Cómo se decide el alcance

El alcance no se improvisa: lo que la reunión no deja claro queda por confirmar, y el modelo no lo supone. Antes sí lo suponía, porque el prompt se lo pedía. El del inventario le pedía registrar cada decisión abierta «con sus opciones y la que asumes», y el del plan, «hacer un supuesto razonable» cuando faltaba un dato. Así, en la estimación de ejemplo del 29 de noviembre, el piloto en dos canteras aparecía a la vez como punto por confirmar, como supuesto, como nombre de una etapa y en los supuestos de la propuesta.

Ahora el modelo lee la reunión y clasifica, y Python decide qué se estima, con las reglas de `app/services/scope_rules.py`:

1. **Lo que la reunión deja abierto es una pregunta por confirmar**: alguien dijo que no lo sabe o que lo tiene que ver, o se plantearon opciones sin elegir una. El modelo la escribe con sus respuestas posibles, sin elegir ninguna, porque el esquema del inventario no tiene dónde escribir una suposición. Lo que nadie dejó abierto no es una pregunta, y cada requisito dice de qué preguntas depende.
2. **Lo que depende de una pregunta no se estima**, aunque el modelo lo haya dado por acordado. La propuesta lo muestra en los puntos por confirmar, junto a su pregunta.
3. **Las frases dudosas se marcan para revisar.** Si la frase de la reunión que respalda un requisito estimado tiene palabras como «lo vemos» o «no sé todavía», el informe interno lo avisa. El requisito sigue estimado, porque una lista de palabras se equivoca: en la reunión del premezclado, «si eso lo pudieran hacer en el celular… nos ahorraríamos un montón» suena dudosa y era un requisito acordado.
4. **El plan no nombra lo que está por confirmar.** Si el nombre de una etapa o un entregable lo nombra, como una etapa llamada «Piloto en dos canteras» con el piloto sin decidir, el informe lo avisa, porque el cliente lo leería como incluido.
5. **Los supuestos de la propuesta son solo condiciones**: las fijas de la consultora, incluidas las legales, y las que dijo el cliente. Si al plan le falta un dato del cliente, lo escribe como pregunta y también pasa a los puntos por confirmar.

Las convenciones de la consultora no son preguntas para el cliente: hacer web si la reunión no decide la tecnología y usar el tamaño S salvo que pidan claramente más que una primera versión. El modelo las aplica, y el informe interno las muestra con el mismo texto que lee el modelo.

Que nada se suponga tiene un costo: la primera estimación cubre menos y deja más puntos por confirmar. La consultora los confirma con el cliente y vuelve a estimar con `scope_changes`.

### Lo que cambió, medido

Lo medí con el evaluador del inventario, con diez inventarios de cada transcripción antes del cambio y diez después, el 2 de diciembre. La primera versión dejó de suponer, pero el modelo empezó a inventar dudas que nadie planteó en la reunión, como quién produce los videos o en qué formato están los manuales. Con la regla estricta, eso dejaba sin estimar partes centrales del producto, y en las estimaciones completas el CV de las horas base subió del 5 al 23 %. Por eso el prompt acota qué es una pregunta: solo lo que alguien dejó abierto en la reunión, con la frase que lo muestra. Si solo una parte de un requisito depende de la pregunta, esa parte va como un requisito aparte y lo demás se estima. Así quedó:

| Diez inventarios de cada transcripción | Canteras, antes | Canteras, después | Premezclado, antes | Premezclado, después |
|---|---:|---:|---:|---:|
| Preguntas con una respuesta supuesta, en total | 19 de 19 | 0 de 9 | 27 de 27 | 0 de 25 |
| Requisitos acordados que no se estiman porque dependen de una pregunta, en total | | 3 | | 5 |
| Horas base, mediana | 1,862 (CV 7 %) | 1,837 (CV 5 %) | 1,734 (CV 8 %) | 1,756 (CV 6 %) |

Ninguna pregunta trae ya una respuesta supuesta, y las horas varían algo menos que antes. En el premezclado, «quién acompaña el piloto» se resolvía unas veces con «la consultora» y otras con «el cliente»; ahora queda por confirmar en las diez. En las diez estimaciones completas de las canteras, la mediana de horas base quedó en 1,829, casi igual que las 1,823 del 28 de noviembre, pero el CV subió del 5 al 9 %. Lo que más mueve las horas es qué preguntas ve el modelo: en una estimación, la duda de si el asistente tiene que funcionar sin conexión lo dejó sin estimar, y bajó a 1,448 horas. Las carpetas son `2026-12-02_193324_alcance-antes-canteras`, `2026-12-02_195750_alcance-preguntas-acotadas-canteras`, `2026-12-02_193537_alcance-antes-premezclado`, `2026-12-02_195950_alcance-preguntas-acotadas-premezclado` y `2026-12-02_200248_estimacion-con-preguntas-acotadas`; las de la primera versión terminan en `alcance-despues-*` y `estimacion-sin-supuestos`.

### Preguntar antes de estimar

En la clase de la sesión 3, el docente propuso un prompt que haga de checklist: que revise qué información falta y se la pregunte al usuario con opciones, en lugar de un chat en el que el usuario tiene que saber redactar. El estimador lo hace con una lista fija de once datos que hay que conocer para estimar cualquier proyecto (`app/context/checklist.py`), como qué sistema de RR. HH. hay que leer, quién prepara los contenidos o quién forma a los usuarios. No es la lista de lo que se construye, que es el catálogo, sino de lo que hay que saber para estimarlo bien, y un dato entra solo si su respuesta cambia las horas, el tamaño de un componente o si algo se estima. La excepción es el plazo, que cambia el cronograma y no las horas: se pregunta cuando la reunión no lo fija, y si el inventario ya lo trae, Python no lo da por faltante.

Cada dato trae su pregunta y sus opciones ya escritas. En el inventario, el modelo solo marca qué datos no responde la reunión, eligiendo de la lista, así que no puede inventar dudas. Hay dos tipos de preguntas, con reglas distintas:
- **Lo que la reunión dejó abierto** sigue la regla estricta: lo que depende de ello no se estima si nadie lo responde.
- **Lo que falta de la lista** se pregunta, pero si queda sin responder no saca nada de la estimación: pasa a los puntos por confirmar.

Con las respuestas, Python escribe los cambios de alcance (`app/services/scope_questions.py`) y el inventario se repite una vez. Lo medí con diez estimaciones de las canteras sin responder y diez con unas respuestas fijas (`evals/respuestas/onboarding_seguridad_canteras.txt`), como si la consultora respondiera siempre lo mismo:

| Diez estimaciones de las canteras | Preguntas acotadas, sin la lista | Con la lista, sin responder | Con la lista y respuestas fijas |
|---|---:|---:|---:|
| Horas base, mediana | 1,829 (CV 9 %) | 1,817 (CV 5 %) | 2,160 (CV 7 %) |
| Precio mediano (USD) | 269,221 (CV 11 %) | 266,617 (CV 5 %) | 317,574 (CV 6 %) |
| Semanas | 17 en las diez | 17 en las diez | 17 en seis; de 18 a 22 en cuatro |
| Puntos por confirmar por estimación | 3 a 5 | 7 a 11 | 3 a 5 |

La lista devolvió la estabilidad, incluso sin responder: el CV de las horas bajó del 9 al 5 %. Las dudas que el modelo convertía en preguntas estrictas, y que sacaban partes del producto de la estimación, ahora van a la lista, que no saca nada. La lista además es muy estable: en nueve de las diez estimaciones, el modelo marcó los mismos seis datos. El costo es que, sin responder, la propuesta lleva de 7 a 11 puntos por confirmar.

Con las respuestas, no queda ningún dato sin responder y los puntos por confirmar vuelven a 3 a 5. Pero las respuestas suman trabajo: leer el historial de cada persona, que la consultora forme a los usuarios y guardar los certificados. Por eso las horas suben un 19 %, y en cuatro de diez estimaciones el equipo ya no cabe en las 17 semanas. Lo que todavía varía, con un CV del 7 %, son los tamaños S o M que elige el modelo y las horas que pone él, no el alcance. Las carpetas son `2026-12-02_220922_estimacion-sin-respuestas` y `2026-12-02_221401_estimacion-con-respuestas-fijas`. Se midieron con la primera versión de la lista, de diez datos, antes de sumar el plazo; en la reunión de las canteras no cambia nada, porque fija el plazo en cuatro meses.

## De dónde salen las horas

Si el modelo pone las horas, la misma reunión da estimaciones muy distintas. En la primera versión, que estimaba todo en una sola llamada, la misma transcripción dio entre 1,640 y 2,200 horas base. Por eso el modelo ya no pone horas, igual que tampoco calcula dinero: solo clasifica los requisitos con el catálogo, y Python calcula las horas. Si el inventario no cambia, las horas tampoco.

El catálogo (`app/context/catalog.py`) sigue el método por analogía de la guía de costos de la GAO (GAO-20-195G), la oficina que audita al gobierno de EE. UU. Cada componente dice de qué fuente salen sus horas y qué parte es una convención propia:

- Las horas base son las de una primera versión web e incluyen diseño, desarrollo y pruebas (Innovation Insight, octubre de 2026). La misma fuente da los multiplicadores para el producto completo (×3), la app móvil (×1.2) y web y móvil (×1.35), y el 35 % que se suma para gestión, QA y lanzamiento.
- Las horas de las integraciones con sistemas de RR. HH. salen de Truto, Kombo e Integrate.io, y las del descubrimiento y el acompañamiento después del lanzamiento, de UpBusinessCo.
- Quién hace cada hora es una convención. En web construyen backend y frontend; en móvil, backend y móvil. El 35 % se reparte entre gestión, liderazgo técnico, QA y DevOps con el peso que tenían en la primera versión de las tres estimaciones de referencia, que eran ficticias. Ese reparto quedó fijo desde que las referencias se arman con el propio catálogo, para no calcularlo a partir de sí mismo.
- Dentro de cada componente, las horas se reparten con las fases del ISBSG, una base de datos internacional de proyectos de software. Las pruebas de cada funcionalidad las hace quien la construye, y el QA independiente va en el 35 %.
- El tamaño M es, por convención, el punto medio entre S y L.
- Los componentes sin datos públicos de horas, como las encuestas o la analítica con historial, los estima el modelo, y el informe los marca «a revisar».

A veces el modelo deja sin horas un componente que no está en el catálogo. El esquema no puede impedirlo, porque *structured outputs* no permite exigir que una lista tenga elementos, así que lo revisa Python. Si a un requisito que se estima le faltan horas, una llamada corta le pide al modelo solo esas horas, y si siguen faltando, la estimación falla con un 502 en vez de salir incompleta.

El informe interno dice de dónde sale cada hora: del catálogo, con su fuente, o del modelo, marcada «a revisar». Las tres estimaciones de referencia del system prompt (`app/context/examples.py`) también se arman con el catálogo. Cada una tiene su inventario de alcance, escrito a mano con frases de su reunión, y su plan, y el código calcula sus horas igual que en una estimación real.

## Cómo se arma el cronograma

Con las horas fijas, lo que más variaba entre estimaciones eran las semanas. El modelo proponía entre 13 y 20 semanas para la misma reunión, y con los alargues de Python el cronograma iba de 13 a 23, aunque el cliente había pedido el producto «en unos cuatro meses». Ahora el plazo del cliente fija la duración, en seis pasos:

1. **El modelo lee el plazo** al hacer el inventario, con la cantidad y la unidad que dijo el cliente (4 meses) y la frase que lo respalda. Si la reunión no da un plazo, o da una fecha sin decir cuándo empieza el proyecto, lo deja vacío.
2. **Python lo pasa a semanas**, con 30.44 días por mes: 4 meses son 17 semanas.
3. **El modelo organiza las etapas para que sumen ese plazo.** Si no suman, Python las ajusta en la misma proporción, sin dejar ninguna etapa con menos de una semana.
4. **Python revisa la carga de cada persona, semana a semana.** Cuenta un profesional por perfil y un máximo de 40 horas por semana, con los imprevistos incluidos.
5. **Si alguien no cabe, Python primero mueve semanas entre etapas**, sin cambiar el total. En cada paso pasa una semana de una etapa a otra: la que más reduce las horas que sobran por encima de 40. Nunca le quita semanas al descubrimiento, porque la quinta ley de QSM pide dar tiempo al análisis y al diseño. El informe dice qué etapas cambiaron y pide revisar que cada una tenga tiempo para sus entregables.
6. **Si moviendo semanas no caben todos, Python alarga la etapa** en la que alguien no cabe, aunque eso pase del plazo, y el informe lo avisa: el plazo nunca se cumple a costa de sobrecargar a alguien. Si apretar las etapas al plazo obligara a alargar más que con las semanas que propuso el modelo, Python parte de las del modelo.

El informe interno dice qué plazo pidió el cliente, si Python ajustó o movió etapas y si el cronograma cumple el plazo. La API devuelve el plazo en `summary.requested_weeks` y los cambios de etapas en `summary.schedule_adjustments`.

## Comparación con proyectos terminados (QSM)

Las horas salen del catálogo, con sus fuentes, pero la duración la decidían el modelo y el plazo del cliente, sin ningún dato de mercado detrás. Por eso el informe interno compara cada estimación con los datos de QSM, una empresa que recopila datos de proyectos de software terminados: más de 10,000 proyectos de sistemas de negocio desde 1980. Estas comparaciones son controles: avisan, pero no cambian ni las horas ni el precio. Los datos y sus fuentes están en `app/context/benchmarks.py`, y los cálculos, en `app/services/industry.py`.

- **La duración de referencia** es lo que dura un proyecto típico de QSM con el mismo esfuerzo. Parte de la mediana de los proyectos terminados desde 2010, sobre todo sistemas de negocio: 5.13 meses y 25.84 personas-mes. Esa duración se ajusta al esfuerzo de cada estimación con la raíz cúbica, el exponente que comparten COCOMO II y McConnell, dos modelos clásicos de estimación: si el esfuerzo se multiplica por 8, la duración se duplica. El ajuste es propio, porque QSM ya no publica sus tablas por tamaño de proyecto. Como QSM mide desde los requisitos hasta la puesta en producción, el descubrimiento queda fuera de la comparación.
- **El cronograma comprimido.** Si el cronograma queda por debajo del 75 % de la referencia, que es el calendario más corto que acepta COCOMO II, el informe avisa que está comprimido. Si lo que lo comprime es el plazo del cliente, el aviso recomienda negociar el plazo o el alcance. Según las dos primeras leyes de QSM, hay un tiempo mínimo de desarrollo, y acortar un proyecto sumando gente sube el costo y los defectos más de lo que ahorra en tiempo.
- **El análisis y el diseño.** Con el inventario de alcance, el informe calcula qué parte del esfuerzo va a analizar y diseñar: el descubrimiento, el diseño de la interfaz, la arquitectura (las horas de liderazgo técnico de la configuración) y el diseño UX/UI de cada componente. Si no llega al 20 % que recomienda la quinta ley de QSM, avisa. El 20 % funciona como aviso, porque forzarlo con más horas subiría el precio sin el ahorro en construcción que QSM observa en los proyectos que dedican ese tiempo a analizar y diseñar.
- **El equipo.** El informe da cuántas personas a tiempo completo tiene el proyecto, de media y en la semana de más carga, al lado de las de un proyecto típico de QSM con el mismo esfuerzo. La cuarta ley de QSM dice que los equipos pequeños rinden más.
- **El crecimiento típico.** La sensibilidad suma un escenario con el crecimiento medio que QSM mide en proyectos terminados: un 16 % más de esfuerzo que las horas base. El 10 % de imprevistos no cambia, porque es una decisión de precio.

## Qué tan estable es la estimación

El modelo no responde siempre lo mismo a la misma pregunta, así que la misma reunión puede dar estimaciones distintas. El evaluador de consistencia mide cuánto cambian. Manda la misma transcripción varias veces al modelo real y calcula cada estimación con el mismo código del servicio. Después compara las horas base, el precio, las semanas frente al plazo del cliente, las horas de cada perfil, los puntos de alcance por confirmar y la comparación con QSM.

Sirve para juzgar con números un cambio en el prompt, en el catálogo o en las referencias: se mide antes, se hace el cambio y se vuelve a medir con la misma transcripción. Con `--pipeline` mide el recorrido de dos llamadas del servicio (`inventario`, el de siempre) o la estimación en una sola llamada (`directo`), que se mantiene como línea base.

```bash
uv run python -m evals.consistency run transcripciones/onboarding_seguridad_canteras.txt --runs 10 --label con-inventario
uv run python -m evals.consistency run transcripciones/onboarding_seguridad_canteras.txt --runs 5 --pipeline directo --label linea-base
```

Usa la API key del `.env` y cuesta dinero, unos 0.01 USD y entre uno y dos minutos por estimación, así que no corre en los tests ni en el pipeline. La primera llamada va sola, para que las demás encuentren el system prompt en la caché del proveedor, y las demás van de cuatro en cuatro (`--concurrency`). Con `--scope-changes archivo.txt` mide con cambios de alcance.

Cada tanda queda en `evals/resultados/<fecha>_<etiqueta>/`:

| Archivo | Qué lleva |
|---|---|
| `llamada_NN.json` | El borrador, el inventario si lo hubo, los tokens, el costo y la latencia de cada llamada, o el error si falló |
| `config.json` | El recorrido, el modelo, el commit y una huella de los system prompts y de la transcripción. La huella es un código corto que cambia si cambia el texto, y nunca guarda el texto |
| `informe.md` | La media, la mediana, el mínimo, el máximo y la variación de cada cifra; las horas de cada perfil; cada llamada frente a QSM, con sus avisos; y los puntos por confirmar |
| `resumen.json` | Las mismas cifras, para guardarlas o compararlas |

Para volver a calcular el informe de una tanda con el código actual, sin llamar al modelo, o para comparar dos tandas:

```bash
uv run python -m evals.consistency report evals/resultados/<antes> evals/resultados/<después>
```

Con una carpeta, reescribe su informe. Con varias, solo muestra la comparación y deja los informes de cada carpeta como los dio el código de su día. El evaluador del inventario (`evals/inventory_consistency.py`) hace lo mismo solo con la primera llamada, compara los componentes y los tamaños de cada llamada y cuesta menos de 0.01 USD por llamada. También cuenta el alcance: las preguntas por confirmar, las que traían una respuesta supuesta en los inventarios de antes del 2 de diciembre, lo acordado que depende de una pregunta y lo estimado con una frase dudosa.

Así cambió la estabilidad con cada versión, siempre con diez estimaciones de la transcripción de las canteras, salvo la línea base, que tiene cinco. El CV, o coeficiente de variación, dice cuánto se alejan las estimaciones de su promedio, en porcentaje: cuanto más bajo, más estable.

| | Una sola llamada | Inventario y catálogo | Con la regla del plazo | Con las referencias del catálogo | Sin suposiciones de alcance | Con la lista de datos |
|---|---:|---:|---:|---:|---:|---:|
| Tanda | 24 de noviembre | 24 de noviembre | 25 de noviembre | 28 de noviembre | 2 de diciembre | 2 de diciembre |
| Horas base, mediana | 1,848 (CV 11 %) | 1,826 (CV 5 %) | 1,792 (CV 6 %) | 1,823 (CV 5 %) | 1,829 (CV 9 %) | 1,817 (CV 5 %) |
| Precio mediano (USD) | 278,681 (CV 7 %) | 266,722 (CV 5 %) | 263,044 (CV 6 %) | 272,244 (CV 5 %) | 269,221 (CV 11 %) | 266,617 (CV 5 %) |
| Semanas | 16 a 17 (CV 3 %) | 13 a 23 (CV 15 %) | 17 en las diez | 17 en las diez | 17 en las diez | 17 en las diez |

Cada columna se midió con el código de su día, salvo la del 28 de noviembre, que se recalculó con el código que ya mueve semanas entre etapas. Las carpetas son `2026-11-24_182934_linea-base`, `2026-11-24_222950_estimacion-calibrada`, `2026-11-25_133236_estimacion-con-plazo`, `2026-11-28_211954_estimacion-con-datos-de-qsm`, `2026-12-02_200248_estimacion-con-preguntas-acotadas` y `2026-12-02_220922_estimacion-sin-respuestas`. Las dos últimas se explican en **Cómo se decide el alcance**; las dos del 2 de diciembre son sin responder ninguna pregunta.

La tanda del 28 de noviembre dejó tres hallazgos:

- **En cuatro de las diez, Backend no cabía en las etapas que propuso el modelo.** Antes de que Python moviera semanas, esos cronogramas pasaban a 18 o 19 semanas. Moviendo de una a cuatro semanas, sin tocar el descubrimiento, las cuatro caben en las 17. En la que más cambia, la etapa del asistente pasa de 4 a 8 semanas y la de pruebas y lanzamiento, de 3 a 1, y por eso el informe pide revisar las etapas. No depende solo de las horas: una estimación con 402 horas de backend cupo sin mover nada y otra con 366 no, porque también importa en qué etapas pone el modelo las partidas de backend.
- **El precio mediano subió un 3.4 % frente al 25 de noviembre.** Las horas base subieron un 1.7 %, sobre todo porque el modelo dio por acordada la integración con el HRIS (el sistema de RR. HH. del cliente) en cinco de diez estimaciones, frente a una de diez el 25. El costo laboral por hora subió un 0.9 %, porque Backend pesa más (del 19.1 al 19.9 % de las horas). El prompt del inventario es el mismo: lo que cambió es cómo el modelo lee una reunión que dice que el HRIS tiene API, pero no dice de dónde salen los datos de rotación.
- **El análisis y el diseño quedan justo por debajo del 20 % en las diez**, con una mediana del 19.0 %. El catálogo reparte el diseño de cada componente con las fases del ISBSG, y eso deja esta parte casi en el umbral de QSM.

## Tests y pipeline

```bash
uv run pytest
```

Para correr solo los tests rápidos de sesiones multi-turno, adjuntos, memoria híbrida, plantillas Jinja2 y guardrails (sin llamadas a APIs externas):

```bash
uv run pytest tests/test_sessions.py tests/test_attachments.py tests/test_metadata_updater.py tests/test_session_integration.py tests/prompts/ tests/test_guardrails.py
```

Los tests contra PostgreSQL se saltan si no hay `TEST_DATABASE_URL`. Para correrlos, con PostgreSQL arrancado (`docker compose up -d`), agrégala al `.env` o pásala al comando:

```bash
TEST_DATABASE_URL=postgresql+asyncpg://estimator:estimator_dev@127.0.0.1:5432/estimations_test uv run pytest
```

Los tests no usan la clave real ni llaman a la API de ningún proveedor: fijan una clave falsa, no leen el `.env` y simulan las APIs de Anthropic y de Gemini por HTTP, o reemplazan el estimador por uno simulado. Como la simulación está en HTTP, el adaptador, PydanticAI y los SDK funcionan como en producción. Comprueban:

- la estructura de carpetas (incluyendo `app/prompts/loader.py`, las diez plantillas `v1/*.j2` y `v2/*.j2` y `app/services/guardrails.py`), que `.env` esté ignorado por git, que no haya claves en el código y que solo el adaptador importe los SDK;
- las plantillas Jinja2 (`tests/prompts/test_estimation_v1.py` y `test_estimation_v2.py`): que la transcripción entre literal en `<transcripcion>`, el inventario en `<inventario>` y `<cambios_de_alcance>` solo si existe; que cada `output_format` active solo sus instrucciones; que `detail_level=detailed` incluya las asunciones por etapa y `summary`/`medium` no; que `examples.j2` recorra las referencias de `app/context/examples.py` y se omita si llega vacío; que el prefijo fijo antes de `<output_preferences>` sea idéntico byte a byte tanto en `v1/` como en `v2/` para proteger la caché de Anthropic; que `v2/` añada `<scope>` y cambie la huella SHA-256; que `StrictUndefined` falle al faltar una variable; que versiones inválidas o desconocidas lancen `UnknownPromptVersionError` (HTTP 422); que ninguno de los diez `.j2` haga cálculos aritméticos dentro de `{{ ... }}`; el render de `inventory/v1` y `missing_hours/v1`; y que `prompt.rendered` registre versión y huella sin volcar PII;
- los guardrails y límites de plausibilidad (`tests/test_guardrails.py`): bloqueo con HTTP 400 ante *prompt injection* (en español e inglés) antes de llamar al modelo o abrir el stream; detección local de PII (correo, teléfono, SSN e IBAN) en modos `redact`, `log_only` y `block` sin falsos positivos en las transcripciones reales ni fuga en los logs; filtro de salida `filter_output_pii` que redacta PII residual sin lanzar nunca excepción; y cotas `ge`/`le` en esquemas Pydantic (`Requirement.quantity`, `Deadline.amount`, `Phase.weeks`, `RoleHours.hours`, `Expense` y `WorkAssignment`);
- los logs: que cada evento sea una línea JSON, que todas las llamadas de una estimación lleven el mismo identificador, también con dos estimaciones en paralelo y entre las preguntas y la estimación de la API, que ningún log lleve el texto de la transcripción ni de las respuestas, y que una llamada que falla registre lo que costó;
- la política de respaldo, una prueba por cada caso: qué errores pasan al respaldo, cuáles se reintentan en el mismo proveedor y cuáles fallan sin respaldo, el costo de lo que se descartó, el registro de quién respondió y la alerta del informe interno;
- que Python reproduzca los precios de las tres estimaciones de referencia y que la propuesta sume el precio sin mostrar costos ni márgenes;
- la forma de la llamada al modelo, su tiempo de espera, el reintento cuando la respuesta deja de llegar y el rechazo de respuestas cortadas, rechazadas o que no cumplen el esquema;
- `/health`, Swagger, la API (incluyendo `detail_level`, `output_format`, `prompt_version` y un recorrido completo con `fake_anthropic`), cada código de error, incluido el 422 con valores fuera de enum y el 504 cuando la respuesta deja de llegar dos veces, y que el servidor no arranque sin la clave, ni en producción sin base de datos;
- el historial, con el repositorio en memoria y con PostgreSQL, para comprobar que los dos se comportan igual: que dos peticiones al mismo tiempo sobre la misma estimación llamen al modelo una sola vez, que una estimación colgada se pueda retomar a los 30 minutos, que el reintento de un plan que falló no repita el inventario, que el costo cuente los intentos que fallaron, la retención de 90 días, el borrado y que de un error ajeno solo se guarde el tipo;
- PostgreSQL: que la tabla use UUID, JSONB y TIMESTAMPTZ, que un `None` se guarde como NULL, que la API guarde en la base real y que el servidor no arranque si PostgreSQL no responde;
- la caché de respuestas, en memoria y en PostgreSQL: que la misma llamada no vuelva al modelo, que cambie la clave con cualquier cosa que cambie la respuesta (un espacio en la reunión, el system prompt, el esquema, el modelo, `max_tokens` o el razonamiento), que venza a sus horas, que no guarde lo que respondió el respaldo ni una llamada que falló, que se apague por defecto, que el evaluador se la salte siempre, que una estimación que falla o se borra se lleve sus respuestas, que una caché caída no detenga la estimación y que sobreviva a un reinicio del servidor;
- el inventario y las horas del catálogo, la llamada que completa las horas que faltan y el error si siguen faltando, y la unión del inventario con el plan;
- las preguntas antes de estimar: que el modelo solo pueda marcar datos de la lista, que las preguntas lleven sus opciones y las dos que suma Python, que las respuestas se escriban como cambios de alcance y que sin respuestas no haya otra llamada;
- las reglas de alcance: que lo que depende de una pregunta no se estime, que el esquema no tenga dónde escribir una suposición, las frases dudosas, el plan que nombra algo por confirmar y que las referencias cumplan las mismas reglas;
- el plazo: el paso de meses a semanas, el ajuste de las etapas, las semanas que se mueven entre etapas antes de alargar, sin tocar el descubrimiento, y el aviso cuando el equipo no cabe;
- la comparación con QSM y que las estimaciones de referencia salgan del catálogo sin que Python tenga que alargarlas;
- los evaluadores de consistencia, con un modelo simulado;
- el streaming: que el JSON del modelo se pueda leer cortado en cualquier punto, incluso en mitad de una tilde, que los avisos de cada paso lleguen en orden y que el texto vuelva a empezar si la llamada se repite;
- los endpoints en streaming: el orden de los eventos, que el resultado sea el mismo que queda guardado, que el 422, el 404 y el 409 lleguen como código HTTP antes de abrir el stream, que cada fallo después llegue como evento con el código de la versión normal, y que de un error inesperado no salga su mensaje;
- el cliente HTTP de la interfaz, con un servidor simulado: el formato SSE, los errores antes y durante el stream, un stream que se corta y una API que no responde;
- la interfaz, con `AppTest` de Streamlit, hablando con la API de verdad en el mismo proceso y con los servicios simulados: el formulario `st.form` del paso 2 con sus preguntas, opciones y selectores tipados (`detail_level` y `output_format`), también cuando no hay preguntas, las respuestas y preferencias que llegan al estimador, estimar sin responder, el avance mientras el modelo escribe, el panel lateral con los prompts exactos que usa el servicio y las métricas de cada llamada, los dos informes con `prompt_version` en "Cómo se armó", el historial guardado que abre cualquier estimación, también desde otra sesión, el reintento de una que falló, que un texto corto no llegue a la API, el mensaje cuando la transcripción no es un proyecto y que sin la API no siga;
- que la interfaz y su cliente solo importen los esquemas de la API, ningún servicio.

El workflow `.github/workflows/estimador-cag.yml` los corre en GitHub Actions en cada push a `mis-entregables` o a una rama `entregable-session-*`. Levanta un PostgreSQL de un solo uso, instala las dependencias exactas de `uv.lock`, pasa todos los tests, también los de integración, y arranca el servidor de verdad con la base de datos y la caché de respuestas encendida para comprobar `/health`, `/docs`, el historial, el contexto y que el stream valide el cuerpo antes de abrirse.

## Decisiones de diseño

- **`claude-haiku-5-5` en vez del `claude-haiku-4-5` del enunciado**, porque es más nuevo, más barato y tiene un contexto de 1 millón de tokens.
- **El modelo no hace cálculos.** Con *structured outputs*, el modelo clasifica el alcance, organiza las etapas y redacta; las horas salen del catálogo, y Python valida y calcula todo lo demás. Por eso las cifras siempre cuadran.
- **Dos llamadas en vez de una.** Clasificar el alcance y organizar el proyecto son tareas distintas, y separarlas deja ver qué varía en cada una. Cuesta una llamada más y algo más de espera. La estimación en una sola llamada sigue en `llm_service.generate_draft`, como línea base del evaluador.
- **El plazo del cliente fija la duración**, porque es la fecha que el cliente necesita, y repartir el trabajo en todo el plazo deja más holgura que terminar antes con más carga por semana. Si alguien no cabe, mover semanas entre etapas cumple el plazo con el mismo equipo y las mismas horas. El descubrimiento nunca pierde semanas, porque acortarlo no cambia las horas, pero deja menos tiempo de calendario para analizar y diseñar.
- **Las reglas de alcance están en Python, no en el prompt.** Una regla en el prompt es una instrucción que el modelo puede seguir o no; en Python se cumple siempre y se prueba con un test. Es el mismo camino que siguieron las horas y el precio. Por eso la regla más importante está en el esquema: si el inventario no tiene dónde escribir una suposición, el modelo no la puede hacer.
- **Las alertas son solo lo que depende de cada estimación.** El informe interno avisa lo que pide una acción en este proyecto, como un punto de alcance sin decidir, un cronograma comprimido o alargado, o poco esfuerzo en análisis y diseño. Lo que es política de la empresa y saldría igual en todas las estimaciones va como contexto en su sección: el margen del 30 % en el estado de resultados, el tope de 150 USD/h y el espacio para negociar hasta él en el precio frente al mercado, y las tarifas por perfil fuera del rango de las consultoras pequeñas en los costos laborales. Las alertas salen una sola vez, en el resumen, y los controles de coherencia muestran solo los que pasaron.
- **El system prompt no lleva dinero.** No tiene tarifas, costos, márgenes ni ubicaciones: el modelo no los necesita, y así no pueden aparecer en la propuesta.
- **Prompt caching en los dos system prompts.** El proveedor guarda la parte del prompt que se repite (unos 7,900 tokens en el del inventario y 18,500 en el del plan), y las llamadas siguientes pagan esa parte a una décima del precio.
- **Las llamadas al modelo, detrás de un puerto.** Los servicios piden una respuesta con un esquema y reciben el objeto validado, sin saber qué proveedor respondió (`app/services/llm_port.py`). Solo el adaptador (`app/adapters/pydantic_ai_llm.py`) importa PydanticAI y los SDK, y un test lo comprueba. Así, cambiar de proveedor o de librería solo toca ese archivo. Todo es asíncrono, para que FastAPI pueda atender otras peticiones mientras espera al modelo.
- **PydanticAI para hablar con los proveedores.** Da la misma forma de pedir salida estructurada, leer el streaming, contar los tokens y clasificar los errores con Anthropic y con Google. Antes de adoptarlo, comprobé con las APIs simuladas que a Claude le llega lo mismo que antes: el system prompt en caché, el esquema estricto (sin el título de cada campo), 32,000 tokens de salida y el razonamiento adaptativo intacto.
- **El respaldo de otro proveedor.** Si Claude falla, responde `gemini-4-hydrogen`. Un respaldo del mismo proveedor caería con él. La política es propia, porque la de PydanticAI no pasa al respaldo una respuesta en streaming que el modelo rechazó o cortó:
  - si el proveedor está saturado (429 o 529), pasa al respaldo sin reintentar, porque reintentar en hora punta solo retrasa;
  - si falla el servidor, se cae la conexión o la respuesta deja de llegar, reintenta una vez en el mismo proveedor, que conserva su caché, y después pasa al respaldo;
  - si el modelo no existe, se niega, se corta o no cumple el esquema, pasa al respaldo;
  - si la clave o la petición están mal (401, 403 o 400), falla sin respaldo, porque cambiar de proveedor no lo arregla.

  Gemini puede escribir hasta 64,000 tokens de salida, el doble que Claude, porque razona más: en el evaluador, una de diez estimaciones de Hydrogen se cortó en 32,000. Cada llamada registra quién respondió y por qué, y si respondió el respaldo, el informe interno lo avisa. El costo usa la tabla de precios propia, que incluye lo que se descartó, porque el proveedor también lo cobra.
- **La interfaz pregunta en lugar de conversar, con parámetros tipados.** En la sesión 3 la interfaz dejó de ser un chat y pasó a guiar a la consultora con una sola ronda de preguntas cerradas, para que no tenga que redactar instrucciones para el modelo. En la sesión 4 el paso 2 quedó siempre dentro de un `st.form` y sumó dos selectores tipados (`detail_level` y `output_format`, validados con los enums `DetailLevel` y `OutputFormat` en Pydantic) que controlan el detalle y la presentación sin tocar las reglas de alcance ni el esquema JSON. `project_type` quedó fuera del formulario porque en este estimador el modelo identifica uno o varios tipos de producto directamente desde la transcripción en `product_types` (`app/schemas/inventory.py`, con los 12 tipos de `app/context/catalog.py`); exigir un selector único podría contradecir lo acordado en la reunión o forzar un proyecto híbrido en una sola categoría.
- **Prompts en plantillas Jinja2 versionadas (`v1/` y `v2/`), cero cálculos en Jinja2.** Las instrucciones en lenguaje natural salieron del código Python a diez archivos `.j2` versionados (`estimation/v1/`, `estimation/v2/`, `inventory/v1/` y `missing_hours/v1/`), con un único cargador (`app/prompts/loader.py`) configurado con `StrictUndefined` para fallar al instante si falta una variable. `estimation/v2/` añade un bloque `<scope>` de límites estrictos de alcance y privacidad sin pisar `v1/`, y puede seleccionarse desde la API con `?prompt_version=v2` (rechazando con 422 cualquier versión inexistente). Ninguno de los cinco archivos de `app/context/` (`catalog.py`, `checklist.py`, `examples.py`, `cost_model.py`, `benchmarks.py`) pasó a Jinja2 y ningún cálculo aritmético sale de Python: `examples.j2` se incluye con `{% include %}` y recorre con `{% for %}` las tres estimaciones de referencia ya calculadas por `app/context/examples.py`, y un test impide operaciones matemáticas dentro de `{{ ... }}`. Tanto en `v1` como en `v2`, todo el contenido fijo va al inicio de `system.j2` y `<output_preferences>` queda al final, para que cambiar el detalle o el formato no rompa la caché de prefijo de Anthropic. `app/services/prompt_builder.py` (`borrador-v1`) se conserva intacto solo como línea base heredada del evaluador de una llamada.
- **Guardrails locales antes de la caché, política `redact` por defecto para PII y rangos de plausibilidad.** `app/services/guardrails.py` corre siempre en local y de forma determinista antes de consultar la caché exacta o llamar al modelo (sin enviar transcripciones a una API externa de moderación). Declara explícitamente sus políticas de fallo: `exception` (HTTP 400 con `reason: prompt_injection`) ante intentos claros de secuestro de instrucciones; para PII (correo, teléfono, SSN e IBAN), `PII_GUARDRAIL_MODE` usa `redact` por defecto (reemplaza el dato por marcadores neutros como `[EMAIL_REDACTADO]` antes de guardar o llamar al LLM, protegiendo datos reales de RR. HH. sin romper la reunión), con soporte también para `log_only` y `block`; y a la salida aplica `filter` (`filter_output_pii`, que nunca lanza excepción y redacta cualquier dato personal residual). Además, los esquemas Pydantic (`inventory.py`, `draft.py`, `plan.py`) fijan cotas plausibles (`ge`/`le`) para detectar errores de escala al instante.
- **Sesiones multi-turno, adjuntos por Camino B y actualizador híbrido de `ProjectMetadata` (sesión 5):**
  - **Separación estricta entre historial crudo y memoria destilada (`app/services/sessions.py`, `app/schemas/sessions.py`).** `ConversationHistory` mantiene una ventana deslizante de `MAX_TURNS = 6` pares `(usuario, asistente)` descartando los más antiguos y regenerando siempre el system prompt como invariante mediante `to_messages_list()`. `ProjectMetadata` (`project_name`, `assumed_team_size`, `mentioned_technologies`, `agreed_scope`, `explicit_constraints`, `rejected_options`) vive aparte, sobrevive cuando los primeros turnos salen de la ventana y se almacena en un diccionario en memoria del proceso (`SessionStore`), aceptando voluntariamente la volatilidad en esta fase de arquitectura CAG (en producción se sustituiría únicamente `SessionStore` por Redis o PostgreSQL sin refactorizar el modelo de dominio).
  - **Elección del Camino B para adjuntos (`app/services/attachments.py`).** Se eligió extracción local en Python con `pypdf` (PDF) y `python-docx` (párrafos y tablas de Word, además de `.txt` y `.md`) frente al envío multimodal directo al proveedor (Camino A) por tres razones: mantiene la independencia de proveedor detrás de `StructuredLLM` (`claude-haiku-5-5`, `gemini-4-hydrogen` y futuro Ollama), obliga a que todo texto extraído pase por `app/services/guardrails.py` (bloqueo de *prompt injection* HTTP 400 y redacción local de PII) antes de salir de la máquina, y prepara el pipeline de lectura de documentos para el chunking de RAG en el módulo 3. Además, se aplica un presupuesto explícito de caracteres por archivo y por turno, y en el historial guardado solo se conserva un extracto compacto para no re-pagar documentos extensos en turnos siguientes.
  - **Actualizador híbrido de tres capas para `ProjectMetadata` (`app/services/metadata_updater.py`).** En lugar de depender solo de expresiones regulares frágiles o solo de un extractor LLM sin filtro, la memoria se actualiza en tres capas: (1) **base determinista** tomada directamente de `ScopeInventory` y `EstimationDraft` del turno (`project_name`, requisitos `acordado`, requisitos `excluido` y `deadline`); (2) **extractor LLM ligero** vía `StructuredLLM` con su propia plantilla `app/prompts/metadata/v1/` (sin el bloque CAG de 18,500 tokens) para capturar lenguaje libre ES/EN (`mentioned_technologies`, `assumed_team_size`, restricciones de negocio y revisiones/descartes); y (3) **validador y reconciliador determinista en Python** que valida cotas Pydantic, deduplica, aplica la **Política 1 de olvido** (todo lo que entra en `rejected_options` sale de `mentioned_technologies` y `agreed_scope`) y ofrece degradación elegante a una heurística determinista si el extractor falla.
  - **Posición de `<project_metadata>` al final de `system.j2`.** El bloque condicional `{% if project_metadata and project_metadata.has_facts %}` se coloca al final del system prompt (después de `</output_preferences>` y `</catalog>`) con instrucción explícita de tratar esos campos como hechos establecidos. Así el prefijo estático de ~18,500 tokens permanece idéntico byte a byte entre turnos y conserva el ahorro de caché de prefijo en Anthropic.
  - **Tres políticas explícitas de olvido.** Política 1 (revisión y `rejected_options` en `metadata_updater.py`), Política 2 (TTL de 24 h por inactividad en `SessionStore`, respondiendo HTTP 410 al expirar) y Política 3 (reset explícito creando una sesión limpia con `POST /sessions` o el botón "Nueva conversación" en Streamlit).
- **Por qué no se implementa caché semántica en `estimador-cag` (decisión de cierre de la sesión 4).** Después de evaluar el patrón con Redis Stack y embeddings, se descarta aquí por tres motivos concretos: (1) cada transcripción de reunión es casi única (con menos de un 5 % de repetición, calcular embeddings empeora la latencia neta); (2) un falso positivo es muy caro porque dos reuniones parecidas donde cambia un requisito o un plazo devolverían un presupuesto desactualizado en silencio; y (3) calcular embeddings con un proveedor externo (OpenAI) mandaría datos de empleados a un tercero y añadiría Redis cuando el stack ya tiene PostgreSQL. El patrón vectorial queda reservado para `pgvector` y casos repetitivos o recuperación por ítems (RAG) en las sesiones 7 y 8.
- **Delimitadores híbridos: XML por fuera y Markdown por dentro.** Las plantillas usan etiquetas XML en las fronteras estructurales y alrededor de cualquier texto que venga del usuario (`<instructions>`, `<reference_projects>`, `<rules>`, `<output_preferences>`, `<transcripcion>`, `<inventario>`, `<cambios_de_alcance>`) para separar órdenes de datos tanto en `claude-haiku-5-5` como en el respaldo `gemini-4-hydrogen`, y Markdown dentro de cada bloque para que los cambios en git sean fáciles de revisar.
- **La interfaz es un cliente de la API.** En la sesión 3 importaba el servicio, como pedía el ejercicio, para ver el acoplamiento antes de resolverlo en clase. Ahora pide todo por HTTP con `api_client.py`, y de la aplicación solo importa los esquemas de la API, que son el contrato; un test lo comprueba. Así, la API key, el modelo, la base de datos y los cálculos viven solo en el servidor, lo que estima la interfaz queda en el historial y pasa por la caché, y cambiar la interfaz por otra no toca el servidor. Cuesta arrancar dos procesos en lugar de uno.
- **La API tiene una versión en streaming de cada paso, con Server-Sent Events.** Es un endpoint aparte, con el mismo cuerpo, como en el servicio de la clase. SSE alcanza, porque el servidor solo le habla al cliente, y su campo `event` distingue el avance, el resultado y el error sin inventar un formato. Va por `POST`, porque la transcripción trae datos de empleados y no puede ir en la URL; por eso un navegador lo leería con `fetch` y no con `EventSource`, que solo hace `GET`. Lo que se puede comprobar antes de abrir el stream responde con su código HTTP, y lo que falla después llega como evento `error` con el código que tendría la versión normal. La estimación corre en una tarea aparte: si el cliente se va a la mitad, termina igual y queda en el historial, porque ya se está pagando. Y FastAPI manda un `: ping` cada 15 segundos sin eventos, así que los silencios mientras el modelo piensa no dejan la conexión muda.
- **En el streaming se ve lo que escribe el modelo, pero legible.** El ejercicio pide ver la estimación "escribiéndose" token a token, y el modelo no escribe el informe: devuelve JSON y el informe lo arma Python al final. Mostrar ese JSON sería ilegible, y una tercera llamada para redactar un resumen costaría más tiempo y podría cambiar cifras. Por eso `app/services/progress.py` lee el JSON mientras llega, aunque esté incompleto, y la interfaz muestra los requisitos y la propuesta de valor a medida que el modelo los escribe. Es el texto real del modelo, sin llamadas extra, y deja ver desde el principio cómo leyó el alcance. Los endpoints en streaming mandan esos mismos avisos como eventos. Los endpoints normales y el evaluador no los piden, y su estimación es la misma.
- **Tres minutos sin datos y la llamada se da por colgada.** El SDK de Anthropic espera 600 segundos sin recibir datos, y en una tanda del evaluador cuatro de diez llamadas tardaron 10 minutos en fallar (`evals/resultados/2026-11-25_131801_estimacion-con-plazo`). Tampoco puede ser un tiempo corto, porque mientras el modelo piensa la API no manda nada: en una estimación medida, ese silencio duró 23 y 25 segundos. Con 180 segundos (`LLM_TIMEOUT_SECONDS`), una llamada colgada falla a los 3 minutos y cabe incluso una respuesta que use pensando los 32,000 tokens de `max_tokens`. Si la respuesta deja de llegar, el adaptador la repite una vez y después pasa al respaldo. Si no hay respaldo, o también se cuelga, la API responde 504. Cada llamada registra cuántas veces se repitió (`retries`).
- **La configuración se carga tarde.** Importar la app no necesita la clave, pero el servidor no arranca sin ella.
- **Los logs, en JSON y sin las transcripciones.** Cada evento es una línea JSON (`app/logging_config.py`), así que se pueden filtrar las líneas de una estimación o sumar sus costos sin leer texto libre. Cada llamada al modelo deja un evento al empezar, uno por cada intento que falla y uno al terminar o al fallar del todo, con el proveedor y el modelo que respondieron, los tokens, el costo, el tiempo, el motivo de fin, el motivo del respaldo y la versión y la huella del system prompt. Por ejemplo:

  ```json
  {"ts": "2026-12-04T22:50:57.304+00:00", "level": "INFO", "logger": "app.adapters.pydantic_ai_llm", "event": "llm.call.finished", "estimation_id": "84d4da7a-…", "call_id": "ef439dadec6c", "label": "Plan", "prompt_version": "plan-v1", "prompt_hash": "9c1e…", "provider": "anthropic", "model": "claude-haiku-5-5", "cache_read_tokens": 20639, "output_tokens": 9000, "cost_usd": 0.0071, "latency_ms": 38565, "stop_reason": "end_turn", "fallback_reason": null}
  ```

  Las transcripciones traen datos de empleados, así que en el log no entra ni su texto ni el de las respuestas, y de una excepción solo se registra el tipo, porque su mensaje puede citar la respuesta del modelo. `LOG_LEVEL` solo afecta a la aplicación, y las librerías solo muestran advertencias.
- **Un identificador por estimación, creado en el servicio.** `app/services/tracing.py` lo crea al empezar la estimación y lo lleva en el contexto de la tarea, así que el endpoint y Streamlit, que no pasa por HTTP, lo comparten, y cada log escrito dentro lo lleva solo. La API lo devuelve en `estimation_id`, la interfaz lo muestra en "Cómo se armó" y el evaluador lo guarda en cada llamada. Es también la clave con la que se guarda la estimación.
- **La versión y la huella de cada system prompt.** Las plantillas activas viven versionadas en carpetas (`v1/`, con validación `^v\d+$` en `app/prompts/loader.py`), la API devuelve `prompt_version` (`"v1"`) en `EstimateResponse`, y cada render emite un evento JSON `prompt.rendered` con el nombre del prompt, su versión y los primeros 12 caracteres de su SHA-256, sin volcar transcripciones ni datos personales. Cada llamada al modelo registra además su propia etiqueta de versión (`inventario-v1`, `horas-v1`, `plan-v1` o `borrador-v1`) y su huella, que cambia sola si cambia cualquier parte del texto, el catálogo o las referencias. Así se sabe qué prompt exacto usó cada estimación sin guardarlo en el log.

- **Cada estimación se guarda en PostgreSQL, detrás de un puerto.** El historial (`app/services/estimation_runs.py`) guarda y lee con un repositorio que no sabe dónde vive (`app/services/repository_port.py`). Hay dos adaptadores: el de PostgreSQL, que con la caché de respuestas es lo único que importa SQLAlchemy, y uno en memoria, para los tests y para correr sin Docker. Los mismos tests corren con los dos, así que se comportan igual. PostgreSQL corre en Docker y escucha solo en `127.0.0.1`; FastAPI y Streamlit siguen fuera de Docker.
- **Una sola tabla, con los documentos en JSONB.** `estimation_runs` guarda cada estimación en una fila: el `id` como UUID nativo, el estado, las fechas como TIMESTAMPTZ, y en JSONB la revisión del alcance, las preguntas, las respuestas, el inventario con las respuestas, el resultado, cada llamada al modelo con quién respondió, la versión y la huella de su prompt, y el error. Cada fila dice con qué versión de los documentos se escribió (`schema_version`). El resultado se guarda tal como lo devolvió la API, así que leer una estimación guardada devuelve lo mismo que devolvió al estimarla.
- **Un bloqueo para no pagar dos veces.** Antes de llamar al modelo, la estimación pasa a `estimando` con un solo `UPDATE ... WHERE status IN (...) RETURNING`, y eso se guarda antes de la llamada. De dos clics o dos pestañas al mismo tiempo, solo uno la toma; el otro recibe un 409. Si la petición que la tomó se cae a la mitad, la estimación queda `estimando`, y a los 30 minutos otra petición puede tomarla.
- **Reintentar solo lo que falló.** Si el plan falla, la estimación queda `fallida` con su inventario, y el reintento no vuelve a leer la reunión: si las respuestas habían cambiado el inventario, ese inventario se guardó antes de pedir el plan, y solo se repite el plan. El costo de la estimación suma también lo que se cobró por los intentos que fallaron.
- **La transcripción se borra a los 90 días.** Trae datos de empleados, así que cada estimación se borra sola a los `RETENTION_DAYS` días de creada, y también se puede borrar a mano. El borrado corre al arrancar el servidor, al crear una estimación y al abrir el historial. El texto completo vive solo en la base de datos: el log sigue llevando datos de control.
- **Sin base de datos, en memoria.** Sin `DATABASE_URL`, el servidor arranca igual, guarda en memoria y lo avisa en el log y en `/health`, para poder probar sin Docker. En producción, `DATABASE_URL` es obligatoria.
- **Una caché de respuestas, apagada por defecto.** Con `RESPONSE_CACHE=true`, si llega otra vez la misma llamada al modelo, se responde con lo que el modelo dijo la primera vez, en milisegundos y sin costo. Está apagada porque la misma reunión da estimaciones distintas de una llamada a otra, y con la caché se repetiría siempre la primera; además, un presupuesto casi nunca se procesa dos veces. No es la caché del prompt del proveedor: esa abarata cada llamada, y esta la evita.
- **La caché guarda cada llamada al modelo, no la estimación.** Va delante del adaptador (`app/services/response_cache.py`), que no sabe que existe, y se consulta antes de cada llamada. Python vuelve a calcular las horas, el cronograma y el precio cada vez, así que un cambio en ese código se ve de inmediato y no cuando vence la caché. La clave es la huella SHA-256 del system prompt, el mensaje, el esquema de la respuesta, el modelo principal y lo que se le envía, como `max_tokens` o el razonamiento. Si cambian las referencias, cambia la clave del plan y la del inventario sigue valiendo. Vive en la misma base que las estimaciones, en la tabla `llm_response_cache`, y cada respuesta vence a las `RESPONSE_CACHE_TTL_HOURS` horas.
- **Qué no se guarda en la caché.** Lo que respondió el respaldo, porque es la segunda opción y se repetiría aunque Claude ya esté disponible, y las llamadas que fallaron. Si una estimación falla, sus respuestas salen de la caché, para que el reintento no repita una respuesta que Python rechazó; si se borra, también, porque las respuestas pueden citar frases de la reunión. El evaluador de consistencia se la salta siempre, porque mide cuánto varía el modelo. Y si la caché falla, la llamada sigue al modelo: la caché nunca detiene una estimación. Cada acierto queda en el log (`llm.cache.hit`) con lo que costó la respuesta original, que es lo que se ahorró, y el informe interno avisa qué llamadas salieron de la caché.

## Limitaciones conocidas

- **La estimación todavía varía.** En la última tanda, sin responder ninguna pregunta, la misma transcripción dio entre 1,745 y 1,988 horas base (CV del 5 %), frente a 1,640 a 2,200 en la línea base de una sola llamada (CV del 11 %). Con las mismas respuestas en las diez, el CV es del 7 %: lo que varía son los tamaños y las horas que pone el modelo. Lo que todavía cambia es cómo el modelo lee el alcance. La integración con el HRIS es el caso más claro: con el mismo prompt, salió acordada en una de diez estimaciones el 25 de noviembre y en cinco de diez el 28. Los tamaños también varían; por ejemplo, las cuentas y roles salen como S en unas llamadas y como M en otras. Mostrar en el prompt del inventario un ejemplo de cada tamaño por componente no lo mejoró: los tamaños no variaron menos y las horas del catálogo variaron más (`evals/resultados/2026-11-28_190432_inventario-sin-ejemplos-por-tamano` y `2026-11-28_190616_inventario-con-ejemplos-por-tamano`). Y `claude-haiku-5-5` no permite bajar la temperatura, el parámetro que reduce el azar de las respuestas.
- **Mover semanas puede dejar etapas muy cortas.** En una estimación del 28 de noviembre, la etapa de pruebas y lanzamiento quedó en una semana. El informe pide revisarlo, pero no lo corrige.
- **El respaldo cuesta unas 20 veces más.** En la prueba real del 4 de diciembre, la misma estimación costó 0.018 USD con `claude-haiku-5-5` y 0.38 USD con `gemini-4-hydrogen`, que además tardó 187 segundos en lugar de 119. Gemini escribió más tokens de salida y no leyó nada de su caché implícita, aunque el system prompt se repetía. Por eso el respaldo es solo para cuando Claude falla.
- **PydanticAI tiene una lista fija de los modelos de Claude con salida estructurada.** Con un nombre que no está en ella, no envía la petición. El estimador lo trata como un modelo que no existe y pasa al respaldo, pero si se cambia `LLM_MODEL` por un Claude más nuevo, hay que actualizar PydanticAI.
- **Un plazo largo estira el cronograma.** Si el cliente da mucho más plazo del que hace falta, el cronograma dura ese plazo con menos horas por semana. El informe lo deja ver en la dedicación media de cada perfil, pero no lo avisa.
- **Una llamada colgada alarga la espera.** Con el reintento, cada llamada colgada suma 3 minutos, y si se cuelga dos veces seguidas, la API responde 504 a los 6 minutos. El intento cortado no devuelve el uso de tokens, así que su costo no entra en `estimated_cost_usd`.
- **El reparto entre perfiles es una convención y mueve el precio.** Con la primera versión del catálogo, que daba casi toda la construcción y las pruebas a perfiles full-stack y de QA de Latinoamérica, el precio mediano bajó a 221,882 USD con las mismas horas; con el reparto actual quedó en 266,722 USD. Cambiará cuando la consultora tenga proyectos propios terminados.
- **Las frases dudosas y los nombres del plan se buscan con listas de palabras.** Una lista no reconoce la duda si cambian las palabras, y puede avisar de más. Por eso solo avisa y no cambia nada. Una lectura por significado, con *embeddings*, queda para las sesiones 7 y 8.
- **El plan todavía pregunta después de estimar.** Si al plan le falta un dato del cliente, como la distancia a las canteras para los viajes, lo escribe como pregunta, pero eso pasa cuando la estimación ya está hecha: va a los puntos por confirmar y no al formulario. La lista de datos cubre lo que mueve las horas, y esas preguntas del plan no sacan nada de la estimación.
- **Una persona tiene que revisar la propuesta antes de enviarla**, porque el modelo puede leer mal un dato de la transcripción.
- **La tabla se crea, pero no se migra.** Al arrancar, el servidor crea la tabla si no existe. Si un día cambia su forma, hará falta Alembic para migrarla; el lugar está marcado en `app/adapters/postgres_repository.py`.
- **La API no pide usuario ni contraseña.** Cualquiera que llegue al servidor puede leer el historial, con las transcripciones. Por eso, por ahora, la API y PostgreSQL deben correr solo en el equipo de quien estima.
- **Si el cliente se va justo después de tomar la estimación, queda «en curso».** El stream de la estimación la toma antes de abrirse, para responder 404 o 409 con su código. Si el cliente se desconecta en ese instante, antes de que empiece el stream, nadie la estima, y queda bloqueada hasta que pasan los 30 minutos del bloqueo. Una vez abierto el stream, en cambio, la estimación termina aunque el cliente se vaya.
- **Con la caché encendida, no hay forma de pedir una estimación nueva desde la API.** La misma reunión con las mismas respuestas da la estimación guardada hasta que vence. Para pedir otra hay que apagar `RESPONSE_CACHE` o esperar las horas de `RESPONSE_CACHE_TTL_HOURS`.
- **Las sesiones conversacionales viven en memoria del proceso.** `SessionStore` usa un diccionario en memoria por simplicidad en la fase CAG: las sesiones multi-turno se pierden al reiniciar FastAPI y no se comparten entre réplicas. La separación entre `ConversationHistory` y `ProjectMetadata` ya permite migrar el almacén a Redis o PostgreSQL sin tocar el resto del servicio.
- **La caché solo reconoce el texto idéntico.** Un espacio de más o un saludo distinto en la transcripción ya es otra clave. Una caché por significado sería arriesgada aquí: dos reuniones del mismo proyecto, una con un requisito cambiado, se parecen lo suficiente como para devolver la estimación de la otra.
