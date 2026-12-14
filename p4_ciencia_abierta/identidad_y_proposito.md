# Identidad, Empatía, Biomimesis y Verificación de Marca — Alisio by VeltSystem (`MS26_E16`)

> **Respaldo institucional:** `un paquete M&S 2026-II · PROTOPIA`  
> **Autor:** Luis Mateo Nieto Vargas (`E16`) · Maestría en Ingeniería, Universidad del Magdalena.

---

## 1. Tarjeta de Identidad y Propósito (≤ 35 palabras)

> **Para** el equipo de monitoreo del campus **que decide** la regla de envío del ESP32-S3, **Alisio** estima autonomía y falsas alertas en noches húmedas **frente a** KiBaM/κ-Köhler clásicos, **verificado con** datos SISAIRE.

- **Conteo:** 34 palabras (cumple el límite ≤ 35 palabras).
- **Usuario que decide:** Equipo de monitoreo de calidad del aire del campus UNIMAG.
- **Decisión:** Regla de envío LoRaWAN ($\theta_{\text{al}}$ e histéresis) programada en el ESP32-S3.
- **Marca madre:** **Alisio** *by VeltSystem* (nombre del viento alisio que barre el Caribe colombiano).
- **Modelo subyacente (P1):** **Brisa** (`brisa-v0` v0.1.0, `brisa-v1` v1.0.0).

---

## 2. Mapa de Empatía del Decisor (Equipo de Monitoreo UNIMAG)

| Dimensión | Hallazgo operativo para el tablero | Estado de validación |
|---|---|---|
| **Piensa y siente** | Temor a que los nodos se apaguen en semanas nubladas o disparen alertas falsas en madrugadas de niebla costera (> 85 % RH). | `[supuesto]` por validar en entrevista con operador real UNIMAG |
| **Ve** | Series horarias ruidosas de sensores ópticos de bajo costo y cortes abruptos de telemetría LoRaWAN sin explicación energética previa. | Verificado en datos SISAIRE (`UNIMAG` 05–12 jun 2024) |
| **Dice y hace** | Ajusta umbrales a ojo o desactiva alertas nocturnas para ahorrar batería, arriesgando perder episodios reales de quema o polvo. | `[supuesto]` por confirmar con protocolo operativo del campus |
| **Dolores** | Falsas alarmas en noches húmedas (15.5 % de la semana húmeda en v0 sin filtro) y falta de trazabilidad de cuántos episodios reales se pierden al subir $\theta_{\text{al}}$. | Cuantificado en `p3_dashboard/data/metricas.json` |
| **Ganancias** | Elegir un umbral $\theta_{\text{al}}$ con respaldo cuantitativo (autonomía + episodios perdidos = 0) antes de flashear el firmware ESP32-S3. | Cubierto por Alisio (`brisa-v1` + M5/M7) |

---

## 3. Espiral de Biomimesis: Torpor de los colibríes (`P-TP-03`)

- **Pista biológica:** *Torpor nocturno de los colibríes* ante balance energético crítico (regulación reversible de tasa metabólica para sobrevivir la noche sin agotar reservas).
- **Tres formulaciones de función:**
  1. *¿Cómo hace la naturaleza para suspender funciones costosas durante periodos de baja cosecha energética y reactivarlas sin daño?*
  2. *¿Cómo hace la naturaleza para distinguir una señal real de peligro de un estímulo ambiental espurio antes de gastar reserva metabólica?*
  3. *¿Cómo hace la naturaleza para proteger el núcleo vital con umbrales asimétricos de entrada y salida (histéresis) frente a fluctuaciones rápidas?*
- **Estrategias abstraídas:**
  - **Al modelo (`Brisa`):** Dualidad `activo / deep-sleep` controlada por relé BMS con histéresis ($3.30\text{ V} / 3.65\text{ V}$) y filtro de bajo costo energético ($6.40\,\mu\text{J}$) antes de activar el radio LoRaWAN ($49.5\text{ mJ}$, $7\,738\times$ más caro).
  - **Al dashboard (`Alisio`):** Indicadores explícitos de estado energético, falsas alarmas evitadas y episodios reales perdidos por regla de envío.
  - **Al roadmap (`TRL`):** Validación gradual desde laboratorio (TRL 4) hasta entorno relevante con condensación extrema $> 97\%$ RH (TRL 5) y gemelo digital horario (TRL 6).
- **Dónde se rompe la analogía:** El colibrí reduce su temperatura corporal y metabolismo de forma continua y bioquímica; el ESP32-S3 conmuta de manera discreta por voltaje BMS y no sufre daño metabólico irreversible si permanece dentro del rango seguro de la celda Li-ion, aunque sí pierde cobertura temporal de muestreo.
- **Fuente biológica:** `[verificar]` Revisar ficha de AskNature / literatura fisiológica de torpor en colibríes (no incluida aún en `p3_dashboard/literatura/referencias_MS26_E16.bib`).

---

## 4. Protocolo de Verificación de Disponibilidad y Choques de Marca (`P-TP-05`)

> **Nota de integridad:** Este protocolo documenta las consultas exactas que debe ejecutar el autor antes de registro oficial; **no** afirma disponibilidad jurídica ni de mercado.

| Candidato | GitHub / PyPI / npm | Zenodo / Google Scholar | SIC (Colombia) / WIPO Global Brand | Choque semántico / Riesgo |
|---|---|---|---|---|
| **Alisio** | `"Alisio" air quality OR IoT OR LoRaWAN` | `"Alisio" AND ("PM2.5" OR "LoRaWAN")` | SIC clases 9 (sensores/software) y 42 (monitoreo); WIPO Madrid `"ALISIO"` | En español refiere a los vientos alisios del Caribe (positivo). Sin chistes involuntarios en ES/EN/PT. |
| **Brisa** | `"Brisa" tinyml OR "PM2.5" OR esp32` | `"Brisa" AND ("hygroscopic" OR "PM2.5")` | SIC / WIPO clases 9 y 42 `"BRISA"` | Uso común en ES/PT ("breeze"); alto riesgo de colisión genérica como marca independiente, adecuado como nombre interno de modelo bajo **Alisio**. |
| **VeltSystem** | `"VeltSystem"` | `"VeltSystem"` | SIC / WIPO `"VELTSYSTEM"` clase 42 | Término distintivo compuesto; verificar homónimos fonéticos (`Veltsystem`, `WeltSystem`). |
