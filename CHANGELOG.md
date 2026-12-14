# Changelog

Todos los cambios notables del Paquete Técnico-científico M&S (`MS26_E16`) se documentan en este archivo siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y [Semantic Versioning](https://semver.org/lang/es/).

## [0.1.0] - 2026-12-13

### Agregado
- Estructura modular oficial del Paquete v1: `p1_modelo/`, `p2_atlas/`, `p3_dashboard/`, `p4_ciencia_abierta/`, `design-system/`, `data/`, `tests/`.
- Arnés de codirección `AGENTS.md` con sección `Capa P3` y bitácora `BITACORA.md`.
- Esqueleto de registro de versiones `p1_modelo/registry.py` (`ModelVersion`, `REGISTRY`, `register`).
- Archivos de datos del Dashboard P3: `p3_dashboard/data/identidad.json`, `metricas.json` y `trl.json`.
- Metadatos de ciencia abierta: `CITATION.cff`, `LICENSE` (MIT + CC BY 4.0) y `p4_ciencia_abierta/declaracion_ia.md`.

### Cambiado
- Estandarización de código de estudiante `S16` → `E16` en scripts MATLAB, Live Scripts, Simulink, HTMLs, documentación y fuentes LaTeX.
- Consolidación de datos reales/sintéticos en `data/` y láminas del Atlas en `p2_atlas/laminas/` como fuentes únicas.

### Eliminado
- Copias duplicadas de `grafo_conocimiento_boveda.png`, datos CSV/MAT y figuras en `entregas/` y `modelo_semilla_MS26_S16/`.
- Artefactos temporales de compilación LaTeX (`*.aux`, `*.log`, `*.fls`, `*.fdb_latexmk`, `*.synctex.gz`), cachés Simulink (`slprj/`, `*.slxc`) y archivos `.zip` locales.
