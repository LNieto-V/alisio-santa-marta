#!/usr/bin/env python3
"""
Genera los tres entregables HTML autocontenidos de MS26_E16:
  1. Ficha_T0_E16_Luis_Nieto_COMPLETA.html (42 campos diligenciados)
  2. Bitacora_y_Grafo_W1-3_MS26_E16.html (bitacora + grafo HD + referencias APA 7)
  3. Dashboard_Interactivo_MS26_E16.html (simulador + datos reales SISAIRE + MATLAB + ESP32-S3 + grafo)
"""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
BOVEDA_DIR = BASE_DIR.parent / "boveda_MS_2026-II"
OUT_DIR = BASE_DIR / "p3_dashboard"
ASSETS_DIR = OUT_DIR / "assets"
REAL_DIR = BASE_DIR / "data" / "reales"

FICHA_SRC = Path(
    "/home/tensei/.gemini/antigravity/brain/b62850d3-1b80-4b23-9e41-43022feb2922/.user_uploaded/media_1796688810245_0d133da4.html"
)
GRAFO_SRC = BOVEDA_DIR / "grafo_conocimiento_boveda.png"

ASSETS_DIR.mkdir(parents=True, exist_ok=True)
# Grafo referenciado directamente desde boveda_MS_2026-II/grafo_conocimiento_boveda.png (sin duplicar 4.1 MB)


# ==============================================================================
# 1. FICHA T0 COMPLETA (42 CAMPOS CONTENTEDITABLE)
# ==============================================================================
FICHA_RESPUESTAS = [
    # 0..1: Seccion 1 (Quien soy)
    "Lograr que el monitoreo de calidad del aire en ciudades costeras como Santa Marta sea confiable, autónomo y de bajo costo, sin sacrificar la precisión de las alertas por culpa de la humedad ni agotar la batería del nodo.",
    "Trabajando en sistemas AIoT y revisando literatura científica junto con datos de estaciones SISAIRE/IDEAM, noté que los sensores ópticos de bajo costo sobrestiman el PM2.5 en ambientes húmedos y que transmitir datos constantemente vuelve inviable la autonomía energética en campo.",
    # 2..5: Seccion 3 (Perfil de mi caso)
    "Un nodo sensor AIoT autónomo (alimentado por batería y panel solar) desplegado en Santa Marta que mide PM2.5, humedad relativa, temperatura y presión, procesa o corrige lecturas en el borde y envía alertas tempranas por LoRaWAN.",
    "La concentración aparente de PM2.5 reportada por el sensor óptico (afectada por el sesgo higroscópico) y el estado de carga de la batería del nodo.",
    "La regla o umbral de transmisión por evento en LoRaWAN y el ajuste de corrección por humedad; como variables externas que no controlo pero analizo están la humedad relativa y la radiación solar.",
    "El equipo de monitoreo ambiental del campus y autoridades locales (como DADSA/CORPAMAG) que necesitan alertas tempranas confiables sin falsas alarmas.",
    # 6..9: Seccion 4 (Pregunta Faro)
    "Comprender cómo la humedad relativa distorsiona de forma no lineal la lectura óptica de PM2.5 y cómo la regla de transmisión por eventos gobierna la descarga de la batería.",
    "Evitar falsas alarmas en madrugadas húmedas y evitar que el nodo se apague justo cuando sí hay un episodio real de contaminación.",
    "Un modelo v0 ejecutable en MATLAB/Simulink que acople la corrección del sesgo por humedad con el balance de la batería bajo una regla de transmisión por eventos.",
    "¿Cómo cambia la autonomía de la batería de un nodo de PM2.5 en Santa Marta al subir o bajar el umbral de envío por evento bajo noches húmedas (>85 %), a partir de qué umbral el nodo empieza a apagarse o a mandar falsas alertas, para que el equipo de monitoreo del campus decida qué regla de envío programar en el ESP32-S3?",
    # 10..16: Seccion 5 (Siete intuiciones)
    "En el PM2.5, con humedad baja o moderada la lectura cambia poco, pero al pasar cierto punto de humedad alta el error se dispara rápido porque las partículas absorben agua. En la batería, si el nodo transmite más seguido el consumo sube gradualmente, pero si se disparan ráfagas de falsos picos LoRaWAN la carga cae bruscamente.",
    "La lectura de PM2.5 es una oscilación diaria con picos agudos en las madrugadas muy húmedas. La batería hace dientes de sierra diarios (carga con el sol y descarga en la noche) con escalones hacia abajo cada vez que transmite.",
    "Sí: si el nodo transmite por evento, su decisión actual depende de lo último que envió. Tiene memoria (histéresis): ante una misma lectura de PM2.5 puede transmitir o quedarse callado según lo que ya reportó antes.",
    "Puedo medir PM2.5 óptico, humedad, temperatura y voltaje de batería; puedo mover el periodo de muestreo, el umbral LoRaWAN y la corrección por humedad; los límites son la capacidad de la batería, la memoria del microcontrolador y el clima externo que no controlo.",
    "Tendría que mostrar, con datos reales de SISAIRE que no se usaron para ajustarlo, que baja las falsas alarmas en noches húmedas sin dejar pasar episodios reales ni apagarse en semanas nubladas.",
    "La generación solar cae casi a cero mientras el consumo base sigue; si además la humedad dispara falsas transmisiones, la batería pasa de ciclos estables a descargarse hasta apagar el nodo.",
    "Que el nodo sea un sistema acoplado donde enviar menos datos —pero filtrados y en el momento justo— alarga la batería sin perder alertas reales.",
    # 17..25: Seccion 6 (Tabla de dialogo ALUNA: 3 filas x 3 cols, tono autentico de inicio W1)
    "Cuando dices que el sensor se 'dispara' en la madrugada, ¿cambia parejo con la humedad o solo después de cierto punto?",
    "Al principio casi no se nota, pero cuando la humedad pasa de ~85 % las partículas absorben agua y la lectura óptica sube de golpe.",
    "Dejé de tratar el error de humedad como un ruido lineal y lo vi como un cambio de régimen con umbral.",
    "Si tu nodo transmite menos veces para ahorrar batería, ¿cómo sabes qué dejó de enviar entre un paquete y otro?",
    "Depende de la diferencia respecto al último dato enviado; si el umbral es muy alto ahorro energía pero pierdo picos cortos, y si es muy bajo transmito demasiado.",
    "Enfoqué la Pregunta Faro en ese compromiso directo entre umbral por evento, falsas alertas y autonomía.",
    "¿Qué prueba sencilla con datos reales te diría si tu regla de envío aguanta una semana nublada?",
    "Pasar una semana real húmeda y nublada de las estaciones de Santa Marta por el modelo y ver en qué punto el voltaje cruza el límite de corte.",
    "Aterricé el alcance de W1-W2: usar datos horarios reales de Santa Marta para probar el umbral antes de tocar el hardware.",
    # 26..28: Seccion 7 (En una frase / Ley / Que pedire a mi triada)
    "Mi caso combina dos comportamientos acoplados: un crecimiento acelerado del error óptico cuando la humedad se acerca al 100 %, y un balance de carga en la batería con memoria y umbrales de corte.",
    "Puedo apoyar a la tríada pasando nuestras ideas a scripts ordenados en MATLAB y verificando que las gráficas coincidan con los balances básicos.",
    "Que me ayuden a revisar si mi Pregunta Faro ya quedó acotada y si la ecuación de humedad y batería tiene los supuestos bien puestos.",
    # 29..32: Seccion 8 (Acuerdos de la triada)
    "CP3 lo conduce Camilo Ardila y CP4 lo conduzco yo (Luis Nieto), acompañados por Sheyla Castañeda en la revisión de validación.",
    "En la carpeta compartida de la tríada T5 y en el repositorio Git del proyecto.",
    "Por el grupo de WhatsApp de la tríada cada dos días y una llamada corta de 15 minutos antes de cada clínica.",
    "Avisar con tiempo si alguien se traba en una ecuación o script para revisarlo juntos sin dejar todo para última hora.",
    # 33..34: Seccion 9 (Lo que ofrezco / Lo que pedire a mi bina)
    "Puedo compartir el esqueleto inicial en MATLAB para leer los datos de las estaciones y guiar la lectura de código mientras rotamos.",
    "Que me ayude a organizar los bloques en Simulink sin enredarme con las conexiones y probar juntos los parámetros de corte.",
    # 35..37: Seccion 10 (Acuerdos de la bina)
    "En mi portátil con MATLAB instalado (o en el equipo de laboratorio cuando trabajemos presencial).",
    "Cada 25 o 30 minutos, o apenas terminemos de probar un bloque.",
    "En una nota sencilla compartida en la carpeta de la bina, anotando qué parámetro dio problemas y cómo lo destrabamos.",
    # 38..41: Seccion 11 (Autovaloracion 0 a 4 + Que llevare a la clinica)
    "3",
    "3",
    "3",
    "Mi Pregunta Faro v1 afinada, el diagrama de entradas/salidas del nodo y dos dudas concretas sobre cómo armar el corte de batería con histéresis en Simulink.",
]


