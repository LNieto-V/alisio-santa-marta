# Anexos Personales Diligenciados de las Guías (`E16 · Luis Mateo Nieto Vargas`)

---

## 1. Guía W2-3 · Taller P3 «Dashboard con Roadmap TRL» (Página 57)

### Mi plan de incrementos
- **Nombre del Dashboard:** `Alisio · Laboratorio de Brisa (E16)` (`https://lnieto-v.github.io/alisio-santa-marta/`)
- **Decisión (verbo + objeto):** Definir la regla de envío LoRaWAN ($\theta_{\text{al}}$ e histéresis) del ESP32-S3 que maximiza autonomía sin perder episodios reales de $\text{PM}_{2.5}$.
- **Versiones:**
  - `v0`: `brisa-v0` (`0.1.0`) — planta física acoplada con alerta sobre lectura óptica cruda $y_{\text{opt}}$.
  - `v1`: `brisa-v1` (`1.0.0`) — compuerta higroscópica $\hat{C} = y_{\text{opt}}/g(\text{RH})$ en ESP32-S3 (`6.40 µJ`) + predictor `Ridge-ARX (t+1h)`.
  - `lit-`: `lit-Petters2007` ($\kappa$-Köhler continuo) y `lit-Manwell1993` (batería KiBaM pura sin BMS/LoRaWAN).
- **Métricas:**
  - `error`: RK4 vs equilibrio analítico $C^*$ (`0.0`, umbral `< 1e-3`); paridad MATLAB R2026b `ode45` vs Python RK4 (`MAE V_bat = 1.47e-5 V`); sesgo $\text{RH} \ge 85\%$ (`24.83 µg/m³` en `v0` vs `0.0 µg/m³` en `v1`).
  - `tiempo`: mediana `t50 = 46.38 ms` por simulación semanal (Python) y `40.62 µs` por inferencia `DLinear int8` en ESP32-S3.
  - `robustez`: `R = 1.0` (`19/19` casos: paso $h$ vs $h/2$ con $\Delta V = 0.000951\text{ V}$, 3 `SoC0`, $\pm 20\%$ $\kappa/I_{\max}$ y barrido ida/vuelta simétrico).
  - `utilidad`: `26` falsas alertas evitadas en semana húmeda UNIMAG (`V_min` sube de `3.7779 V` a `3.8400 V`); `192` falsas alertas evitadas en UNIMAG (`2 804` h) y `230` en TAYRONA (`2 875` h) con `0` episodios reales perdidos.
- **Hito 1 (TRL 6 · fecha `2026-12-22`):** Sombra digital (Gemelo Digital Nivel 2) alimentada cada hora con $\text{PM}_{2.5}$, RH y voltaje del nodo real en UNIMAG, operando sin intervención manual.
- **Hito 2 (TRL 7 · fecha `2027-01-30`):** Piloto operativo multi-nodo en colegios y campus de Santa Marta con semáforo comunitario activo.
- **Release al cerrar el taller:** `v1.1.0-rc`
- **Tres cambios para la entrega v1:**
  1. Reevaluación numérica independiente por versión + paridad `MATLAB R2026b` (`MS26_E16_06_brisa_v1_validacion.m`).
  2. Curva de error calculado ($y_{\text{opt}} - \text{PM}_{2.5\text{ real}}$) y marcador del pico máximo con `% RH` (sugerencia de la bina `E02` Camilo Ardila).
  3. Conversión a App instalable (PWA) con navegación móvil y despliegue continuo en GitHub Pages.

### 10.1 Demo cruzada en bina (`E16 + E02` Camilo Ardila)
| Criterio | ¿Lo logra la bina sin ayuda? | Evidencia en el tablero |
|---|---|---|
| **P3.1** Identidad y decisión en cabecera | Sí | En `/` (`Hoy`): semáforo y propósito visible sin jerga. |
| **P3.2** Cambia de versión y explica la diferencia | Sí | En `/laboratorio/`: selector `A vs B` y botones rápidos (`brisa-v0 vs brisa-v1`). |
| **P3.3** Encuentra cita completa y curva superpuesta | Sí | Tabla de literatura verificada + curvas `A` vs `B` superpuestas en `/laboratorio/`. |
| **P3.4** Lee las 4 métricas y su semáforo | Sí | En `/metricas/`: tarjetas de error, tiempo, robustez, utilidad y badge ámbar «por calcular» en `degradacion_bateria_termica = null`. |
| **P3.5** Dice el TRL, evidencia y siguiente hito | Sí | En `/roadmap/` y `/campo-trl5/`: TRL 5 con 5 evidencias reales + metas TRL 6 y TRL 7. |

