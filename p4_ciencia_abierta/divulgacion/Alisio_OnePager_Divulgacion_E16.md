# Alisio by VeltSystem — Ficha de Divulgación (`P4 · MS26_E16`)

> **Un paquete M&S 2026-II · PROTOPIA** · Universidad del Magdalena, Santa Marta.

---

## El aire del Caribe no siempre es humo: a veces es brisa

En ciudades costeras como **Santa Marta**, durante la madrugada la humedad relativa supera el **85 %**. Los sensores ópticos de bajo costo cuentan las partículas de polvo rodeadas de agua como si fueran humo peligroso, disparando **falsas alarmas** que gastan la batería solar del nodo.

### ¿Qué hace Alisio?
1. **Mira el aire:** mide polvo fino ($\text{PM}_{2.5}$) y humedad cada hora.
2. **Piensa antes de gritar:** su modelo interno **Brisa** (`DLinear int8` en un chip `ESP32-S3`) descuenta el agua de la niebla con solo **`6.40 µJ`** de energía (`7 738×` menos que transmitir por radio LoRaWAN).
3. **Cuida su batería como un colibrí:** alterna entre reposo profundo y envío por evento con histéresis (`35 / 32 µg/m³` en alerta y `3.30 / 3.65 V` en batería KiBaM).

---

## Resultados verificados con datos reales de Santa Marta (SISAIRE)

| Estación | Sin filtro (`Brisa v0`, $\theta=35$) | Subiendo umbral a $40$ sin filtro | **Con Alisio (`Brisa v1`, $\theta=35$)** |
|---|---|---|---|
| **UNIMAG (2 804 h)** | `192` falsas alertas | `157` falsas y **pierde `37/70` reales** | **`0` falsas alertas · `0` perdidas** |
| **TAYRONA (2 875 h)** | `230` falsas alertas | `180` falsas y **pierde `21/32` reales** | **`0` falsas alertas · `0` perdidas** |

---

## Ciencia Abierta y Reproducibilidad
- **Código y datos abiertos:** `p1_modelo/` (modelos versionados en `REGISTRY`), `data/` (series horarias reales SISAIRE `g4t8-zkc3`), `tests/` (`17` pruebas automáticas) y `alisio-web/` (aplicación web Astro conectada en vivo a `datos.gov.co`).
- **Licencia:** MIT (código) y CC BY 4.0 (textos y figuras) · Autor: **Luis Mateo Nieto Vargas** (`E16`).
