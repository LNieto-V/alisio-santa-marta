# Lámina de Control FPIC para la Feria Shark Tank PROTOPIA (`E16`)

> **Turno:** 12 · **Tanque:** B · **Horario:** Sábado 19 de diciembre, 10:06–10:16  
> **Figura recomendada en la diapositiva:** [C1_control_fpic_vs_base.png](file:///home/tensei/ms_maestria/p2_atlas/laminas/C1_control_fpic_vs_base.png)  
> **Demo en vivo:** https://lnieto-v.github.io/alisio-santa-marta/control/

---

## 1. Texto breve para la diapositiva (1 lámina nueva)

- **Título:** *Control adaptativo FPIC: el sensor habla menos cuando hay nubes, sin apagar la batería*
- **Pregunta de control (1 línea):** Mantener la carga de la batería cerca del **65 %** (y cero cortes del BMS) ajustando suavemente **cada cuántos minutos envía datos** (`T* ≈ 45.7 min`, `N = 3`), sin perder alertas reales de polvo fino para que el equipo del campus programe una regla segura en el ESP32-S3.
- **3 números clave en pantalla:**
  - **Caso base fijo (15 min):** `5` cortes de batería en 30 días nublados (`0/7` casos robustos).
  - **Control clásico P (`N = 0`):** no se apaga, pero brinca bruscamente (`±33.7 min` de variación).
  - **FPIC (`Brisa v1.2`, `N = 3`):** `0` cortes de batería, variación `4×` más suave (`±8.3 min`), `|λ| = 0.35 < 1` y `6/7` escenarios robustos `±20 %`.

---

## 2. Guion hablado (25 segundos, lenguaje cotidiano para la primera pregunta del Shark Faro)

> «El Shark Faro nos pregunta qué queremos controlar y cómo. Lo que **no queremos** que pase es que el nodo se apague en días nublados o mande alertas falsas en noches húmedas. Para evitarlo, además de filtrar la humedad en el chip, en la versión `v1.2` ajustamos **cada cuántos minutos envía datos la radio**. Si la batería baja, el nodo espacia sus envíos; si sube, los acerca. Y para que no esté saltando de un extremo a otro, usamos la técnica **FPIC** con suavidad `N = 3`: así la batería se mantiene alrededor del 65 % sin apagarse ni una sola vez, mientras el caso base fijo de 15 minutos se apaga cinco veces.»

---

## 3. Lista rápida de participación en la Feria (Tríada T6 y Vocerías)

- **Tríada T6:**
  - `E09` María José Amézquita *(conductora)* — anotar 1 fortaleza verificada + 1 sugerencia con dato/prueba.
  - `E10` Miguel Villamil — anotar 1 fortaleza verificada + 1 sugerencia con dato/prueba.
- **Vocerías asignadas en Tanque B:**
  - **Turno 2 (`E08` Laudys):** rol **Demonio vocero** (preguntar límite físico, supuesto más frágil o qué pasa si falla un parámetro en ±20 %).
  - **Turno 14 (`E14` Juan Fawcett):** rol **Ángel vocero** (destacar la decisión práctica que habilita el modelo y su evidencia más sólida).
