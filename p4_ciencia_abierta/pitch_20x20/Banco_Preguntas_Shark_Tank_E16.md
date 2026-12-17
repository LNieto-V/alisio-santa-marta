# Banco Maestro de Defensa · Feria Shark Tank PROTOPIA (`E16 · Alisio`)

- **Turno:** Turno 12 · Tanque B (`10:06–10:16`, sábado 19 dic)
- **Pedido oficial:** **60 HMP por el 30 % de mi Roadmap** (escalamiento `TRL 5 → TRL 6` el `2026-12-22`).
- **Regla de oro:** Responde siempre con **dato exacto + archivo/prueba que lo respalda + límite honesto**. Nunca inventes mediciones de campo que no existen.

---

## 1. Los 5 Sharks de tu Council (en vivo salen 2 por ruleta: prepárate para los 5)

### 1. Shark Axioma (*Primeros principios · Modelo + Roadmap de Evolución*)
- **Pregunta literal:** *«¿Qué supuesto de tu modelo, si resulta falso, lo derrumba? ¿Qué versión de tu Roadmap (v1→v2→v3) lo corrige y qué cambia en las ecuaciones?»*
- **Respuesta lista (35 s):**
  > *«El supuesto más sensible es **S1** (`p1_modelo/supuestos.md`): acotar la actividad de agua en $a_w \le 0.97$ en la ley $\kappa$-Köhler por tramos. Si en una madrugada de lluvia o niebla densa en Santa Marta la humedad supera el 97 % y condensa agua sobre el lente óptico, $1/(1-a_w)$ diverge y la lectura real se distorsiona (`MAE = 1.3857 µg/m³` en nuestro ensayo TRL 5 vs `0.0` en régimen nominal). Además, el supuesto **S2** asume parámetros KiBaM constantes sin degradación térmica (`degradacion_bateria_termica = null`). En el Roadmap (`p1_modelo/roadmap.md`), **`v2`** introduce validación en campo para $\text{RH} > 97\%$ y ajuste térmico de la capacidad $Q_{\max}(T)$ y conductancia $k(T)$ del KiBaM; y **`v3`** conecta esa corrección a la Sombra Digital horaria (TRL 6).»*
- **Repregunta posible:** *«¿Y por qué no usaste $\kappa$-Köhler continuo desde el principio?»*
  > *«Lo comparamos explícitamente con `lit-Petters2007` en `registry.py`. El continuo sobreestima `y_opt` en `MAE = 2.1849 µg/m³` respecto a la calibración por tramos (`RH_sw = 85 %`) en la ventana real de UNIMAG porque a baja humedad las partículas aún no deliquescen igual.»*

### 2. Shark Épsilon (*Contrarian · V&V · Atlas de Simulación Dinámica*)
- **Pregunta literal:** *«Muéstrame que "Inanición energética (el nodo deja de sostenerse)" no es un artefacto numérico: ¿coinciden la vía analítica y la numérica, con qué error y con qué paso o tolerancia?»*
- **Respuesta lista (35 s):**
  > *«Lo verificamos por cuatro vías independientes en `tests/test_p3_4_metricas.py` y MATLAB:*
  > *1) Equilibrio analítico exacto de Nazaroff $C^* = \frac{P a}{a + k_d} C_{\text{out}}$ frente a RK4: error absoluto `0.0` (`< 1e-3`).*
  > *2) Paridad cruzada entre dos motores distintos: Python `RK4` (`solver.py`) frente a MATLAB R2026b `ode45` (`RelTol=1e-7, AbsTol=1e-9` en `MS26_E16_06_brisa_v1_validacion.m`): $\text{MAE}_{C} = 2.39\times 10^{-4}\ \mu\text{g/m}^3$ y $\text{MAE}_{V_{\text{bat}}} = 1.47\times 10^{-5}\text{ V}$ con `0` diferencias en alertas.*
  > *3) Sensibilidad de paso $h = 0.05\text{ h}$ vs $h/2 = 0.025\text{ h}$: diferencia máxima $\Delta V = 0.000951\text{ V}$ (`< 1 mV`).*
  > *4) Barrido ida y vuelta de $\theta_{\text{al}} \in [25, 45]$ simétrico (`ida_vuelta_simetrico = true`, `19/19` casos `R = 1.0`).»*

