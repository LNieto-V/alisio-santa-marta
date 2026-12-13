---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Sistema dinámico híbrido de flujos y saltos (Inclusión híbrida)"
anio: 2009
tags: [ms-2026-II, modelos-dinamicos, hibrido, no-suave]
curso: "Modelado y Simulación 2026-II"
fuente: "Goebel, Sanfelice & Teel (2009), IEEE Control Systems Magazine"
estado_verificacion: VERIFICAR
---

# Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)

Marco formal $(C, F, D, G)$ para modelar sistemas que combinan evolución continua en el tiempo con transiciones discretas instantáneas al cruzar superficies de guarda.

## Ideas clave
- Modela la conmutación de modos del nodo sensor: reposo ($S$), muestreo ($M$), inferencia ($I$) y transmisión ($T$).
- Incorpora un temporizador de permanencia $\tau$ (*dwell-time*) y una bandera biestable de histéresis $\ell \in \{0,1\}$ para evitar oscilaciones rápidas (*chattering*) y comportamiento Zeno.
- Provee condiciones básicas híbridas para estabilidad asintótica y robustez ante perturbaciones.

## Estados, ecuaciones y supuestos
- **Estado aumentado:** $x = (C, q_1, q_2, \tau)$ con $\tau$ en segundos ($\text{s}$), modo discreto $m \in \{S, M, I, T\}$, *latch* $\ell \in \{0,1\}$.
- **Estructura general:**
  $$\dot{x} \in F(x), \quad x \in C \qquad \text{(flujo)}; \qquad x^+ \in G(x), \quad x \in D \qquad \text{(salto)}$$
  *(Numeración exacta de ecuaciones y notación del tutorial de 2009: `[VERIFICAR]`)*
- **Superficies de guarda del nodo (Qwen §3.2):** $h_1 = V(q_1,q_2)-V_{\text{LOW}}$, $h_2 = V(q_1,q_2)-V_{\text{HIGH}}$, $h_3 = Q(\hat{C})-C_{\text{th}}$, $h_4 = \tau - T_{\min}$.
- **Supuestos:** conjuntos $C, D$ cerrados y mapas $F, G$ semicontinuos superiormente con valores convexos.
- **Fuente (APA 7 + DOI):** Goebel, R., Sanfelice, R. G., & Teel, A. R. (2009). *IEEE Control Systems Magazine*, 29(2), 28–93. `https://doi.org/10.1109/MCS.2008.931718` (N1 Q1 / N2 IEEE).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[Goebel 2009 — Sistemas Dinámicos Híbridos]]
- [[Sudevalayam y Kulkarni 2011 — Nodos con Cosecha de Energía]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Bifurcaciones Dinámicas y No Suaves]]
- [[Suavizado con tanh — Qué se Pierde]]
- [[Q2 — Mecanismos No Lineales y No Suaves]]
