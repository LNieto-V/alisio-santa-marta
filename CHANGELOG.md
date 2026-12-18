# Changelog

Todos los cambios notables del Paquete Técnico-científico M&S (`MS26_E16`) se documentan en este archivo siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y [Semantic Versioning](https://semver.org/lang/es/).

## [1.2.0] - 2026-12-18

### Agregado (Control FPIC, Manual de Usuario y Portafolio P4)
- **Modelo P1 `brisa-v1.2` y módulo `p1_modelo/control_fpic.py`:** control adaptativo del periodo de envío LoRaWAN $T(k)$ mediante Inducción al Punto Fijo (FPIC, Angulo y Taborda, 2017) sobre el mapa diario de carga de Poincaré ($T^* = 45.67\text{ min}$, $N = 3$). Verificación $\times 2$ (`|Δλ| ≤ 4.9e-10`, jacobiano KiBaM $2\times 2$ `0.3485 < 1`) y robustez $\pm 20\,\%$ (`6/7` escenarios sin cortes BMS frente a `0/7` en el caso base fijo de `15 min`).
- **Lámina Atlas P2:** `p2_atlas/laminas/C1_control_fpic_vs_base.png` (`300 DPI`).
- **Dashboard P3 (`alisio-web`):** ruta interactiva `/control/` (Módulo M4), ruta `/manual/` + `MANUAL_USUARIO.md` en español cotidiano y pruebas `tests/test_p3_8_control_fpic.py` (`20/20` `OK`).
- **Portafolio P4 y Ficha T2 v2:** post de LinkedIn (`Post_LinkedIn_Alisio_E16.md`), lámina de Feria FPIC (`Lamina_Control_FPIC_Feria_E16.md`), entrada BibTeX `angulo2017fpic` y `MS26_E16_Ficha_T2_v2_Diligenciada.html` (`19/19` recuadros).

### Cambiado
- **Honestidad de madurez tecnológica (`trl.json`, `campo_trl5.py`, `campo-trl5.astro`, `roadmap.astro`):** se declara **TRL 4 verificado** hoy y **TRL 5 como meta activa** respaldada preliminarmente por el ensayo simulado calibrado (`RH > 97 %`), pendiente de validación física en campo.

## [1.1.0-rc] - 2026-12-16

### Agregado (retroalimentación bina `E02` + modo App instalable PWA)
- **Error calculado por humedad en gráficas** (`en-vivo.astro` y `laboratorio.astro`): curva `y_opt − PM2.5_real`, cálculo de error medio y marcador visual en el **pico de error más alto** indicando su magnitud (`+µg/m³`) y la humedad relativa (`% RH`) en ese instante.
- **PWA instalable (`alisio-web`):** `manifest.webmanifest` (`display: standalone`), iconos PNG (`192`, `512`, `apple-touch-icon`), Service Worker (`sw.js` con respaldo offline para rutas y caché de SISAIRE), botón `Instalar` en barra superior y barra de navegación inferior fija en móvil (`<= 680px`).

## [1.0.1-rc] - 2026-12-15

### Cambiado (solo frontend `alisio-web/`, modelo físico `brisa-v1` sin cambios)
- Auditoría y tratamiento con `unslop-anything` (`0` hallazgos en `detect.js`, `18/18` enlaces y `76/76` IDs preservados).
- Accesibilidad web: `:focus-visible` global con la paleta de Alisio, soporte `prefers-reduced-motion`, `aria-live="polite"` en semáforo e indicadores en vivo, y mensajes explícitos cuando `datos.gov.co` no responde.
- Rendimiento y limpieza visual: dimensiones explícitas (`960x540`) en `hero-santa-marta.webp`, barra de batería animada con `transform: scaleX(...)` sin reflow, eliminación de puntos decorativos/pulsos infinitos, mayúsculas con tracking exagerado y umbral `85 %` leído directamente desde `simulaciones.json`.

## [1.0.0-rc] - 2026-12-13

### Agregado
- Motor de simulación híbrido RK4 y verificación analítica/comparativa en `p1_modelo/solver.py`.
- Cuatro modelos registrados en `p1_modelo/registry.py`: `brisa-v0` (0.1.0), `brisa-v1` (1.0.0), `lit-Petters2007` (2007.1.0) y `lit-Manwell1993` (1993.1.0).
- Design System completo en `design-system/` (`tokens.json`, `tokens.css`, `logo_alisio.svg`) con paleta oficial Atlas del curso.
- Ficha de producto, empatía, biomimesis (torpor del colibrí) y verificación de marca en `p4_ciencia_abierta/identidad_y_proposito.md`.
- CLI de automatización `scripts/alisio_cli.py` (`simulate`, `build`, `test`, `package`, `serve`, `all`).
- Módulos del tablero `p3_dashboard/modules/` (`styles.css`, `landing.html`, `lab.html`, `app.js`) con los 5 mínimos del P3 (M1, M5, M6, M7, M8) e hidratación 100 % desde JSON.
- Suite de 11 pruebas automáticas en `tests/` (`test_p3_1_identidad.py` .. `test_p3_5_trl.py`, `test_p3_build.py`).

### Cambiado
- `p3_dashboard/data/identidad.json` actualizado con la identidad **Alisio by VeltSystem** + modelo **Brisa** (propósito de 34 palabras).
- `p3_dashboard/data/metricas.json` calculado automáticamente desde `scripts/alisio_cli.py simulate`.

### Eliminado
- HTML monolítico suelto en la raíz (`Alisio by VeltSystem · Dashboard E16 (2).html`), reemplazado por el flujo modular que genera `p3_dashboard/Alisio_by_VeltSystem_E16.html`.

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
