---
tipo: nota
categoria: "Cuaderno MS26_D01_Cerebro"
titulo_real: "Q2 — Mecanismos no lineales y no suaves en el sistema"
anio: 2026
tags: [ms-2026-II, cuaderno, no-lineal, no-suave]
curso: "Modelado y Simulación 2026-II"
fuente: "Gemini Notebook MS26_D01_Cerebro (Respuesta 2)"
estado_verificacion: verificado
---

# Q2 — Mecanismos No Lineales y No Suaves

Inventario de fuentes de no linealidad y discontinuidad identificadas en el cuaderno `MS26_D01_Cerebro`.

## Ideas clave
- **Crecimiento higroscópico ($\kappa$-Köhler):** condensación cuando $\text{RH} > 70\%$ (severa $>85\%$); sobrestimación de $40\%$ hasta $250\%\text{–}400\%$ ($2.5\times\text{–}3.9\times$). Corrección binaria por trozos en OPC ($\text{RH}<85\%$ lineal vs. $\ge 85\%$ $\kappa$-Köhler).
- **Conmutación por eventos (*event-triggered*):** salto brusco en LoRaWAN de reposo ($<2\ \mu\text{A}$) a transmisión ($80\text{–}110\ \text{mA}$) al superar $U_{\text{alerta}}$.
- **Histéresis y *dwell-time*:** bandas $(V_{\text{LOW}}, V_{\text{HIGH}})$ y temporizador $T_{\min}$ para impedir *chattering* y comportamiento Zeno.
- **Saturación:** en corriente cosechada solar $I_h(G)$, límites de batería y respuesta óptica ante $>100\ \mu\text{g/m}^3$.
- **Activaciones y cuantización INT8:** $\sigma$, $\tanh$ (suaves en Tiny-GRU); ReLU $\max(0,x)$ (quiebre de pendiente en cero); escalera con zonas muertas por $\text{INT8}$; bifurcaciones *if-else* en Random Forest.
- **Sin contacto mecánico:** las fuentes descartan colisiones o fricción seca mecánica.

## Conexiones
- [[MOC — Cuaderno MS26_D01_Cerebro]]
- [[Modelo Higroscópico κ-Köhler (Crilley y Petters)]]
- [[Sistema Dinámico Híbrido de Flujos y Saltos (Goebel 2009)]]
- [[Lente No Suave — Sistema Híbrido y Guardas]]
- [[Q1 — Variables de Estado y Unidades]]
- [[Q3 — Equilibrios y Regímenes Reportados]]
