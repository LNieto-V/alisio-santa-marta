---
tipo: nota
categoria: "PM2.5 · Síntesis del Proyecto"
titulo_real: "Qwen — análisis de sistemas dinámicos del nodo sensor"
anio: 2026
tags: [ms-2026-II, pm]
curso: "Modelado y Simulación 2026-II"
---

# Análisis del Sistema — Tres Lentes (Lineal · Suave · No Suave)

Análisis del nodo sensor autónomo de predicción temprana de PM2.5 con tres lentes dinámicas: lineal, no lineal suave y no suave, para elegir entre Modelo A (híbrido físico-estocástico) y Modelo B (TinyML cuantizado + LODCO).

## Ideas clave
- Microentorno urbano → sensor óptico de bajo costo → MCU clase RP2040 con predictor → radio; panel 12 V/20 W + Li-Ion 18650.
- Controlador de modos con histéresis y dwell-time; hardware de referencia: Wardana et al., 2023.
- Convención: supuestos propios marcados; nada de datos numéricos inventados; afirmaciones pendientes marcadas [VERIFICAR].

## Conexiones
- [[MOC — Modelado y Simulación 2026-II]]
- [[MOC — PM2.5 y Síntesis del Proyecto]]
- [[MOC — Tres Lentes del Sistema]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Lente No Lineal Suave — Ganancia Higroscópica y Tipping]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Suavizado con tanh — Qué se Pierde]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Modelado Dinámico del Compromiso Exactitud–Recursos en Nodos PM2.5]]
- [[Propuesta de I+D+i — Predicción Temprana de PM2.5]]
- [[LODCO — Inferencia Disparada por Dificultad de Instancia]]
- [[Puslecki 2026 — Instance Hardness como Criterio de Decisión en TinyML]]
