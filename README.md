# Paquete Técnico-científico M&S v1 · E16

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25475261.svg)](https://doi.org/10.5281/zenodo.25475261)

**Curso:** Modelado y Simulación (`M&S 2.0` · `2026-II`) — Maestría en Ingeniería, Universidad del Magdalena  
**Estudiante:** Luis Mateo Nieto Vargas (`E16` · `lmnieto@unimagdalena.edu.co`)  
**Tríada:** T6 (`E09` María José Amézquita, `E16` Luis Nieto, `E10` Miguel Villamil) · **Bina:** `E16 + E02` (Camilo Ardila)  
**Caso:** Nodo AIoT de PM2.5 con panel solar en Santa Marta: batería, humedad y regla de envío LoRaWAN  
**Citación (APA 7 · Zenodo):** Nieto Vargas, L. M. (2026). *Paquete Técnico-científico M&S v1 (E16): Nodo AIoT de PM2.5 en Santa Marta — batería, humedad y regla de envío LoRaWAN* (Version v1.3.0) [Computer software]. Zenodo. <https://doi.org/10.5281/zenodo.25475261> *(DOI todas las versiones: `10.5281/zenodo.25475260`)*  
**Divulgación pública (LinkedIn, 21 dic 2026):** <https://lnkd.in/p/eyra9khW> · **Evento objetivo:** EIEI ACOFI 2027 (Puerta B · resúmenes hasta `9 abr 2027`)

---

## Pregunta Faro

> ¿Cómo cambia la autonomía de la batería de un nodo de PM2.5 en Santa Marta al variar el umbral de transmisión por evento en noches húmedas (> 85 %), a partir de qué umbral el nodo entra en apagado o emite falsas alertas, para que el equipo de monitoreo del campus decida qué regla de envío programar en el ESP32-S3?

- **Quién decide:** Equipo de monitoreo de calidad del aire del campus (regla de envío del ESP32-S3).
- **Decisión que apoya:** Regla de envío que maximiza autonomía sin perder episodios reales de PM2.5.

---

## Arquitectura del Paquete Técnico-científico v1

```text
ms_maestria/
├── README.md                  # Identidad, Pregunta Faro y mapa ecuación → función
├── AGENTS.md                  # Arnés de codirección con IA y Capa P3
├── BITACORA.md                # Registro cronológico de cambios y pruebas (OK/FALLA)
├── CHANGELOG.md               # Versionado semántico (SemVer) del Paquete y Dashboard
├── CITATION.cff               # Metadatos de citación (APA 7 / Zenodo)
├── LICENSE                    # MIT (código) + CC BY 4.0 (textos y figuras)
├── requirements.txt           # Dependencias Python
├── data/                      # Fuente única de datos (reales SISAIRE + sintéticos)
├── design-system/             # Logo, tokens de color/tipografía y plantillas
├── p1_modelo/                 # P1 · Modelo + Roadmap de Evolución (registry M0, MATLAB, Simulink)
├── p2_atlas/                  # P2 · Atlas de Simulación Dinámica (scripts y láminas A0–A5, V0–V2)
├── p3_dashboard/              # P3 · Dashboard con Roadmap TRL (data/*.json, literatura, módulos)
├── p4_ciencia_abierta/        # P4 · Portafolio de ciencia abierta (pitch 20×20, ponencia, declaración IA)
├── tests/                     # Pruebas automáticas (registro, verificación ×2, artefactos)
├── docs/                      # Ficha T0, Reporte V0 y fuentes LaTeX activas
├── archivo/w1_historico/      # PDFs congelados entregados en Semana 1
└── boveda_MS_2026-II/         # Bóveda de conocimiento Obsidian (108+ notas)
```

---

## Mapa Ecuación → Función (P1 · Modelo Semilla V0)

| Componente del Modelo | Ecuación / Regla | Implementación |
|---|---|---|
| Concentración interior / cámara óptica | $dC/dt = p_a C_{\text{ext}} - \lambda C$ | [`MS26_E16_02_build_simulink.m`](p1_modelo/matlab/MS26_E16_02_build_simulink.m) |
| Crecimiento higroscópico ($\kappa$-Köhler por tramos) | Factor $f(\text{RH})$ activado para $\text{RH} \ge 85\%$ ($\kappa$-Köhler) | [`MS26_E16_00_datos_y_entrenamiento.m`](p1_modelo/matlab/MS26_E16_00_datos_y_entrenamiento.m) |
| Batería de dos tanques (KiBaM) | Estados $(q_1, q_2)$: carga disponible y retenida | [`MS26_E16_02_build_simulink.m`](p1_modelo/matlab/MS26_E16_02_build_simulink.m) / [`MS26_E16_Nodo_PM25_Semilla.slx`](p1_modelo/simulink/MS26_E16_Nodo_PM25_Semilla.slx) |
| Corte y rearme del BMS (histéresis) | Relé de voltaje $3.30\text{ V} / 3.65\text{ V}$ | [`MS26_E16_02_build_simulink.m`](p1_modelo/matlab/MS26_E16_02_build_simulink.m) |
| Relé de alerta LoRaWAN | Histéresis $35 / 32\ \mu\text{g/m}^3$ (`θ_alerta`) | [`MS26_E16_03_Atlas_codim1.m`](p2_atlas/scripts/MS26_E16_03_Atlas_codim1.m) |
| Validación y entrenamiento `brisa-v1` (MATLAB) | Compuerta $\hat{C}=y_{\text{opt}}/g(\text{RH})$ + `Ridge-ARX` `t+1h` | [`MS26_E16_06_brisa_v1_validacion.m`](p1_modelo/matlab/MS26_E16_06_brisa_v1_validacion.m) |
| Control adaptativo FPIC / FPIC-A (Python ↔ MATLAB) | Mapa diario $q(k+1)=P(q(k),T(k))$ + EMA $T^*(k)$ (S6) | [`control_fpic.py`](p1_modelo/control_fpic.py) / [`MS26_E16_07_control_fpic.m`](p1_modelo/matlab/MS26_E16_07_control_fpic.m) |
| Registro modular Python (M0) | `ModelVersion` + `REGISTRY` | [`p1_modelo/registry.py`](p1_modelo/registry.py) |

- **Plan del nodo mínimo TRL 5 (DD3 · ~USD 96):** [`p4_ciencia_abierta/Plan_Nodo_Minimo_TRL5_E16.md`](p4_ciencia_abierta/Plan_Nodo_Minimo_TRL5_E16.md)

---

## Aplicación Web Desplegable (`alisio-web/` · Astro 5 + PWA)

- **URL principal en producción (GitHub Pages):** <https://lnieto-v.github.io/alisio-santa-marta/>
- **Repositorio GitHub:** <https://github.com/LNieto-V/alisio-santa-marta>
- **URL espejo (Netlify):** <https://alisio-santa-marta.netlify.app>

Proyecto independiente en Astro (PWA instalable) desplegado automáticamente con GitHub Actions (`.github/workflows/deploy-pages.yml`) y conectado en vivo a SISAIRE (`datos.gov.co`, `g4t8-zkc3`) desde el navegador:

```bash
cd alisio-web
npm install
npm run dev      # http://localhost:4321
npm run build    # Genera sitio estático en alisio-web/dist/
```

## Entorno Python y Automatización (`Alisio by VeltSystem`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Flujo completo: simular modelos (REGISTRY) -> ensamblar tablero -> pruebas P3.1-P3.5 -> ZIP Padlet
python scripts/alisio_cli.py all

# Flujo continuo en tiempo real (SISAIRE g4t8-zkc3 -> auto-entrenamiento Ridge-ARX)
python3 scripts/alisio_cli.py sync
python scripts/alisio_cli.py retrain
python scripts/alisio_cli.py watch --interval 3600

# Subcomandos individuales
python scripts/alisio_cli.py simulate
python scripts/alisio_cli.py build
python scripts/alisio_cli.py test
python scripts/alisio_cli.py package
python scripts/alisio_cli.py serve --port 8000
```
