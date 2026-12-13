---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Filtrado espacial dinámico de Kalman con modelo de observación inverso"
anio: 2023
tags: [ms-2026-II, modelos-dinamicos, kalman, calibracion]
curso: "Modelado y Simulación 2026-II"
fuente: "Heffernan et al. (2023), Annals of Applied Statistics"
estado_verificacion: VERIFICAR
---

# Filtrado Espacial Dinámico de Kalman (Heffernan 2023)

Modelo bayesiano en espacio de estados con ecuación de observación inversa multiplicativa para mitigar el sesgo de subestimación de sensores de bajo costo en picos de $\text{PM}_{2.5}$.

## Ideas clave
- La calibración regresiva convencional subestima casi a la mitad los episodios diarios insalubres de $\text{PM}_{2.5}$.
- El acoplamiento multiplicativo ganancia–desplazamiento con covariables meteorológicas ($\text{RH}, T$) introduce bilinealidad estado × covariable.
- La actualización discreta tipo Kalman en cada muestreo por eventos convierte la estimación en un **salto** dentro de un sistema híbrido.

## Estados, ecuaciones y supuestos
- **Variables de estado y observación:**
  - $x_t(s)$: concentración verdadera latente de $\text{PM}_{2.5}$ en sitio $s$ y tiempo $t$ ($\mu\text{g/m}^3$).
  - $y_t(s)$: lectura cruda del sensor de bajo costo ($\mu\text{g/m}^3$).
  - $z_t(s)$: covariables meteorológicas ($\text{RH}$ en %, $T$ en $^\circ\text{C}$, indicadores temporales).
- **Ecuaciones:** actualización de estado tipo Kalman $\hat{C}^+ = \hat{C} + K\cdot(y - \hat{C})$; forma explícita de observación inversa y parámetros $(\beta, \theta)$ `[VERIFICAR en texto original]`.
- **Supuestos:** errores de observación gaussianos i.i.d.; parámetros transferibles por colocalización; campo latente modelado como proceso gaussiano espacial; requiere al menos una estación de referencia en red.
- **Dominio de uso:** redes urbanas de sensores de bajo costo (validado en red SEARCH de Baltimore) para diagnosticar días insalubres.
- **Fuente (APA 7 + DOI):** Heffernan, C., Peng, R., Gentner, D. R., Koehler, K., & Datta, A. (2023). *The Annals of Applied Statistics*, 17(4), 3056–3087. `https://doi.org/10.1214/23-AOAS1751` (N1 Q1, IMS).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Heffernan 2023 — Filtrado Espacial Dinámico en PM2.5]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Preguntas Abiertas de la Literatura]]
- [[Q1 — Variables de Estado y Unidades]]
