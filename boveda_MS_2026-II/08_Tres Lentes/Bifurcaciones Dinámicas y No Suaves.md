---
tipo: analisis
categoria: "Tres Lentes Dinámicas"
titulo_real: "Bifurcaciones suaves y no suaves plausibles en el nodo sensor"
anio: 2026
tags: [ms-2026-II, tres-lentes, bifurcaciones]
curso: "Modelado y Simulación 2026-II"
fuente: "Análisis Qwen §2.3 y §3.3"
estado_verificacion: VERIFICAR
---

# Bifurcaciones Dinámicas y No Suaves

Catálogo de bifurcaciones estructuralmente plausibles al variar la ganancia del lazo alerta $\to$ consumo ($d_1$), la higroscopicidad ($\kappa$) o la cosecha solar media.

## Ideas clave
- **Lente no lineal suave (`[VERIFICAR]` mediante continuación numérica):**
  - **Silla-nodo (*fold*):** colisión y aniquilación entre el régimen de vigilancia sostenible y el régimen dormido rancio al bajar cosecha o subir $\kappa$ $\to$ colapso súbito de autonomía (firma: *critical slowing down* en varianza y autocorrelación lag-1 del SoC).
  - **Hopf** (N1) y **Flip / Neimark–Sacker** (N2): oscilaciones auto-sostenidas, alternancia día por medio o ciclos *boom-bust* al elevar la ganancia de lazo.
  - **Transcrítica / Tridente:** no esperables ($p_0 > 0$ impide $E=0$ como equilibrio y no hay simetría).
- **Lente no suave (`[VERIFICAR]`):**
  - **Colisión con el borde (BCB):** choque de un ciclo de *duty* con la frontera de causalidad $\mathcal{E} = B$ en $(B, \tilde{B})$ $\to$ salto abrupto de período sin cruce suave de autovalores.
  - ***Grazing* (rozamiento tangente):** $V(q_1, q_2)$ roza $V_{\text{LOW}}$ durante el pulso del ventilador provocando ráfagas irregulares.
  - **Deslizamiento (Filippov) y *chattering*:** cuando el controlador pide ON y la energía exige OFF sobre $h=0$, especialmente si la histéresis es menor que el paso de cuantización de $Q(\hat{C})$.

## Conexiones
- [[MOC — Tres Lentes del Sistema]]
- [[Lente No Lineal Suave — Ganancia Higroscópica y Tipping]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]]
- [[Q3 — Equilibrios y Regímenes Reportados]]
