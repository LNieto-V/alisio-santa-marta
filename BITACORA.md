# Bitácora de Codirección y Desarrollo (`MS26_E16`)

Registro cronológico de hitos, decisiones y verificación de pruebas (`OK` / `FALLA`).

| Fecha | Versión | Módulo | Cambio | Prueba |
|---|---|---|---|---|
| 2026-12-09 | `v0.1.0` | `P1 · P2` | Entrega V0: Modelo Semilla (KiBaM + $\kappa$-Köhler + relé LoRaWAN/BMS), calibración SISAIRE (UNIMAG/TAYRONA), Atlas V0 (`A0`–`A5`, `V0`–`V2`) y Reporte V0. | `OK` (verificado `Simulink` vs `ode45`) |
| 2026-12-13 | `v0.1.0` | `Repo · Arnés P3` | Reorganización completa al Kit oficial del Paquete v1 (`p1_modelo/`, `p2_atlas/`, `p3_dashboard/`, `p4_ciencia_abierta/`, `design-system/`, `data/`, `tests/`). Eliminación de duplicados (~40+ MB redundantes), basura LaTeX/Simulink y estandarización `S16` → `E16`. Creación de `AGENTS.md`, `registry.py`, `identidad.json`, `metricas.json`, `trl.json`. | `OK` (estructura, JSONs y sintaxis Python verificados) |
| 2026-12-13 | `v1.0.0-rc` | `Alisio · P1+P3+P4` | Implementación de `p1_modelo/solver.py` (RK4) y 4 modelos en `REGISTRY` (`brisa-v0`, `brisa-v1`, `lit-Petters2007`, `lit-Manwell1993`). Design System (`tokens.json`, `tokens.css`, `logo_alisio.svg`), ficha de identidad/biomimesis/marca en `p4_ciencia_abierta/identidad_y_proposito.md`, CLI `scripts/alisio_cli.py`, módulos UI `p3_dashboard/modules/` (M5, M6, M7, M8) y suite de 11 pruebas (`P3.1`–`P3.5` + `build`). | `OK` (`11/11` pruebas pasan; HTML `1.65 MB` y ZIP `1.00 MB` generados) |
| 2026-12-13 | `v1.0.0-rc` | `Alisio · Flujo Continuo` | Ingesta en tiempo real SISAIRE `datos.gov.co` (`g4t8-zkc3`, `p1_modelo/sisaire_sync.py`), auto-entrenador continuo `Ridge-ARX t+1h` Champion/Challenger (`p1_modelo/auto_trainer.py`), pestaña `⚡ En vivo · Continuo` (reproductor 168 h, What-If $\theta/\kappa$, botones de sincronización y reentrenamiento) y API REST en `serve`. | `OK` (`14/14` pruebas pasan; +47 h reales sincronizadas; `UNIMAG_Test MAE=3.9996`, `TAYRONA_0shot MAE=5.7081`) |