def generar_ficha_t0() -> Path:
    txt = FICHA_SRC.read_text(encoding="utf-8")
    txt = txt.replace("const LS='msT0.';", "const LS='msT0_v2.';")
    # Reemplazar cada <div class="ed" contenteditable="true"...></div> o <b class="ed" contenteditable="true"></b>
    pattern = re.compile(r'(<(?:div|b)\b[^>]*contenteditable="true"[^>]*>)(.*?)(</(?:div|b)>)', re.S)
    matches = list(pattern.finditer(txt))
    assert len(matches) == len(FICHA_RESPUESTAS), (
        f"Se esperaban {len(FICHA_RESPUESTAS)} campos, pero se encontraron {len(matches)}"
    )

    out_parts = []
    last = 0
    for idx, m in enumerate(matches):
        out_parts.append(txt[last : m.start()])
        safe_ans = html.escape(FICHA_RESPUESTAS[idx])
        out_parts.append(f"{m.group(1)}{safe_ans}{m.group(3)}")
        last = m.end()
    out_parts.append(txt[last:])

    out_path = OUT_DIR / "Ficha_T0_E16_Luis_Nieto_COMPLETA.html"
    out_path.write_text("".join(out_parts), encoding="utf-8")
    return out_path


# ==============================================================================
# 2. DATOS REALES DESDE CSV PARA BITACORA Y DASHBOARD
# ==============================================================================
def cargar_datos_reales() -> dict:
    win_rows = []
    with open(REAL_DIR / "ventana_real_unimag_7d.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            win_rows.append({
                "t_h": float(r["t_h"]),
                "pm25_sisaire": round(float(r["pm25_sisaire"]), 2),
                "pm25_nodo": round(float(r["pm25_nodo"]), 2),
                "pm25_optico": round(float(r["pm25_optico"]), 2),
                "temp_c": round(float(r["temp_c"]), 2),
                "rh_pct": round(float(r["rh_pct"]), 2),
                "rglobal": round(float(r["rglobal_wm2"]), 1),
                "v_bat": round(float(r["v_bat"]), 3),
                "alerta": int(float(r["alerta_lora"])),
            })

    met_rows = []
    with open(REAL_DIR / "metricas_entrenamiento.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            met_rows.append({
                "modelo": r["modelo"],
                "split": r["split"],
                "mae": round(float(r["MAE_ug_m3"]), 3),
                "rmse": round(float(r["RMSE_ug_m3"]), 3),
                "r2": round(float(r["R2"]), 3),
            })

    esp_rows = []
    with open(REAL_DIR / "presupuesto_esp32.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            esp_rows.append({
                "model": r["model"],
                "precision": r["precision"],
                "mae": round(float(r["mae_hil"]), 4),
                "lat_us": round(float(r["lat_us_s3"]), 2),
                "e_inf_uJ": round(float(r["E_inf_s3_uJ"]), 2),
                "ratio": round(float(r["ratio_Etx_sobre_Einf_s3"]), 0),
            })

    return {"ventana": win_rows, "metricas": met_rows, "esp32": esp_rows}


CAT_COLORS = {
    "00_Meta": "#475569",
    "01_TinyML": "#2563eb",
    "02_LoRaWAN": "#0d9488",
    "03_Calidad del Aire": "#16a34a",
    "04_PM25_Sintesis": "#ca8a04",
    "05_Telemetria por Eventos": "#dc2626",
    "06_Citacion y Escritura": "#9333ea",
    "07_Modelos Dinamicos": "#ea580c",
    "08_Tres Lentes": "#db2777",
    "09_Cuaderno MS26_D01_Cerebro": "#0284c7",
}


def extraer_grafo_boveda() -> dict:
    """Lee todas las notas .md de boveda_MS_2026-II y construye nodos + aristas."""
    md_files = sorted(
        p for p in BOVEDA_DIR.rglob("*.md")
        if not any(part.startswith(".") or part.startswith("_") for part in p.relative_to(BOVEDA_DIR).parts)
    )
    stem_to_id: dict[str, str] = {}
    raw_notes = []
    for p in md_files:
        rel = p.relative_to(BOVEDA_DIR)
        cat = rel.parts[0] if len(rel.parts) > 1 else "00_Meta"
        nid = p.stem
        stem_to_id[nid.lower()] = nid
        raw_notes.append((nid, cat, p.read_text(encoding="utf-8", errors="replace")))

    nodes_map = {}
    edges_set = set()
    for nid, cat, content in raw_notes:
        # Extraer titulo (# Heading) o usar stem
        body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", content, count=1, flags=re.S)
        m_h1 = re.search(r"^#\s+(.+)$", body, re.M)
        title = m_h1.group(1).strip() if m_h1 else nid

        # Extraer DOI si existe
        m_doi = re.search(r"(https?://doi\.org/[^\s\)\]`>\"']+)", content)
        if not m_doi:
            m_doi_raw = re.search(r"\bdoi:\s*(10\.\d{4,9}/[^\s\)\]`>\"']+)", content, re.I)
            doi_url = f"https://doi.org/{m_doi_raw.group(1)}" if m_doi_raw else ""
        else:
            doi_url = m_doi.group(1).rstrip(".,;")

        # Resumen limpio: primer parrafo no vacio sin encabezados ni listas vacias
        lines = []
        for ln in body.splitlines():
            s = ln.strip()
            if not s or s.startswith("#") or s.startswith("```") or s.startswith("---") or s.startswith("|"):
                continue
            s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
            s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
            s = re.sub(r"[*_`>]", "", s)
            if len(s) > 25:
                lines.append(s)
            if len(" ".join(lines)) >= 220:
                break
        summary = (" ".join(lines))[:230].strip()
        if len(" ".join(lines)) > 230:
            summary += "…"

        nodes_map[nid] = {
            "id": nid,
            "title": title,
            "cat": cat,
            "color": CAT_COLORS.get(cat, "#64748b"),
            "summary": summary or "Nota de referencia en la bóveda de investigación.",
            "doi": doi_url,
            "deg": 0,
        }

        # Wikilinks [[destino|alias]] o [[carpeta/destino#sec]]
        for wl in re.findall(r"\[\[([^\]]+)\]\]", content):
            target = wl.split("|")[0].split("#")[0].strip()
            target_stem = Path(target).stem.lower()
            if target_stem in stem_to_id:
                tid = stem_to_id[target_stem]
                if tid != nid:
                    pair = tuple(sorted((nid, tid)))
                    edges_set.add(pair)

    edges = []
    for a, b in sorted(edges_set):
        nodes_map[a]["deg"] += 1
        nodes_map[b]["deg"] += 1
        edges.append({
            "s": a,
            "t": b,
            "same": nodes_map[a]["cat"] == nodes_map[b]["cat"],
        })

    # Ordenar nodos por categoria y luego por grado descendente
    nodes = sorted(nodes_map.values(), key=lambda n: (n["cat"], -n["deg"], n["id"]))
    return {"nodes": nodes, "edges": edges, "cats": CAT_COLORS}


