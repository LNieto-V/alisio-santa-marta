# Reporte Técnico-Científico V1 — Alisio by VeltSystem (`MS26_E16`)

> **Paquete:** `Alisio by VeltSystem` (modelo físico **Brisa `v1.2.0`**)  
> **Autor:** Luis Mateo Nieto Vargas (`E16`) · Maestría en Ingeniería, Universidad del Magdalena  
> **Decisor:** Equipo de monitoreo de calidad del aire del campus — regla de envío del `ESP32-S3`  
> **Estado de madurez:** **TRL 4 verificado** · **Meta TRL 5** (ensayo simulado calibrado en condensación extrema, pendiente de campo real)

---

## 1. Pregunta Faro y evolución del modelo (`v0 → v1 → v1.2`)

- **Pregunta Faro (W1–W2):** *«¿Cómo cambia la autonomía de la batería de un nodo de $\text{PM}_{2.5}$ en Santa Marta al variar el umbral de transmisión por evento en noches húmedas ($> 85\,\%$), a partir de qué umbral el nodo entra en apagado o emite falsas alertas, para que el equipo de monitoreo del campus decida qué regla de envío programar en el ESP32-S3?»*
- **Pregunta Faro de control (`v1.2`, W3):** *Mantener la carga de la batería solar por encima del corte del BMS ($3.30\text{ V}$, zona objetivo $\text{SoC}^* = 65\,\%$) moviendo el periodo de envío LoRaWAN $T(k)$ con control FPIC ($T^* = 45.67\text{ min}$, $N = 3$) y la compuerta higroscópica en el chip ($6.40\ \mu\text{J}$/inferencia), para que el equipo de monitoreo del campus programe una regla segura en el ESP32-S3 sin perder episodios reales de $\text{PM}_{2.5}$.*

