---
tipo: nota
categoria: "PM2.5 · Síntesis del Proyecto"
titulo_real: "Informe Gemini Deep Research (documento fuente del análisis)"
anio: 2026
tags: [ms-2026-II, pm]
curso: "Modelado y Simulación 2026-II"
---

# Modelado Dinámico del Compromiso Exactitud–Recursos en Nodos PM2.5

Síntesis de literatura que integra cuatro subdominios — física del microentorno, sensado óptico de bajo costo, subsistema energético y conmutación de modos — en un único sistema dinámico acoplado.

## Ideas clave
- La concentración de $\text{PM}_{2.5}$ se modela con ODEs de balance de masa ([[Balance de Masa de Partículas en Microentorno (Nazaroff)]]).
- Sensores ópticos de bajo costo: no linealidad $>100\ \mu\text{g/m}^3$ y artefacto higroscópico severo $>85\%$ HR $\to$ [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]] o [[Filtrado Espacial Dinámico de Kalman (Heffernan 2023)]].
- Energía y conmutación: [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]], [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]] y [[Control Estocástico de Colas Energéticas LODCO (Mao 2016)]].
- SRAM/Flash no es estado dinámico: es restricción algebraica que filtra modos admisibles; el compromiso real es energía $\leftrightarrow$ exactitud ([[Modelo TinyML y Tiny-GRU Cuantizado INT8]]).
- Compara dos arquitecturas dominantes en [[Modelo Fuerte A vs Modelo Fuerte B]] y define las brechas en [[Preguntas Abiertas de la Literatura]] y [[Evidencia Faltante para Elegir Modelo]].

## Conexiones
- [[MOC — PM2.5 y Síntesis del Proyecto]]
- [[MOC — Modelos Dinámicos]]
- [[Pregunta Faro — Compromiso Exactitud-Recursos]]
- [[Análisis del Sistema — Tres Lentes (Lineal · Suave · No Suave)]]
- [[Propuesta de I+D+i — Predicción Temprana de PM2.5]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Preguntas Abiertas de la Literatura]]
- [[Evidencia Faltante para Elegir Modelo]]
- [[Puslecki 2026 — Instance Hardness como Criterio de Decisión en TinyML]]
- [[Wardana 2023 — Nodo de Referencia (hardware)]]
- [[Ng 2024 — LSTM vs GRU vs VARIMA para Series de Calidad del Aire]]
- [[Rodrigues 2026 — TinyML en Sensores Virtuales de Calidad del Aire]]
