---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Kinetic Battery Model (KiBaM) — Modelo cinético de batería de dos pozos"
anio: 1993
tags: [ms-2026-II, modelos-dinamicos, energia, kibam]
curso: "Modelado y Simulación 2026-II"
fuente: "Manwell & McGowan (1993), Solar Energy; Limoge (2017) Ec. 3.9"
estado_verificacion: verificado
---

# Modelo Cinético de Batería KiBaM (Manwell y McGowan)

Modelo electroquímico compacto de dos ecuaciones diferenciales ordinarias acopladas que representa la carga disponible inmediata y la carga ligada en reserva.

## Ideas clave
- Captura el efecto tasa-capacidad y la recuperación electroquímica durante intervalos de reposo, crítico bajo descargas pulsadas (ventilador óptico + láser + LoRaWAN).
- **Aclaración de Qwen (§1.1):** el flujo interno entre pozos es **lineal** (vasos comunicantes); la no linealidad real proviene del mapa tensión–SoC $V(q_1, q_2)$, los límites físicos $0 \le q_1$, $q \le q_{\max}$ y la conmutación de carga.
- Posee un autovalor integrador $\lambda_2 = 0$ (conservación de carga total) y un modo de recuperación $\lambda_3 = -\frac{k}{c(1-c)}$ con constante $\tau_{\text{rec}} = \frac{c(1-c)}{k}$.

## Estados, ecuaciones y supuestos
- **Variables de estado:**
  - $q_1$: carga disponible en el pozo de uso inmediato ($\text{Ah}$ o $\text{C}$).
  - $q_2$: carga ligada en el pozo de reserva ($\text{Ah}$ o $\text{C}$).
  - Alturas aparentes: $h_1 = q_1 / c$, $h_2 = q_2 / (1-c)$ (normalizadas).
  - Tensión en terminales: $V(t)$ ($\text{V}$).
- **Ecuaciones de estado (verificadas en Limoge 2017, Ec. 3.9):**
  $$\frac{dq_1}{dt} = -\frac{k}{c}\,q_1 + \frac{k}{1-c}\,q_2 - I_{\text{neta}}, \qquad \frac{dq_2}{dt} = +\frac{k}{c}\,q_1 - \frac{k}{1-c}\,q_2$$
  con $I_{\text{neta}} = I_{\text{carga}} - I_{\text{cosechada}}$ ($\text{A}$), fracción $c$ (adim.) y conductancia $k$ ($\text{h}^{-1}$).
- **Mapa tensión–SoC:** $V(q_1, q_2)$ `[VERIFICAR parametrización específica para celda Li-Ion 18650]`.
- **Supuestos y límites:** desarrollado originalmente para plomo-ácido con $c, k$ constantes; omite difusión en estado sólido y envejecimiento térmico en celdas Li-Ion sin extensiones.
- **Fuente (APA 7 + DOI):** Manwell, J. F., & McGowan, J. G. (1993). *Lead acid battery storage model for hybrid energy systems*. *Solar Energy*, 50(5), 399–405. `https://doi.org/10.1016/0038-092X(93)90060-2` (N1 Q1 / N2 Elsevier).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Manwell y McGowan 1993 — Modelo KiBaM]]
- [[Addabbo 2021 — Cosecha Solar para Monitoreo LoRaWAN]]
- [[Delgado 2024 — LoRaWAN sin Baterías (Energy Harvesting)]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Control Estocástico de Colas Energéticas LODCO (Mao 2016)]]
- [[Q1 — Variables de Estado y Unidades]]
- [[Q5 — Decisión Práctica y Límites de Validez]]
