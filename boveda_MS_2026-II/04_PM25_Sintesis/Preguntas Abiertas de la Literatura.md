---
tipo: sintesis
categoria: "PM2.5 · Síntesis del Proyecto"
titulo_real: "Preguntas que la literatura no resuelve para el nodo sensor autónomo"
anio: 2026
tags: [ms-2026-II, pm, brechas]
curso: "Modelado y Simulación 2026-II"
fuente: "Informe Gemini Deep Research §4 + Notebook MS26_D01"
estado_verificacion: verificado
---

# Preguntas Abiertas de la Literatura

Brechas científicas identificadas en las fuentes N1/N2 que permanecen sin resolver para el despliegue de nodos autónomos de $\text{PM}_{2.5}$.

## Ideas clave
**Desde el Informe de Modelado Dinámico (§4):**
1. **Acoplamiento higroscópico–KiBaM nocturno:** ¿cómo interactúan el crecimiento higroscópico ($\text{RH} > 85\%$) y los pulsos del sensor óptico con el vaciamiento del pozo $q_1$ antes de la recuperación de $q_2$?
2. **Histéresis y *dwell-time* bajo salidas cuantizadas ruidosas:** ¿cómo dimensionar bandas anti-Zeno cuando la conmutación depende simultáneamente de predicciones $\text{INT8}$ ruidosas y tensión real de batería?
3. **Sensibilidad en cola superior dentro de SRAM estricta:** ¿cómo recalibrar sesgos multiplicativos o deriva estacional de $\kappa$ sin estaciones colocalizadas continuas ni desbordar $\le 512\ \text{KB}$ de SRAM?

**Desde el Notebook (`MS26_D01`):**
4. **Deriva física $\leftrightarrow$ propagación de error $\text{INT8}$** a lo largo de meses de operación.
5. **Costo energético real del preprocesamiento** (búfer circular, $I^2C$/UART, filtrado físico) sobre las ventanas de *deep sleep*.
6. **Penalización asimétrica MCDA** entre falsos positivos (consumo LoRaWAN $80\text{–}110\ \text{mA}$) y falsos negativos (omisión de alerta sanitaria).

## Conexiones
- [[MOC — PM2.5 y Síntesis del Proyecto]]
- [[Pregunta Faro — Compromiso Exactitud-Recursos]]
- [[Evidencia Faltante para Elegir Modelo]]
- [[Lente No Lineal Suave — Ganancia Higroscópica y Tipping]]
- [[Filtrado Espacial Dinámico de Kalman (Heffernan 2023)]]
- [[Rajapakse 2023 — Reformable TinyML (Survey)]]
