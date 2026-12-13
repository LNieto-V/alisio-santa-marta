---
tipo: sintesis
categoria: "Modelos Dinámicos"
titulo_real: "Comparación de arquitecturas candidatas: Modelo Fuerte A vs Modelo Fuerte B"
anio: 2026
tags: [ms-2026-II, modelos-dinamicos, comparacion]
curso: "Modelado y Simulación 2026-II"
fuente: "Informe Gemini Deep Research (Cierre) + Qwen §5"
estado_verificacion: verificado
---

# Modelo Fuerte A vs Modelo Fuerte B

Síntesis decisoria entre las dos arquitecturas candidatas dominantes para resolver la [[Pregunta Faro — Compromiso Exactitud-Recursos]].

## Ideas clave
- **Modelo Fuerte A (Sistema Híbrido Físico-Estocástico en Espacio de Estados):** combina [[Balance de Masa de Partículas en Microentorno (Nazaroff)]] + [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]] + [[Filtrado Espacial Dinámico de Kalman (Heffernan 2023)]] + [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]] + [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]].
  - *Fortalezas:* huella mínima de SRAM/Flash, interpretabilidad física, mejor extrapolación en picos, garantías anti-Zeno.
  - *Debilidades:* sensible a parámetros variables en el tiempo ($a, k_d, \kappa$).
- **Modelo Fuerte B (TinyML Cuantizado + LODCO):** combina [[Modelo TinyML y Tiny-GRU Cuantizado INT8]] + [[Control Estocástico de Colas Energéticas LODCO (Mao 2016)]] restringido por KiBaM.
  - *Fortalezas:* captura relaciones multivariables sin conocer geometría/ventilación ni distribución previa de cosecha solar.
  - *Debilidades:* riesgo de subestimación fuera de distribución en picos raros, insensibilidad ante caídas bruscas de batería, mayor huella fija de Flash/SRAM.
- **Veredicto preliminar de Qwen (§5):** favorece el andamio híbrido del Modelo A como contenedor, con observación $\kappa$-Köhler y política LODCO extendida como mapa de saltos.

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Pregunta Faro — Compromiso Exactitud-Recursos]]
- [[Evidencia Faltante para Elegir Modelo]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Modelado Dinámico del Compromiso Exactitud–Recursos en Nodos PM2.5]]
