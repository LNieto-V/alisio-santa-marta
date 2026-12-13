---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Modelo físico de observación óptica con crecimiento higroscópico (κ-Köhler)"
anio: 2018
tags: [ms-2026-II, modelos-dinamicos, aerosol, higroscopicidad]
curso: "Modelado y Simulación 2026-II"
fuente: "Crilley et al. (2018) Ecs. 4-6; Petters & Kreidenweis (2007)"
estado_verificacion: verificado
---

# Modelo Higroscópico κ-Köhler (Crilley y Petters)

Modelo físico no lineal que corrige la sobreestimación óptica de masa de $\text{PM}_{2.5}$ provocada por la condensación de vapor de agua sobre partículas solubles en ambientes húmedos.

## Ideas clave
- Cuando la humedad relativa supera ~70% (y de forma severa $>85\%$), las partículas crecen higroscópicamente y dispersan más luz: los sensores ópticos de bajo costo sobrestiman la masa seca entre 40% y 250%–400% (factor $2.5\times$ a $3.9\times$).
- **Hallazgo verificado (Crilley et al., 2018, §3.3):** la corrección recomendada es **binaria (no suave a trozos)**: regresión lineal si $\text{RH} < 85\%$ y modelo $\kappa$-Köhler si $\text{RH} \ge 85\%$, logrando acuerdo $\le 33\%$ frente a referencia TEOM-FDMS.

## Estados, ecuaciones y supuestos
- **Variables y unidades:**
  - $\text{PM}_{2.5,\text{raw}}$, $\text{PM}_{2.5,\text{corr}}$: masa bruta y corregida ($\mu\text{g/m}^3$).
  - $a_w = \text{RH}/100$: actividad del agua (adim.).
  - $m/m_0$: razón de masa húmeda/seca (adim.); $g(\text{RH})$: factor de crecimiento (adim.).
- **Ecuación verificada (Crilley et al., 2018, Ecs. 4–6):**
  $$\frac{m}{m_0} = 1 + \frac{\rho_w}{\rho_p}\cdot\frac{\kappa}{\frac{1}{a_w} - 1} = 1 + \frac{\rho_w}{\rho_p}\cdot\kappa\cdot\frac{a_w}{1 - a_w}$$
  con $\rho_p = 1.65\ \text{g/cm}^3$, $\rho_w = 1\ \text{g/cm}^3$, $\kappa \in [0.38, 0.41]$ ajustado para $\text{PM}_{2.5}$ ($\kappa = 0.3$ genérico).
- **Forma empírica del Notebook:** $g(\text{HR}) = \left(1 + \kappa\frac{\text{HR}}{100-\text{HR}}\right)^{1/3}$; parámetros $a,b$ de corrección directa `[VERIFICAR]`.
- **Supuestos:** partículas esféricas homogéneas, densidad seca uniforme, equilibrio termodinámico instantáneo y $\kappa$ constante.
- **Fuentes (APA 7 + DOI):**
  - Crilley, L. R., et al. (2018). *Atmospheric Measurement Techniques*, 11(2), 709–720. `https://doi.org/10.5194/amt-11-709-2018` (N1 Q1).
  - Petters, M. D., & Kreidenweis, S. M. (2007). *Atmospheric Chemistry and Physics*, 7(8), 1961–1971. `https://doi.org/10.5194/acp-7-1961-2007` (N1 Q1).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Crilley 2018 — Corrección Higroscópica OPC-N2]]
- [[Giordano 2021 — Calibración de Sensores Ópticos de PM2.5]]
- [[Wardana 2023 — Nodo de Referencia (hardware)]]
- [[Rodrigues 2026 — TinyML en Sensores Virtuales de Calidad del Aire]]
- [[Lente No Lineal Suave — Ganancia Higroscópica y Tipping]]
- [[Q2 — Mecanismos No Lineales y No Suaves]]
