# AGENTS.md — Arnés de Codirección con IA (E16)

**Proyecto:** Nodo AIoT de PM2.5 con panel solar en Santa Marta: batería, humedad y regla de envío LoRaWAN (`MS26_E16`).  
**Autor:** Luis Mateo Nieto Vargas (`E16`).

---

## Principios de Codirección (3H + VSM)

1. **Identidad (`S5`):** Todo cambio debe servir a la Pregunta Faro y al usuario que decide (**Equipo de monitoreo de calidad del aire del campus — regla de envío del ESP32-S3**).
2. **Fuente única (`S2`):**
   - Los datos reales y sintéticos viven únicamente en `data/`.
   - Las referencias bibliográficas viven en `p3_dashboard/literatura/referencias_MS26_E16.bib` (sin inventar citas; toda sugerencia de IA sin DOI verificado se marca `[verificar]`).
3. **Código único:** No duplicar archivos ni scripts entre carpetas.

---

## Capa P3 (Dashboard con Roadmap TRL)

- **Archivos de datos del P3 (`p3_dashboard/data/`):**
  - `identidad.json`: nombre del paquete/dashboard, usuario, decisión, propósito (≤ 35 palabras) y respaldo PROTOPIA.
  - `metricas.json`: métricas de desempeño (`error`, `tiempo`, `robustez`, `utilidad`).
  - `trl.json`: nivel TRL actual con evidencia enlazada y dos hitos siguientes con fecha y criterio medible.
- **Regla de registro:** Toda versión del modelo (`v0`, `v1`, `lit-AutorAño`) vive en `p1_modelo/registry.py` (`REGISTRY`). Ningún módulo del Dashboard duplica parámetros.
- **Regla de interfaz:** Ningún número del P3 se escribe a mano en la interfaz; todo dato mostrado debe rastrearse a `p3_dashboard/data/*.json`, `data/`, una prueba en `tests/` o una cita verificada.
- **Integridad de citas y métricas:** Si una métrica no ha sido calculada por script, su valor permanece en `null` (mostrado en ámbar como «por calcular»).

---

## Pruebas que nunca deben fallar (`tests/`)

1. **P3.1 · Identidad:** `identidad.json` es válido y contiene `usuario`, `decision`, `proposito` y `respaldo`.
2. **P3.2 · Registro sano y selector:** Cada versión registrada en `p1_modelo/registry.py` corre con sus parámetros por defecto sin producir `NaN` o infinito, y el comparador distingue versiones (`A == B` da diferencia `< 1e-12`).
3. **P3.3 · Contraste con literatura:** Toda versión externa `lit-*` tiene cita completa verificada en `.bib` y pasa su test de reproducción.
4. **P3.4 · Métricas y artefactos:** Verificación ×2 (analítica vs numérica) y robustez frente a paso `h` vs `h/2`, tolerancia y barrido ida/vuelta.
5. **P3.5 · Roadmap TRL:** `trl.json` es acumulativo y cada nivel declarado enlaza a archivos reales existentes en el repositorio.
