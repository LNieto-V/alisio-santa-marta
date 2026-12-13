# Modelamiento y Simulación (MS 2026-II) — Maestría en Ingeniería

**Programa:** Maestría en Ingeniería — Universidad del Magdalena  
**Materia:** Modelamiento y Simulación (`MS26-II`)  
**Autor:** Luis Mateo Nieto Vargas (`lmnieto@unimagdalena.edu.co`)  

---

## Estructura del Repositorio

```text
~/ms_maestria/
├── README.md                                  # Documentación general del repositorio
├── .gitignore                                 # Reglas de exclusión (.venv, slprj, *.slxc, *.zip, LaTeX aux)
├── requirements.txt                           # Dependencias Python (matplotlib, numpy)
├── boveda_MS_2026-II/                         # Bóveda de conocimiento Obsidian (notas, grafo y scripts)
├── modelo_semilla_MS26_S16/                   # Modelo semilla Simulink/MATLAB, análisis simbólico, atlas y reporte
├── entregas/
│   ├── MS26_S16_Entrega_V0/                   # Entrega V0 (reporte PDF, ficha, dashboard, LiveScript)
│   └── ENTREGA_CONCURSO_E16/                  # Material de concurso E16 (Atlas congelado, PechaKucha, Tarjeta PRO)
└── archivo/
    └── boveda_MS_2026-II_v2.zip               # Respaldo comprimido de la bóveda (ignorado por Git)
```

> [!NOTE]
> La carpeta `entregas/ENTREGA_CONCURSO_E16/MS26_E16_W1_Atlas_v0.1_2026-12-09/` es una copia congelada de la entrega oficial y no se modifica (ni se versionan sus archivos ZIP).

---

## Entorno Python

Para ejecutar los scripts de la bóveda y generación de entregables HTML:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Procedencia e Historial

El contenido de este repositorio proviene de `~/Proyectos/latex/05_asistencia_magma/` (estado consolidado hasta el commit `d3fffd5` en `~/Proyectos/latex`). El historial de commits previo a la separación se conserva íntegramente en `~/Proyectos/latex`.
