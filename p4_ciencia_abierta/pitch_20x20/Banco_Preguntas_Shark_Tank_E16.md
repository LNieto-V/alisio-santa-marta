# Guía de Respuestas Claras · Feria Shark Tank PROTOPIA (`E16 · Alisio`)

- **Turno:** Turno 12 · Tanque B (`10:06–10:16`, sábado 19 de diciembre)
- **Pedido:** **60 horas de mentoría (HMP) por el 30 % de mi hoja de ruta** (pasar de pruebas calibradas a tener el sensor real conectado en el campus el 22 de diciembre).
- **Idea central en 10 segundos:** *«En las noches húmedas de Santa Marta, las gotitas del mar hinchan el polvo y hacen creer al sensor que hay humo. Alisio filtra esa neblina dentro del chip para no mandar alertas falsas y cuidar la batería solar.»*

---

## 1. Respuestas para los 5 Jurados (Sharks) — listas para hablar en voz alta

### 1. Shark Axioma *(Pregunta qué parte del modelo podría fallar y cómo se corrige)*
> *«El punto más delicado está cuando la humedad en Santa Marta pasa del **97 %**, por ejemplo en una madrugada con lluvia o neblina muy espesa. Ahí se pueden formar gotas directamente sobre el lente del sensor y nuestra corrección matemática ya no alcanza igual: en nuestro ensayo extremo el error sube de cero a **1.39 puntos**. También asumimos por ahora que el calor no desgasta la batería con el tiempo. En la siguiente versión (**v2**) medimos esa neblina extrema y el desgaste por calor directamente en el campus, y en la **v3** eso se ajusta solo cada hora.»*
- *(Si te piden el dato técnico: supuestos `S1` y `S2` en `p1_modelo/supuestos.md` y evolución en `roadmap.md`).*

### 2. Shark Épsilon *(Pregunta cómo sabes que el apagado de batería es real y no un error de cálculo)*
> *«Lo comprobamos de cuatro maneras distintas para estar 100 % seguros de que no es un fallo de programación. Primero, comparamos el cálculo del computador contra la fórmula exacta hecha a mano y dio prácticamente cero diferencia. Segundo, montamos exactamente el mismo problema en dos programas distintos — **Python y MATLAB** — y ambos dieron los mismos voltajes con una diferencia minúscula de centésimas de milivoltio, y exactamente las mismas alertas. Tercero, redujimos el paso de cálculo a la mitad y el resultado no cambió. Y cuarto, probamos subir y bajar el umbral de alerta y el sistema respondió de forma simétrica.»*
- *(Si te piden el dato técnico: `MAE_Vbat = 1.47e-5 V` en `MS26_E16_06_brisa_v1_validacion.m`, `ΔV < 1 mV` en paso `h/2` y `19/19` pruebas en `metricas.json`).*

### 3. Shark Capital *(Pregunta qué nivel de madurez tienes hoy y cómo subes antes del 22 de diciembre)*
> *«Hoy estamos en **nivel 5 (TRL 5)** porque probamos el sistema con datos oficiales reales de Santa Marta y un ensayo calibrado de humedad extrema, con **17 pruebas automáticas en verde**. ¿Qué demuestra que funciona? Con los datos reales de la Universidad del Magdalena, el sensor sin filtro habría mandado **192 falsas alertas** por neblina; con Alisio bajamos a **cero falsas alertas** sin perder ni un solo episodio real de contaminación, y en la semana más húmeda la batería se mantuvo más cargada (`3.84 V` frente a `3.78 V`). La meta para el **22 de diciembre (nivel 6)** es conectar el sensor físico del campus para que envíe datos reales cada hora al tablero sin intervención humana.»*

### 4. Shark Ágora *(Pregunta cuál es tu figura principal, dónde la publicas y dónde está todo abierto)*
> *«Nuestra imagen principal muestra dos cosas muy claras: cómo el filtro evita que el sensor gaste batería en noches húmedas y en qué punto poner un panel solar más grande deja de servir porque la batería ya se llenó del todo. Con eso planeamos enviar un artículo abierto a revistas de sensores como **HardwareX** o **Sensors**. Todo el código, los datos y la aplicación web ya son públicos en **GitHub** con licencia abierta, y el 22 de diciembre cerramos la versión final para generar su identificador permanente en **Zenodo** (DOI).»*
- *(Si te piden los nombres: láminas `V3` y `A5` en `p2_atlas/laminas/` y plan en `ponencia_y_articulo_E16.md`).*

### 5. Shark Faro *(Se pone en los zapatos del equipo del campus: ¿qué decido hoy y qué riesgo corro?)*
> *«La recomendación para el equipo del campus es clara: dejar la alerta en **35** y **activar el filtro de humedad de Alisio dentro del chip**, en lugar de subir el límite a 40 para ahorrar batería. En palabras sencillas: el agua del mar en la noche engaña al sensor común, y nuestro filtro corrige ese engaño gastando **más de 7 700 veces menos energía** que mandar una alerta por radio. ¿Cuál es el riesgo honesto? Si cae una lluvia muy fuerte por encima del 97 % de humedad o la batería se calienta mucho, aún nos falta medirlo en campo real; por eso el tablero muestra en ámbar lo que falta por calcular hasta el 22 de diciembre.»*

---

## 2. Las 10 Preguntas Difíciles (y respuestas claras y honestas)

1. **«¿Por qué dices que el error en noches húmedas baja a `0.0`? ¿No suena demasiado perfecto?»**
   > *«Buena pregunta: da cero en condiciones normales porque usamos la fórmula inversa exacta sobre un modelo limpio. Pero cuando metemos humedad extrema por encima del 97 % con ruido real, el error sube a **1.39 puntos**. Por eso mostramos ambos números en el tablero y nunca ocultamos ese límite.»*

