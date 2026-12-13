---
tipo: analisis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Paso 2 · Lente 1: Modelo lineal mínimo y pruebas de no linealidad"
anio: 2026
tags: [ms-2026-II, tres-lentes, lineal]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §1"
estado_verificacion: verificado
---

# Lente Lineal — Modelo Mínimo Desacoplado

Aproximación lineal en tiempo continuo $\dot{x} = Ax + Bu$ con modo operativo fijo, utilizada para caracterizar las escalas de relajación y diseñar pruebas empíricas de falsación.

## Ideas clave
- **Desacoplamiento estructural:** con modo fijo, la matriz $A$ es diagonal por bloques; la concentración $C$ y las cargas $(q_1, q_2)$ están **desacopladas**, por lo que el compromiso exactitud–recursos desaparece.
- **Espectro de $A$:** $\lambda_1 = -(a+k_d)$, $\lambda_2 = 0$ (integrador por conservación de carga), $\lambda_3 = -\frac{k}{c(1-c)}$ (recuperación $\tau_{\text{rec}} = \frac{c(1-c)}{k}$). Al ser todo real, el modelo **no oscila**.
- **Rango aceptable:** modo fijo, $\text{RH} \lesssim 60\text{–}70\%$ `[SUPUESTO]`, $C < 100\ \mu\text{g/m}^3$, $\text{SoC} \sim 20\text{–}80\%$ `[SUPUESTO]`.
- **Pruebas con datos para delatar no linealidad:**
  - *Prueba A:* ganancia $r = y_{\text{OPC}}/C_{\text{ref}}$ por bins de $\text{RH}$ (constante si lineal vs. divergente por $\kappa$-Köhler).
  - *Prueba B:* homogeneidad ante pulsos $I$ y $2I$ en batería.
  - *Prueba C:* barrido lento de irradiancia ascendente/descendente para detectar lazo de histéresis.

## Estados, ecuaciones y supuestos
$$\dot{C} = -(a+k_d)C + P a C_{\text{out}} + s, \quad \dot{q}_1 = -\frac{k}{c}q_1 + \frac{k}{1-c}q_2 - I_{\text{neta}}, \quad \dot{q}_2 = \frac{k}{c}q_1 - \frac{k}{1-c}q_2$$
- Discretización Euler/ZOH `[SUPUESTO]`: $x(n+1) = (I + T_s A)x(n) + T_s B u(n)$.

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Balance de Masa de Partículas en Microentorno (Nazaroff)]]
- [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]]
- [[Tabla Comparativa — Tres Lentes]]
- [[Q3 — Equilibrios y Regímenes Reportados]]