| Versión | Qué incorpora | Evidencia principal |
|---|---|---|
| `brisa-v0` (`0.1.0`) | Planta híbrida: cámara Nazaroff + $\kappa$-Köhler por tramos ($85\,\%$) + KiBaM ($q_1, q_2$) + relés BMS ($3.30/3.65\text{ V}$) y LoRaWAN ($35/32\ \mu\text{g/m}^3$) sin filtro. | `192` falsas alertas en `UNIMAG` (`2 804 h`), `230` en `TAYRONA` (`2 875 h`). |
| `brisa-v1` (`1.0.0`) | Compuerta higroscópica en el borde (`DLinear int8`, `6.40 µJ` en `ESP32-S3`, `7 738×` más barata que LoRaWAN `49.5 mJ`). | `0` falsas alertas y `0` episodios reales perdidos; paridad MATLAB R2026b (`MAE_V = 1.47e-5 V`, lámina [V3](file:///home/tensei/ms_maestria/p2_atlas/laminas/V3_verificacion_brisa_v1_matlab_vs_python.png)). |
| `brisa-v1.2` (`1.2.0`) | Periodo de envío adaptativo LoRaWAN $T(k)$ mediante **FPIC** (Angulo y Taborda, 2017) sobre el mapa diario de Poincaré $q(k+1) = P(q(k), T(k))$. | `0` cortes BMS en 30 días nublados (vs `5` en base fijo `15 min`), lámina [C1](file:///home/tensei/ms_maestria/p2_atlas/laminas/C1_control_fpic_vs_base.png). |

---

## 2. Análisis paramétrico, control FPIC y verificación ×2

1. **Punto fijo de operación (`p1_modelo/control_fpic.py`):** bajo escenario de nubosidad costera (`30 %` de la cosecha solar media real de UNIMAG = `0.555 Ah/día`), el balance de carga neutro en $\text{SoC}^* = 65\,\%$ ($q^* = 2.275\text{ Ah}$) se sostiene con $T^* = 45.67\text{ min}$.
2. **Ley FPIC:**
   $$T(k) = \frac{\hat{T}(q(k)) + N \cdot T^*}{N + 1}, \quad N = 3 > \max|\lambda| - 1 = 0.60$$
3. **Verificación ×2:**
   - **Analítica vs. numérica (diferencias finitas 1D):** para $N = 3$, $\lambda_{\text{analítico}} = 0.3485$ y $|\Delta \lambda|_{\max} \le 4.9\times 10^{-10}$ en todo el barrido $N \in [0, 10]$.
   - **Jacobiano KiBaM $2\times 2$ completo (RK4):** $\max|\text{eig}(J_{2\times 2})| = 0.3485 < 1$.
4. **Comparativa justa (30 días, $\text{SoC}_0 = 50\,\%$, nubosidad $-20\,\%$ en días 11–15) y robustez $\pm 20\,\%$:**

| Estrategia | Cortes BMS | $V_{\min}$ (V) | Variación $\sigma(T)$ (min) | Ritmo medio (min) | Envíos (30 d) | Robustez $\pm 20\,\%$ |
|---|---:|---:|---:|---:|---:|---:|
| Base fijo (`15 min`) | `5` | `3.090` | `0.00` | `15.0` | `1 344` | `0 / 7` |
| Clásico P (`N = 0`) | `0` | `3.600` | `33.72` | `71.1` | `814` | `7 / 7` |
| Histéresis (`20 / 90 min`) | `0` | `3.600` | `28.00` | `76.0` | `816` | `7 / 7` |
| **FPIC (`Brisa v1.2`, `N = 3`)** | **`0`** | **`3.600`** | **`8.26`** | **`54.1`** | **`817`** | **`6 / 7`** |

- **Límite honesto hallado:** FPIC supera `6/7` escenarios sin cortes BMS con variación `4×` menor que el control P; solo registra `1` corte en el caso extremo donde se combina `-20 %` de radiación solar durante los 30 días con la racha nublada adicional, porque la inducción hacia $T^*$ acota el periodo máximo efectivo a $(T_{\max} + N T^*)/(N + 1) = 64.25\text{ min}$.

---

## 3. Reflexión en los tres roles (3H · Cabeza, Corazón, Manos)

- **Cabeza (rigor y honestidad científica):** La hipótesis inicial de biestabilidad por realimentación solar no apareció (el barrido ida/vuelta es simétrico), pero emergió el problema real de la conmutación y descarga en semanas nubladas. En `v1.2.0` se formuló el mapa de Poincaré diario con verificación $\times 2$ (`1D` y `2×2`) y se corrigió la declaración de madurez a **TRL 4 verificado + meta TRL 5** para no sobrevender un ensayo simulado como prueba de campo.
- **Corazón (decisión, empatía y co-diseño):** Cada iteración respondió a un actor real: el equipo de monitoreo del campus (regla en el ESP32-S3), la bina `E02` (curva de error y pico con `% RH`), la tríada `T6` (`E09`, `E10`) y el público general (lenguaje cotidiano, app PWA instalable y [MANUAL_USUARIO.md](file:///home/tensei/ms_maestria/MANUAL_USUARIO.md)).
- **Manos (reproducibilidad y producto):** Código único en `p1_modelo/`, `20/20` pruebas automáticas en verde (`tests/test_p3_1`..`test_p3_8` + `build`), paridad MATLAB R2026b (`V3`), lámina `C1`, app web desplegada en GitHub Pages (`8` rutas) y portafolio `P4` listo para DOI en Zenodo.

---

## 4. Plan accionable de transferencia (`TRL 4 → TRL 5 → TRL 6`)

1. **Corto plazo (22 dic 2026 · Cierre W3-3):** Entregar Paquete `v1.2.0`, activar DOI en Zenodo y publicar post de divulgación ([Post_LinkedIn_Alisio_E16.md](file:///home/tensei/ms_maestria/p4_ciencia_abierta/divulgacion/Post_LinkedIn_Alisio_E16.md)).
2. **Meta TRL 5 (campo controlado):** Instalar el nodo físico `ESP32-S3` junto a estación de referencia en UNIMAG durante eventos nocturnos `RH > 97 %`, cargar el CSV real en `/campo-trl5/` y reemplazar el ensayo preliminar.
3. **Meta TRL 6 (gemelo continuo) y transferencia:** Alimentar la Sombra Digital (`alisio-unimag-01`) cada hora vía LoRaWAN y entregar la regla calibrada (`θ = 35/32 µg/m³` + FPIC `N = 3`) al equipo de monitoreo del campus; someter ponencia a **IEEE LATINCOM / ColCom**.
