# Roadmap de Evolución del Modelo (`v0 → v1 → v2 → v3`)

| Versión | SemVer | Qué entra | Por qué y qué evidencia lo justifica |
|---|---|---|---|
| `v0` | `0.1.0` | Modelo Semilla híbrido: KiBaM ($q_1, q_2$), $\kappa$-Köhler por tramos ($\text{RH}=85\%$), corte/rearme BMS ($3.30/3.65\text{ V}$), relé de alerta LoRaWAN ($35/32\ \mu\text{g/m}^3$), calibrado con datos horarios reales de UNIMAG y validado en TAYRONA. | Base de la Semana 1 verificada `Simulink` vs `ode45` y documentada en el Atlas V0 (`A0`–`A5`, `V0`–`V2`). |
| `v1` | `1.0.0` | Registro modular (`registry.py`), foco en el relé de alerta en noches húmedas y puente de energía/latencia para `DLinear int8` en ESP32-S3. | Cierra la brecha de la Ficha T1/T2: un fenómeno central defendible ante el Shark Épsilon con verificación ×2. |
| `v1.2` | `1.2.0` | Control adaptativo FPIC (`T(k)`) sobre el mapa diario de Poincaré y variante **FPIC-A (`T*(k)` con EMA `α = 0.25`, escenario S6)** + paridad MATLAB R2026b (`MS26_E16_07_control_fpic.m`). | Profundización Sección 8 (Ficha T3): cierra S6 pasando de `6/7` a **`7/7`** en robustez ±20 % (`1 → 0` cortes BMS), verificación `h` vs `h/2` en KiBaM 2×2 y robustez ante ruido (±30 mV) y retardo (1 día). |
| `v2` | `2.0.0` | Validación en campo de condensación extrema ($\text{RH} > 97\%$) con nodo piloto en campus UNIMAG y ajuste térmico de KiBaM. | Prueba pendiente #3 de la Ficha T2: eleva el sistema a **TRL 5** (validación en entorno relevante). |
| `v3` | `3.0.0` | Sombra digital en línea conectada al nodo real cada hora (PM2.5, RH y voltaje de celda) con reentrenamiento/alerta adaptativa. | Meta **TRL 6** (Gemelo Digital Nivel 2) para el equipo de monitoreo del campus. |