2. **«Tu predictor de la próxima hora tiene un ajuste (`R²`) de 0.31. ¿Eso no es bajito?»**
   > *«Sí, es totalmente honesto: predecir cómo estará el aire dentro de una hora solo con datos del propio sensor es difícil porque el viento cambia de golpe. Pero nuestra decisión principal **no** depende de adivinar el futuro, sino de limpiar la lectura **en el instante actual** para no mandar falsas alertas por neblina.»*

3. **«El ensayo de humedad extrema dice "simulado". ¿Entonces ya estás en TRL 5 o sigues en TRL 4?»**
   > *«Estamos justo en el puente entre **TRL 4 y TRL 5**: la lógica y las pruebas con datos oficiales reales de la ciudad ya están validadas, pero la prueba de lluvia extrema (> 97 %) se hizo con datos calibrados y por eso el tablero tiene un aviso claro de **"Ensayo simulado"**. Preferimos ser 100 % transparentes antes que inflar el nivel.»*

4. **«¿Por qué hay un cuadro que dice "por calcular" en el tablero?»**
   > *«Porque todavía no hemos medido cómo el calor de Santa Marta desgasta la batería física en campo. En lugar de inventar un número bonito, lo dejamos marcado como pendiente hasta conectarlo en TRL 6.»*

5. **«¿Qué pasa si se daña el sensor de humedad? ¿Alisio deja de avisar si hay un incendio real?»**
   > *«No, nunca deja de avisar. Si el sensor de humedad falla o manda un dato raro, el programa usa un valor seguro de respaldo y sigue vigilando el aire para no dejar ciega la alerta.»*

6. **«¿Qué es más peligroso: una falsa alerta o que el equipo se quede apagado unas horas?»**
   > *«Que el equipo se apague durante una contaminación real es mucho más grave. Justamente por eso quitamos las 26 falsas alertas de la semana húmeda: así cuidamos la batería para que el sensor **siempre esté despierto** cuando ocurra un episodio de humo real.»*

7. **«¿Por qué tienes código en MATLAB, en Python y además una página web?»**
   > *«Cada uno cumple un papel sin repetirse: MATLAB sirvió para comprobar nuestras cuentas de forma independiente; Python corre las 17 pruebas automáticas de calidad; y la página web permite que cualquier persona —desde un niño hasta el operador del campus— entienda el aire hoy e incluso la instale como app en el celular.»*

8. **«¿Qué te aportó tu compañero de bina (`E02`) cuando probó tu tablero?»**
   > *«Camilo nos dio una gran idea: dijo que en las gráficas faltaba ver de frente la diferencia entre el aire real y lo que ve un sensor sin filtro, marcando cuál fue el error más alto y cuánta humedad había en ese momento. Lo agregamos en la versión `v1.1` y de verdad hace que se entienda mucho más rápido.»*

9. **«¿Por qué la versión nueva (`v1`) muestra una diferencia pequeña frente al archivo original de Simulink?»**
   > *«Porque el archivo original era de la versión vieja (`v0`), que sí mandaba 26 falsas alertas y gastaba más batería. Al ahorrar esas 26 transmisiones en `v1`, el voltaje queda un poquito más alto, y de ahí sale esa diferencia positiva.»*

10. **«En todo esto, ¿qué decidiste tú y qué hizo la IA?»**
    > *«La IA ayudó a estructurar scripts, limpiar el diseño web y acelerar pruebas. Pero las decisiones clave fueron mías: exigir datos reales de Santa Marta en lugar de inventados, enfocar toda la historia en el problema de la humedad nocturna, pedir comprobación cruzada en MATLAB, quitar el lenguaje técnico para el público y agregar la gráfica que pidió mi bina. Todo está anotado por versión en la declaración de IA.»*

---

## 3. Hilo para contar las 20 láminas en 6 min 40 s (sin enredos)

| Láminas | Tiempo | Qué dices en lenguaje sencillo |
|---|---|---|
| **1–2** | `0:00–0:40` | **El problema:** 2 de la mañana en Santa Marta, aire limpio pero mucha humedad del mar; el sensor común confunde neblina con humo y gasta su batería. Pregunta clave y quién decide (equipo del campus). |
| **3** | `0:40–1:00` | **El pedido:** **`60 horas de mentoría por el 30 % de mi hoja de ruta`** para conectar el sensor físico en el campus antes del 22 de diciembre. |
| **4–7** | `1:00–2:20` | **Cómo funciona por dentro:** cómo entra el aire, cómo se hincha el polvo con agua, cómo respira la batería y qué cambia en cada versión (`v0 → v3`). |
| **8–11** | `2:20–3:40` | **Las pruebas:** por qué el nodo se apaga si falta sol o desperdicia si sobra, y cómo comprobamos en Python y MATLAB que no hay errores de cálculo. |
| **12–15** | `3:40–5:00` | **Demo en vivo (App):** mostrar la web en `https://lnieto-v.github.io/alisio-santa-marta/` — el semáforo ciudadano, la gráfica con el pico de error (bina `E02`) y cómo subir el límite a 40 pierde más de la mitad de las alertas reales. |
| **16–17** | `5:00–5:40` | **Ciencia abierta:** nuestra figura principal, el plan de artículo abierto, el código libre en GitHub y el plan de DOI en Zenodo. |
| **18** | `5:40–6:00` | **Honestidad (riesgos):** lo que aún falta probar bajo lluvia real (> 97 % humedad) y el desgaste térmico de la batería marcado «por calcular». |
| **19–20** | `6:00–6:40` | **Cierre:** por qué vale la pena apoyar este proyecto ahora y reiterar el pedido (`60 HMP / 30 %`) para darle al campus una regla segura de monitoreo. |
