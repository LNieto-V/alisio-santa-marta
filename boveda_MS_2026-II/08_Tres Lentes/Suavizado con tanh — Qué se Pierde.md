---
tipo: analisis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Efectos de suavizar la conmutación híbrida con tanh"
anio: 2026
tags: [ms-2026-II, tres-lentes, no-suave, tanh]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §3.4"
estado_verificacion: verificado
---

# Suavizado con tanh — Qué se Pierde

Evaluación metodológica de los riesgos físicos y numéricos al reemplazar las guardas discontinuas del controlador por aproximaciones suaves tipo $\tanh$.

## Ideas clave
1. **Pérdida de memoria:** $\tanh$ es univaluada y no puede representar la histéresis multivaluada del *latch* $\ell$ (salvo añadiendo un estado extra).
2. **Violación de causalidad energética:** al ablandar las guardas en una capa de frontera $\varepsilon$, el modelo «pide prestada» energía, sobreestima la autonomía y **subestima la tasa de falsos negativos (FNR) en picos**.
3. **Distorsión de bifurcaciones y cuantización:** la BCB se vuelve *stiff* y mal localizada; desaparecen los escalones y zonas muertas de $\text{INT8}$.
4. **Pseudo-equilibrios imposibles:** aparecen estados «medio despiertos» con *duty* fraccionario y se invalidan los certificados anti-Zeno.
- **Recomendación (`[SUPUESTO]`):** usar $\tanh$ únicamente como andamio exploratorio de gradientes, validando siempre el límite $\varepsilon \to 0$ contra el modelo híbrido.

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]]
