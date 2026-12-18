# Manual de Usuario — Alisio by VeltSystem (`v1.2.0`)

> **Qué es Alisio:** Una aplicación web y paquete técnico-científico para decidir cada cuánto y bajo qué regla debe enviar alertas un nodo solar de calidad del aire ($\text{PM}_{2.5}$) en Santa Marta, evitando falsas alarmas en noches húmedas y protegiendo la batería.

---

## 1. Para quién es y qué problema resuelve
- **Usuario principal:** Equipo de monitoreo de calidad del aire del campus y red ciudadana de Santa Marta.
- **El problema:** En noches costeras húmedas ($\text{RH} > 85\,\%$), las partículas captan agua y engañan a los sensores ópticos de bajo costo. Sin filtro, el sensor «grita» alertas falsas por LoRaWAN y descarga la batería.
- **La solución de Alisio (modelo Brisa):**
  1. **Filtra la humedad en el chip (`brisa-v1`):** distingue polvo real de niebla nocturna directamente en el ESP32-S3 (`6.40 µJ` por inferencia).
  2. **Adapta el ritmo de envío (`brisa-v1.2` con FPIC):** ajusta cada cuántos minutos transmite el nodo para mantener la batería estable incluso en semanas nubladas.

---

## 2. Cómo usar e instalar la aplicación web (PWA)
- **En línea:** `https://lnieto-v.github.io/alisio-santa-marta/`
- **Tablero offline autocontenido:** `p3_dashboard/Alisio_by_VeltSystem_E16.html` (se abre con doble clic en cualquier navegador).
- **Instalar como app en celular o PC:**
  - En Chrome / Edge / Android: pulsa **Instalar** en la barra superior o en el menú del navegador (*«Instalar aplicación»*).
  - En iPhone (Safari): toca *Compartir → Agregar a pantalla de inicio*.

---

## 3. Guía pantalla por pantalla
1. **Hoy (`/`):** Resumen rápido del estado de la estación, alertas evitadas y nivel de batería.
2. **En vivo (`/en-vivo/`):** Consulta datos horarios reales de **SISAIRE** (`UNIMAG` y `TAYRONA`), calcula el error causado por la humedad y señala el **pico máximo de error con su `% RH`**.
3. **Explorar (`/laboratorio/`):** Mueve el umbral de aviso y el efecto de humedad ($\kappa$) para ver por qué subir el umbral sin filtrar hace perder episodios reales; compara `brisa-v0`, `brisa-v1`, `brisa-v1.2` y modelos de literatura.
4. **Control FPIC (`/control/`):** Simula 30 días con nubosidad (días 11–15) y mueve la suavidad $N$ y el ritmo objetivo $T^*$ para comparar el caso base fijo (`15 min`) frente al control clásico P, histéresis y **FPIC**.
5. **Ciencia (`/metricas/`, `/campo-trl5/`, `/roadmap/`, `/manual/`):**
   - Muestra las métricas verificadas, el consumo del chip ESP32-S3 y las tablas de umbrales.
   - Permite subir un archivo CSV propio de campo para evaluar la meta **TRL 5** ($\text{RH} > 97\,\%$).
   - Declara explícitamente **TRL 4 verificado** hoy y **TRL 5 como meta activa** (lo aún no medido en campo se muestra como «por calcular»).

---

## 4. Cómo interpretar las gráficas y señales
- **Línea azul:** concentración real de $\text{PM}_{2.5}$ (referencia o corregida).
- **Línea ocre:** lectura óptica inflada por la humedad.
- **Línea punteada coral:** error por humedad ($y_{\text{opt}} - \text{PM}_{2.5\text{ real}}$) con marcador circular en el pico máximo.
- **Controles de accesibilidad (barra superior):** `A+` / `A−` cambian el tamaño de letra; `◐` alterna modo claro/oscuro.

---

## 5. Uso reproducible desde terminal (equipo técnico)
Desde `/home/tensei/ms_maestria`:

```bash
# 1. Evaluar control adaptativo FPIC y generar lámina C1
.venv/bin/python scripts/alisio_cli.py control-eval

# 2. Correr todas las versiones del modelo (v0, v1, v1.2, literatura)
.venv/bin/python scripts/alisio_cli.py simulate

# 3. Ensamblar tablero HTML offline
.venv/bin/python scripts/alisio_cli.py build

# 4. Ejecutar las 20 pruebas automáticas
.venv/bin/python scripts/alisio_cli.py test
```

---

## 6. Solución rápida de problemas
- **No cargan datos en «En vivo»:** Verifica tu conexión; si `datos.gov.co` está lento, Alisio usa caché de 5 minutos y conserva el último registro válido.
- **No ves los cambios tras actualizar la app:** Cierra y vuelve a abrir la PWA (o recarga con `Ctrl+Shift+R`) para activar el nuevo Service Worker `v1.2.0`.
