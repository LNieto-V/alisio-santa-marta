---
tipo: checkpoint
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Checkpoint — Verificación directa de dos afirmaciones en fuentes originales"
anio: 2026
tags: [ms-2026-II, cuaderno, checkpoint, verificar]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Checkpoint)"
estado_verificacion: VERIFICAR
---

# Checkpoint — Verificación en Fuentes Originales

Registro de dos afirmaciones clave del cuaderno `MS26_D01_Cerebro` marcadas para contraste directo en los documentos originales por el investigador.

> [!IMPORTANT]
> Estado: **Pendiente de verificación humana** sobre los PDFs originales locales (`Entrega_3_Propuesta_Investigacion.pdf` y `Wardana 2023`).

## Ideas clave
1. **Sobreestimación higroscópica ($\text{RH} > 70\%$):**
   - *Afirmación:* En zonas costeras con $\text{RH} > 70\%$, las partículas absorben agua, incrementan la dispersión óptica y sobrestiman $\text{PM}_{2.5}$ hasta en un $40\%$.
   - *Localización reportada:* `Entrega_3_Propuesta_Investigacion.pdf`, Sección 2 (*Resumen*, pág. 2) y Sección 3.a (*Descripción del problema*, pág. 3). `[VERIFICAR en PDF original]`
2. **Desempeño de 1D-CNN causal INT8 en Cortex-M4F:**
   - *Afirmación:* 1D-CNN cuantizada a $\text{INT8}$ en ARM Cortex-M4F (TFLite Micro) logra $94.2\%$ de exactitud, latencia de $18.4\ \text{ms}$, $28.6\ \text{KB}$ de SRAM y $42.1\ \text{KB}$ de Flash sobre ventanas de $64$ muestras.
   - *Localización reportada:* `Entrega_3_Propuesta_Investigacion.pdf`, Sección 5.1 (*Estado del arte*, pág. 5), citando a Wardana et al. (2023). `[VERIFICAR contraste directo con Wardana 2023, dado que la nota de Wardana en la bóveda indica que el contenido extraído previo no correspondía al texto completo]`

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Modelo TinyML y Tiny-GRU Cuantizado INT8]]
- [[Wardana 2023 — Nodo de Referencia (hardware)]]
- [[Propuesta de I+D+i — Predicción Temprana de PM2.5]]
