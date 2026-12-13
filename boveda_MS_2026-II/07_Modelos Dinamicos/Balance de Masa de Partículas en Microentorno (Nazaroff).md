---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Indoor particle dynamics — Balance de masa dinámico de partículas en microentorno (ODE)"
anio: 2004
tags: [ms-2026-II, modelos-dinamicos, aerosol]
curso: "Modelado y Simulación 2026-II"
fuente: "Nazaroff (2004), Indoor Air, doi:10.1111/j.1600-0668.2004.00286.x"
estado_verificacion: VERIFICAR
---

# Balance de Masa de Partículas en Microentorno (Nazaroff)

Modelo fundacional en tiempo continuo de conservación de masa para la evolución de la concentración de material particulado en un volumen de control.

## Ideas clave
- Modela infiltración, ventilación, deposición superficial, filtración y fuentes locales.
- En modo operativo fijo, el subsistema de partículas es lineal y converge al equilibrio estable $C^*$.
- Admite conmutación discreta ante cambios abruptos de ventilación o fuentes intermitentes.

## Estados, ecuaciones y supuestos
- **Variables de estado y entradas:**
  - $C$ (o $C_{\text{in}}$): concentración de masa de partículas en el volumen de control ($\mu\text{g/m}^3$).
  - $C_{\text{out}}$: concentración exterior ($\mu\text{g/m}^3$).
  - $s = S/V$: fuente volumétrica ($\mu\text{g}\cdot\text{m}^{-3}\cdot\text{h}^{-1}$).
- **Ecuación de estado (forma simplificada por tasa de intercambio, verificada en Qwen):**
  $$\frac{dC}{dt} = -(a + k_d)\,C + P\cdot a\cdot C_{\text{out}} + s$$
  - Notación completa de cada rama de flujo en Ec. (1) original de Nazaroff (2004): `[VERIFICAR]`.
- **Parámetros:** $a$ tasa de intercambio de aire ($\text{h}^{-1}$), $k_d$ deposición superficial ($\text{h}^{-1}$), $P$ penetración (adim.).
- **Equilibrio:** $C^* = \frac{P\cdot a\cdot C_{\text{out}} + s}{a + k_d}$ con autovalor $\lambda_1 = -(a + k_d) < 0$.
- **Supuestos:** zona única bien mezclada; $P, a, k_d$ constantes en ventanas cortas; desprecia coagulación y formación química secundaria rápida.
- **Dominio de uso:** microentornos interiores, semicerrados y cañones urbanos para predicción a corto plazo (minutos a horas).
- **Fuente (APA 7 + DOI):** Nazaroff, W. W. (2004). *Indoor particle dynamics*. *Indoor Air*, 14(Suppl. 7), 175–183. `https://doi.org/10.1111/j.1600-0668.2004.00286.x` (N1 Q1 / N2 Wiley; no re-verificada en texto completo).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Nazaroff 2004 — Dinámica de Partículas en Microentornos]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Q1 — Variables de Estado y Unidades]]
- [[Q3 — Equilibrios y Regímenes Reportados]]
