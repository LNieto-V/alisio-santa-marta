---
tipo: sintesis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Tabla comparativa: qué explica y qué no explica cada lente"
anio: 2026
tags: [ms-2026-II, tres-lentes, comparacion]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §4"
estado_verificacion: verificado
---

# Tabla Comparativa — Tres Lentes

Síntesis comparativa del poder explicativo y los límites de las lentes lineal, no lineal suave y no suave sobre el nodo sensor autónomo de $\text{PM}_{2.5}$.

## Ideas clave

| Lente | Qué SÍ explica del caso | Qué NO explica |
|---|---|---|
| **Lineal** | Relajación del microentorno ($a+k_d$); recuperación del pozo ligado ($\tau_{\text{rec}}$); vaciado medio de batería; diseño inicial de filtros; interior de cada región ReLU cuantizada | Compromiso exactitud–recursos (bloques desacoplados); artefacto por $\text{RH}$; colapso por sobre-activación; cortes, histéresis, cuantización; FNR en picos |
| **No lineal suave** | Artefacto higroscópico (ganancia convexa, $\kappa$ estacional); *tipping* de autonomía (silla-nodo); oscilaciones *boom-bust* del *duty* (Hopf/flip/NS); sesgo multiplicativo | Umbrales duros y memoria de histéresis; *chattering* y Zeno; BCB; escalones de cuantización; corte BMS; latencia exacta de alerta |
| **No suave** | Conmutación de modos, histéresis y *dwell-time*; corte por tensión; causalidad energética LODCO; cuantización/ReLU; corrección binaria $\text{RH}<85\%$; *chattering*, *grazing* y BCB | Física suave del aerosol dentro de cada modo ($f_m$); no predice $\kappa$ ni su deriva estacional; requiere parámetros identificados con lentes 1–2 |

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Lente No Lineal Suave — Ganancia Higroscópica y Tipping]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Análisis del Sistema — Tres Lentes (Lineal · Suave · No Suave)]]
