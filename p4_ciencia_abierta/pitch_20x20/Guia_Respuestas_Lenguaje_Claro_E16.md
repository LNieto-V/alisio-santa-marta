# Guía de Respuestas en Lenguaje Claro (`E16 · Alisio`)

Pensada para hablar de forma **natural, fluida y sin enredos técnicos** frente a cualquier público, sin dejar de respaldar cada dato con números reales.

---

## 1. Tu explicación en 30 segundos (para abrir o resumir)

> *«En Santa Marta, cuando entra la brisa del mar en la madrugada, la humedad sube de golpe. Las motitas de polvo absorben agua como una esponja y se hinchan. Un sensor común ve esas gotas, cree que hay un incendio y empieza a mandar alertas falsas que le gastan la batería solar. **Alisio** le enseña al chip del sensor a distinguir entre agua y humo real antes de encender la radio, evitando todas las falsas alarmas sin perder un solo episodio de contaminación real.»*

---

## 2. Respuestas fluidas para los 5 Sharks (30 s cada una)

### 1. Shark Axioma *(¿Qué puede fallar en tu idea y cómo lo resuelves?)*
> *«El punto más delicado es cuando la humedad casi llega al 100 %, como en una noche de lluvia fuerte, porque se pueden formar gotitas directo sobre el lente del sensor y ahí nuestra fórmula de corrección deja de ser exacta. También asumimos por ahora que el calor no desgasta la batería con el tiempo. En la siguiente versión (`v2`) ajustamos ambas cosas directamente con mediciones del equipo real instalado en el campus, y en la `v3` conectamos esos datos cada hora a nuestra app web.»*

### 2. Shark Épsilon *(¿Cómo sabes que tus números son reales y no un error de cálculo?)*
> *«Porque no confiamos en una sola herramienta: lo probamos por partida doble. Comparamos los cálculos paso a paso en Python contra la fórmula matemática exacta (con error prácticamente cero) y además corrimos el mismo modelo en MATLAB: las dos plataformas coinciden hasta en diezmilésimas de voltio y marcan exactamente las mismas alertas. También cambiamos el tamaño del paso de cálculo y probamos subir y bajar el umbral en ida y vuelta para confirmar que el resultado no cambia.»*

### 3. Shark Capital *(¿En qué nivel estás hoy, qué lo prueba y qué sigue al 22 de diciembre?)*
> *«Hoy estamos en **nivel 5**, con 17 pruebas automáticas pasando y validado con datos reales de Santa Marta: en la estación de UNIMAG (`2 804` horas) un sensor sin filtro habría dado `192` falsas alertas; con Alisio bajamos a **cero falsas alertas** y **cero episodios reales perdidos**, manteniendo la batería siempre por encima de `3.84 V`. Nuestra meta al **22 de diciembre (nivel 6)** es conectar el equipo físico en el campus para que envíe sus datos cada hora de forma automática a la app web.»*

### 4. Shark Ágora *(¿Qué vas a publicar y dónde está abierto?)*
> *«Nuestra gráfica principal compara cómo un sensor normal desperdicia energía gritando falsas alertas en noches húmedas frente a nuestro filtro, y muestra cuánta energía solar basta para que el equipo nunca se apague. Con eso preparamos un artículo para revista abierta de sensores y ya tenemos todo el código y los datos públicos en GitHub con licencia abierta, listos para sacar su código identificador permanente (DOI en Zenodo) al cerrar el 22 de diciembre.»*

### 5. Shark Faro *(En palabras simples: ¿qué me recomiendas programar y qué riesgo corro?)*
> *«Te recomiendo dejar el aviso en `35`, pero activando el filtro de humedad de Alisio en el chip, en lugar de subir el límite a `40` para ahorrar batería. ¿Por qué? Porque si subes el límite a `40`, pierdes más de la mitad de las alertas reales cuando sí hay humo. El único riesgo abierto hoy es una madrugada de lluvia con humedad arriba del 97 %, donde todavía tenemos un pequeño margen de error (`1.4` puntos), y justamente por eso el tablero lo deja señalado con total transparencia para medirlo en campo el 22 de diciembre.»*

---

## 3. Las 10 preguntas difíciles en lenguaje sencillo

1. **«¿Por qué dices que el error en noches húmedas baja a cero? ¿No suena demasiado perfecto?»**
   > *«En la prueba normal da cero porque el filtro aplica la fórmula inversa exacta sobre los datos limpios. Pero cuando probamos niebla extrema arriba del 97 % de humedad con ruido, el error sube a `1.39` puntos. Ponemos ambos números sobre la mesa para ser 100 % transparentes.»*

