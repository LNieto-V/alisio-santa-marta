# Post de LinkedIn — Divulgación (`P4 · E16`)

> **Estado:** **Publicado (21 dic 2026)** · <https://lnkd.in/p/eyra9khW>  
> **DOI Zenodo (`v1.3.0`):** <https://doi.org/10.5281/zenodo.25475261>

---

En Santa Marta, cuando la humedad nocturna pasa del 85 %, los sensores ópticos económicos de PM2.5 empiezan a marcar picos que en realidad no existen. El sensor confunde gotitas de agua con humo, se la pasa disparando alertas por LoRaWAN y termina descargando la batería solar antes de tiempo.

En el curso de Modelado y Simulación de la Maestría en Ingeniería (Universidad del Magdalena) estuve trabajando en una salida práctica a ese problema con Alisio (modelo Brisa v1.3.0), usando datos reales horarios de las estaciones UNIMAG y TAYRONA de SISAIRE.

La idea tiene dos partes:
- Corregir el sesgo por humedad directamente en un ESP32-S3. Ejecutar el modelo cuantizado cuesta 6,40 µJ, que es más de 7 700 veces menos energía que transmitir por radio. Aun metiendo incertidumbre real de sensor y chip, evitó 179 de 192 falsas alertas en UNIMAG y 208 de 230 en TAYRONA, conservando la mayoría de episodios reales.
- Regular cada cuánto transmite el nodo en días nublados con un lazo de control adaptativo (FPIC-A). Así pasamos de 5 cortes de batería en un mes nublado (envío fijo cada 15 min) a 0 cortes, validado tanto en Python como en MATLAB.

Todavía estamos en TRL 4 (laboratorio y datos reales); el siguiente paso es armar el nodo mínimo y sacarlo una semana a campo para probarlo en noches con condensación real (> 97 % HR).

Dejé todo abierto por si a alguien le sirve o quiere cacharrearlo:
App interactiva: https://lnieto-v.github.io/alisio-santa-marta/
Paquete y DOI (Zenodo): https://doi.org/10.5281/zenodo.25475261
Repo en GitHub: https://github.com/LNieto-V/alisio-santa-marta

#IoT #TinyML #CalidadDelAire #LoRaWAN #Unimagdalena #SantaMarta