### 3. Shark Capital (*Ejecutor · TRL · Dashboard + Roadmap TRL*)
- **Pregunta literal:** *«Tu dashboard promete "Regla de envío que maximiza autonomía sin perder episodios reales de PM2.5". ¿En qué TRL está hoy, qué métrica de desempeño lo prueba y qué hito lo sube un nivel antes del 22 de diciembre?»*
- **Respuesta lista (35 s):**
  > *«Hoy está en **TRL 5** (`trl.json`), respaldado por 5 evidencias reales en el repositorio y 17/17 pruebas automáticas en verde. La métrica de **utilidad** (`metricas.json`) lo prueba con datos oficiales SISAIRE: en UNIMAG (`2 804` h) `brisa-v1` evita las `192` falsas alertas de `v0` (`230` en TAYRONA) con **`0` episodios reales perdidos**; y en la semana húmeda evita `26` horas de transmisión falsa elevando $V_{\min}$ de `3.7779 V` a `3.8400 V`. El hito al **22 de diciembre (TRL 6)** es alimentar nuestra Sombra Digital (`/en-vivo/`) cada hora desde un nodo ESP32-S3 físico en UNIMAG sin intervención manual.»*

### 4. Shark Ágora (*Expansionista · Ciencia abierta · Portafolio*)
- **Pregunta literal:** *«¿Cuál es tu figura publicable, en qué revista, evento o blog la defiendes, y dónde están el código y los datos abiertos (licencia, DOI)? Piensa en "Colisión con la saturación de la batería (borde)".»*
- **Respuesta lista (35 s):**
  > *«Mi figura principal combina la verificación cruzada `V3_verificacion_brisa_v1_matlab_vs_python.png` (ahorro energético al filtrar noches húmedas) con el diagrama de bifurcación de borde `A5` / colisión con saturación $H_{\text{sat}} = 0.143\text{ Wh/ciclo}$ (donde más panel solar ya no aporta autonomía). El plan IMRyD (`p4_ciencia_abierta/ponencia_y_articulo_E16.md`) apunta a **HardwareX** o **Sensors** y a ponencia nacional de IoT. Todo el código y los datos están abiertos en `https://github.com/LNieto-V/alisio-santa-marta` bajo licencias **MIT** (código) y **CC BY 4.0** (datos/docs), con `CITATION.cff` listo para emitir el **DOI en Zenodo** al cerrar el release `v1.1.0` el 22 de diciembre.»*

### 5. Shark Faro (*Outsider que decide · Coordinadora de monitoreo del campus*)
- **Pregunta literal:** *«Me pongo en los zapatos de: Equipo de monitoreo de calidad del aire del campus (regla de envío del ESP32-S3). Con lo que tienes hoy, ¿qué decisión me recomiendas, qué riesgo asumo si te equivocas y cómo me lo explicas sin ecuaciones?»*
- **Respuesta lista (35 s):**
  > *«Te recomiendo programar el umbral en **`35 µg/m³` con histéresis de `3 µg/m³` activando el filtro de humedad en el chip (`Brisa v1`)**, en lugar de subir el umbral a `40` para ahorrar batería. Sin ecuaciones: cuando hay brisa marina nocturna, las gotitas de agua inflan el polvo como una esponja y el sensor cree que hay humo; nuestro chip corrige ese efecto gastando `7 738` veces menos energía que enviar una alerta falsa por radio. **¿Qué riesgo asumes?** Si ocurre condensación extrema (`RH > 97 %`) con gotas sobre el lente o envejecimiento térmico de la batería, todavía tenemos un error de ensayo de `1.39 µg/m³` y no tenemos la degradación térmica medida en campo; por eso el tablero marca ese campo en ámbar ("por calcular") y nuestro hito del 22 de diciembre lo mide en el campus.»*

