# Supuestos del Modelo (`P1 · E16`)

Tabla viva de supuestos estructurales del Modelo Semilla V0 y su efecto si fallan.

| # | Supuesto | Rango / Condición | Efecto si falla | Versión que lo aborda |
|---|---|---|---|---|
| S1 | Actividad de agua acotada ($a_w \le 0.97$) en la corrección higroscópica $\kappa$-Köhler por tramos ($\text{RH} \ge 85\%$) | $\text{RH} \in [0, 97]\%$ | En condensación real ($\text{RH} > 97\%$) el factor de crecimiento diverge o subestima falsas alertas | `v0` (declarado) → Validación en campo en `v2` / TRL 5 |
| S2 | Modelo de batería de dos tanques KiBaM ($q_1, q_2$) con parámetros efectivos constantes | Temperatura ambiente de Santa Marta | Degradación térmica o envejecimiento de celda altera capacidad disponible $q_1$ y umbral de corte BMS ($3.30\text{ V} / 3.65\text{ V}$) | `v0` → Calibración experimental en `v2` |
| S3 | Dinámica de cámara óptica lineal de primer orden con pérdida $\lambda$ | Flujo laminar del ventilador del sensor | Obstrucción o deriva del ventilador cambia $\tau = 1/\lambda$ y retrasa la detección del episodio | `v0` |
| S4 | Modelo local cuantizado (`DLinear int8` en ESP32-S3) conserva la envolvente de episodios reales | Inferencia periódica en borde | Deriva estacional de aerosoles cambia la calibración sin reentrenamiento | `v1` / `v2` |
