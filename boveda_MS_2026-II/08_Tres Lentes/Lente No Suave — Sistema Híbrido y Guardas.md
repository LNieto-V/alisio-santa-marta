---
tipo: analisis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Paso 2 · Lente 3: Modelo no suave e inclusión híbrida"
anio: 2026
tags: [ms-2026-II, tres-lentes, no-suave, hibrido]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §3"
estado_verificacion: VERIFICAR
---

# Lente No Suave — Sistema Híbrido y Guardas

Formalización híbrida à la Goebel–Sanfelice–Teel para capturar umbrales duros, histéresis con memoria, *dwell-time*, cuantización $\text{INT8}$ y saltos de actualización.

## Ideas clave
- **Inventario de lo no suave:** conmutación de modos $\{S, M, I, T\}$ con histéresis y *dwell-time*; corte BMS `[VERIFICAR valores]`; causalidad energética LODCO ($\mathcal{E} \le B$); cuantización $\text{INT8}$ y ReLU; corrección binaria $\text{RH} < 85\%$ vs. $\ge 85\%$ en Crilley et al. (2018); estatición de ventilador `[VERIFICAR]`; sin contactos mecánicos `[SUPUESTO]`.
- **Dos consecuencias estructurales:**
  1. El *latch* $\ell \in \{0,1\}$ convierte la banda $[V_{\text{LOW}}, V_{\text{HIGH}}]$ en **memoria multivaluada**.
  2. La actualización de Kalman $\hat{C}^+ = \hat{C} + K(y - \hat{C})$ en el modo $M$ es un **salto discreto**.

## Estados, ecuaciones y supuestos
- **Superficies de conmutación:**
  - $h_1(x) = V(q_1, q_2) - V_{\text{LOW}}$ (corte *brown-out*)
  - $h_2(x) = V(q_1, q_2) - V_{\text{HIGH}}$ (rearme)
  - $h_3(x) = Q(\hat{C}) - C_{\text{th}}$ (alerta sobre predicción cuantizada)
  - $h_4(x) = \tau - T_{\min}$ (*dwell-time*)

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]]
- [[Control Estocástico de Colas Energéticas LODCO (Mao 2016)]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Suavizado con tanh — Qué se Pierde]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Q2 — Mecanismos No Lineales y No Suaves]]
