# Portafolio de Ciencia Abierta: Ponencia, Artículo IMRyD y Plan DOI (`P4 · E16`)

> **Paquete:** `Alisio by VeltSystem` (modelo físico **Brisa**) · `MS26_E16`  
> **Autor:** Luis Mateo Nieto Vargas (`E16`) · Maestría en Ingeniería, Universidad del Magdalena  
> **Repositorio abierto:** https://github.com/LNieto-V/alisio-santa-marta (licencias `MIT` + `CC BY 4.0`, `CITATION.cff`)

---

## 1. Resumen de Ponencia (250 palabras)

- **Evento objetivo:** **EIEI ACOFI 2027** (*Puerta B · Avances en Investigación — «gemelos digitales y simulación avanzada»*), Cartagena de Indias, presencial, `14–17 sep 2027` · **Resúmenes hasta:** `9 abr 2027` · **Trabajo completo:** `12 may 2027` · <https://acofi.edu.co/eiei2027/informacion-academica/categorias-de-participacion/>. *(Nota: definir autores definitivos antes del envío).*

> **Título:** *Compensación higroscópica en el borde para evitar falsas alertas LoRaWAN en nodos solares de PM2.5 en clima costero*
>
> En ciudades costeras tropicales como Santa Marta, la humedad relativa nocturna supera con frecuencia el 85 %. Bajo estas condiciones, los sensores ópticos de bajo costo sobreestiman la concentración de material particulado fino ($\text{PM}_{2.5}$) debido al crecimiento higroscópico de las partículas ($\kappa$-Köhler), disparando transmisiones LoRaWAN innecesarias que agotan la batería de nodos autónomos alimentados por energía solar.
>
> Este trabajo presenta **Alisio** (modelo físico **Brisa**), un paquete técnico-científico híbrido que acopla la dinámica de cámara óptica de Nazaroff, la ley higroscópica $\kappa$-Köhler por tramos, un modelo de batería de dos tanques (KiBaM) con histéresis de protección BMS ($3.30\text{ V} / 3.65\text{ V}$) y un relé de alerta LoRaWAN con histéresis ($35/32\ \mu\text{g/m}^3$). Frente a la arquitectura base sin filtro (`brisa-v0`), la versión `brisa-v1` incorpora compensación higroscópica ejecutada directamente en un microcontrolador ESP32-S3 (`DLinear int8`, `6.40 µJ` por inferencia, `7 738×` más económica que transmitir un paquete LoRaWAN de `49.5 mJ`).
>
> Evaluado sobre series horarias reales de la red SISAIRE (`g4t8-zkc3`, `01-Mar-2024 → 31-Dic-2025`) en las estaciones UNIMAG (`2 804` h válidas de `9 822` brutas; `530` h en 2025) y TAYRONA (`2 875` h válidas de `9 829` brutas; `462` h en 2025), e incorporando incertidumbre realista del sensor y del chip ($\sigma_{\text{RH}}=2.0\,\%$, $\sigma_\kappa/\kappa=15\,\%$, $\text{MAE}_{\text{HIL}}=0.58\ \mu\text{g/m}^3$), `brisa-v1` evita `179` de `192` falsas alertas en UNIMAG ($-93.2\,\%$, conservando `65/70` episodios reales) y `208` de `230` en TAYRONA ($-90.4\,\%$, conservando `28/32` episodios reales). En el corte 2025 evita `15` (`7.5`/mes activo) en UNIMAG y `4` (`2.0`/mes activo) en TAYRONA. El modelo cuenta con verificación cruzada entre Python (RK4) y MATLAB R2026b (`ode45`, $\text{MAE}_{V} = 1.47\times 10^{-5}\text{ V}$) y código abierto reproducible con tablero interactivo PWA para toma de decisiones del equipo de monitoreo del campus.

---

## 2. Plan de Artículo Científico (Estructura IMRyD)