---

## 2. Guía W3-2 · Taller Paquete Técnico-científico v1 (Página 48)

- **Nombre del Paquete:** `Alisio` *(by VeltSystem)* — **P1:** `Brisa` (`v0.1.0` / `v1.0.0`) — **P3:** `Alisio · Laboratorio de Brisa (E16)` (`v1.1.0-rc`)
- **Significado (ES):** Nombre propio del viento **alisio** del Caribe colombiano (evoca brisa costera constante y lectura limpia del aire sin neblina).
- **Meaning (EN):** Caribbean trade wind (*Alisio*), paired with **Brisa** (*breeze*) for the embedded physical model.
- **Propósito (34 palabras):** *Para el equipo de monitoreo del campus que decide la regla de envío del ESP32-S3, Alisio estima autonomía y falsas alertas en noches húmedas frente a KiBaM/κ-Köhler clásicos, verificado con datos SISAIRE.*
- **Promesa medible:** Evitar el 100 % de las falsas alertas por humedad nocturna ($\text{RH} \ge 85\,\%$) en la ventana UNIMAG/TAYRONA sin perder episodios reales ($\text{PM}_{2.5} \ge 35\ \mu\text{g/m}^3$), con costo computacional de `6.40 µJ` por inferencia en ESP32-S3.
- **TRL declarado:** `TRL 5` (ensayo calibrado `RH > 97 %` marcado como `"simulado": true`; meta `TRL 6` el `2026-12-22`).
- **Colores de marca:** Arena costera (`#F6F2EA` / `#FFFDF9`), Azul bahía profundo (`#0F2933`), Turquesa Caribe (`#146C78`), Ámbar solar (`#B97D1E`) y Terracota alerta (`#C24D2C`).
- **Logo (idea):** Silueta circular minimalista de ola/viento alisio sobre bahía costera en turquesa y arena ([logo-alisio.webp](file:///home/tensei/ms_maestria/alisio-web/public/logo-alisio.webp) y [logo_alisio.svg](file:///home/tensei/ms_maestria/design-system/logo_alisio.svg)).

---

## 3. Guía W3-2 · Feria Shark Tank PROTOPIA (Página 36)

- **Turno:** Turno 12 · Tanque B (`10:06–10:16`, sábado 19 de diciembre de 2026) · Tríada `T6` (`E09`, `E16`, `E10`).
- **Mi pedido:** **`60 HMP por el 30 % de mi Roadmap`**, **TRL declarado:** `TRL 5` (ensayo calibrado `RH > 97 %`), **Condición de due diligence (22 dic):** demostrar ingesta horaria continua del nodo físico en UNIMAG alimentando la Sombra Digital (TRL 6) y verificar reproducibilidad del tag `v1.1.0`.

### Guiones de Vocería (30 segundos en voz alta)

#### 1. Vocero Demonio · Turno 2 (`E08 · Laudys Gutiérrez` — Intrusiones de polvo sahariano y $\text{PM}_{10}$ en Santa Marta)
> *«Como demonio, reconocemos que el problema de intrusiones saharianas en Santa Marta tiene alto impacto ambiental, pero señalamos dos riesgos críticos que deben cerrarse antes del due diligence: primero, ¿cómo distinguen un evento real de polvo sahariano de un pico higroscópico costero si la humedad supera el 85 % — [completar tras ver su Paquete v1: verificar si modelan g(RH) o solo umbral directo]?; segundo, si la regla de alerta usa histéresis, ¿mostraron la verificación ×2 analítica vs numérica y el barrido ida y vuelta para probar que las transiciones no dependen del paso de integración?»*

#### 2. Vocero Ángel · Turno 14 (`E14 · Juan Fawcett` — Contratos arquitectónicos y degradación del código por agentes IA)
> *«Como ángel, destacamos que el proyecto de Juan ataca un dolor real y medible de la ingeniería de software actual: evitar que los agentes de programación rompan la arquitectura al iterar rápido. Su mayor fortaleza respaldada es [completar tras ver su Paquete v1: citar su métrica de degradación o contrato arquitectónico verificado]. Vemos una oportunidad clara de escalamiento hacia TRL 6–7 integrando su verificador de contratos directamente como compuerta en pipelines CI/CD como GitHub Actions, justo antes de fusionar código generado por IA.»*
