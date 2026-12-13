---
tipo: nota
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Q5 — Decisión práctica que apoya el modelo y límites de validez"
anio: 2026
tags: [ms-2026-II, cuaderno, limites, decisiones]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Respuesta 5)"
estado_verificacion: verificado
---

# Q5 — Decisión Práctica y Límites de Validez

Decisiones operativas que habilita el modelo y fronteras explícitas donde los autores reportan que deja de ser válido.

## Ideas clave
- **Decisiones que apoya:**
  1. Pronóstico anticipado ($1\text{–}3\ \text{h}$) para alertas tempranas en salud pública antes de la exposición.
  2. Telemetría por eventos en LoRaWAN (radio en *deep sleep*, reducción $>85\%\text{–}90\%$ de paquetes, operación *energy-neutral* con panel solar $5\ \text{W}$).
  3. Selección objetiva de arquitecturas embebidas (MLP, 1D-CNN, Tiny-GRU, Random Forest) balanceando exactitud y recursos.
- **Límites de validez reportados:**
  - No extrapolación geográfica sin reentrenamiento/recalibración.
  - Colapso de calibraciones lineales bajo $\text{RH} > 70\%\text{–}85\%$ por crecimiento higroscópico.
  - Saturación óptica por encima de $100\ \mu\text{g/m}^3$.
  - No sustituye instrumentación gravimétrica regulatoria oficial.
  - Deriva temporal por ensuciamiento óptico y envejecimiento del láser/fotodiodo tras meses de operación.
  - Inviabilidad de Transformers o redes FP32 en $\text{SRAM} \le 512\ \text{KB}$.
  - Omisión de cargas basales en LODCO original y de difusión sólida/envejecimiento térmico en KiBaM estándar.

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Control Estocástico de Colas Energéticas LODCO (Mao 2016)]]
- [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Q4 — Verificación, Validación y Métricas]]
- [[Checkpoint — Verificación en Fuentes Originales]]