HEB_CSS = """
  .heb-toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 12px; }
  .heb-toolbar input[type=search] { flex: 1; min-width: 220px; padding: 8px 12px; border: 1px solid #cbd5e1;
                                    border-radius: 8px; font-size: .9rem; }
  .heb-btn { border: 1px solid #cbd5e1; background: #f8fafc; color: #0f172a; padding: 6px 11px;
             border-radius: 7px; cursor: pointer; font-size: .84rem; font-weight: 600; }
  .heb-btn:hover { background: #e2e8f0; }
  .heb-btn.active { background: #002060; color: #fff; border-color: #002060; }
  .heb-cats { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
  .heb-cat { border: 1px solid #cbd5e1; background: #fff; padding: 4px 10px; border-radius: 999px;
             font-size: .78rem; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; }
  .heb-cat.active { background: #0f172a; color: #fff; border-color: #0f172a; }
  .heb-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  .heb-wrap { display: grid; grid-template-columns: minmax(0, 1.85fr) minmax(270px, 1fr); gap: 16px; align-items: start; }
  @media (max-width: 880px) { .heb-wrap { grid-template-columns: 1fr; } }
  .heb-stage { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden; position: relative; }
  .heb-stage svg { width: 100%; height: 640px; display: block; cursor: grab; user-select: none; }
  .heb-stage svg:active { cursor: grabbing; }
  .heb-panel { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px; }
  .heb-panel h3 { margin: 0 0 6px; color: #002060; font-size: 1.04rem; }
  .heb-meta { font-size: .82rem; color: #475569; margin-bottom: 10px; }
  .heb-sum { font-size: .88rem; color: #1e293b; margin-bottom: 12px; line-height: 1.5; }
  .heb-neigh { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .heb-chip { background: #fff; border: 1px solid #cbd5e1; border-radius: 999px; padding: 3px 9px;
              font-size: .77rem; cursor: pointer; color: #0f172a; }
  .heb-chip:hover { background: #002060; color: #fff; border-color: #002060; }
"""


def heb_html_block(prefix: str = "g1") -> str:
    return f"""
    <div class="heb-toolbar">
      <input id="{prefix}_q" type="search" placeholder="Buscar nota, autor o concepto (ej: KiBaM, Crilley, ESP32)..." oninput="hebFilter('{prefix}')">
      <button class="heb-btn" onclick="hebZoom('{prefix}', 1.25)">+ Zoom</button>
      <button class="heb-btn" onclick="hebZoom('{prefix}', 0.8)">- Zoom</button>
      <button class="heb-btn" onclick="hebReset('{prefix}')">Reiniciar vista</button>
      <button class="heb-btn" onclick="hebTogglePng('{prefix}')">Ver PNG HD</button>
    </div>
    <div id="{prefix}_cats" class="heb-cats"></div>
    <div class="heb-wrap">
      <div class="heb-stage">
        <svg id="{prefix}_svg" viewBox="-560 -560 1120 1120"></svg>
      </div>
      <div class="heb-panel" id="{prefix}_panel">
        <span class="heb-meta" id="{prefix}_stats">Cargando grafo...</span>
        <h3 id="{prefix}_title">Pasa el cursor o haz clic en un nodo</h3>
        <div class="heb-meta" id="{prefix}_cat"></div>
        <p class="heb-sum" id="{prefix}_sum">Explora los conceptos, modelos dinámicos y artículos Q1 de la bóveda. Usa la rueda del ratón para hacer zoom y arrastra para moverte.</p>
        <div id="{prefix}_doi"></div>
        <div class="heb-meta" style="margin-top:10px;font-weight:700">Conexiones directas:</div>
        <div class="heb-neigh" id="{prefix}_neigh"></div>
      </div>
    </div>
    <div id="{prefix}_pngbox" style="display:none;margin-top:14px;text-align:center">
      <img src="assets/grafo_conocimiento_boveda.png" style="max-width:100%;border-radius:10px;border:1px solid #cbd5e1" alt="Grafo HD estático">
    </div>
    """