- **Título tentativo:** *Edge Hygroscopic Compensation for Event-Triggered LoRaWAN PM2.5 Solar Nodes in Humid Coastal Climates*
- **Revista objetivo (acceso abierto):** *HardwareX* (Elsevier) o *Sensors* (MDPI, sección *Sensor Networks*).
- **Figura principal publicable:** Composición combinando:
  1. [V3_verificacion_brisa_v1_matlab_vs_python.png](file:///home/tensei/ms_maestria/p2_atlas/laminas/V3_verificacion_brisa_v1_matlab_vs_python.png) (verificación cruzada $\times 2$ de la compuerta $\hat{C} = y_{\text{opt}}/g(\text{RH})$ y ahorro de voltaje KiBaM entre `brisa-v0` y `brisa-v1`).
  2. [C1_control_fpic_vs_base.png](file:///home/tensei/ms_maestria/p2_atlas/laminas/C1_control_fpic_vs_base.png) (control adaptativo FPIC `brisa-v1.2` vs. caso base y control clásico con verificación $\times 2$ y robustez $\pm 20\,\%$).

| Sección IMRyD | Contenido y evidencia trazable en el repositorio |
|---|---|
| **Introducción** | Problemática del sesgo higroscópico en sensores ópticos de $\text{PM}_{2.5}$ en el Caribe colombiano y costo energético del radio LoRaWAN frente al cómputo local en ESP32-S3. Contraste con Petters & Kreidenweis (2007) y Manwell & McGowan (1993) (`referencias_MS26_E16.bib`). |
| **Métodos** | Formulación híbrida (`p1_modelo/models/brisa_v0.py`, `brisa_v1.py`, `MS26_E16_02_build_simulink.m`), verificación numérica ×2 (`MS26_E16_06_brisa_v1_validacion.m`, RK4 vs `ode45` vs equilibrio analítico $C^*$) y protocolo de entrenamiento causal `Ridge-ARX (t+1h)` sin fuga temporal (`p1_modelo/auto_trainer.py`). |
| **Resultados** | Barrido de umbrales $\theta \in [25, 45]\ \mu\text{g/m}^3$ sobre UNIMAG (`2 804` h) y TAYRONA (`2 875` h), perfil energético HIL en ESP32-S3 (`data/reales/presupuesto_esp32.csv`) y ensayo calibrado de condensación extrema $\text{RH} > 97\,\%$ (`data/sinteticos/ensayo_condensacion_gt97_trl5.csv`, $\text{MAE} = 1.3857\ \mu\text{g/m}^3$). |
| **Discusión** | Por qué subir el umbral a $40\ \mu\text{g/m}^3$ no sustituye el filtro higroscópico (pierde `52.9 %` de episodios reales en UNIMAG y `65.6 %` en TAYRONA), límites declarados (`RH > 97 %` y degradación térmica KiBaM pendiente de campo TRL 6) y escalabilidad a red ciudadana. |

---

## 3. Divulgación (Post de LinkedIn · Publicado)
- **Publicado (21 dic 2026):** <https://lnkd.in/p/eyra9khW> · respaldo en [Post_LinkedIn_Alisio_E16.md](file:///home/tensei/ms_maestria/p4_ciencia_abierta/divulgacion/Post_LinkedIn_Alisio_E16.md).

---

## 4. Archivo Abierto y DOI Permanente (Zenodo · Emitido)

1. **Estado actual (21 dic 2026):** Repositorio público activo en https://github.com/LNieto-V/alisio-santa-marta con licencias `MIT` (código) y `CC BY 4.0` (documentación/datos), `CITATION.cff` `v1.3.0` y **DOI emitido en Zenodo**.
2. **DOI versión `v1.3.0`:** https://doi.org/10.5281/zenodo.25475261 (`10.5281/zenodo.25475261`)
3. **DOI concepto (todas las versiones):** https://doi.org/10.5281/zenodo.25475260 (`10.5281/zenodo.25475260`)
4. **Cita APA 7:** Nieto Vargas, L. M. (2026). *Paquete Técnico-científico M&S v1 (E16): Nodo AIoT de PM2.5 en Santa Marta — batería, humedad y regla de envío LoRaWAN* (Version v1.3.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25475261
