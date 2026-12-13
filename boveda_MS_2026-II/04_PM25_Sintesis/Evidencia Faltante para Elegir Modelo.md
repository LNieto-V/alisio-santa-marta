---
tipo: sintesis
categoria: "PM2.5 · Síntesis del Proyecto"
titulo_real: "Evidencia empírica faltante para elegir entre Modelo A y Modelo B"
anio: 2026
tags: [ms-2026-II, pm, evidencia, pareto]
curso: "Modelado y Simulación 2026-II"
fuente: "Informe Gemini Deep Research (Cierre) + Qwen §5 + Notebook"
estado_verificacion: verificado
---

# Evidencia Faltante para Elegir Modelo

Cuatro piezas de evidencia experimental y analítica necesarias para decidir con rigor entre el [[Modelo Fuerte A vs Modelo Fuerte B]] (y entre Tiny-GRU $\text{INT8}$ vs. Random Forest en Flash ROM).

## Ideas clave
1. **Frontera de Pareto en hardware real** (Cortex-M / RP2040 / ESP32-S3) sobre 3 ejes simultáneos: $\text{FNR}$ en eventos insalubres, energía total por ciclo (aspirador + MCU + radio) y huella pico SRAM/Flash $\to$ *prueba de geometría BCB (Lente 3)*.
2. **Dataset multitemporada ($\ge 6\text{–}12$ meses) colocalizado** con referencia BAM o TEOM-FDMS cubriendo $\text{RH} > 85\%$, $\text{PM}_{2.5} > 100\ \mu\text{g/m}^3$ e irradiancia solar real $\to$ *$\kappa(t)$ y Prueba A (Lentes 1–2)*.
3. **Validación de batería Li-Ion bajo pulsos acoplados reales** contrastando la cola lineal de LODCO frente al KiBaM extendido en días nublados $\to$ *Prueba B + grazing (Lentes 1 y 3)*.
4. **Estrés de conmutación e histéresis ante rampas rápidas** para medir latencia de alerta y *chattering*, además de *power profiling* comparativo entre Tiny-GRU $\text{INT8}$ (tablas LUT $\sigma/\tanh$) y Random Forest en ROM.

## Conexiones
- [[MOC — PM2.5 y Síntesis del Proyecto]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Pregunta Faro — Compromiso Exactitud-Recursos]]
- [[Preguntas Abiertas de la Literatura]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Q4 — Verificación, Validación y Métricas]]
