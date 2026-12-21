# Post de LinkedIn — Divulgación (`P4 · E16`)

> **Título sugerido:** *Un sensor que no grita en las noches húmedas.*  
> **Estado:** Listo para publicar (primera versión · Portafolio P4).

---

En Santa Marta, cuando cae la noche y la humedad supera el 85 %, pasa algo curioso: el aire puede estar limpio, pero un sensor óptico económico de calidad del aire empieza a marcar picos falsos. ¿La razón? Las gotitas de agua sobre las partículas microscópicas hacen que la luz del sensor rebote como si hubiera más polvo del que realmente hay.

Sin un filtro inteligente, el equipo cree que hay una emergencia, «grita» alertas falsas por radio LoRaWAN y se queda sin batería antes de tiempo.

En mi trabajo de Maestría en Ingeniería en la Universidad del Magdalena (**Alisio by VeltSystem · modelo Brisa**) probamos una solución de dos pasos sobre miles de horas reales de las estaciones **UNIMAG (2 804 h)** y **TAYRONA (2 875 h)** de SISAIRE:

1. **Filtrar en el propio chip (`ESP32-S3`):** distinguir niebla de polvo real cuesta `6.40 µJ` por lectura (más de 7 700 veces menos energía que enviar un mensaje por radio) y, aun incluyendo incertidumbre real del sensor y del chip (`±2 %` HR, `κ ±15 %`, error `int8` de `0.58 µg/m³`), evitó **179 de 192 falsas alertas en UNIMAG (−93.2 %)** y **208 de 230 en TAYRONA (−90.4 %)**, conservando **65/70** y **28/32** episodios reales (`15 → 0` y `5 → 1` en el corte 2025).
2. **Adaptar cada cuánto habla el sensor (`Brisa v1.2` con control FPIC):** en semanas nubladas, en vez de transmitir fijo cada 15 minutos hasta apagar la batería (5 cortes), el nodo ajusta suavemente su ritmo alrededor de `45.7 min` y evita todos los cortes de energía.

Hoy el proyecto está verificado en **TRL 4** (laboratorio, datos reales y paridad Python/MATLAB) y avanza hacia **TRL 5** con pruebas de campo en condensación extrema (`> 97 %` de humedad), porque en ciencia abierta tan importante es mostrar lo que funciona como declarar con honestidad lo que aún falta por medir.

Puedes explorar los datos en vivo y probar el simulador desde cualquier celular aquí:
👉 https://lnieto-v.github.io/alisio-santa-marta/

#CalidadDelAire #IoT #TinyML #CienciaAbierta #SantaMarta #Unimagdalena #LoRaWAN #EnergíaSolar
