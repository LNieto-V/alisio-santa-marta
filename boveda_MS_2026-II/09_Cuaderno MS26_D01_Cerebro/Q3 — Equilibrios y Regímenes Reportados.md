---
tipo: nota
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Q3 — Equilibrios y regímenes reportados"
anio: 2026
tags: [ms-2026-II, cuaderno, equilibrios, regimenes]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Respuesta 3)"
estado_verificacion: verificado
---

# Q3 — Equilibrios y Regímenes Reportados

Regímenes dinámicos y operacionales identificados bajo las tres lentes y el marco normativo colombiano.

## Ideas clave
- **Régimen desacoplado (lente lineal):** $C^* = \frac{P\cdot a\cdot C_{\text{out}} + s}{a + k_d}$ con autovalores reales $\lambda_1 = -(a+k_d)$, $\lambda_2 = 0$ (integrador KiBaM), $\lambda_3 = -\frac{k}{c(1-c)}$ ($\tau_{\text{rec}} = \frac{c(1-c)}{k}$); sin oscilaciones.
- **Equilibrio energético y colapso (lente no lineal suave):** $I_h(G) = I_L(d^*)$. En $(E, v)$ pueden coexistir dos atractores (vigilancia alta sostenible vs. dormido rancio), colisionando en bifurcación silla-nodo (*fold*); también posibles Hopf, Flip y Neimark–Sacker.
- **Regímenes discretos (lente híbrida):** cuencas gobernadas por $V \ge V_{\text{HIGH}}$ (activo) y $V \le V_{\text{LOW}}$ (*brown-out*).
- **Regímenes normativos ambientales (Resolución 2254 de 2017, Colombia):** bajo ($0\text{–}12.0\ \mu\text{g/m}^3$), medio ($12.1\text{–}37.5\ \mu\text{g/m}^3$) y alto ($>37.5\ \mu\text{g/m}^3$).

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Balance de Masa de Partículas en Microentorno (Nazaroff)]]
- [[Q2 — Mecanismos No Lineales y No Suaves]]
- [[Q4 — Verificación, Validación y Métricas]]
