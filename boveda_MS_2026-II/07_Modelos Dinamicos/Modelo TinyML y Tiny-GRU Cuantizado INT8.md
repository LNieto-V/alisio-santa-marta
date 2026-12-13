---
tipo: modelo
categoria: "Modelos Dinámicos"
titulo_real: "Modelos TinyML cuantizados INT8 en microcontrolador (Tiny-GRU, 1D-CNN, MLP, Random Forest)"
anio: 2023
tags: [ms-2026-II, modelos-dinamicos, tinyml, int8]
curso: "Modelado y Simulación 2026-II"
fuente: "Wardana et al. (2023); Ng et al. (2024); Jacob et al. (2018); Notebook MS26_D01"
estado_verificacion: verificado
---

# Modelo TinyML y Tiny-GRU Cuantizado INT8

Familia de predictores embebidos comprimidos a aritmética entera de 8 bits ($\text{INT8}$) para ejecutarse en microcontroladores con SRAM restringida ($\le 512\ \text{KB}$ en ESP32-S3; $264\ \text{KB}$ en RP2040).

## Ideas clave
- **SRAM y Flash no son estados dinámicos**, sino restricciones algebraicas que filtran qué arquitecturas son admisibles en silicio.
- **Tiny-GRU (Ng et al., 2024):** memoria de estado oculto constante $O(1)$ en SRAM con no linealidades suaves ($\sigma$, $\tanh$).
- **1D-CNN y MLP (Wardana et al., 2023):** activaciones ReLU ($\max(0,x)$, afín a trozos no suave); cuantización TFLite Micro reduce el tamaño en $85.4\ \text{KB}$ y $102.6\ \text{KB}$ manteniendo $R^2 > 0.70$ a $1\ \text{h}$, pero con poca sensibilidad ante caídas bruscas de batería.
- **Random Forest compilado a Flash ROM:** evaluación condicional *if-else* con consumo *Zero-SRAM* y latencia sub-milisegundo.

## Estados, ecuaciones y supuestos
- **Estado oculto Tiny-GRU (Notebook MS26_D01):** $h_t \in \mathbb{R}^d$ (adimensional/normalizado), ventana $X \in \mathbb{R}^{L \times K}$ ($L=64$):
  $$z_t = \sigma(W_z x_t + U_z h_{t-1} + b_z), \quad \tilde{h}_t = \tanh(W_h x_t + U_h(r_t \odot h_{t-1}) + b_h), \quad h_t = (1-z_t)\odot h_{t-1} + z_t\odot \tilde{h}_t$$
- **Cuantización INT8:** transforma el mapa continuo en escalera con zonas muertas; dimensiones exactas de capas ocultas de Wardana (2023): `[VERIFICAR]`.
- **Fuentes:** [[Wardana 2023 — Nodo de Referencia (hardware)]], [[Ng 2024 — LSTM vs GRU vs VARIMA para Series de Calidad del Aire]], [[Jacob 2018 — Cuantización INT8]].

## Conexiones
- [[MOC — Modelos Dinámicos]]
- [[MOC — TinyML]]
- [[Wardana 2023 — Nodo de Referencia (hardware)]]
- [[Ng 2024 — LSTM vs GRU vs VARIMA para Series de Calidad del Aire]]
- [[Jacob 2018 — Cuantización INT8]]
- [[Banbury 2021 — MLPerf Tiny Benchmark]]
- [[Modelo Fuerte A vs Modelo Fuerte B]]
- [[Q4 — Verificación, Validación y Métricas]]
