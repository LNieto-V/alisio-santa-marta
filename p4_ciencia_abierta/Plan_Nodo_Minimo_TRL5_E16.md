# Plan de 1 página · Nodo mínimo TRL 5 (`Alisio · Brisa v1.2`)

> **Hito:** Paso de **TRL 4** (verificado en laboratorio y datos reales SISAIRE) a **TRL 5** (validación en entorno relevante — campus UNIMAG, co-ubicado junto a estación de referencia SISAIRE).  
> **Autor:** Luis Mateo Nieto Vargas (`E16`) · **Ventana de despliegue:** Ene–Feb 2027 (4 semanas) · **Costo total estimado:** **~USD 96 (~405 000 COP)** *(tasa de referencia: 4 200 COP/USD)*.

---

## 1. Objetivo operativo del hito TRL 5
Construir y desplegar **un nodo solar autónomo mínimo** ejecutando **`Brisa v1.2`** (`DLinear int8` en `ESP32-S3` + compuerta higroscópica con histéresis `35/32 µg/m³` + control adaptativo FPIC del periodo LoRaWAN) durante **7 días continuos (`168 h`)** en el campus UNIMAG, co-ubicado junto a la estación oficial SISAIRE para capturar noches húmedas (`HR > 85 %`) y eventos de condensación extrema (`HR > 97 %`).

---

## 2. Lista de materiales (BOM) y presupuesto estimado

| Componente | Especificación mínima recomendada | Función en el nodo | Costo est. (USD) | Costo est. (COP) |
|---|---|---|---:|---:|
| **MCU + LoRaWAN** | `Heltec WiFi LoRa 32 V3` (`ESP32-S3` + `SX1262` 915 MHz) | Inferencia `int8` (`6.40 µJ`), control FPIC y enlace LoRaWAN | 24 | 101 000 |
| **Sensor óptico PM₂.₅** | `Plantower PMS5003` *(alt.: `Sensirion SPS30`)* | Medición óptica cruda `y_opt` (µg/m³) | 18 | 76 000 |
| **Sensor HR / Temp** | `Sensirion SHT31-D` con membrana PTFE (`±2 % HR`) | Medición de humedad relativa `RH` y temperatura `T` | 8 | 34 000 |
| **Batería Li-ion** | Celda 18650 `3.7 V / 3 500 mAh` (`Samsung 35E` o equiv.) + portabatería | Almacenamiento modeledo por KiBaM (`Q_max = 3.5 Ah`) | 9 | 38 000 |
| **Panel solar + BMS** | Panel monocristalino `6 V / 5 W` + cargador (`CN3791` / `TP4056 + DW01A`) | Cosecha solar y corte/reconexión BMS (`3.30 / 3.65 V`) | 18 | 76 000 |
| **Telemetría y carcasa** | Sensor `INA219` ($V_{\text{bat}}, I_{\text{load}}$) + caja IP65 con escudo ventilado | Registro de potencia real y protección contra lluvia/insectos | 19 | 80 000 |
| **Total nodo mínimo** | **Prototipo completo listo para intemperie** | **Validación TRL 5 (7 días / 168 h)** | **96** | **405 000** |

---

## 3. Cronograma (4 semanas · Ene–Feb 2027)

| Semana | Actividad principal | Entregable verificable |
|---|---|---|
| **S1 · Ene 2027** | Adquisición de componentes y pruebas de banco (`SHT31`, `INA219`, inferencia `DLinear int8` en `ESP32-S3`) | Log de banco con latencia/energía medida vs. `presupuesto_esp32.csv` |
| **S2 · Ene 2027** | Integración mecánica en carcasa IP65 ventilada y prueba controlada de descarga BMS (`3.30 / 3.65 V`) | Registro de corte y reconexión real sin daño de batería |
| **S3 · Feb 2027** | Despliegue co-ubicado en campus UNIMAG junto a estación SISAIRE (`7 días / 168 h` continuas) | Archivo CSV completo con esquema `data/campo/plantilla_campo_trl5.csv` |
| **S4 · Feb 2027** | Ejecución automática de `p1_modelo/campo_trl5.py` y actualización de `validacion_campo_trl5.json` | Estado `verificado_campo` en Dashboard P3 y cierre formal TRL 5 |

---

## 4. Criterios medibles de éxito (una semana nocturna con humedad alta)

1. **Cobertura y exposición húmeda:** $\ge 95\,\%$ de horas válidas ($\ge 160 / 168\text{ h}$), incluyendo al menos **3 noches con `HR > 85 %`** (y registro explícito si ocurre condensación `> 97 %`).
2. **Desempeño de alertas:** reducción de falsas alertas nocturnas $\ge 80\,\%$ respecto a la lectura óptica cruda (`brisa-v0`) y sensibilidad $\ge 85\,\%$ en episodios reales $\ge 35\ \mu\text{g/m}^3$.
3. **Exactitud física:** $\text{MAE} \le 3.5\ \mu\text{g/m}^3$ en régimen normal (`HR ≤ 97 %`) y $\text{MAE} \le 6.0\ \mu\text{g/m}^3$ en condensación extrema (`HR > 97 %`).
4. **Autonomía energética:** **0 cortes del BMS** ($V_{\text{bat}} > 3.30\text{ V}$) durante toda la semana bajo control adaptativo FPIC.
