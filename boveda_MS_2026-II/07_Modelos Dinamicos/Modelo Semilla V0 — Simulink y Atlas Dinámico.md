---
tipo: modelo_dinamico
curso: M&S 2026-II
codigo: MS26_S16
estado: calibrado_datos_reales_sisaire
tags:
  - modelo-semilla
  - simulink
  - sisaire
  - tinyml
  - esp32-s3
  - kibam
  - kappa-kohler
---

# Modelo Semilla V0 — Simulink Autocontenido y Datos Reales SISAIRE (`MS26_S16`)

> **Proyecto:** *Sistema de Inteligencia Artificial Embebida para la Predicción Temprana de $\text{PM}_{2.5}$ en Nodos Sensores Autónomos*

## 1. Datos Reales y Entrenamiento (`UNIMAG` + `TAYRONA`)
- **Fuente oficial:** `sisaire_santa_marta_hourly_2024plus.csv` (CORPAMAG/SISAIRE).
- **Calibración dinámica (`UNIMAG` Train):** $\rho = 0.6416$, $q_w = 41.559\ (\mu\text{g/m}^3)^2$, $a+k_d = 0.4439\text{ h}^{-1}$.
- **Modelos $t+1\text{ h}$:** `Ridge-ARX` (`MAE = 2.64 ug/m³` en `UNIMAG Test`) y `Tree-ARX` (`MAE = 4.46 ug/m³`, $R^2 = 0.584$ en validación externa *zero-shot* sobre `TAYRONA`).

## 2. Simulink Autocontenido y Verificación
- **Archivo:** `modelo_semilla_MS26_S16/simulink/MS26_S16_Nodo_PM25_Semilla.slx` (con `ModelWorkspace` interno cargado con la ventana real `R2` de `UNIMAG`; simulado con `clear all` en `8,477` pasos sin errores).
- **Simulink vs. `ode45` (`R2`):** `RMSE(C) = 5.5269e-05 ug/m³`, `RMSE(V_bat) = 2.7809e-06 V`.
- **Puente ESP32-S3 (`int8`):** `DLinear` (`6.40 uJ`, `7,738x < E_tx`), `MLP` (`20.18 uJ`, `2,454x < E_tx`), `TinyGRU` (`131.29 uJ`, `377x < E_tx`).
- **Informe PDF:** `modelo_semilla_MS26_S16/docs/Informe_Modelo_Semilla_MS26_S16.pdf`