HEB_JS = """
function initHEB(prefix, GRAPH) {
  const svg = document.getElementById(prefix + '_svg');
  const catsEl = document.getElementById(prefix + '_cats');
  const nodes = GRAPH.nodes, edges = GRAPH.edges;
  const N = nodes.length;
  const R_NODE = 335, R_ARC = 352, R_LBL = 364;
  const pos = {}, adj = {};
  nodes.forEach(n => { adj[n.id] = []; });
  edges.forEach(e => { adj[e.s].push(e.t); adj[e.t].push(e.s); });

  // Agrupar por categoria dejando pequeno espacio angular entre grupos
  const catList = [...new Set(nodes.map(n => n.cat))];
  const gapRad = 0.045;
  const totalGap = gapRad * catList.length;
  const step = (2 * Math.PI - totalGap) / Math.max(N, 1);

  let ang = -Math.PI / 2;
  const catArcs = [];
  catList.forEach(c => {
    const grp = nodes.filter(n => n.cat === c);
    const aStart = ang;
    grp.forEach(n => {
      pos[n.id] = { x: R_NODE * Math.cos(ang), y: R_NODE * Math.sin(ang), ang, node: n };
      ang += step;
    });
    const aEnd = ang - step;
    catArcs.push({ cat: c, color: grp[0].color, a0: aStart, a1: aEnd });
    ang += gapRad;
  });

  // Botones de categoria
  let activeCat = 'ALL';
  let lockedId = null;
  let tx = 0, ty = 0, scale = 1;

  const mkCatBtn = (label, val, color) => {
    const b = document.createElement('button');
    b.className = 'heb-cat' + (val === 'ALL' ? ' active' : '');
    b.innerHTML = (color ? `<span class="heb-dot" style="background:${color}"></span>` : '') + label;
    b.onclick = () => {
      activeCat = val;
      catsEl.querySelectorAll('.heb-cat').forEach(x => x.classList.remove('active'));
      b.classList.add('active');
      applyVisualState();
    };
    catsEl.appendChild(b);
  };
  mkCatBtn(`Todas (${N})`, 'ALL', '');
  catArcs.forEach(ca => mkCatBtn(ca.cat.replace(/^\\d+_/, ''), ca.cat, ca.color));

  // Construir SVG
  const NS = 'http://www.w3.org/2000/svg';
  const gRoot = document.createElementNS(NS, 'g');
  svg.appendChild(gRoot);

  // Arcos exteriores de categoria
  catArcs.forEach(ca => {
    if (ca.a1 <= ca.a0) return;
    const x0 = R_ARC * Math.cos(ca.a0), y0 = R_ARC * Math.sin(ca.a0);
    const x1 = R_ARC * Math.cos(ca.a1), y1 = R_ARC * Math.sin(ca.a1);
    const large = (ca.a1 - ca.a0) > Math.PI ? 1 : 0;
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', `M ${x0.toFixed(1)} ${y0.toFixed(1)} A ${R_ARC} ${R_ARC} 0 ${large} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`);
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', ca.color);
    path.setAttribute('stroke-width', '5');
    path.setAttribute('stroke-linecap', 'round');
    path.setAttribute('opacity', '0.85');
    gRoot.appendChild(path);
  });

  // Aristas con bundling hacia el centro (beta = 0.78)
  const edgeEls = [];
  edges.forEach(e => {
    const p1 = pos[e.s], p2 = pos[e.t];
    if (!p1 || !p2) return;
    const beta = 0.78;
    const cx1 = p1.x * (1 - beta), cy1 = p1.y * (1 - beta);
    const cx2 = p2.x * (1 - beta), cy2 = p2.y * (1 - beta);
    const d = `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${cx1.toFixed(1)} ${cy1.toFixed(1)}, ${cx2.toFixed(1)} ${cy2.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', d);
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', e.same ? p1.node.color : '#94a3b8');
    path.setAttribute('stroke-width', e.same ? '1.3' : '0.9');
    path.setAttribute('opacity', e.same ? '0.42' : '0.26');
    gRoot.appendChild(path);
    edgeEls.push({ el: path, s: e.s, t: e.t, same: e.same, c: p1.node.color });
  });

  // Nodos y etiquetas radiales
  const nodeEls = {};
  nodes.forEach(n => {
    const p = pos[n.id];
    const g = document.createElementNS(NS, 'g');
    g.style.cursor = 'pointer';

    const r = 4.0 + Math.sqrt(n.deg) * 2.1;
    const circ = document.createElementNS(NS, 'circle');
    circ.setAttribute('cx', p.x.toFixed(1));
    circ.setAttribute('cy', p.y.toFixed(1));
    circ.setAttribute('r', r.toFixed(1));
    circ.setAttribute('fill', n.color);
    circ.setAttribute('stroke', '#fff');
    circ.setAttribute('stroke-width', '1.4');
    g.appendChild(circ);

    const deg = p.ang * 180 / Math.PI;
    const flip = (deg > 90 && deg < 270) || (deg < -90 && deg > -270);
    const lx = R_LBL * Math.cos(p.ang), ly = R_LBL * Math.sin(p.ang);
    const lbl = document.createElementNS(NS, 'text');
    lbl.setAttribute('x', lx.toFixed(1));
    lbl.setAttribute('y', ly.toFixed(1));
    lbl.setAttribute('font-size', '9.2');
    lbl.setAttribute('font-family', 'system-ui, sans-serif');
    lbl.setAttribute('fill', '#1e293b');
    lbl.setAttribute('dominant-baseline', 'middle');
    lbl.setAttribute('text-anchor', flip ? 'end' : 'start');
    lbl.setAttribute('transform', `rotate(${(flip ? deg + 180 : deg).toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)})`);
    const shortName = n.id.length > 34 ? n.id.slice(0, 32) + '…' : n.id;
    lbl.textContent = shortName;
    g.appendChild(lbl);

    g.addEventListener('mouseenter', () => { if (!lockedId) highlightNode(n.id); });
    g.addEventListener('mouseleave', () => { if (!lockedId) applyVisualState(); });
    g.addEventListener('click', (ev) => {
      ev.stopPropagation();
      lockedId = (lockedId === n.id) ? null : n.id;
      if (lockedId) highlightNode(lockedId);
      else applyVisualState();
    });

    gRoot.appendChild(g);
    nodeEls[n.id] = { g, circ, lbl, node: n };
  });

  svg.addEventListener('click', () => { lockedId = null; applyVisualState(); });

  function showInfo(n) {
    document.getElementById(prefix + '_title').textContent = n.title;
    document.getElementById(prefix + '_cat').textContent = `${n.cat.replace(/^\\d+_/, '')} · ${n.deg} conexiones`;
    document.getElementById(prefix + '_sum').textContent = n.summary;
    const doiEl = document.getElementById(prefix + '_doi');
    doiEl.innerHTML = n.doi ? `<a href="${n.doi}" target="_blank" rel="noopener" style="font-size:.82rem;color:#002060;font-weight:700">Abrir fuente DOI ↗</a>` : '';
    const neighEl = document.getElementById(prefix + '_neigh');
    neighEl.innerHTML = '';
    (adj[n.id] || []).forEach(nid => {
      const chip = document.createElement('button');
      chip.className = 'heb-chip';
      chip.textContent = nid.length > 28 ? nid.slice(0, 26) + '…' : nid;
      chip.onclick = (ev) => {
        ev.stopPropagation();
        lockedId = nid;
        highlightNode(nid);
      };
      neighEl.appendChild(chip);
    });
  }

  function highlightNode(id) {
    const n = pos[id].node;
    showInfo(n);
    const nb = new Set(adj[id] || []);
    nb.add(id);
    edgeEls.forEach(e => {
      const hit = (e.s === id || e.t === id);
      e.el.setAttribute('opacity', hit ? '0.92' : '0.04');
      e.el.setAttribute('stroke-width', hit ? '2.4' : '0.7');
      if (hit) e.el.setAttribute('stroke', '#002060');
      else e.el.setAttribute('stroke', e.same ? e.c : '#94a3b8');
    });
    Object.values(nodeEls).forEach(({ circ, lbl, node }) => {
      const keep = nb.has(node.id);
      circ.setAttribute('opacity', keep ? '1' : '0.18');
      lbl.setAttribute('opacity', keep ? '1' : '0.16');
      lbl.setAttribute('font-weight', node.id === id ? '700' : '400');
    });
  }

  function applyVisualState() {
    const q = (document.getElementById(prefix + '_q').value || '').trim().toLowerCase();
    const visible = new Set();
    nodes.forEach(n => {
      const okCat = (activeCat === 'ALL' || n.cat === activeCat);
      const okQ = (!q || n.id.toLowerCase().includes(q) || n.title.toLowerCase().includes(q) || n.cat.toLowerCase().includes(q));
      if (okCat && okQ) visible.add(n.id);
    });
    document.getElementById(prefix + '_stats').textContent = `${visible.size} de ${N} notas visibles · ${edges.length} conexiones`;
    edgeEls.forEach(e => {
      const ok = visible.has(e.s) && visible.has(e.t);
      e.el.setAttribute('stroke', e.same ? e.c : '#94a3b8');
      e.el.setAttribute('stroke-width', e.same ? '1.3' : '0.9');
      e.el.setAttribute('opacity', ok ? (e.same ? '0.42' : '0.26') : '0.03');
    });
    Object.values(nodeEls).forEach(({ circ, lbl, node }) => {
      const ok = visible.has(node.id);
      circ.setAttribute('opacity', ok ? '1' : '0.14');
      lbl.setAttribute('opacity', ok ? '1' : '0.14');
      lbl.setAttribute('font-weight', '400');
    });
    if (lockedId && visible.has(lockedId)) highlightNode(lockedId);
  }

  // Zoom y Pan
  function updateTransform() {
    gRoot.setAttribute('transform', `translate(${tx.toFixed(1)}, ${ty.toFixed(1)}) scale(${scale.toFixed(3)})`);
  }
  svg.addEventListener('wheel', ev => {
    ev.preventDefault();
    const f = ev.deltaY < 0 ? 1.12 : 0.89;
    scale = Math.min(Math.max(scale * f, 0.5), 4.5);
    updateTransform();
  }, { passive: false });

  let drag = false, sx = 0, sy = 0;
  svg.addEventListener('mousedown', ev => { drag = true; sx = ev.clientX; sy = ev.clientY; });
  window.addEventListener('mousemove', ev => {
    if (!drag) return;
    tx += (ev.clientX - sx) * (1120 / svg.clientWidth);
    ty += (ev.clientY - sy) * (1120 / svg.clientHeight);
    sx = ev.clientX; sy = ev.clientY;
    updateTransform();
  });
  window.addEventListener('mouseup', () => { drag = false; });

  window['hebZoom_' + prefix] = f => { scale = Math.min(Math.max(scale * f, 0.5), 4.5); updateTransform(); };
  window['hebReset_' + prefix] = () => { tx = 0; ty = 0; scale = 1; lockedId = null; updateTransform(); applyVisualState(); };
  window['hebFilter_' + prefix] = () => { lockedId = null; applyVisualState(); };

  applyVisualState();
  // Seleccionar nodo central mas conectado al iniciar
  const topNode = [...nodes].sort((a, b) => b.deg - a.deg)[0];
  if (topNode) showInfo(topNode);
}
function hebZoom(p, f) { window['hebZoom_' + p](f); }
function hebReset(p) { window['hebReset_' + p](); }
function hebFilter(p) { window['hebFilter_' + p](); }
function hebTogglePng(p) {
  const b = document.getElementById(p + '_pngbox');
  b.style.display = (b.style.display === 'none') ? 'block' : 'none';
}
"""