2. **«Tu pronóstico a una hora tiene un ajuste del 31 % (`R² = 0.31`). ¿Eso sirve?»**
   > *«Para predecir el futuro a una hora, la brisa y las quemas cambian rápido y por eso el ajuste es moderado. Pero nuestra decisión principal no depende de adivinar el futuro: depende de limpiar la lectura de humedad **en el instante** en que el sensor mide, y ahí la ganancia sí es total (`192` falsas alertas evitadas en UNIMAG y `230` en Tayrona).»*

3. **«Si esa prueba de niebla extrema es simulada, ¿por qué dices que ya estás en nivel 5?»**
   > *«Porque la prueba usa un ensayo calibrado sobre datos reales de UNIMAG y está marcada abiertamente en la app con un aviso naranja de "ensayo simulado". En rigor, estamos cerrando la transición del nivel 4 al 5 y el 22 de diciembre lo confirmamos con el sensor físico en el campus (nivel 6).»*

4. **«¿Por qué hay un dato que dice "por calcular" en la app?»**
   > *«Porque todavía no hemos medido en campo cuánto se desgasta esa batería por el calor de Santa Marta. Preferimos mostrar honestamente "por calcular" antes que inventar un número bonito sin haberlo medido.»*

5. **«¿Y si se daña el sensor de humedad en campo?»**
   > *«El programa tiene un plan B: si falta el dato de humedad o llega un valor imposible, usa un valor de respaldo seguro (`75 %`) para no bloquear el sistema ni dejar de avisar si hay contaminación real.»*

6. **«¿Qué es más grave: una falsa alarma o que el equipo se quede apagado unas horas?»**
   > *«Que se quede apagado durante una emergencia real es mucho más grave. Por eso Alisio evita las `26` falsas alertas de una semana húmeda: así ahorra energía y mantiene la batería alta (`3.84 V`) para estar siempre despierto cuando sí haya peligro.»*

7. **«¿Por qué si el sensor avisa por radio no simplemente suben el límite de `35` a `40`?»**
   > *«Porque en los datos reales de UNIMAG subir el límite a `40` hace que se pierdan `37` de `70` horas de contaminación real (más de la mitad), y aun así siguen quedando `157` falsas alertas por humedad. En cambio, filtrar la humedad en el chip cuesta `7 738` veces menos energía que mandar un mensaje por radio y no pierde ni una sola alerta real.»*

8. **«¿Qué aportó tu compañero de bina (`E02`, Camilo) al tablero?»**
   > *«Al probar la app, Camilo nos sugirió mostrar directamente en la gráfica la línea de cuánto se equivoca el sensor por la humedad y señalar el punto exacto donde el error es más alto junto con la humedad de ese momento. Lo agregamos en la versión `v1.1` tanto en "En vivo" como en "Explorar".»*

9. **«¿Por qué tienen código en MATLAB, en Python y una app web?»**
   > *«MATLAB es nuestro laboratorio para comprobar que las cuentas están bien hechas; Python corre las 17 pruebas automáticas en segundos cada vez que tocamos algo; y la app web (instalable en el celular) traduce todo eso a un semáforo claro que entiende cualquier persona.»*

10. **«¿Qué decidiste tú y qué hizo la IA?»**
    > *«La IA ayudó a estructurar scripts, pruebas y pantallas web. Yo descarté los datos inventados y exigí datos reales de Santa Marta, elegí enfocar todo en las noches húmedas, pedí comprobar los resultados también en MATLAB, quité el lenguaje técnico de la pantalla principal y decidí qué queda "por calcular" hasta medir en campo.»*

---

## 4. Tu guion de 20 láminas (1 frase natural por lámina · 20 s c/u)

