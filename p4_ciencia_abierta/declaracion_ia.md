# Declaración de Uso de IA (`P4 · E16`)

Registro transparente de codirección humano–IA en el Paquete Técnico-científico M&S (`MS26_E16` · Luis Mateo Nieto Vargas), desglosado por versión y alcance hasta la **Semana 2 (W2)**.

## 1. Registro histórico cerrado (Semana 1 · W1)

| Versión / Alcance | Qué decidí yo (arbitraje propio) | Qué delegué a la IA | Cómo lo verifiqué |
|---|---|---|---|
| **W1 · `v0.1.0` Semilla (`P1` + `P2`)** | Descartar series sintéticas propuestas inicialmente e imponer datos horarios reales de SISAIRE (`UNIMAG` y `TAYRONA`); selección de `DLinear int8` para ESP32-S3. | Estructuración de scripts MATLAB/Simulink (`MS26_E16_00`..`05`) y análisis simbólico inicial. | Verificación numérica `Simulink` vs `ode45`, pruebas de paso e ida/vuelta en `MS26_E16_02_build_simulink.m`. |

---

## 2. Alcances por versión en Semana 2 (W2)

| Versión / Alcance | Qué decidí yo (arbitraje propio) | Qué delegué a la IA | Cómo lo verifiqué |
|---|---|---|---|
| **W2 · `v0.1.0 → Arnés P3`** *(Reorganización y estándar E16)* | Aprobar la arquitectura oficial del Kit (`p1_modelo/`, `p2_atlas/`, `p3_dashboard/`, `p4_ciencia_abierta/`, `design-system/`, `data/`, `tests/`), mover W1 a `archivo/w1_historico/` y estandarizar `S16` → `E16` según retroalimentación docente. | Migración de archivos, limpieza de duplicados y creación de `AGENTS.md`, `registry.py`, `identidad.json`, `metricas.json`, `trl.json` y `referencias_MS26_E16.bib`. | Validación de sintaxis Python/JSON, ausencia de `S16` en activos vigentes y enlaces de evidencia reales. |
| **W2 · `v1.0.0-rc`** *(Motor Brisa v1, MATLAB v1, SISAIRE y Tablero P3)* | Fijar el **fenómeno central único** (relé LoRaWAN `35/32 µg/m³` en noches húmedas), definir la identidad **Alisio by VeltSystem**, exigir **reevaluación independiente** por versión (`brisa-v0`, `brisa-v1`, `lit-Petters2007`, `lit-Manwell1993`) y exigir paridad con **MATLAB R2026b** (`v1` además de `v0`), eliminando el modo dual para mantener lenguaje universal. | Implementación de `p1_modelo/solver.py` (RK4 + consumo `E_inf_uJ`), `sisaire_sync.py` (`datos.gov.co` `g4t8-zkc3`), `auto_trainer.py` (`Ridge-ARX t+1h`), `campo_trl5.py`, `digital_twin.py`, script MATLAB `MS26_E16_06_brisa_v1_validacion.m`, tablero offline HTML (`Alisio_by_VeltSystem_E16.html`) y app web Astro 5 (`alisio-web/`). | Suite `17/17` `unittest` (`P3.1`–`P3.7` + `build`), paridad MATLAB R2026b `ode45` vs Python RK4 (`MAE V_bat = 1.47e-5 V`, `Ridge-ARX max\|Δw\| = 4.99e-7`) y contraste en vivo con `UNIMAG` / `TAYRONA`. |
| **W2 · `v1.0.1-rc`** *(Auditoría UX y accesibilidad web, solo frontend)* | Aislar la mejora visual/accesibilidad en una versión nueva sin sobrescribir `v1.0.0-rc` ni modificar la física o métricas de `brisa-v1`. | Aplicación de la skill `unslop-anything` sobre `alisio-web/src/` (`:focus-visible`, `prefers-reduced-motion`, `aria-live`, `scaleX` en barra de batería, dimensiones explícitas en hero y eliminación de patrones genéricos). | Escaneo estático `detect.js` (`12` hallazgos → `0`), `record.js --check` (`18/18` enlaces y `76/76` IDs preservados), `astro build` (6 rutas) y `17/17` pruebas Python. |
| **W2 · `v1.1.0-rc`** *(Retroalimentación Bina E02, App PWA y GitHub Pages)* | Incorporar la sugerencia de mi bina (**E02**): graficar el **error calculado** ($y_{\text{opt}} - \text{PM}_{2.5\text{ real}}$) y señalar el **pico máximo con su `% RH`**; exigir formato tipo App instalable (PWA), corregir problemas responsive detectados en captura, optimizar tasa de refresco y migrar el despliegue continuo a **GitHub Pages** gratuito. | Curva de error y marcador de pico con `% RH` en `en-vivo.astro` y `laboratorio.astro`, manifiesto PWA (`manifest.webmanifest`), Service Worker (`sw.js`), barra inferior móvil desacoplada del header, caché SISAIRE + `requestAnimationFrame`, y workflow `.github/workflows/deploy-pages.yml` con soporte `BASE_PATH`. | Pruebas en local (`127.0.0.1:4321`), `detect.js` (`0` hallazgos), `astro build` dual (`/` y `/alisio-santa-marta/`), `17/17` pruebas Python y verificación `HTTP 200` en las 6 rutas en `https://lnieto-v.github.io/alisio-santa-marta/`. |

---

## 3. Límites y honestidad científica declarados
- **Datos reales:** las series horarias de `UNIMAG` y `TAYRONA` provienen del portal oficial SISAIRE (`datos.gov.co`, recurso `g4t8-zkc3`).
- **Ensayo TRL 5 (`RH > 97 %`):** el archivo `data/sinteticos/ensayo_condensacion_gt97_trl5.csv` (`MAE = 1.3857 µg/m³`) corresponde a un ensayo calibrado sobre estadística de UNIMAG y está marcado explícitamente como `"simulado": true` en `metricas.json`.
- **Métricas aún sin campo real:** `degradacion_bateria_termica` permanece en `null` («por calcular» en el tablero) hasta contar con mediciones continuas del nodo físico en **TRL 6**.
