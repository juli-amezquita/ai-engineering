# Mis entregables — Máster en AI Engineering (LIDR)

Este es mi fork del repositorio del máster. Las ramas `main`, `session_N` y `session_N_live` son el material de referencia de los mentores. Mi trabajo vive en estas ramas:

- **`mis-entregables`**: la rama base y la rama por defecto del repositorio. Acumula mi versión del proyecto guía (el estimador de software) sesión a sesión, y este README es el índice de los entregables: cada uno aparece en la tabla desde que empieza, con el enlace a su rama.
- **`entregable-session-N`**: el ejercicio de cada sesión. Nace de `mis-entregables`, se entrega por enlace y, una vez entregada, se fusiona en `mis-entregables` y no vuelve a cambiar.

## Entregables

| Sesión | Tema | Rama | Fecha límite | Estado |
|---|---|---|---|---|
| 2 | Scaffolding FastAPI con arquitectura CAG | [`entregable-session-2`](../../tree/entregable-session-2) | 2026-11-22 | Entregado |
| 3 | Wrappers de modelos y arquitectura de capas | [`entregable-session-3`](../../tree/entregable-session-3) | 2026-11-30 | Entregado |
| 4 | Del chat a la interfaz de producto y plantillas Jinja2 | [`entregable-session-4`](../../tree/entregable-session-4) · [`pre-session-04`](../../tree/pre-session-04) | 2026-12-13 | Entregado |
| 5 | Memoria conversacional y contexto enriquecido | [`entregable-session-5`](../../tree/entregable-session-5) · [`pre-session-05`](../../tree/pre-session-05) | 2026-12-20 | Entregado |

## Proyecto

El proyecto vive en `estimador-cag/`, que nace con el entregable de la sesión 2. Su README explica cómo instalarlo, configurarlo y probarlo.

El workflow `.github/workflows/estimador-cag.yml` valida en GitHub Actions la estructura del proyecto y que el servicio funcione, en cada push a `mis-entregables` o a una rama `entregable-session-*`.
