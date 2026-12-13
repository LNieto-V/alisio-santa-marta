---
tipo: sintesis
categoria: "PM2.5 · Síntesis del Proyecto"
titulo_real: "Pregunta Faro — Compromiso exactitud-recursos en nodos autónomos de PM2.5"
anio: 2026
tags: [ms-2026-II, pm, pregunta-faro]
curso: "Modelado y Simulación 2026-II"
fuente: "Notebook MS26_D01 + Análisis Qwen"
estado_verificacion: verificado
---

# Pregunta Faro — Compromiso Exactitud-Recursos

Eje rector de la investigación en Modelado y Simulación 2026-II para articular la física del aerosol, el cómputo embebido y la autonomía energética.

## Ideas clave
- **Formulación (Notebook / Deep Research):** *«¿Cómo resolver el compromiso entre exactitud predictiva y consumo de recursos (memoria y energía) al desplegar un modelo de predicción temprana de $\text{PM}_{2.5}$ en un nodo sensor autónomo?»*
- **Formulación como sistema dinámico acoplado (Qwen `[SUPUESTO]`):** *«¿Cómo modelar como un único sistema dinámico acoplado el compromiso exactitud–recursos (energía, SRAM/Flash) de un nodo sensor autónomo solar de predicción temprana de $\text{PM}_{2.5}$, para elegir entre el Modelo A (híbrido físico-estocástico) y el Modelo B (TinyML cuantizado + LODCO)?»*
- **Nota estructural:** SRAM y Flash actúan como restricciones algebraicas de admisibilidad; el compromiso dinámico real acopla **energía $\leftrightarrow$ exactitud**.

## Conexiones
- [[MOC — PM2.5 y Síntesis del Proyecto]]
- [[MOC — Modelado y Simulación 2026-II]]
- [[Propuesta de I+D+i — Predicción Temprana de PM2.5]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Preguntas Abiertas de la Literatura]]
- [[Evidencia Faltante para Elegir Modelo]]
