# Bitácora de Codirección y Desarrollo (`MS26_E16`)

Registro cronológico de hitos, decisiones y verificación de pruebas (`OK` / `FALLA`).

| Fecha | Versión | Módulo | Cambio | Prueba |
|---|---|---|---|---|
| 2026-12-09 | `v0.1.0` | `P1 · P2` | Entrega V0: Modelo Semilla (KiBaM + $\kappa$-Köhler + relé LoRaWAN/BMS), calibración SISAIRE (UNIMAG/TAYRONA), Atlas V0 (`A0`–`A5`, `V0`–`V2`) y Reporte V0. | `OK` (verificado `Simulink` vs `ode45`) |
| 2026-12-13 | `v0.1.0` | `Repo · Arnés P3` | Reorganización completa al Kit oficial del Paquete v1 (`p1_modelo/`, `p2_atlas/`, `p3_dashboard/`, `p4_ciencia_abierta/`, `design-system/`, `data/`, `tests/`). Eliminación de duplicados (~40+ MB redundantes), basura LaTeX/Simulink y estandarización `S16` → `E16`. Creación de `AGENTS.md`, `registry.py`, `identidad.json`, `metricas.json`, `trl.json`. | `OK` (estructura, JSONs y sintaxis Python verificados) |
