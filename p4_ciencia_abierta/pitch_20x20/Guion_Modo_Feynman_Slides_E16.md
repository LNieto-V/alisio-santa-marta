# Guion Modo Feynman sobre tus 10 Diapositivas (`MS26_E16_W2-1_PechaKucha10x10.pdf`)

> **Duración total:** ~2 minutos (unos 12 segundos por diapositiva, dentro del rango de 1 a 3 minutos).  
> **Idea central:** explicar todo sin palabras complicadas, usando la analogía del *vigilante con linterna* y las *esponjitas de polvo*.

---

### Diapositiva 1 · Pregunta Faro: humedad y batería
> «Imaginen un sensor de aire en Santa Marta como un vigilante con una linterna. Su trabajo es sonar una alarma cuando ve mucho polvo fino. Pero en la madrugada, si la humedad pasa del 85 %, las motitas de polvo se hinchan como esponjitas con agua, la linterna se confunde y el vigilante manda falsas alarmas hasta quedarse sin pila. Yo quiero saber **en qué punto pasa eso** para no botar batería.»

### Diapositiva 2 · Cerebro digital: 108 notas Q1
> «Antes de hacer cuentas, armé un mapa gigante como una telaraña con 108 fichas de estudios reales. Así conecté cómo se comporta el polvo húmedo, cómo se descarga la pila, cuándo habla el radio y cómo hacer cuentas pequeñitas en el chip.»

### Diapositiva 3 · Modelo semilla autocontenido en Simulink
> «Después dibujé esa máquina en Simulink como si fueran tuberías de agua: por un lado entra el aire de la calle, en la mitad la humedad infla la lectura, arriba el sol llena dos tanques de batería, y dos interruptores deciden cuándo llamar por radio o cuándo dormirse para no apagarse.»

### Diapositiva 4 · Datos reales: UNIMAG y TAYRONA
> «Para no inventar cuentos, metí mediciones reales de dos estaciones de Santa Marta: UNIMAG y TAYRONA. Entrené un modelo sencillito en una estación y lo probé en la otra sin hacer trampa, y vimos que logra seguir el polvo real con bastante cercanía.»

### Diapositiva 5 · Tres semanas reales en Santa Marta
> «Aquí probamos tres semanas reales. En la semana seca (arriba), cero falsas alarmas. Pero en la semana húmeda de junio (en medio), el aire estaba tranquilo y aun así la humedad pasó de 85 % casi la mitad del tiempo, disparando falsas alarmas el **15.5 %** de la semana. Abajo probamos qué pasa si arranca casi descargado: se duerme hasta que sale el sol.»

### Diapositiva 6 · Codim 1: cosecha solar crítica
> «En esta gráfica movimos una sola perilla: cuánta luz de sol recoge al día. Si recibe menos de 0.05 vatios-hora por ciclo, no le alcanza ni para mirar; si recibe más de 0.143, la pila se llena a tope. Entre esos dos puntos es donde mejor se cuida la energía.»

### Diapositiva 7 · No suave: umbral y falsas alertas
> «Aquí movimos el umbral de la alarma. Si lo ponemos muy bajito en noches húmedas, el radio empieza a prenderse y apagarse a cada rato y gasta la pila. Además vimos que si suavizamos ese salto del 85 % de humedad en la computadora, el modelo miente y no muestra la caída real del voltaje.»

### Diapositiva 8 · Codim 2: humedad vs. umbral
> «Este mapa de colores junta las dos cosas al tiempo: humedad abajo y umbral de alarma a la izquierda. La mancha amarilla brillante abajo a la derecha es la zona peligrosa: humedad mayor al 85 % con umbral bajito, donde las falsas alarmas se disparan solas.»

### Diapositiva 9 · Mi Prompt PRO: antes y después
> «Esta es la parte del concurso. Al principio le pedí un modelo a la IA y me inventó datos de clima y me dio códigos que se rompían al moverlos de carpeta. Yo mismo la corregí: puse a varias IA a revisarse entre sí, exigí datos reales de Santa Marta y probé que el código corriera limpio en cualquier computador.»

### Diapositiva 10 · Decisión ESP32-S3 y límites
> «Y esta es la respuesta final: hacer cuentas dentro del chip del sensor (un ESP32-S3) para separar humedad de polvo real gasta **6.40 microjulios**, o sea **7,738 veces menos energía** que prender el radio para mandar un mensaje. ¿Dónde deja de funcionar mi modelo? Si la humedad pasa del **97 %** y cae neblina directa sobre el lente; por eso en la Semana 2 lo revisaré con mi tríada T6 antes de probarlo en campo. ¡Muchas gracias!»

---

## Respuestas en Modo Feynman para las preguntas del jurado

1. **«Si subes el umbral de alerta a 40 µg/m³, ¿cuántas alertas reales dejas de dar?»**
   > «En las 2,722 horas reales de la estación UNIMAG, si ponemos el límite en 35 hay 70 horas de alerta real, pero si lo subimos a 40 quedan solo 33. O sea, **dejamos de avisar 37 horas reales, más de la mitad (52.9 %)**. Es como subirle el volumen al televisor para no oír la lluvia: terminas sin oír cuando sí te llaman. Por eso toca limpiar el efecto de la humedad antes de decidir si avisamos.»

2. **«¿Por qué dices que tu modelo es "no suave" y por qué importa?»**
   > «Porque tiene escalones bruscos, como un interruptor de luz: a los 85 % de humedad el error pega un brinco, la alarma se prende en 35 y se apaga en 32, y la batería se apaga en 3.30 voltios. Si en el papel redondeamos esos escalones para que queden lisitos, la computadora nos engaña y nos dice que la pila aguanta cuando en la vida real ya se habría apagado.»

3. **«¿Qué error le encontraste a la IA que más te sirvió corregir?»**
   > «Primero me inventó el clima de Santa Marta en vez de usar las estaciones reales de la ciudad, y segundo me entregó archivos de MATLAB y Simulink que solo funcionaban dentro de su carpeta original. Al obligarla a usar datos reales y probar todo desde una carpeta limpia, el modelo se volvió confiable.»

4. **«¿Para qué sirve todo esto si todavía no está en la calle?»**
   > «Para no quemar plata ni tiempo soldando a ciegas. Ya sabemos desde el computador exactamente qué chip y qué modelo ligero (`DLinear` o `MLP`) gastarían miles de veces menos batería que el radio, antes de llevar el prototipo a campo.»
