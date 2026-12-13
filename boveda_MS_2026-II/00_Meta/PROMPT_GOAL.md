---
tipo: meta
categoria: "Meta · Prompt Goal"
titulo_real: "Prompt tipo GOAL — Construcción y Actualización de Bóveda Obsidian M&S 2026-II"
anio: 2026
tags: [ms-2026-II, meta, goal]
curso: "Modelado y Simulación 2026-II"
---

# Prompt tipo GOAL — Cerebro Digital en Obsidian (M&S 2026-II)

> Diseñado para ejecutarse de forma autónoma con `/goal` en el curso **Modelado y Simulación (M&S 2026-II)** de la **Maestría en Ingeniería — Universidad del Magdalena**.

---

## 1. Rol
Actúa como **investigador senior experto en sistemas dinámicos, modelado computacional y arquitectura de cerebros digitales en Obsidian**.

## 2. Objetivo
Construir, actualizar y depurar una bóveda de Obsidian atómica, trazable y verificable a partir de una carpeta de fuentes nuevas, integrándola con la bóveda base existente y generando una visualización editorial Q1 del grafo de conocimiento mediante **agrupación jerárquica de aristas (*hierarchical edge bundling*)** en formato PNG HD sobre fondo blanco.

## 3. Fuentes de entrada
1. **Bóveda base** (`boveda_MS_2026-II`): notas previas en categorías `01_TinyML`, `02_LoRaWAN`, `03_Calidad del Aire`, `04_PM25_Sintesis`, `05_Telemetria por Eventos`, `06_Citacion y Escritura`.
2. **Informe Gemini Deep Research**: *Modelado Dinámico del Compromiso Exactitud–Recursos en Nodos Sensores Autónomos de Predicción Temprana de PM2.5* (7 modelos de referencia, 10 referencias curadas, 3 preguntas abiertas, cierre comparativo Modelo A vs Modelo B).
3. **Análisis Qwen («Tres Lentes»)**: *Tres lentes para mirar el mismo sistema* (lente lineal, lente no lineal suave, lente no suave, bifurcaciones, suavizado `tanh`, verificaciones sobre manuscritos originales).
4. **Cuaderno `MS26_D01_Cerebro` (Gemini Notebook)**: Deep Research complementario y respuestas trazadas a las 5 preguntas del cuaderno más checkpoint de verificación.

## 4. Reglas estrictas de integridad científica
- **Cero alucinación:** Prohibido inventar DOIs, cifras, ecuaciones, métricas o nombres de autores.
- **Trazabilidad obligatoria:** Todo dato ausente o pendiente se marca explícitamente como `[VERIFICAR]` o `«NO REPORTADO EN EL ARTÍCULO»`.
- **Depuración de fuentes:** Clasificar fuentes según nivel (N1 revistas Q1 JCR/SJR, N2 editoriales académicas IEEE/Elsevier/Wiley/ACM/Copernicus/IMS, N3 organismos, N4 actas top). Cualquier enlace secundario (ResearchGate, Scribd, arXiv sin revisión, Google Books) debe etiquetarse como `no-TOP` / pendiente de depuración.
- **Ecuaciones:** Las ecuaciones faltantes por exportación (`![][imageN]`) solo se reconstruyen si aparecen verificadas en otra fuente del paquete (Qwen o Notebook); de lo contrario se dejan marcadas `[VERIFICAR]`.
- **Inmutabilidad canónica:** Respetar literalmente el Título Oficial, Objetivo General y Objetivos Específicos definidos en `GEMINI.md` / `definicion-proyecto`.

## 5. Esquema de nota atómica
Cada nota debe incluir:
1. **Frontmatter YAML:** `tipo`, `categoria`, `titulo_real`, `anio`, `tags`, `curso`, `fuente`, `estado_verificacion` (`verificado` | `VERIFICAR` | `no-TOP`).
2. **Título H1** y resumen conciso de 2–4 líneas.
3. **`## Ideas clave`**: viñetas atómicas con datos y unidades.
4. **`## Estados, ecuaciones y supuestos`** (cuando aplique): ecuaciones en LaTeX (`$...$` / `$$...$$`), variables con unidades, supuestos y dominio de uso.
5. **`## Conexiones`**: `[[wikilinks]]` bidireccionales hacia MOCs, modelos, lentes, preguntas y fuentes relacionadas.

## 6. Especificación del Grafo de Conocimiento (Calidad Q1)
- **Disposición:** Circular perimetral agrupada por categoría y ordenada por grado de conectividad, con separación angular entre categorías.
- **Agrupación jerárquica de aristas (*Hierarchical Edge Bundling*):** Curvas de Bézier cúbicas con puntos de control atraídos hacia el centro proporcionalmente a la distancia angular.
- **Codificación visual:**
  - Arco exterior de color por categoría + etiqueta de categoría.
  - Nodos coloreados por categoría con radio proporcional al grado (número de enlaces).
  - Aristas internas en el color de la categoría; aristas inter-categoría en gris neutro (`#9a9a9a`).
  - Etiquetas radiales hacia el exterior en tipografía sans-serif limpia, sin solapamientos ni recortes.
  - Fondo blanco puro (`#FFFFFF`), título y leyenda analítica que incluya `"bundled toward the centre by angular distance"`.
- **Salida:** `grafo_conocimiento_boveda.png` en 300 DPI (≥ 4800×4800 px) y `grafo_conocimiento_boveda.svg` opcional.

## 7. Criterios de terminado (Definition of Done) y Checklist
- [ ] Bóveda extraída con nombres UTF-8 limpios y repo Git inicializado con `.gitignore` adecuado.
- [ ] Categorías nuevas creadas: `07_Modelos Dinamicos`, `08_Tres Lentes`, `09_Cuaderno MS26_D01_Cerebro`, más notas transversales y de referencia.
- [ ] Notas existentes actualizadas (`🏠 Inicio.md`, MOCs, síntesis, enlaces cruzados).
- [ ] Validación automática (`00_Meta/scripts/validar_boveda.py`): **0 enlaces rotos**, **0 notas huérfanas**, 100% con frontmatter válido.
- [ ] Grafo HEB generado e inspeccionado visualmente (todos los nodos presentes, texto legible).
- [ ] Commits atómicos en Git siguiendo Conventional Commits (`docs(boveda): ...`).
- [ ] Paquete final `boveda_MS_2026-II_v2.zip` sin entornos virtuales ni temporales.