REFERENCIAS_APA = [
    ("Nazaroff, W. W. (2004). Indoor particle dynamics. Indoor Air, 14(Suppl. 7), 175–183.", "https://doi.org/10.1111/j.1600-0668.2004.00286.x"),
    ("Crilley, L. R., et al. (2018). Evaluation of a low-cost optical particle counter (Alphasense OPC-N2) for ambient air monitoring. Atmospheric Measurement Techniques, 11(2), 709–720.", "https://doi.org/10.5194/amt-11-709-2018"),
    ("Petters, M. D., & Kreidenweis, S. M. (2007). A single parameter representation of hygroscopic growth and cloud condensation nucleus activity. Atmospheric Chemistry and Physics, 7(8), 1961–1971.", "https://doi.org/10.5194/acp-7-1961-2007"),
    ("Manwell, J. F., & McGowan, J. G. (1993). Lead acid battery storage model for hybrid energy systems. Solar Energy, 50(5), 399–405.", "https://doi.org/10.1016/0038-092X(93)90060-2"),
    ("Goebel, R., Sanfelice, R. G., & Teel, A. R. (2009). Hybrid dynamical systems. IEEE Control Systems Magazine, 29(2), 28–93.", "https://doi.org/10.1109/MCS.2008.931718"),
    ("Giordano, M. R., et al. (2021). From low-cost sensors to high-quality data: A summary of challenges and best practices. Journal of Aerosol Science, 158, 105833.", "https://doi.org/10.1016/j.jaerosci.2021.105833"),
    ("Karagulian, F., et al. (2019). Review of the performance of low-cost sensors for air quality monitoring. Atmosphere, 10(9), 506.", "https://doi.org/10.3390/atmos10090506"),
    ("Heffernan, C., et al. (2023). Dynamic spatial filtering for PM2.5 low-cost sensor networks. The Annals of Applied Statistics, 17(4), 3056–3087.", "https://doi.org/10.1214/23-AOAS1751"),
    ("Sudevalayam, S., & Kulkarni, P. (2011). Energy harvesting sensor nodes: Survey and implications. IEEE Communications Surveys & Tutorials, 13(3), 443–461.", "https://doi.org/10.1109/SURV.2011.060710.00094"),
    ("Adelantado, F., et al. (2017). Understanding the limits of LoRaWAN. IEEE Communications Magazine, 55(9), 34–40.", "https://doi.org/10.1109/MCOM.2017.1600613"),
    ("Addabbo, T., et al. (2021). Solar Energy Harvesting for LoRaWAN-Based Pervasive Environmental Monitoring. Acta IMEKO, 10(2), 146–154.", "https://doi.org/10.21014/acta_imeko.v10i2.1046"),
    ("Merenda, M., Porcaro, C., & Iero, D. (2020). Edge machine learning for AI-enabled IoT devices: A review. Sensors, 20(9), 2533.", "https://doi.org/10.3390/s20092533"),
    ("Rajapakse, V., Karunanayake, I., & Ahmed, N. (2023). Intelligence at the extreme edge: A survey on reformable TinyML. ACM Computing Surveys, 55(13s), 1–30.", "https://doi.org/10.1145/3583683"),
    ("David, R., et al. (2021). TensorFlow Lite Micro: Embedded Machine Learning for TinyML Systems. MLSys, 3, 800–811.", "https://doi.org/10.48550/arXiv.2010.08678"),
]


# ==============================================================================
# 3. BITACORA + GRAFO DE CONOCIMIENTO (W1-3)
# ==============================================================================
def generar_bitacora_html(grafo_data: dict) -> Path:
    refs_li = "\n".join(
        f'<li>{html.escape(cite)} <a href="{url}" target="_blank" rel="noopener">{url}</a></li>'
        for cite, url in REFERENCIAS_APA
    )
    grafo_json = json.dumps(grafo_data, ensure_ascii=False)
    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bitácora W1-3 y Grafo de Conocimiento Interactivo · MS26_E16</title>
<style>
  :root {{
    --bg: #f6f8fb; --card: #ffffff; --ink: #1e293b; --muted: #475569;
    --navy: #002060; --teal: #0f766e; --line: #e2e8f0; --accent: #eef4ff;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
         background: var(--bg); color: var(--ink); line-height: 1.6; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 28px 20px 60px; }}
  header {{ background: linear-gradient(135deg, #002060, #0f4c81); color: #fff;
            padding: 28px 32px; border-radius: 16px; margin-bottom: 24px; }}
  header h1 {{ margin: 0 0 6px; font-size: 1.75rem; }}
  header p {{ margin: 0; opacity: .92; font-size: .98rem; }}
  .badge {{ display: inline-block; background: rgba(255,255,255,.18); padding: 3px 10px;
            border-radius: 999px; font-size: .8rem; margin-right: 6px; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px;
           padding: 22px 26px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(15,23,42,.04); }}
  h2 {{ color: var(--navy); margin-top: 0; font-size: 1.25rem; border-bottom: 2px solid var(--accent); padding-bottom: 8px; }}
  h3 {{ color: var(--teal); margin-bottom: 6px; font-size: 1.05rem; }}
  .timeline {{ border-left: 3px solid var(--navy); padding-left: 18px; margin-left: 6px; }}
  .step {{ margin-bottom: 18px; position: relative; }}
  .step::before {{ content: ''; width: 12px; height: 12px; background: var(--teal); border-radius: 50%;
                   position: absolute; left: -25px; top: 6px; border: 2px solid #fff; }}
  .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 16px; }}
  .kpi {{ background: var(--accent); border-radius: 10px; padding: 14px 16px; }}
  .kpi strong {{ display: block; font-size: 1.35rem; color: var(--navy); }}
  ul.refs li {{ margin-bottom: 8px; font-size: .92rem; }}
  table {{ width: 100%; border-collapse: collapse; font-size: .93rem; }}
  th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--line); text-align: left; }}
  th {{ background: var(--accent); color: var(--navy); }}
  {HEB_CSS}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div><span class="badge">M&amp;S 2026-II</span><span class="badge">Código MS26_E16</span><span class="badge">Luis Mateo Nieto Vargas</span></div>
    <h1>Bitácora de Investigación y Grafo de Conocimiento Interactivo</h1>
    <p>Proyecto: <em>Sistema de Inteligencia Artificial Embebida para la Predicción Temprana de PM<sub>2.5</sub> en Nodos Sensores Autónomos</em></p>
  </header>

  <div class="card">
    <h2>1. El hilo conductor de la semana (en palabras simples)</h2>
    <p>Arrancamos con una inquietud muy concreta de Santa Marta: un sensor económico de PM<sub>2.5</sub> se deja engañar por la humedad nocturna de la costa (cuando pasa de 85 %) y, si además manda alertas por radio LoRaWAN cada vez que la lectura sube, se gasta la batería antes de tiempo. En lugar de quedarnos en teoría o en curvas inventadas, conectamos todo el flujo con <strong>datos reales de las estaciones oficiales CORPAMAG/SISAIRE (UNIMAG y TAYRONA)</strong>, armamos un modelo en <strong>Simulink que corre solo sin errores</strong> y comprobamos con tiempos reales de un <strong>ESP32-S3</strong> que pensar en el nodo sale miles de veces más barato que transmitir.</p>
    <div class="grid2">
      <div class="kpi"><strong>1,305 + 2,170 h</strong>Datos reales horarios limpios (UNIMAG y TAYRONA)</div>
      <div class="kpi"><strong>5.53e-5 µg/m³</strong>Diferencia máxima Simulink vs. ode45 (2.78 µV en batería)</div>
      <div class="kpi"><strong>2,454× a 7,738×</strong>Ahorro energético de inferencia int8 frente a LoRaWAN</div>
    </div>
  </div>

  <div class="card">
    <h2>2. Bitácora paso a paso (Estaciones 1 a 5 de W1-3)</h2>
    <div class="timeline">
      <div class="step">
        <h3>Estación 1 · Pregunta Faro y Bóveda Obsidian</h3>
        <p>Construimos la bóveda <code>boveda_MS_2026-II</code> cruzando literatura Q1 de sensores ópticos (Crilley et al., 2018; Petters &amp; Kreidenweis, 2007), balance en microentornos (Nazaroff, 2004), batería KiBaM (Manwell &amp; McGowan, 1993), sistemas híbridos (Goebel et al., 2009) y TinyML en ESP32-S3 (Merenda et al., 2020; Rajapakse et al., 2023).</p>
      </div>
      <div class="step">
        <h3>Estación 2 · Datos reales SISAIRE y entrenamiento sin fuga</h3>
        <p>En <code>MS26_E16_00_datos_y_entrenamiento.m</code> calibramos la memoria natural del aire en UNIMAG (&rho; = 0.6416, q<sub>w</sub> = 41.56) y entrenamos modelos ligeros a 1 hora (70 % train / 30 % test cronológico en UNIMAG + validación externa 0-shot en TAYRONA). <code>Ridge-ARX</code> logró MAE = 2.64 µg/m³ en UNIMAG Test y <code>Tree-ARX</code> generalizó con R² = 0.584 en TAYRONA.</p>
      </div>
      <div class="step">
        <h3>Estación 3 · Simulink autocontenido y chequeo contra ode45</h3>
        <p>Corregimos el error de variables faltantes guardando parámetros y series reales dentro del <code>ModelWorkspace</code> de <code>MS26_E16_Nodo_PM25_Semilla.slx</code>. Al abrirlo desde cero con <code>clear all</code> simuló 8,477 pasos sin fallos. En la semana húmeda real R2 (junio 2024), la humedad nocturna (>85 % el 47.9 % del tiempo) disparó alertas falsas el 15.5 % de la semana.</p>
      </div>
      <div class="step">
        <h3>Estación 4 · Atlas Dinámico V0 (Láminas A0–A5)</h3>
        <p>Mapeamos las transiciones suaves de energía-varianza (H<sub>min</sub> = 0.0500 Wh/ciclo, H<sub>sat</sub> = 0.1433 Wh/ciclo) y las conmutaciones no suaves del umbral LoRaWAN y corte BMS (3.30 V / 3.65 V), comprobando que no dependen del paso de integración (&Delta;t/2) ni del transitorio (2&times;).</p>
      </div>
      <div class="step">
        <h3>Estación 5 · Puente con hardware real ESP32-S3</h3>
        <p>Al cruzar con las mediciones HIL reales de <code>esp32_hil_comparison.csv</code>, ejecutar <code>DLinear (int8)</code> cuesta 6.40 µJ y <code>MLP (int8)</code> 20.18 µJ frente a 49.50 mJ de un paquete LoRaWAN: filtrar localmente antes de transmitir es la decisión ganadora.</p>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>3. Grafo de Conocimiento Interactivo (Bóveda Obsidian)</h2>
    <p>Explora las notas y conexiones reales de la bóveda con agrupación jerárquica de aristas (<em>hierarchical edge bundling</em>). Pasa el mouse o haz clic en cualquier nodo para fijarlo, inspeccionar su resumen, abrir su DOI o navegar por sus vecinos.</p>
    {heb_html_block("bit")}
  </div>

  <div class="card">
    <h2>4. Lista de chequeo de entregables</h2>
    <table>
      <tr><th>Entregable</th><th>Archivo</th><th>Estado</th></tr>
      <tr><td>Ficha T0 diligenciada (42 campos)</td><td><code>entregables_html/Ficha_T0_E16_Luis_Nieto_COMPLETA.html</code></td><td>Listo</td></tr>
      <tr><td>Simulink autocontenido con datos reales</td><td><code>simulink/MS26_E16_Nodo_PM25_Semilla.slx</code></td><td>Probado con <code>clear all</code></td></tr>
      <tr><td>Informe PDF coloquial con citas APA 7</td><td><code>docs/Informe_Modelo_Semilla_MS26_E16.pdf</code></td><td>14 páginas</td></tr>
      <tr><td>Dashboard interactivo todo-en-uno</td><td><code>entregables_html/Dashboard_Interactivo_MS26_E16.html</code></td><td>Listo</td></tr>
    </table>
  </div>

  <div class="card">
    <h2>5. Referencias verificadas (APA 7 + DOI)</h2>
    <ul class="refs">{refs_li}</ul>
  </div>
