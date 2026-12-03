# Consistencia: estimacion-sin-respuestas

- Transcripción: `transcripciones/onboarding_seguridad_canteras.txt` (huella 402c1ff99f4f)
- Cambios de alcance: no
- Recorrido: inventario · modelo: claude-haiku-5-5 · system prompt 59bb5d1f650c · commit 1c3de36 con cambios sin commit en app/
- Fecha: 2026-12-02T22:09:22
- Llamadas válidas: 10 de 10 · costo total 0.0925 USD

## Cifras

| | Media | Mediana | Mínimo | Máximo | Amplitud | CV |
|---|---:|---:|---:|---:|---:|---:|
| Horas base | 1,852 | 1,817 | 1,745 | 1,988 | 14 % | 5 % |
| Precio (USD) | 271,727 | 266,617 | 255,273 | 293,469 | 15 % | 5 % |
| Semanas | 17 | 17 | 17 | 17 | 0 % | 0 % |

La amplitud dice cuánto más alta es la llamada más alta que la más baja. El CV (coeficiente de variación) es la desviación estándar dividida por la media: cuanto más bajo, más estable. La mediana es la cifra que daría quedarse con la llamada del medio.

## Dónde está la variación: horas base por perfil

Ordenados de más a menos variación. Si un perfil no aparece en una llamada, cuenta como 0 horas.

| Perfil | Llamadas en las que aparece | Media | Mínimo | Máximo | Desviación estándar |
|---|---:|---:|---:|---:|---:|
| Backend | 10 de 10 | 369 | 320 | 440 | 47 |
| Frontend | 10 de 10 | 280 | 240 | 299 | 16 |
| Consultoría de RR. HH. | 10 de 10 | 96 | 86 | 130 | 13 |
| Full-stack | 2 de 10 | 5 | 0 | 32 | 11 |
| QA | 10 de 10 | 195 | 179 | 220 | 11 |
| Ingeniería de datos | 10 de 10 | 118 | 106 | 132 | 9 |
| Liderazgo técnico | 10 de 10 | 219 | 209 | 234 | 9 |
| Diseño UX/UI | 10 de 10 | 242 | 227 | 253 | 8 |
| Ciencia de datos | 10 de 10 | 16 | 8 | 32 | 7 |
| Gestión de proyecto | 10 de 10 | 116 | 108 | 124 | 6 |
| DevOps | 10 de 10 | 84 | 80 | 90 | 4 |
| IA / ML | 10 de 10 | 111 | 111 | 111 | 0 |

## Cada llamada

| Llamada | Horas base | Precio (USD) | Semanas (propuestas) | Plazo pedido | Tareas | Puntos por confirmar | Semanas movidas por Python | Etapas alargadas por Python |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,988 | 288,199 | 17 (17) | 17 | 16 | 9 | sí | 0 |
| 2 | 1,808 | 263,444 | 17 (17) | 17 | 14 | 8 | no | 0 |
| 3 | 1,986 | 293,469 | 17 (17) | 17 | 16 | 7 | sí | 0 |
| 4 | 1,745 | 259,460 | 17 (17) | 17 | 14 | 7 | sí | 0 |
| 5 | 1,964 | 288,667 | 17 (17) | 17 | 15 | 9 | no | 0 |
| 6 | 1,751 | 255,273 | 17 (17) | 17 | 14 | 10 | no | 0 |
| 7 | 1,817 | 266,211 | 17 (17) | 17 | 15 | 11 | no | 0 |
| 8 | 1,843 | 271,453 | 17 (17) | 17 | 13 | 10 | no | 0 |
| 9 | 1,817 | 267,023 | 17 (17) | 17 | 14 | 9 | no | 0 |
| 10 | 1,799 | 264,071 | 17 (17) | 17 | 14 | 9 | no | 0 |

## Frente a proyectos terminados (QSM)

La referencia es lo que dura, según QSM, un proyecto típico con el mismo esfuerzo, sin el descubrimiento; por debajo del mínimo (el 75 %) el cronograma queda comprimido. El análisis y diseño sale del inventario de alcance, y QSM recomienda al menos un 20 %. Los avisos son los del informe interno de la consultora.

- Cronograma comprimido: 0 de 10 llamadas.
- Plazo del cliente por debajo del mínimo: 0 de 10.
- Análisis y diseño por debajo del 20 %: 10 de 10.