---

## 2. Las 10 Preguntas Difíciles de Demonios (y cómo responderlas sin titubear)

1. **«¿Por qué el sesgo de `brisa-v1` en `RH >= 85 %` te da exactamente `0.0 µg/m³`? ¿No es trampa usar la misma fórmula inversa?»**
   > *«Excelente observación: en simulación nominal (`RH <= 97 %`), `brisa-v1` aplica la inversa exacta $y_{\text{opt}}/g(\text{RH})$ sobre la planta determinista, por eso da `0.0`. Pero cuando inyectamos ruido y condensación extrema (`RH > 97 %`) en el ensayo TRL 5 (`ensayo_condensacion_gt97_trl5.csv`), el error real sube a **`1.3857 µg/m³`**. Por eso mantenemos ambos números separados y declarados.»*

2. **«Tu modelo `Ridge-ARX` tiene `R² = 0.3146` en `UNIMAG_Test`. ¿No es muy bajo para predecir PM2.5?»**
   > *«Sí, y es honesto: `R² = 0.3146` (`MAE = 3.91 µg/m³`) refleja que las ráfagas de viento o quemas puntuales a 1 hora vista tienen alta estocasticidad sin variables exógenas de tráfico. Pero el corazón de nuestra decisión **no** depende de predecir picos futuros con `R² = 0.9`, sino de corregir en tiempo real el sesgo higroscópico óptico en el nodo (`brisa-v1`).»*

3. **«El ensayo de condensación TRL 5 dice `"simulado": true`. ¿Entonces sigues en TRL 4 o ya estás en TRL 5?»**
   > *«En **evaluación estricta de hardware en campo**, estamos en transición `TRL 4 → TRL 5`: la Ficha T2 nos puso `TRL 4` como evidencia inicial y `TRL 5` como meta de Feria. Validamos el algoritmo frente a un ensayo calibrado de condensación extrema sobre estadística real de UNIMAG (`7` h con `RH > 97 %`) y dejamos el banner explícito de **"Ensayo simulado"** en `/campo-trl5/` hasta conectar el nodo físico en TRL 6. Más vale un TRL honesto que uno inflado.»*

4. **«¿Por qué `degradacion_bateria_termica` está en `null`?»**
   > *«Regla de integridad del Paquete (`AGENTS.md`): toda métrica que requiera medición física no observada permanece en `null` ("por calcular") en lugar de inventar una curva térmica. Se mide en campo en la ventana TRL 6.»*

5. **«Si falla el sensor de humedad (`DHT22`/`SHT31`) en el nodo, ¿tu filtro `brisa-v1` colapsa?»**
   > *«Buen punto de diseño: en `solver.py` y `sisaire.ts` acotamos `RH` al intervalo físico `[0, 97] %` y si falta el dato usamos respaldo seguro (`fallback = 75 %`, equivalente a `brisa-v0` conservador) sin producir `NaN` ni apagar el relé.»*

6. **«¿Qué es peor para salud pública: una falsa alerta o una hora ciega cuando el BMS corta en `3.30 V`?»**
   > *«Una hora ciega durante un episodio real es más grave que una falsa alerta aislada. Precisamente por eso `brisa-v1` evita `26` transmisiones falsas en la semana húmeda para mantener el voltaje por encima de `3.84 V` (lejos del corte BMS de `3.30 V`) y **garantizar** que el nodo esté despierto cuando ocurra un episodio real.»*

7. **«¿Por qué en tu repositorio hay MATLAB `v0` y también `v1`, además de Python y una web Astro?»**
   > *«MATLAB/Simulink (`MS26_E16_02` y `06`) es nuestro laboratorio de verificación independiente (`ode45` + simbólico); Python (`p1_modelo/` + `tests/`) automatiza el registro de versiones y las 17 pruebas reproducibles; y `alisio-web/` expone el tablero público PWA conectado a `datos.gov.co`. La fuente de datos (`data/`) y los JSON (`p3_dashboard/data/`) son únicos para no duplicar parámetros.»*

