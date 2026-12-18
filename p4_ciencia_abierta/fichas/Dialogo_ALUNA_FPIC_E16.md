# Diálogo Socrático ALUNA IA · Control y Optimización con FPIC (`E16`)

> **Método PROTOPIA:** Predigo · Contrasto · Decido · Implemento · Explico  
> **Técnica:** FPIC — Control por Inducción al Punto Fijo (Angulo y Taborda, 2017)  
> **Caso:** Nodo AIoT solar de $\text{PM}_{2.5}$ en Santa Marta (`brisa-v1.2`)

---

## Ronda 1 · Predigo (Cabeza)
- **ALUNA IA:** Si no intervienes el ritmo de envío en una racha de días nublados y dejas un envío fijo rápido, ¿qué predices que ocurrirá con la batería y qué variable miraría el equipo del campus?
- **Mi respuesta:** Si el nodo transmite fijo cada `15 min` durante una semana nublada, la batería descargará por debajo de `3.30 V` y el BMS cortará el sistema varias veces. Quien decide en el campus miraría cuántos cortes o apagones sufre el nodo y qué porcentaje de carga conserva a medianoche (`SoC`).
- **Retroalimentación (qué estuvo claro / qué sonó débil / sugerencia):** Claro el efecto físico sobre los cortes BMS; faltaba acotar el escenario solar específico (`30 %` de cosecha media de UNIMAG + caída `-20 %` en días 11–15).

## Ronda 2 · Contrasto (Cabeza)
- **ALUNA IA:** ¿Tu perilla candidata (`T(k)`, periodo de envío LoRaWAN) de verdad se puede mover en el `ESP32-S3`, cuánto cuesta y qué la limita?
- **Mi respuesta:** Sí, en el firmware del `ESP32-S3` es un temporizador de sueño profundo (`deep-sleep`). Cambiar `T(k)` no cuesta energía adicional en cómputo (`DLinear int8` solo gasta `6.40 µJ`), pero sí está limitado físicamente entre `10 min` (para permitir calentamiento óptico del sensor y respetar ciclo de trabajo LoRaWAN) y `120 min` (para no perder continuidad horaria), manteniendo siempre el disparo inmediato por evento si $\hat{C} \ge 35\ \mu\text{g/m}^3$.
- **Retroalimentación:** Buena separación entre costo de cómputo y límites reales del sensor óptico; mantener explícito que la alerta por evento sigue activa.

## Ronda 3 · Decido (Manos)
- **ALUNA IA:** ¿Cuál es el mapa discreto de tu sistema entre ciclos y cuál es el punto fijo deseado $x^*$ y $\hat{u}^*$?
- **Mi respuesta:** Tomé el mapa diario de carga a medianoche (Poincaré): $q(k+1) = P(q(k), T(k))$. Fijé como punto de operación deseado $\text{SoC}^* = 65\,\%$ ($q^* = 2.275\text{ Ah}$), que se sostiene en equilibrio neutro con un periodo estacionario $T^* = 45.67\text{ min}$.
- **Retroalimentación:** Mapa y equilibrio bien definidos desde el balance energético real de UNIMAG.

## Ronda 4 · Implemento (Manos)
- **ALUNA IA:** ¿Cómo calculas $\lambda$ en $q^*$, qué $N$ eliges con FPIC y cómo verificas $\times 2$ y robustez $\pm 20\,\%$?
- **Mi respuesta:** El controlador proporcional agresivo tiene $\lambda_{\text{open}} = -1.60$ (oscila en periodo-2). Con FPIC $T(k) = (\hat{T}(q(k)) + N T^*)/(N + 1)$, el criterio $N > \max|\lambda| - 1 = 0.60$ se cumple con holgura eligiendo $N = 3$, dando $\lambda_{\text{FPIC}} = 0.3485$ ($|\lambda| < 1$). Verifiqué $\times 2$ comparando $\lambda$ analítico vs diferencias finitas ($|\Delta\lambda| \le 4.9\times 10^{-10}$) y el jacobiano $2\times 2$ KiBaM RK4 ($0.3485 < 1$), más 7 escenarios de robustez $\pm 20\,\%$ (`6/7` sin cortes vs `0/7` en el caso base, declarando honestamente el límite cuando se acumulan `-20 %` solar permanente y nubosidad).
- **Retroalimentación:** Verificación doble sólida y límite honesto bien explicado.

## Ronda 5 · Explico (Corazón)
- **ALUNA IA:** Ponte en los zapatos del equipo del campus: ¿qué gana, qué arriesga y prefiere control puro u optimización con restricción?
- **Mi respuesta:** Gana continuidad de servicio (`0` cortes de batería frente a `5` en el caso base fijo) y transiciones `4×` más suaves (`±8.26 min` vs `±33.72 min` del control P), sin perder ni un episodio real de $\text{PM}_{2.5}$. Arriesga espaciar un poco las lecturas de rutina en días muy nublados (`~54 min` promedio). Prefiere **optimización con control**: maximizar autonomía suavizando la carga sin perder alertas reales.
- **Retroalimentación:** Decisión alineada con el usuario real del campus.

---

## Pregunta Faro de control (una línea)
> **Mantener la carga de la batería solar por encima del corte del BMS (`3,30 V`; zona objetivo `SoC ≈ 65 %`) moviendo el periodo de envío LoRaWAN `T(k)` con control FPIC (`T* = 45,7 min`, `N = 3`) y la compuerta higroscópica en el chip (`6,40 µJ/inferencia`), para que el equipo de monitoreo del campus decida una regla segura en el `ESP32-S3` sin perder episodios reales de `PM2.5`.**
