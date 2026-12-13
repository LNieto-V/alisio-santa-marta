---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "LODCO — Lyapunov Optimization-based Dynamic Computation Offloading"
anio: 2016
tags: [ms-2026-II, modelos-dinamicos, lodco, lyapunov, eventos]
curso: "Modelado y Simulación 2026-II"
fuente: "Mao, Zhang & Letaief (2016), IEEE JSAC (verificado en arXiv:1605.05488v1)"
estado_verificacion: verificado
---

# Control Estocástico de Colas Energéticas LODCO (Mao 2016)

Algoritmo en tiempo ranurado que decide en línea entre ejecución local, descarga remota (*offload*) o descarte (*drop*) minimizando la deriva-más-penalización de Lyapunov sobre una cola virtual de energía.

## Ideas clave
- No requiere estadísticas previas del canal ni de la cosecha solar.
- **Hallazgo crítico verificado (Mao et al., 2016, nota al pie 6):** el modelo original **ignora explícitamente** consumos ajenos al cómputo y transmisión —en un nodo de $\text{PM}_{2.5}$ omite el reposo, el ventilador aspirador y el láser óptico—, por lo que exige extensión obligatoria.
- Tampoco impone saturación explícita $\min\{\cdot, E_{\max}\}$ en la cola: asume batería suficientemente grande y acota el consumo a posteriori.

## Estados, ecuaciones y supuestos
- **Variables de estado y control (verificadas en arXiv:1605.05488v1):**
  - $B(t)$: energía en batería ($\text{J}$).
  - $\tilde{B}(t) = B(t) - \theta$: cola virtual desplazada ($\text{J}$, Def. 2).
  - Indicadores binarios de modo (local / *offload* / *drop*, Ec. 17), frecuencia de CPU $f$ ($\text{Hz}$), potencia de transmisión $p$ ($\text{W}$).
- **Ecuaciones verificadas:**
  - Dinámica de batería (Ec. 9): $B(t+1) = B(t) - \mathcal{E}(I, f, p) + e(t)$.
  - Causalidad energética (Ec. 8): $\mathcal{E} \le B(t)$.
  - Cosecha acotada (Ec. 6): $0 \le e(t) \le E_H(t)$.
  - Cota de consumo (Ec. 14): $\mathcal{E} \le E_{\max}$.
- **Dominio de uso:** dispositivos IoT con cosecha renovable; en la bóveda se articula con telemetría por eventos y [[Puslecki 2026 — Instance Hardness como Criterio de Decisión en TinyML]].
- **Fuente (APA 7 + DOI):** Mao, Y., Zhang, J., & Letaief, K. B. (2016). *IEEE JSAC*, 34(12), 3590–3605. `https://doi.org/10.1109/JSAC.2016.2611964` (N1 Q1 / N2 IEEE; verificado sobre manuscrito arXiv).

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[LODCO — Inferencia Disparada por Dificultad de Instancia]]
- [[Puslecki 2026 — Instance Hardness como Criterio de Decisión en TinyML]]
- [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Q5 — Decisión Práctica y Límites de Validez]]