8. **«¿Qué aportó tu bina (`E02`) realmente a tu tablero?»**
   > *«En la prueba cruzada, Camilo (`E02`) señaló que faltaba mostrar explícitamente la magnitud del error calculado ($y_{\text{opt}} - \text{PM}_{2.5\text{ real}}$) y el punto del error más alto con su humedad relativa. Lo implementamos en la versión `v1.1.0-rc` tanto en `/en-vivo/` como en `/laboratorio/`.»*

9. **«En `metricas.json`, ¿por qué el `MAE V_bat vs Simulink` de `brisa-v1` (`0.04861 V`) es mayor que el de `brisa-v0` (`0.00287 V`)?»**
   > *«Porque la referencia guardada en `ventana_real_unimag_7d.csv` viene del Simulink `v0` (que transmitía `26` falsas alertas). En `brisa-v1`, al ahorrar esas `26` transmisiones, la batería se mantiene `~49 mV` más alta que `v0`. Frente a nuestro nuevo script MATLAB `v1` (`MS26_E16_06_brisa_v1_validacion.m`), la diferencia es `1.47e-5 V` (`0.015 mV`).»*

10. **«¿Qué decidiste tú frente a lo que hizo la IA?»**
    > *«Yo impuse usar datos reales de SISAIRE desechando series sintéticas, elegí el fenómeno único del relé nocturno por encima de un modelo sobrecargado, exigí paridad MATLAB `v1` + reevaluación independiente por versión, eliminé el modo dual del tablero y definí el pedido TRL. Todo está auditado por versión en `p4_ciencia_abierta/declaracion_ia.md`.*»

---

## 3. Guion Cronometrado 20×20 (`6 min 40 s` = 20 láminas × 20 s)

| Láminas | Tiempo | Contenido clave | Shark objetivo |
|---|---|---|---|
| **1–2** | `0:00–0:40` | Gancho en Santa Marta (niebla nocturna a las 2 a. m.) + Pregunta Faro en 1 línea + Quién decide (`Equipo campus UNIMAG`). | **Faro** |
| **3** | `0:40–1:00` | El pedido: **`60 HMP por el 30 % de mi Roadmap`** (escalar `TRL 5 → TRL 6` al 22 dic). | **Capital** |
| **4–7** | `1:00–2:20` | Ecuaciones (`Nazaroff + κ-Köhler + KiBaM + relé 35/32`), tabla de supuestos (`S1`–`S4`) y evolución `v0 → v1 → v2 → v3`. | **Axioma** |
| **8–11** | `2:20–3:40` | Atlas: relé nocturno + `H_min=0.05` / `H_sat=0.143`; verificación ×2 Python RK4 vs MATLAB `ode45` (`1.47e-5 V`) y barrido ida/vuelta. | **Épsilon** |
| **12–15** | `3:40–5:00` | Demo viva en `https://lnieto-v.github.io/alisio-santa-marta/`: `/` semáforo, `/en-vivo/` con pico de error (bina `E02`), `/laboratorio/` `v0` vs `v1` (`192→0` falsas alertas), `/metricas/` y `/roadmap/`. | **Capital + Faro** |
| **16–17** | `5:00–5:40` | Ciencia abierta: figura publicable `V3 + A5`, plan IMRyD (*Sensors*/*HardwareX*), repo MIT/CC-BY y plan DOI Zenodo. | **Ágora** |
| **18** | `5:40–6:00` | Riesgos y límites honestos: `RH > 97 %` (ensayo simulado) y degradación térmica en `null` hasta campo TRL 6. | **Épsilon** |
| **19** | `6:00–6:20` | Por qué este Council (1 frase de valor para Axioma, Épsilon, Capital, Ágora y Faro). | **Todos** |
| **20** | `6:20–6:40` | Cierre: reiterar pedido (`60 HMP / 30 %`) y la decisión que habilita hoy para el ESP32-S3. | **Faro** |
