# Reporte Técnico — Modelo Semilla V0 y Atlas de Simulación Dinámica (`MS26_S16`)

> **Título Oficial:** *Sistema de Inteligencia Artificial Embebida para la Predicción Temprana de $\text{PM}_{2.5}$ en Nodos Sensores Autónomos*  
> **Objetivo General:** *Implementar un modelo de inteligencia artificial en un nodo sensor embebido para la predicción temprana de $\text{PM}_{2.5}$, sujeto a recursos restringidos de energía y memoria.*  
> **Autor:** Luis Mateo Nieto Vargas (`MS26_S16` · Tríada T5 / Bina B8) · `M&S 2026-II` · Universidad del Magdalena

> [!NOTE]
> Todos los datos ambientales y parámetros nominales de batería/microambiente utilizados en esta fase V0 son **`[SINTÉTICO]`** y **`[SUPUESTO]`**, orientados a verificación estructural en MATLAB/Simulink previo a la fase de campo y HIL con ESP32-S3.

---

## 1. A0 — Identidad del Modelo Semilla V0

| Elemento | Descripción |
| :--- | :--- |
| **Pregunta Faro** | *¿Cómo acoplar la deriva higroscópica ($\text{RH} \ge 85\%$), la dinámica energética KiBaM y la telemetría por eventos en un nodo autónomo $\text{PM}_{2.5}$ para evitar colapsos energéticos y falsas alarmas?* |
| **Estados continuos** | $C(t)$ ($\mu\text{g/m}^3$, Nazaroff 2004); $q_1(t), q_2(t)$ ($\text{Ah}$, KiBaM disponible y retenido). |
| **Estados discretos / híbridos** | $\ell(t) \in \{0, 1\}$ (latch BMS con histéresis $V_{\text{LOW}}=3.30\text{ V}$, $V_{\text{HIGH}}=3.65\text{ V}$); $\text{alerta}(t) \in \{0, 1\}$ (relé LoRaWAN en $\theta_{\text{alerta}} = 35\ \mu\text{g/m}^3$, banda $3\ \mu\text{g/m}^3$). |
| **Mapa discreto codim-1/2** | $(E_n, v_n)$: energía disponible por ciclo y varianza predictiva con realimentación saturante $d_n(E_n, v_n)$. |
| **Modelo Simulink** | [MS26_S16_Nodo_PM25_Semilla.slx](file:///home/tensei/ms_maestria/modelo_semilla_MS26_S16/simulink/MS26_S16_Nodo_PM25_Semilla.slx) — [Diagrama A0](file:///home/tensei/ms_maestria/modelo_semilla_MS26_S16/figuras/A0_diagrama_simulink.png) |

---

## 2. Resultados Simbólicos y Analíticos (`MS26_S16_01`)

1. **Microambiente (Nazaroff, 2004):** Equilibrio $C^* = \frac{s + P a C_{\text{out}}}{a + k_d}$ con valor propio $\lambda_C = -(a + k_d) < 0$ (exponencialmente estable).
2. **Sensibilidad $\kappa$-Köhler (Crilley et al., 2018):** Para $\rho_w = 1.0$, $\rho_p = 1.65$, $\kappa = 0.38$ `[SUPUESTO]`:
   - $\text{RH} = 50\% \rightarrow g = 1.2303,\ \partial g/\partial a_w = 0.9212$
   - $\text{RH} = 85\% \rightarrow g = 2.3051,\ \partial g/\partial a_w = 10.2357$
   - $\text{RH} = 97\% \rightarrow g = 8.4465,\ \partial g/\partial a_w = 255.8923$
3. **Batería KiBaM:** Valores propios de la matriz interna: $\lambda_1 = 0$ (conservación de $q_1+q_2$ sin corriente neta) y $\lambda_2 = -\frac{k}{c(1-c)} < 0$ (relajación entre pozos).
4. **Mapa $(E_n, v_n)$:** Umbrales analíticos de transición en cosecha solar: $H_{\min} = T_c p_0 = 0.0500\text{ Wh/ciclo}$ (inanición energética) y $H_{\text{sat}} = 0.1332\text{ Wh/ciclo}$ (colisión con el borde $E_{\max} = 3.5\text{ Wh}$).

---

## 3. Verificación Cruzada Simulink vs. `ode45` y Pruebas de Artefacto Numérico

| Verificación | Métrica / Comparación | Resultado |
| :--- | :--- | :--- |
| **Simulink vs. `ode45` (E2)** | `RMSE(C)` / `MAE(C)` | `7.0720e-05` / `4.0506e-05` $\mu\text{g/m}^3$ |
| **Simulink vs. `ode45` (E2)** | `RMSE(V_bat)` / `MAE(V_bat)` | `1.1034e-02` / `3.0625e-03` $\text{V}$ |
| **Simulink vs. `ode45` (E2)** | `RMSE(y_opt)` (salto $\text{RH}=85\%$) | `2.0285e-01` $\mu\text{g/m}^3$ |
| **Artefacto A1 ($2\times$ transitorio)** | `N=1200` vs `N=2400` pasos | `max |Δv*| = 5.4974e-04` |
| **Artefacto A2 ($\Delta t / 2$)** | `dt = 0.02 h` vs `dt = 0.01 h` | `max |ΔV_min| = 4.7269e-04 V` |

- **Escenarios Simulink 7 días (`A5`):**
  - `E1` (Seco estable): $V_{\min}=3.815\text{ V}$, $100.0\%$ activo, $0.0\%$ alertas.
  - `E2` (Húmedo costero nocturno): $V_{\min}=3.774\text{ V}$, $100.0\%$ activo, $8.2\%$ alertas disparadas por $\text{RH}>85\%$.
  - `E3` (Nublado severo + recuperación): $V_{\min}=3.407\text{ V}$, $65.4\%$ activo (corte BMS inicial hasta superar $V_{\text{HIGH}}=3.65\text{ V}$), $28.3\%$ alertas.

---

## 4. Puente Hardware-in-the-Loop (ESP32-S3)

A partir de las latencias reales medidas en `modeling_temperature/results/tables/esp32_hil_comparison.csv` (con $V_{\text{mcu}}=3.3\text{ V}$, $I_{\text{mcu}}=45\text{ mA}$ y $E_{\text{tx}}=49.50\text{ mJ}$ `[SUPUESTO]` para un paquete LoRaWAN de $150\text{ ms}$ a $100\text{ mA}$):

| Modelo (`int8` en ESP32-S3) | MAE HIL ($\mu\text{g/m}^3$) | Latencia ($\mu\text{s}$) | $E_{\text{inf}}$ ($\mu\text{J}$) | Razón $E_{\text{tx}} / E_{\text{inf}}$ |
| :--- | :---: | :---: | :---: | :---: |
| **DLinear** | `0.4520` | `43.08` | `6.40` | **`7,738x`** |
| **MLP** | `0.4292` | `135.86` | `20.18` | **`2,454x`** |
| **TinyGRU** | `0.4634` | `884.12` | `131.29` | **`377x`** |
| **TinyLSTM** | `0.5142` | `1050.91` | `156.06` | **`317x`** |

Esto confirma cuantitativamente que la inferencia TinyML embebida cuesta entre **317 y 7,738 veces menos energía** que una sola transmisión LoRaWAN ($E_{\text{inf}} \ll E_{\text{tx}}$), justificando el filtrado/predicción local por eventos.

---

## 5. A6 — Decisión Práctica que Apoya el Modelo

1. **Ajuste del umbral de alerta $\theta_{\text{alerta}}$ y compensación de humedad:** En noches costeras ($\text{RH}_{\max} \ge 85\%$), fijar $\theta_{\text{alerta}} < 35\ \mu\text{g/m}^3$ sin compensación higroscópica provoca *chattering* diario en LoRaWAN y colisión con $V_{\text{LOW}} = 3.30\text{ V}$ cuando $\theta_{\text{alerta}} \le 24\ \mu\text{g/m}^3$ (`A2`, `A4`).
2. **Dimensionamiento de cosecha solar:** Para operar fuera de inanición energética ($H > H_{\min} = 0.05\text{ Wh/ciclo}$) y sin saturar permanentemente la batería ($H < H_{\text{sat}} = 0.1332\text{ Wh/ciclo}$), el modelo delimita la banda operativa donde el control adaptativo $d_n$ reduce la varianza predictiva de $11.0\ \mu\text{g}^2/\text{m}^6$ a $5.6\ \mu\text{g}^2/\text{m}^6$ (`A1`, `A3`).

## 6. A7 — Frontera de Validez (Dónde Deja de Valer)

1. **Delicuescencia extrema ($\text{RH} \to 100\%$):** El factor $\kappa$-Köhler diverge como $(1 - a_w)^{-1}$ y se trunca artificialmente en $a_w = 0.97$; bajo neblina o condensación directa en la cámara óptica del sensor, la relación algebraica deja de ser válida.
2. **Modelo térmico de batería y envejecimiento:** KiBaM V0 asume $Q_{\max} = 3.5\text{ Ah}$ constante y curva OCV lineal en $\text{SoC}$, ignorando caída de capacidad a alta temperatura o degradación por ciclos profundos.
3. **Datos sintéticos vs. campo real:** Hasta calibrar con la estación de referencia y el nodo ESP32-S3 físico en Santa Marta, los parámetros nominales (`[SUPUESTO]`) solo validan la estructura dinámica y las regiones cualitativas de bifurcación.
