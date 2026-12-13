---
tipo: nota
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Q1 — Variables de estado y unidades utilizadas en el modelado"
anio: 2026
tags: [ms-2026-II, cuaderno, variables-estado]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Respuesta 1)"
estado_verificacion: verificado
---

# Q1 — Variables de Estado y Unidades

Síntesis trazada de todas las variables de estado y sus unidades físicas reportadas en las fuentes del cuaderno `MS26_D01_Cerebro`.

## Ideas clave
- **Microentorno del aerosol:** $C$ (o $C_{\text{in}}$) y $C_{\text{out}}$ en $\mu\text{g/m}^3$; en calibración espacial inversa (Kalman), estado latente $x_t(s)$ y lectura $y_t(s)$ en $\mu\text{g/m}^3$.
- **Almacenamiento energético (KiBaM y LODCO):** carga disponible $q_1$ ($\text{Ah}$ o $\text{C}$), carga ligada $q_2$ ($\text{Ah}$ o $\text{C}$), alturas aparentes $h_1, h_2$ (adim.), tensión $V(t)$ o $v_C(t)$ ($\text{V}$), energía residual $B(t)$ o $E(t)$ ($\text{J}$) y cola virtual desplazada $\tilde{B}(t) = B(t)-\theta$ ($\text{J}$).
- **TinyML y secuencias:** estado oculto latente $h_t \in \mathbb{R}^d$ (adim.); ventana deslizante $X \in \mathbb{R}^{L \times K}$ ($L=64$) con $\text{PM}_{2.5}$ ($\mu\text{g/m}^3$), $\text{PM}_{10}$ ($\mu\text{g/m}^3$), $\text{RH}$ ($\%$), $T$ ($^\circ\text{C}$), presión ($h\text{Pa}$) y hora cíclica ($\sin, \cos$).
- **Inclusiones híbridas y energía–varianza:** modo discreto $m \in \{S, M, I, T\}$, temporizador $\tau$ ($\text{s}$), *latch* $\ell \in \{0,1\}$, varianza del error $v$ ($(\mu\text{g/m}^3)^2$).
- **Aclaración clave:** la SRAM ($\le 512\ \text{KB}$ en ESP32-S3; $264\ \text{KB}$ en RP2040) y Flash **no son variables de estado**, sino restricciones algebraicas de hardware.

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Balance de Masa de Partículas en Microentorno (Nazaroff)]]
- [[Modelo Cinético de Batería KiBaM (Manwell y McGowan)]]
- [[Filtrado Espacial Dinámico de Kalman (Heffernan 2023)]]
- [[Lente Lineal — Modelo Mínimo Desacoplado]]
- [[Q2 — Mecanismos No Lineales y No Suaves]]