</div>

<script>
const GRAFO_DATA = {grafo_json};
{HEB_JS}
initHEB('bit', GRAFO_DATA);
</script>
</body>
</html>
"""
    out_path = OUT_DIR / "Bitacora_y_Grafo_W1-3_MS26_E16.html"
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path


# ==============================================================================
# 4. DASHBOARD INTERACTIVO AUTOCONTENIDO
# ==============================================================================
def generar_dashboard_html(data: dict, grafo_data: dict) -> Path:
    data_json = json.dumps(data, ensure_ascii=False)
    refs_json = json.dumps(REFERENCIAS_APA, ensure_ascii=False)
    grafo_json = json.dumps(grafo_data, ensure_ascii=False)

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard Interactivo · Modelo Semilla MS26_E16</title>
<style>
  :root {{
    --bg: #f3f6fb; --card: #ffffff; --ink: #0f172a; --muted: #475569;
    --navy: #002060; --teal: #0f766e; --amber: #b45309; --red: #b91c1c; --line: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
         background: var(--bg); color: var(--ink); }}
  header {{ background: linear-gradient(120deg, #002060, #0d5c63); color: #fff; padding: 20px 28px; }}
  header h1 {{ margin: 0 0 4px; font-size: 1.45rem; }}
  header p {{ margin: 0; opacity: .9; font-size: .92rem; }}
  nav.tabs {{ display: flex; flex-wrap: wrap; gap: 8px; padding: 14px 28px; background: #fff;
              border-bottom: 1px solid var(--line); position: sticky; top: 0; z-index: 20; }}
  nav.tabs button {{ border: 1px solid var(--line); background: #f8fafc; color: var(--ink);
                     padding: 8px 14px; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: .9rem; }}
  nav.tabs button.active {{ background: var(--navy); color: #fff; border-color: var(--navy); }}
  main {{ max-width: 1180px; margin: 0 auto; padding: 22px 20px 60px; }}
  section.tab {{ display: none; }}
  section.tab.active {{ display: block; }}
  .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 16px; }}
  .grid3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px;
           padding: 18px 20px; margin-bottom: 16px; box-shadow: 0 2px 6px rgba(15,23,42,.04); }}
  h2 {{ margin: 0 0 10px; color: var(--navy); font-size: 1.18rem; }}
  h3 {{ margin: 0 0 8px; color: var(--teal); font-size: 1rem; }}
  .ctrl {{ margin-bottom: 14px; }}
  .ctrl label {{ display: flex; justify-content: space-between; font-size: .9rem; font-weight: 600; margin-bottom: 4px; }}
  .ctrl input[type=range], .ctrl select {{ width: 100%; }}
  .kpi {{ background: #f8fafc; border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; }}
  .kpi small {{ color: var(--muted); display: block; font-size: .8rem; }}
  .kpi strong {{ font-size: 1.35rem; color: var(--navy); }}
  .pill {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: .82rem; font-weight: 700; }}
  .ok {{ background: #dcfce7; color: #166534; }}
  .warn {{ background: #fef3c7; color: #92400e; }}
  .bad {{ background: #fee2e2; color: #991b1b; }}
  svg.chart {{ width: 100%; height: 280px; background: #fff; border: 1px solid var(--line); border-radius: 8px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: .88rem; }}
  th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: left; }}
  th {{ background: #eef4ff; color: var(--navy); }}
  .gallery {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }}
  .fig {{ background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 10px; cursor: zoom-in; }}
  .fig img {{ width: 100%; height: 170px; object-fit: contain; }}
  .fig p {{ margin: 6px 0 0; font-size: .84rem; color: var(--muted); text-align: center; }}
  .modal {{ display: none; position: fixed; inset: 0; background: rgba(15,23,42,.88); z-index: 999;
            align-items: center; justify-content: center; padding: 20px; }}
  .modal.open {{ display: flex; }}
  .modal img {{ max-width: 96vw; max-height: 92vh; background: #fff; border-radius: 10px; }}
  .tip {{ font-size: .85rem; color: var(--muted); margin-top: 6px; }}
  {HEB_CSS}
</style>
</head>
<body>
<header>
  <h1>Dashboard Interactivo · Modelo Semilla V0 (MS26_E16)</h1>
  <p>Datos reales SISAIRE (UNIMAG &amp; TAYRONA) · Simulink autocontenido · Puente energético ESP32-S3 · Grafo de Conocimiento</p>
</header>

<nav class="tabs">
  <button class="active" onclick="openTab('sim', this)">1. Simulador Interactivo</button>
  <button onclick="openTab('datos', this)">2. Datos Reales SISAIRE</button>
  <button onclick="openTab('matlab', this)">3. Trabajo en MATLAB y Simulink</button>
  <button onclick="openTab('esp32', this)">4. Puente ESP32-S3</button>
  <button onclick="openTab('grafo', this)">5. Grafo y Referencias</button>
</nav>

<main>
  <!-- TAB 1: SIMULADOR -->
  <section id="sim" class="tab active">
    <div class="grid2">
      <div class="card">
        <h2>Mueve las perillas del nodo</h2>
        <p class="tip">Prueba qué pasa cuando sube la humedad nocturna en Santa Marta y decide si conviene correr TinyML en el ESP32-S3 antes de transmitir.</p>
        <div class="ctrl">
          <label><span>Humedad relativa (RH)</span><span id="lbl_rh">88 %</span></label>
          <input id="sl_rh" type="range" min="40" max="97" step="1" value="88" oninput="updateSim()">
        </div>
        <div class="ctrl">
          <label><span>PM<sub>2.5</sub> real en el aire</span><span id="lbl_pm">14 µg/m³</span></label>
          <input id="sl_pm" type="range" min="2" max="55" step="1" value="14" oninput="updateSim()">
        </div>
        <div class="ctrl">
          <label><span>Umbral de alerta LoRaWAN (&theta;<sub>alerta</sub>)</span><span id="lbl_th">35 µg/m³</span></label>
          <input id="sl_th" type="range" min="20" max="60" step="1" value="35" oninput="updateSim()">
        </div>
        <div class="ctrl">
          <label><span>Modelo cuantizado en ESP32-S3 (int8)</span></label>
          <select id="sel_mdl" onchange="updateSim()"></select>
        </div>
      </div>

      <div class="card">
        <h2>Respuesta instantánea del modelo</h2>
        <div class="grid2">
          <div class="kpi"><small>Factor de inflación óptica g(RH)</small><strong id="out_g">2.70×</strong></div>
          <div class="kpi"><small>Lectura del sensor óptico y<sub>opt</sub></small><strong id="out_y">37.8 µg/m³</strong></div>
          <div class="kpi"><small>Energía de inferencia ESP32-S3</small><strong id="out_einf">6.40 µJ</strong></div>
          <div class="kpi"><small>Ahorro vs. transmisión LoRaWAN (49.5 mJ)</small><strong id="out_rat">7,738×</strong></div>
        </div>
        <div style="margin-top:16px">
          <span id="out_estado" class="pill warn">Falsa alerta por humedad</span>
          <p id="out_explica" class="tip"></p>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 2: DATOS REALES -->
  <section id="datos" class="tab">
    <div class="card">
      <h2>Semana real húmeda en UNIMAG (05–12 jun 2024, 99.4 % medida)</h2>
      <p class="tip">Pasa el cursor sobre la gráfica para ver hora a hora el PM<sub>2.5</sub> real de SISAIRE, la lectura óptica inflada por la humedad y cuándo supera el umbral de 35 µg/m³.</p>
      <svg id="svg_win" class="chart" viewBox="0 0 900 280"></svg>
      <p id="win_hover" class="tip">Pasa el mouse por la gráfica para inspeccionar un punto horario.</p>
    </div>
    <div class="card">
      <h2>Entrenamiento predictivo t+1h sin fuga de datos (UNIMAG 70/30 + TAYRONA 0-shot)</h2>
      <table id="tbl_met"><thead><tr><th>Modelo</th><th>Conjunto</th><th>MAE (µg/m³)</th><th>RMSE (µg/m³)</th><th>R²</th></tr></thead><tbody></tbody></table>
    </div>
  </section>

  <!-- TAB 3: MATLAB & SIMULINK -->
  <section id="matlab" class="tab">
    <div class="card">
      <h2>¿Qué hace cada script de MATLAB y Simulink?</h2>
      <table>
        <tr><th>Script</th><th>Para qué sirve (en palabras simples)</th></tr>
        <tr><td><code>MS26_E16_00_datos_y_entrenamiento.m</code></td><td>Lee los CSV reales de SISAIRE (UNIMAG y TAYRONA), entrena Ridge-ARX y Tree-ARX a 1 hora y extrae 3 semanas reales.</td></tr>
        <tr><td><code>MS26_E16_01_analisis_simbolico.m</code></td><td>Saca fórmulas exactas de equilibrios, sensibilidad a la humedad y puntos de cambio en batería.</td></tr>
        <tr><td><code>MS26_E16_02_build_simulink.m</code></td><td>Construye el modelo Simulink autocontenido (<code>ModelWorkspace</code> interno), simula R1, R2 y R3 y lo compara con <code>ode45</code>.</td></tr>
        <tr><td><code>MS26_E16_03_Atlas_codim1.m</code></td><td>Mueve un parámetro a la vez (cosecha solar o umbral LoRaWAN) y revisa que no haya errores numéricos.</td></tr>
        <tr><td><code>MS26_E16_04_Atlas_codim2.m</code></td><td>Genera mapas de calor 2D combinando cosecha solar vs. esfuerzo y humedad vs. umbral de alerta.</td></tr>
        <tr><td><code>MS26_E16_05_puente_esp32.m</code></td><td>Exporta la semana real y calcula cuántas veces más barata es la inferencia TinyML en ESP32-S3 frente a LoRaWAN.</td></tr>
      </table>
    </div>
    <div class="card">
      <h2>Galería de láminas generadas (clic para ampliar)</h2>
      <div class="gallery" id="gal"></div>
    </div>
  </section>

  <!-- TAB 4: ESP32-S3 -->
  <section id="esp32" class="tab">
    <div class="card">
      <h2>Comparativa real en ESP32-S3 (de <code>esp32_hil_comparison.csv</code>)</h2>
      <div class="ctrl" style="max-width:260px">
        <label><span>Filtrar por precisión</span></label>
        <select id="sel_prec" onchange="renderEsp32()">
          <option value="int8" selected>int8 (cuantizado 8 bits)</option>
          <option value="int16">int16 (16 bits)</option>
          <option value="fp32">fp32 (punto flotante)</option>
        </select>
      </div>
      <table id="tbl_esp"><thead><tr><th>Modelo</th><th>MAE HIL (µg/m³)</th><th>Latencia (µs)</th><th>Energía (µJ)</th><th>Ahorro vs. LoRaWAN</th></tr></thead><tbody></tbody></table>
    </div>
  </section>

  <!-- TAB 5: GRAFO Y REFERENCIAS -->
  <section id="grafo" class="tab">
    <div class="card">
      <h2>Grafo de Conocimiento Interactivo (Bóveda Obsidian)</h2>
      <p class="tip">Filtra por categoría, busca conceptos, haz zoom con la rueda del ratón y clic en cualquier nodo para explorar sus conexiones y fuentes.</p>
      {heb_html_block("dash")}
    </div>
    <div class="card">
      <h2>Referencias bibliográficas (APA 7 + DOI)</h2>
      <ul id="ul_refs"></ul>
    </div>
  </section>
</main>

<div id="modal" class="modal" onclick="this.classList.remove('open')">
  <img id="modal_img" src="" alt="Vista ampliada">
</div>

<script>
const DATA = {data_json};
const REFS = {refs_json};
const GRAFO_DATA = {grafo_json};
{HEB_JS}

function openTab(id, btn) {{
  document.querySelectorAll('section.tab').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}}

function zoomImg(src) {{
  document.getElementById('modal_img').src = src;
  document.getElementById('modal').classList.add('open');
}}

// Poblar selector de modelos int8
const int8Mdls = DATA.esp32.filter(r => r.precision === 'int8');
const selMdl = document.getElementById('sel_mdl');
int8Mdls.forEach((m, i) => {{
  const opt = document.createElement('option');
  opt.value = i;
  opt.textContent = `${{m.model}} (MAE ${{m.mae}}, ${{m.e_inf_uJ}} µJ)`;
  if (m.model === 'DLinear') opt.selected = true;
  selMdl.appendChild(opt);
}});

function updateSim() {{
  const rh = +document.getElementById('sl_rh').value;
  const pm = +document.getElementById('sl_pm').value;
  const th = +document.getElementById('sl_th').value;
  const mdl = int8Mdls[+selMdl.value];
  document.getElementById('lbl_rh').textContent = rh + ' %';
  document.getElementById('lbl_pm').textContent = pm + ' µg/m³';
  document.getElementById('lbl_th').textContent = th + ' µg/m³';

  const aw = Math.min(Math.max(rh / 100, 0), 0.97);
  const g = rh < 85 ? (1 + 0.15 * aw) : (1 + (1 / 1.65) * 0.38 * aw / (1 - aw));
  const y = g * pm;

  document.getElementById('out_g').textContent = g.toFixed(2) + '×';
  document.getElementById('out_y').textContent = y.toFixed(1) + ' µg/m³';
  document.getElementById('out_einf').textContent = mdl.e_inf_uJ.toFixed(2) + ' µJ';
  document.getElementById('out_rat').textContent = Math.round(mdl.ratio).toLocaleString('es-CO') + '×';

  const st = document.getElementById('out_estado');
  const ex = document.getElementById('out_explica');
  if (pm >= th) {{
    st.className = 'pill bad'; st.textContent = 'Episodio real de PM2.5';
    ex.textContent = `El aire real (${{pm}} µg/m³) supera el umbral (${{th}} µg/m³): el nodo debe transmitir la alerta por LoRaWAN.`;
  }} else if (y >= th) {{
    st.className = 'pill warn'; st.textContent = 'Falsa alerta por humedad';
    ex.textContent = `El aire real está en ${{pm}} µg/m³, pero la humedad (${{rh}} %) infla el sensor óptico a ${{y.toFixed(1)}} µg/m³. Correr ${{mdl.model}} en ESP32-S3 ahorra el paquete LoRaWAN (${{Math.round(mdl.ratio)}}× más barato).`;
  }} else {{
    st.className = 'pill ok'; st.textContent = 'Operación normal sin transmisión';
    ex.textContent = `Ni el aire real ni la lectura óptica (${{y.toFixed(1)}} µg/m³) cruzan el umbral de ${{th}} µg/m³. El radio sigue en reposo.`;
  }}
}}
updateSim();

// Grafica SVG de la ventana real
function drawWinChart() {{
  const svg = document.getElementById('svg_win');
  const rows = DATA.ventana;
  const W = 900, H = 280, padL = 48, padR = 20, padT = 18, padB = 30;
  const maxY = 85;
  const x = t => padL + (t / 168) * (W - padL - padR);
  const y = v => H - padB - (Math.min(v, maxY) / maxY) * (H - padT - padB);

  const pathReal = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(r.pm25_sisaire).toFixed(1)).join(' ');
  const pathOpt  = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(r.pm25_optico).toFixed(1)).join(' ');
  const yTh = y(35).toFixed(1);

  let htmlSvg = `
    <line x1="${{padL}}" y1="${{yTh}}" x2="${{W-padR}}" y2="${{yTh}}" stroke="#64748b" stroke-dasharray="5,4"/>
    <text x="${{W-padR-110}}" y="${{yTh-5}}" font-size="11" fill="#475569">Umbral 35 µg/m³</text>
    <path d="${{pathOpt}}" fill="none" stroke="#d97706" stroke-width="1.8"/>
    <path d="${{pathReal}}" fill="none" stroke="#1d4ed8" stroke-width="2"/>
    <text x="${{padL+6}}" y="20" font-size="12" fill="#1d4ed8" font-weight="700">― PM2.5 Real (SISAIRE UNIMAG)</text>
    <text x="${{padL+230}}" y="20" font-size="12" fill="#d97706" font-weight="700">― Lectura Óptica con Humedad</text>
    <line x1="${{padL}}" y1="${{H-padB}}" x2="${{W-padR}}" y2="${{H-padB}}" stroke="#94a3b8"/>
    <text x="${{W/2}}" y="${{H-6}}" font-size="11" fill="#475569" text-anchor="middle">Horas de la semana (0 a 168 h)</text>
  `;
  rows.forEach((r, idx) => {{
    if (idx % 2 === 0) {{
      htmlSvg += `<circle cx="${{x(r.t_h).toFixed(1)}}" cy="${{y(r.pm25_optico).toFixed(1)}}" r="5" fill="transparent" data-idx="${{idx}}" onmouseover="hoverWin(this)"/>`;
    }}
  }});
  svg.innerHTML = htmlSvg;
}}
function hoverWin(el) {{
  const r = DATA.ventana[+el.dataset.idx];
  document.getElementById('win_hover').textContent =
    `Hora ${{r.t_h}} h | PM2.5 real: ${{r.pm25_sisaire}} µg/m³ | Óptico: ${{r.pm25_optico}} µg/m³ | RH: ${{r.rh_pct}} % | Batería: ${{r.v_bat}} V`;
}}
drawWinChart();

// Tabla metricas
const tbMet = document.querySelector('#tbl_met tbody');
DATA.metricas.forEach(m => {{
  tbMet.innerHTML += `<tr><td>${{m.modelo}}</td><td>${{m.split}}</td><td>${{m.mae}}</td><td>${{m.rmse}}</td><td>${{m.r2}}</td></tr>`;
}});

// Galeria MATLAB/Simulink
const figs = [
  ['../figuras/A0_diagrama_simulink.png', 'A0 · Diagrama de bloques Simulink'],
  ['../figuras/V0_entrenamiento_datos_reales.png', 'V0 · Entrenamiento real UNIMAG + TAYRONA'],
  ['../figuras/A5_galeria_regimenes_simulink.png', 'A5 · Tres semanas reales en Simulink'],
  ['../figuras/V1_verificacion_simulink_vs_ode45.png', 'V1 · Chequeo cruzado Simulink vs. ode45'],
  ['../figuras/A1_codim1_suave.png', 'A1 · Barrido suave energía vs. varianza'],
  ['../figuras/A2_codim1_nosuave.png', 'A2 · Umbral LoRaWAN y conmutaciones'],
  ['../figuras/A3_codim2_suave.png', 'A3 · Mapa 2D energía-varianza'],
  ['../figuras/A4_codim2_nosuave.png', 'A4 · Mapa 2D humedad vs. umbral'],
  ['../figuras/V2_puente_esp32_energia.png', 'V2 · Puente energético ESP32-S3']
];
const gal = document.getElementById('gal');
figs.forEach(([src, cap]) => {{
  gal.innerHTML += `<div class="fig" onclick="zoomImg('${{src}}')"><img src="${{src}}" alt="${{cap}}"><p>${{cap}}</p></div>`;
}});

// Tabla ESP32
function renderEsp32() {{
  const p = document.getElementById('sel_prec').value;
  const tb = document.querySelector('#tbl_esp tbody');
  tb.innerHTML = '';
  DATA.esp32.filter(r => r.precision === p).forEach(r => {{
    tb.innerHTML += `<tr><td>${{r.model}}</td><td>${{r.mae}}</td><td>${{r.lat_us}}</td><td>${{r.e_inf_uJ}}</td><td><b>${{Math.round(r.ratio).toLocaleString('es-CO')}}×</b></td></tr>`;
  }});
}}
renderEsp32();

// Referencias
const ulRefs = document.getElementById('ul_refs');
REFS.forEach(([c, u]) => {{
  ulRefs.innerHTML += `<li style="margin-bottom:8px">${{c}} <a href="${{u}}" target="_blank" rel="noopener">${{u}}</a></li>`;
}});
initHEB('dash', GRAFO_DATA);
</script>
</body>
</html>
"""
    out_path = OUT_DIR / "Dashboard_Interactivo_MS26_E16.html"
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path


def main() -> None:
    p_ficha = generar_ficha_t0()
    data = cargar_datos_reales()
    grafo_data = extraer_grafo_boveda()
    print(f"Grafo extraido de boveda_MS_2026-II: {len(grafo_data['nodes'])} nodos, {len(grafo_data['edges'])} aristas")
    p_bit = generar_bitacora_html(grafo_data)
    p_dash = generar_dashboard_html(data, grafo_data)
    print("HTMLs generados correctamente:")
    for p in (p_ficha, p_bit, p_dash):
        print(f"  - {p} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
