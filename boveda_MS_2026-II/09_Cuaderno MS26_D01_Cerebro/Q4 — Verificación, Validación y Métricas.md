---
tipo: nota
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Q4 — Verificación y validación de los modelos (datos y métricas)"
anio: 2026
tags: [ms-2026-II, cuaderno, validacion, metricas]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Respuesta 4)"
estado_verificacion: verificado
---

# Q4 — Verificación, Validación y Métricas

Síntesis de los bancos de datos experimentales, protocolos de partición temporal y métricas multidimensionales reportados en el cuaderno.

## Ideas clave
- **Datasets y protocolos:**
  - *Propuesta Santa Marta:* $>17.500$ registros continuos ($15\ \text{min}$ y $1\ \text{h}$), partición cronológica estricta $70\%/15\%/15\%$ con validación *walk-forward* y escalado causal (cero *data leakage*).
  - *Ng et al. (2024):* $13.080$ observaciones horarias en 5 estaciones de Malasia (imputación PCHIP, $80\%/20\%$, *growing window* 10 pliegues).
  - *Wardana et al. (2023):* $14.400$ muestras (Warwick), ventanas de $64$ muestras, validación cruzada 5 pliegues en Cortex-M4F y RP2040.
  - *Addabbo et al. (2021):* banco con Honeywell HPMA115S0, RFM95 LoRa y STM32L073 verificando $W_H \ge W_\delta(\delta)$.
  - *Heffernan et al. (2023) y Crilley et al. (2018):* colocalización frente a referencias regulatorias TEOM-FDMS y BAM.
- **Métricas:** exactitud ($\text{RMSE}$, $\text{MAE}$, $\text{MAPE}$, $R^2$, $\text{MedAE}$, $F_1$ macro, $\kappa$ ponderado), recursos (latencia $\text{ms}$, $\text{IPS}$ MLPerf Tiny, $\text{SRAM}/\text{Flash}$ en $\text{KB}$, $\mu\text{J}$/inferencia, $\mu\text{A}/\text{mA}$, reducción de paquetes) y compromiso MCDA (PROMETHEE II, TOPSIS, VIKOR).

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Modelo TinyML y Tiny-GRU Cuantizado INT8]]
- [[Banbury 2021 — MLPerf Tiny Benchmark]]
- [[Propuesta de I+D+i — Predicción Temprana de PM2.5]]
- [[Q3 — Equilibrios y Regímenes Reportados]]
- [[Q5 — Decisión Práctica y Límites de Validez]]
