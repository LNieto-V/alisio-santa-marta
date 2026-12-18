# Guion Final · Feria Shark Tank PROTOPIA (`MS26_E16`)

- **Proyecto:** **Alisio** *by VeltSystem* (modelo **Brisa `v1.2.0`**) · `un paquete M&S 2026-II · PROTOPIA`
- **Turno:** Turno 12 · Tanque B (`10:06–10:16`, sábado 19 de diciembre de 2026)
- **Autor:** Luis Mateo Nieto Vargas (`E16`) · Tríada T6 (`E09`, `E16`, `E10`) · Bina 5 (`E16 + E02`)
- **Fenómeno central (foco único):** El **relé de alerta LoRaWAN en noches húmedas** ($\text{RH} \ge 85\,\%$).

---

## 1. Estructura del Pitch (6 minutos + 4 minutos de preguntas)

### Minuto 0:00–0:45 · El problema real en Santa Marta
> *«Imaginen un sensor solar vigilando el aire de Santa Marta de noche. A las 2 de la mañana el aire está limpio, pero la humedad del mar pasa del 85 %. Las gotitas de agua hinchan las partículas de polvo y el sensor óptico cree que hay un incendio. Sin filtro, el nodo grita alertas falsas por radio y se queda sin batería.»*

### Minuto 0:45–1:45 · Identidad y decisión (34 palabras)
> *«Para el equipo de monitoreo del campus que decide la regla de envío del ESP32-S3, **Alisio** estima autonomía y falsas alertas en noches húmedas frente a modelos KiBaM/κ-Köhler clásicos, verificado con datos oficiales de SISAIRE.»*

### Minuto 1:45–3:15 · El fenómeno central y la evidencia real (sin rodeos)
Mostrar la gráfica de `UNIMAG` y la tabla de umbrales en **`alisio-web/` (`/metricas/`)**:
- En `UNIMAG` (`2 804` horas reales), hubo **`70` horas de episodios reales** ($\text{PM}_{2.5} \ge 35\ \mu\text{g/m}^3$).
- Un nodo sin filtro (`Brisa v0`) disparó **`192` falsas alertas** por humedad.
- **¿Qué pasa si alguien sube el umbral a `40 µg/m³` para ahorrar batería?** Sigue teniendo **`157` falsas alertas** y **pierde `37` de `70` episodios reales (52.9 %)**; en `TAYRONA` (0-shot, `2 875` h) pierde **`21` de `32` (65.6 %)**.
- **Con `Brisa v1` en `θ = 35 µg/m³`:** corrige la humedad en el borde con `DLinear int8` en el ESP32-S3 (`6.40 µJ` por inferencia frente a `49.5 mJ` de transmitir por LoRaWAN: **`7 738×` más barato**), logrando **`0` falsas alertas** y **`0` episodios reales perdidos**.

### Minuto 3:15–4:45 · Demo en vivo en `alisio-web/` y Control FPIC (`v1.2`)
1. Abrir **`/` (`Hoy`)**: mostrar el **Semáforo del Aire en vivo** conectado a `datos.gov.co` (`g4t8-zkc3`, `UNIMAG`).
2. Abrir **`/en-vivo/`**: mostrar la serie oficial y la curva de error por humedad con su **pico máximo y `% RH`** (sugerencia de bina `E02`).
3. Abrir **`/control/` (`M4`)**: mostrar cómo el control suave **FPIC (`N = 3`)** evita los **5 cortes de batería** del caso base fijo (`15 min`) en semanas nubladas, estabilizando el ritmo en `45.7 min` (`|λ| = 0.3485 < 1`).
4. Abrir **`/campo-trl5/`**: mostrar el ensayo preliminar bajo condensación extrema (`RH > 97 %`) y la declaración honesta **TRL 4 verificado → meta TRL 5**.

### Minuto 4:45–6:00 · Cierre y pedido al Tanque (TRL 4 → meta TRL 5 / TRL 6)
> *«Hoy Alisio está en **TRL 4 verificado** en laboratorio, datos reales SISAIRE, paridad Python/MATLAB R2026b y **20 pruebas automáticas en verde**, con un ensayo calibrado preliminar como meta hacia **TRL 5**. Para confirmar **TRL 5** y llegar a **TRL 6** este martes 22 —con el nodo físico alimentando nuestra Sombra Digital en el campus UNIMAG— solicitamos **Horas-Mentor PROTOPIA** para instrumentar la ventana de campo y validar condensación real `> 97 % RH` sin intervención manual.»*

---

## 2. Banco de Respuestas Rápidas (4 minutos de preguntas)

1. **«Si subes el umbral a 40 µg/m³, ¿cuántas alertas reales dejas de dar?»**  
   *«En UNIMAG pierdes 37 de 70 horas reales (52.9 %) y aún te quedan 157 falsas alarmas por niebla. En Tayrona pierdes 21 de 32 (65.6 %). Por eso no se sube el umbral: se filtra la humedad en el chip.»*
2. **«¿Cuánto cuesta computar ese filtro en el ESP32-S3?»**  
   *«Medido en hardware real con `DLinear int8`: `6.40 µJ` por inferencia, `7 738` veces menos que enviar un solo paquete LoRaWAN (`49.5 mJ`).»*
3. **«¿Cómo sé que tu modelo no tiene artefactos numéricos?»**  
   *«Está verificado por dos vías: equilibrio analítico exacto frente a RK4 (error `< 1e-3`), `Simulink` vs `ode45` (`2.78 µV`), paso `h` vs `h/2` (`< 1 mV` en `V_bat`) y barrido ida/vuelta simétrico.»*
4. **«¿Qué pasa si la humedad supera el 97 % y hay gotas sobre el lente?»**  
   *«Lo declaramos abiertamente como límite de v0/v1/v1.2: hoy tenemos un ensayo simulado preliminar (TRL 4 verificado hacia meta TRL 5), y nuestro pedido de mentoría es validar esa condensación con el nodo físico en campo.»*
5. **«¿Quién decide con esto y cómo lo usa un ciudadano común?»**  
   *«El equipo de monitoreo del campus decide qué regla de envío programar en el ESP32-S3 desde `/metricas/`, `/laboratorio/` y `/control/`; cualquier vecino o estudiante puede instalar la app (PWA) y consultar `/` o `/manual/` en lenguaje sencillo.»*
