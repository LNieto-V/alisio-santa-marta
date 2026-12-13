---
tipo: analisis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Paso 2 · Lente 2: Modelo no lineal suave (N1 continuo y N2 discreto)"
anio: 2026
tags: [ms-2026-II, tres-lentes, no-lineal]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §2"
estado_verificacion: VERIFICAR
---

# Lente No Lineal Suave — Ganancia Higroscópica y Tipping

Modelado mediante no linealidades suaves que acoplan la ganancia óptica dependiente de humedad con la retroalimentación alerta $\to$ consumo de energía.

## Ideas clave
- **Mecanismos físicos:** (1) captación higroscópica convexa de agua en $\text{RH} > 85\%$; (2) lazo alerta $\to$ consumo donde un pico (o falso positivo nocturno por humedad) vacía $q_1$ antes de que $q_2$ recupere; (3) calibración multiplicativa estado $\times$ covariable.
- **Modelo N1 (continuo físico con lazo cerrado):** acopla ODE de $C$, observación $\kappa$-Köhler $y = g(a_w)C$, *gating* saturante $d$ `[SUPUESTO]` y cosecha saturante $I_h(G) = I_{\max} G/(G + G_{1/2})$ `[SUPUESTO]`.
- **Modelo N2 (discreto energía–varianza):** estados $(E, v)$ con $v$ varianza del error en $(\mu\text{g/m}^3)^2$ y actualización tipo Riccati fraccionada `[SUPUESTO]`.
- **Dos preguntas abiertas del sistema (Qwen §2.5):**
  1. ¿El controlador cierra el lazo alerta $\to$ consumo o usa ciclo de trabajo fijo?
  2. ¿Quién impone el corte energético real (BMS por tensión o controlador por SoC) y con qué histéresis?

## Estados, ecuaciones y supuestos
$$E(n+1) = E(n) + H(n) - T_c[p_0 + p_d d(n)], \qquad v(n+1) = \rho^2 v(n) + q_w - d(n)\frac{v(n)^2}{v(n)+r}$$
con $d(n) = d_{\max}\frac{E}{E+E_{1/2}}\frac{v}{v+v_{1/2}}$ `[SUPUESTO]`.

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Preguntas Abiertas de la Literatura]]