| Llamada | Semanas | Referencia QSM | Mínimo | Análisis y diseño | Equipo medio | Equipo pico | Avisos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 17 | 17.9 | 13.4 | 18.3 % | 3.2 | 3.7 | 2 |
| 2 | 17 | 17.3 | 13.0 | 19.7 % | 2.9 | 4.0 | 2 |
| 3 | 17 | 17.9 | 13.4 | 18.0 % | 3.2 | 3.6 | 3 |
| 4 | 17 | 17.1 | 12.8 | 19.4 % | 2.8 | 3.4 | 3 |
| 5 | 17 | 17.8 | 13.4 | 18.3 % | 3.2 | 3.8 | 2 |
| 6 | 17 | 17.1 | 12.8 | 19.8 % | 2.8 | 3.4 | 2 |
| 7 | 17 | 17.3 | 13.0 | 19.5 % | 2.9 | 3.6 | 2 |
| 8 | 17 | 17.4 | 13.1 | 18.8 % | 3.0 | 3.7 | 2 |
| 9 | 17 | 17.3 | 13.0 | 19.6 % | 2.9 | 3.5 | 2 |
| 10 | 17 | 17.3 | 13.0 | 19.7 % | 2.9 | 3.8 | 2 |

## Puntos de alcance por confirmar

En el recorrido directo los redacta el modelo, así que el mismo punto puede salir con palabras distintas: hay que leerlos para ver si coinciden. Con el inventario, son los requisitos opcionales o condicionados, con la descripción que les dio el modelo.

**Llamada 1**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿En qué formato están los unos 40 manuales de seguridad y procedimientos: documentos digitales con texto, escaneos o una mezcla?
- ¿Qué sistema operativo y qué modelo tienen las tablets de las casetas de los supervisores?

**Llamada 2**
- Piloto en dos canteras con acompañamiento y preparación del despliegue: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.

**Llamada 3**
- Módulo de formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.

**Llamada 4**
- ¿En cuántas canteras empieza el piloto? Opciones: dos canteras; todas las nueve canteras. Hasta confirmarlo, no se estima: acompañamiento del piloto en las dos canteras y preparación del despliegue.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.

**Llamada 5**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿Los aproximadamente 40 manuales de seguridad y procedimientos están en formato digital, y en qué idioma están escritos?
- ¿Cuántas tablets hay en cada caseta y qué sistema operativo usan?

**Llamada 6**
- Piloto de la app de incorporación en dos canteras, con acompañamiento de su despliegue: depende de algo que la reunión no decidió.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿Cuántas tablets hay en cada caseta y cuántos supervisores firman formación en cada cantera?
- ¿Qué manuales de seguridad y procedimientos están en formato digital editable y cuáles solo en papel o escaneados?

**Llamada 7**
- ¿El producto se despliega primero como piloto en dos canteras o en las nueve canteras desde el inicio? Opciones: piloto en dos canteras; las nueve canteras desde el inicio.
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿Con cuántos días de antelación quieren el aviso antes de que venza el reciclaje anual de cada persona?
- ¿Los 40 manuales de seguridad y procedimientos están en formato digital, y en qué idioma están escritos?
- ¿Cuántas tablets hay en cada cantera, de qué sistema operativo son y quién las administra?

**Llamada 8**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- Piloto de incorporación en dos canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿Cuántas tablets tiene cada cantera hoy y con qué sistema operativo funcionan?
- ¿Cuántos supervisores firmarán en tablet en cada cantera durante el primer mes?

**Llamada 9**
- Formación de riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿Qué dos canteras forman el piloto?
- ¿Cuántas tablets hay en cada cantera y cuáles están en zonas sin cobertura?

**Llamada 10**
- Formación en riesgos del lugar para contratistas que entran a las canteras: se mencionó como deseable, sin decidirlo.
- ¿Qué sistema de RR. HH. o de nómina usan? Opciones: uno con API estándar, como BambooHR, Rippling, Gusto o UKG; ADP; workday o SAP SuccessFactors; no hay que conectar ninguno.
- ¿Qué datos hay que leer o escribir en ese sistema? Opciones: solo leer los empleados; leer los empleados con su historial de altas, bajas y cambios de jefe; leer y escribir.
- ¿Quién prepara los contenidos, como textos, videos y cuestionarios? Opciones: el cliente ya los tiene; el cliente los prepara durante el proyecto; los produce la consultora; un proveedor externo.
- ¿Cómo entran los usuarios? Opciones: con la cuenta corporativa, como Microsoft 365 o Google; con usuario y contraseña; con el teléfono y un código; distinto según el tipo de usuario.
- ¿Quién forma a los usuarios y acompaña el lanzamiento? Opciones: la consultora; el cliente, con materiales de la consultora; el cliente, por su cuenta.
- ¿Qué datos personales guarda la aplicación? Opciones: solo datos de trabajo, como el nombre y el puesto; también documentos o fotos, como licencias o certificados; también datos de salud u otros sensibles.
- ¿En qué fecha de inicio quieren empezar el proyecto para llegar a la temporada de contratación de marzo?
- ¿En qué formato están los unos 40 manuales y procedimientos de seguridad, y tienen una versión vigente de cada uno?