1. **Lámina 1 (Gancho):** Imaginen un sensor solar vigilando el aire de Santa Marta a las 2 de la mañana: el aire está limpio, pero la brisa del mar confunde al equipo.
2. **Lámina 2 (Decisión):** Alisio ayuda al equipo de monitoreo del campus a decidir qué regla programar en el sensor para no gastar batería en falsas alarmas.
3. **Lámina 3 (El pedido):** Pedimos **60 Horas-Mentor por el 30 % de nuestro Roadmap** para llevar el prototipo ya validado (`TRL 5`) a funcionar en vivo en el campus el 22 de diciembre (`TRL 6`).
4. **Lámina 4 (Cómo funciona):** Seguimos el aire que entra a la cajita del sensor, cuánta agua absorbe el polvo y cuánta carga queda en la batería solar.
5. **Lámina 5 (El truco de energía):** Revisar la humedad dentro del chip cuesta `7 738` veces menos energía que mandar un mensaje de radio por LoRaWAN.
6. **Lámina 6 (Límites claros):** Sabemos dónde puede fallar: niebla extrema arriba del 97 % de humedad o desgaste de la batería por calor.
7. **Lámina 7 (Evolución):** Empezamos con un modelo sin filtro (`v0`), hoy presentamos `v1` con filtro en el chip, y en `v2` y `v3` lo conectamos al sensor físico del campus.
8. **Lámina 8 (Qué pasa con poca energía):** Si hay varios días muy nublados, la batería cae ciclo tras ciclo hasta que la protección apaga el nodo (`3.30 V`).
9. **Lámina 9 (Qué pasa con mucho sol):** Por encima de cierto nivel de sol, la batería se llena y poner un panel más grande ya no da más autonomía.
10. **Lámina 10 (El problema central):** En noches húmedas, sin filtro, el sensor cruza el límite una y otra vez por pura niebla; con Alisio ese ruido desaparece.
11. **Lámina 11 (Doble verificación):** Comprobamos todo en Python y en MATLAB R2026b: los resultados coinciden hasta en diezmilésimas de voltio y pasan `17/17` pruebas.
12. **Lámina 12 (La app · Hoy):** Cualquier estudiante o vecino abre nuestra app en el celular y ve de inmediato si el aire está limpio o es solo niebla.
13. **Lámina 13 (La app · En vivo):** Conectados en tiempo real a las estaciones oficiales de Santa Marta, mostramos el error por humedad y el punto donde más se engaña el sensor.
14. **Lámina 14 (La app · Explorar):** Quien administra la red puede mover el umbral y comparar versiones: en UNIMAG pasamos de `192` falsas alertas a `0` sin perder episodios reales.
15. **Lámina 15 (La app · Roadmap):** Todo el tablero separa lo ya verificado de lo que sigue «por calcular» hasta instalar el equipo en campo.
16. **Lámina 16 (Ciencia abierta):** Nuestra figura principal resume cuánto ahorra la batería al filtrar la niebla y cuánto sol necesita el nodo para no apagarse.
17. **Lámina 17 (Código abierto):** Todo el proyecto es público en GitHub con licencia abierta, listo para artículo científico y registro permanente en Zenodo el 22 de diciembre.
18. **Lámina 18 (Riesgos honestos):** Declaramos abiertamente que nuestra prueba extrema (`> 97 %` humedad) es un ensayo simulado y que el desgaste térmico se medirá en campo.
19. **Lámina 19 (Por qué este panel):** Cada perfil del jurado ve aquí algo concreto: física verificada, doble comprobación numérica, métricas claras, ciencia abierta y una decisión lista para el campus.
20. **Lámina 20 (Cierre):** Con **60 Horas-Mentor por el 30 % del Roadmap**, dejamos el nodo enviando datos cada hora desde UNIMAG este 22 de diciembre. Muchas gracias.

---

## 5. Tus 2 vocerías de 30 segundos (tono directo y respetuoso)

- **Turno 2 · Vocero Demonio (`E08 · Laudys Gutiérrez` — polvo sahariano y PM10 en Santa Marta):**
  > *«Como demonio, el tema de polvo sahariano en Santa Marta tiene muchísimo valor, pero dejamos dos preguntas clave para revisar antes del cierre: primero, en nuestra costa la humedad nocturna también infla la lectura de los sensores, ¿cómo distinguen un evento real de polvo sahariano de un pico por humedad? Y segundo, cuando la regla de alerta sube y baja, ¿ya probaron con dos métodos distintos que el resultado no cambia según el paso de cálculo que usen?»*

- **Turno 14 · Vocero Ángel (`E14 · Juan Fawcett` — contratos arquitectónicos cuando la IA escribe código):**
  > *«Como ángel, destacamos que Juan ataca un problema muy real hoy: evitar que la IA dañe la estructura de un proyecto cuando genera código rápido. Su mayor fortaleza es [completar con la métrica exacta que muestre Juan en su lámina]. Como oportunidad para escalar al siguiente nivel, su herramienta encaja perfecto como un chequeo automático en GitHub Actions que bloquee cualquier cambio antes de aprobarlo.»*
