# Modelo Semilla V0 — Calibración con Datos Reales SISAIRE, Simulink Autocontenido y Puente ESP32-S3 (`MS26_S16`)

> **Proyecto:** *Sistema de Inteligencia Artificial Embebida para la Predicción Temprana de $\text{PM}_{2.5}$ en Nodos Sensores Autónomos*  
> **Investigador:** Luis Mateo Nieto Vargas (`MS26_S16` · Tríada T5 / Bina B8) · `M&S 2026-II` · Universidad del Magdalena

---

## Estructura del Directorio

- `matlab/`
  - `MS26_S16_00_datos_y_entrenamiento.m`: Carga datos reales horarios de CORPAMAG/SISAIRE (`UNIMAG` y `TAYRONA`), calibra $(\rho, q_w, a+k_d)$, entrena `Linear-ARX`, `Ridge-ARX` y `Tree-ARX` ($t+1\text{ h}$) sin fuga de datos, y extrae 3 ventanas reales de 7 días (`R1`, `R2`, `R3`) + `V0_entrenamiento_datos_reales.png`.
  - `MS26_S16_01_analisis_simbolico.m`: Equilibrios, jacobianos, valores propios, sensibilidad $\kappa$-Köhler y barrido del mapa $(E_n, v_n)$ con los parámetros calibrados de `UNIMAG`.
  - `MS26_S16_02_build_simulink.m`: Construye `simulink/MS26_S16_Nodo_PM25_Semilla.slx` **autocontenido** (todos los parámetros y series de tiempo viven en el `ModelWorkspace` interno del `.slx`), simula `R1`, `R2`, `R3`, verifica contra `ode45` y exporta `A0`, `A5` y `V1`.
  - `MS26_S16_03_Atlas_codim1.m`: Láminas `A1` y `A2` calibradas con datos reales + pruebas de artefacto numérico ($2\times$ transitorio y $\Delta t / 2$).
  - `MS26_S16_04_Atlas_codim2.m`: Mapas de calor `A3` ($150\times 150$) y `A4` ($120\times 120$).
  - `MS26_S16_05_puente_esp32.m`: Exporta `datos_reales/ventana_real_unimag_7d.csv` y cruza con latencias reales en `esp32_hil_comparison.csv` (`presupuesto_esp32.csv` y `V2`).
- `simulink/MS26_S16_Nodo_PM25_Semilla.slx`: Abre y corre directamente en Simulink sin necesidad de ejecutar scripts previos.
- `datos_reales/`: Series horarias pivotadas (`unimag_horario.csv`, `tayrona_horario.csv`), métricas de entrenamiento, ventana real de 7 días y presupuesto ESP32.
- `docs/Informe_Modelo_Semilla_MS26_S16.pdf`: Informe técnico completo (14 páginas, lenguaje claro y cercano con referencias APA 7 + DOI vía `referencias_MS26_S16.bib`).
- `entregables_html/`:
  - `Ficha_T0_S16_Luis_Nieto_COMPLETA.html`: Ficha T0 diligenciada en sus 42 campos editables.
  - `Bitacora_y_Grafo_W1-3_MS26_S16.html`: Bitácora de las 5 estaciones W1-3 con el Grafo de Conocimiento en HD y referencias.
  - `Dashboard_Interactivo_MS26_S16.html`: Dashboard interactivo autocontenido (simulador en vivo, datos reales SISAIRE, scripts MATLAB/Simulink, tabla ESP32-S3 y grafo).

## Reproducción en MATLAB R2026b

```bash
/usr/local/MATLAB/R2026b/bin/matlab -batch "
  run('matlab/MS26_S16_00_datos_y_entrenamiento.m');
  run('matlab/MS26_S16_01_analisis_simbolico.m');
  run('matlab/MS26_S16_02_build_simulink.m');
  run('matlab/MS26_S16_03_Atlas_codim1.m');
  run('matlab/MS26_S16_04_Atlas_codim2.m');
  run('matlab/MS26_S16_05_puente_esp32.m');
"
```
