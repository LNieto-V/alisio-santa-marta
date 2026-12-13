---
tipo: fuente
categoria: "Calidad del Aire"
titulo_real: "Evaluation of a low-cost optical particle counter (Alphasense OPC-N2) for ambient air monitoring"
anio: 2018
tags: [ms-2026-II, aire, opc-n2, n1]
curso: "Modelado y Simulación 2026-II"
fuente: "Crilley et al. (2018), Atmospheric Measurement Techniques, doi:10.5194/amt-11-709-2018"
estado_verificacion: verificado
---

# Crilley 2018 — Corrección Higroscópica OPC-N2

Evaluación en campo de 14 contadores ópticos OPC-N2 frente a monitores de referencia TEOM-FDMS (N1 Q1, Copernicus).

## Ideas clave
- **Verificado directamente en Qwen (§0 y §3.3):** Ecs. 4–6 definen la corrección $\kappa$-Köhler con $\rho_p = 1.65\ \text{g/cm}^3$, $\rho_w = 1\ \text{g/cm}^3$, $\kappa \in [0.38, 0.41]$ ($\kappa = 0.3$ genérico).
- Identifica un artefacto positivo de $2.5\times$ a $3.9\times$ por encima de $\text{RH} > 85\%$, reduciendo la discrepancia a $\le 33\%$ tras corregir.
- La regla recomendada es **binaria**: regresión lineal si $\text{RH} < 85\%$ y $\kappa$-Köhler si $\text{RH} \ge 85\%$.
- DOI: `https://doi.org/10.5194/amt-11-709-2018`.

## Conexiones
- [[MOC — Calidad del Aire]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Giordano 2021 — Calibración de Sensores Ópticos de PM2.5]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Q4 — Verificación, Validación y Métricas]]
