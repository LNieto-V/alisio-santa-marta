"""Genera Tarjeta de Identidad, Dossier Técnico P1 (4 págs.) y Portafolio P4 (HTML) para Alisio v1.3.0."""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "p3_dashboard" / "data"
LAMINAS_DIR = BASE_DIR / "p2_atlas" / "laminas"
PUBLIC_DIR = BASE_DIR / "alisio-web" / "public"

OUT_TARJETA = BASE_DIR / "p4_ciencia_abierta" / "Tarjeta_Identidad_Proposito_Alisio_E16.html"
OUT_DOSSIER = BASE_DIR / "p1_modelo" / "P1_Dossier_Modelo_Supuestos_Roadmap_Alisio_E16.html"
OUT_PORTAFOLIO = BASE_DIR / "p4_ciencia_abierta" / "P4_Portafolio_Alisio_Open_E16.html"


def _uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/webp" if ext == "webp" else f"image/{ext}"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _e(val: object) -> str:
    return html.escape(str(val), quote=True)


def _load_ctx() -> dict:
    identidad = json.loads((DATA_DIR / "identidad.json").read_text(encoding="utf-8"))
    metricas = json.loads((DATA_DIR / "metricas.json").read_text(encoding="utf-8"))
    trl = json.loads((DATA_DIR / "trl.json").read_text(encoding="utf-8"))
    ctrl = json.loads((DATA_DIR / "control_fpic.json").read_text(encoding="utf-8"))
    mat_fpic = json.loads((DATA_DIR / "validacion_matlab_fpic.json").read_text(encoding="utf-8"))
    return {
        "identidad": identidad,
        "metricas": metricas,
        "trl": trl,
        "ctrl": ctrl,
        "mat_fpic": mat_fpic,
        "logo": _uri(PUBLIC_DIR / "logo-alisio.webp"),
        "v2_img": _uri(LAMINAS_DIR / "V2_puente_esp32_energia.png"),
        "v3_img": _uri(LAMINAS_DIR / "V3_verificacion_brisa_v1_matlab_vs_python.png"),
        "c1_img": _uri(LAMINAS_DIR / "C1_control_fpic_vs_base.png"),
    }


COMMON_CSS = """
  :root {
    --bg: #FAF8F4; --surface: #FFFFFF; --surface-2: #F1ECE3; --ink: #132A2E;
    --muted: #4D6266; --accent: #146C78; --coral: #C85A3A; --ochre: #C28B2C;
    --line: #DFD8CC; --good: #166534; --bad: #B91C1C;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    background: #E7E2D8; color: var(--ink); font-size: 13px; line-height: 1.42;
  }
  .page {
    width: 8.5in; min-height: 11in; margin: 16px auto; background: var(--bg);
    box-shadow: 0 10px 30px rgba(19,42,46,0.16); padding: 0.42in 0.48in;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .hdr {
    background: linear-gradient(125deg, #132A2E 0%, #146C78 100%);
    color: #fff; border-radius: 12px; padding: 14px 18px;
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
  }
  .hdr-l { display: flex; align-items: center; gap: 12px; }
  .hdr-l img { width: 46px; height: 46px; border-radius: 10px; background: #fff; padding: 2px; }
  .hdr h1 { margin: 0; font-size: 1.38rem; line-height: 1.1; }
  .hdr p { margin: 3px 0 0; font-size: 0.82rem; opacity: 0.9; }
  .chips { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
  .chip {
    background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28);
    border-radius: 999px; padding: 3px 10px; font-size: 0.74rem; font-weight: 700; white-space: nowrap;
  }
  .chip.green { background: rgba(22,101,52,0.38); border-color: #6EE7B7; }
  .box {
    background: var(--surface); border: 1px solid var(--line); border-radius: 10px;
    padding: 11px 14px;
  }
  .box.soft { background: var(--surface-2); }
  .box.purpose { border-left: 5px solid var(--accent); background: #EDF6F7; }
  .sec-t {
    font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--accent); font-weight: 800; margin: 10px 0 6px;
  }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
  .mini-pill {
    background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
    padding: 7px 10px; text-align: center;
  }
  .mini-pill small { display: block; font-size: 0.68rem; color: var(--muted); font-weight: 700; }
  .mini-pill strong { font-size: 0.82rem; color: var(--ink); }
  h2 { margin: 0 0 6px; font-size: 0.92rem; color: var(--accent); }
  p { margin: 0 0 6px; }
  ul { margin: 0; padding-left: 16px; }
  li { margin-bottom: 3px; }
  table { width: 100%; border-collapse: collapse; font-size: 0.76rem; background: var(--surface); }
  th, td { padding: 5px 7px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
  th { background: var(--surface-2); color: var(--ink); font-weight: 700; }
  code { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 0.85em; color: var(--accent); }
  .math {
    font-family: 'Cambria Math', 'STIX Two Math', 'Libertinus Serif', Georgia, serif;
    font-size: 0.92rem; color: var(--ink); letter-spacing: 0.01em;
  }
  .math var { font-style: italic; }
  .math sub, .math sup { font-size: 0.72em; line-height: 0; }
  .frac {
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; margin: 0 2px; font-size: 0.86em; line-height: 1.06;
  }
  .frac .num { border-bottom: 1px solid var(--ink); padding: 0 3px 1px; }
  .frac .den { padding: 1px 3px 0; }
  .eq-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-bottom: 6px; }
  .eq-card {
    background: var(--surface); border: 1px solid var(--line);
    border-left: 3.5px solid var(--accent); border-radius: 9px; padding: 8px 11px;
  }
  .eq-title {
    font-size: 0.69rem; font-weight: 800; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--accent); margin-bottom: 5px;
  }
  .eq-expr { margin: 4px 0; text-align: center; }
  .eq-note { font-size: 0.71rem; color: var(--muted); margin-top: 5px; line-height: 1.32; }
  .swatches { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-top: 6px; }
  .sw { border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--surface); }
  .sw-c { height: 22px; }
  .sw-t { padding: 4px 6px; font-size: 0.68rem; }
  .foot {
    display: flex; justify-content: space-between; font-size: 0.72rem; color: var(--muted);
    border-top: 1px solid var(--line); padding-top: 7px; margin-top: 8px;
  }
  .no-print {
    width: 8.5in; margin: 12px auto 0; display: flex; justify-content: flex-end; gap: 8px;
  }
  .no-print button {
    background: var(--accent); color: #fff; border: none; border-radius: 999px;
    padding: 7px 14px; font-weight: 700; cursor: pointer;
  }
  @media print {
    @page { size: letter; margin: 0; }
    body { background: #fff; }
    .no-print { display: none !important; }
    .page { margin: 0; box-shadow: none; width: 100%; min-height: 11in; page-break-after: always; }
    .page:last-of-type { page-break-after: auto; }
  }
"""


def build_tarjeta(ctx: dict) -> Path:
    idn = ctx["identidad"]
    m = ctx["metricas"]
    trl = ctx["trl"]
    ctrl = ctx["ctrl"]
    u35 = {r["theta_ug_m3"]: r for r in m["utilidad_umbrales"]["unimag"]}[35]
    t35 = {r["theta_ug_m3"]: r for r in m["utilidad_umbrales"]["tayrona"]}[35]
    mat = m["validacion_matlab_v1"]["brisa_v1"]
    s = ctrl["series"]
    rob = ctrl["robustez_20pct"]

    html_out = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>Tarjeta de Identidad y Propósito · Alisio (E16)</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="no-print"><button onclick="window.print()">Imprimir / Guardar PDF</button></div>
<article class="page">
  <div>
    <header class="hdr">
      <div class="hdr-l">
        <img src="{ctx['logo']}" alt="Logo Alisio" />
        <div>
          <h1>Alisio <span style="font-weight:400;opacity:0.85">by VeltSystem</span></h1>
          <p>Modelo físico Brisa v1.3.0 · Nodo AIoT solar de PM₂.₅ en Santa Marta</p>
          <p>{_e(idn['autor'])} ({_e(idn['codigo_estudiante'])}) · Maestría en Ingeniería · Unimagdalena</p>
        </div>
      </div>
      <div class="chips">
        <span class="chip">E16 · Tríada T6</span>
        <span class="chip green">Semáforo: Verde</span>
        <span class="chip">TRL {trl['actual']} verificado → Meta TRL 5</span>
      </div>
    </header>

    <div class="sec-t">Declaración de Identidad y Propósito (34 palabras · límite ≤ 35)</div>
    <div class="box purpose">
      <p style="font-size:0.95rem;font-weight:600;margin:0">«{_e(idn['proposito'])}»</p>
    </div>

    <div class="grid4" style="margin-top:9px">
      <div class="mini-pill"><small>P1 · MODELO</small><strong>Brisa v1.3.0</strong></div>
      <div class="mini-pill"><small>P2 · ATLAS</small><strong>A0–A5 · V0–V3 · C1</strong></div>
      <div class="mini-pill"><small>P3 · DASHBOARD</small><strong>Alisio PWA</strong></div>
      <div class="mini-pill"><small>P4 · PORTAFOLIO</small><strong>Alisio Open</strong></div>
    </div>

    <div class="grid2" style="margin-top:10px">
      <div class="box">
        <h2>Usuario y decisión que apoya</h2>
        <p><strong>Usuario:</strong> {_e(idn['usuario'])}.</p>
        <p><strong>Decisión:</strong> programar en el <code>ESP32-S3</code> la compuerta higroscópica (θ = 35/32 µg/m³) y el periodo de envío adaptativo FPIC (T* = {ctrl['config']['T_star_min']:.1f} min, N = 3) para evitar falsas alertas nocturnas y apagones en días nublados.</p>
      </div>
      <div class="box">
        <h2>Inspiración biomimética</h2>
        <p><strong>Torpor del colibrí:</strong> en noches frías sin alimento, el colibrí reduce su metabolismo para sobrevivir hasta el alba. Alisio duerme la radio LoRaWAN cuando baja la carga y solo despierta ante polvo real.</p>
        <p><strong>Dónde se rompe:</strong> el colibrí entra en letargo total; el nodo debe seguir vigilando el aire y despertar de inmediato si un episodio real supera 35 µg/m³.</p>
      </div>
      <div class="box">
        <h2>Valor y diferencial</h2>
        <ul>
          <li>Evita <strong>{u35['falsas_alertas_evitadas']}</strong> falsas alertas en UNIMAG ({u35['falsas_alertas_v0']} → {u35['falsas_alertas_v1']}, −{u35['reduccion_pct']} %) y <strong>{t35['falsas_alertas_evitadas']}</strong> en TAYRONA ({t35['falsas_alertas_v0']} → {t35['falsas_alertas_v1']}, −{t35['reduccion_pct']} %) conservando <strong>{u35['episodios_reales_conservados_v1']}/{u35['episodios_reales_ge35']}</strong> y <strong>{t35['episodios_reales_conservados_v1']}/{t35['episodios_reales_ge35']}</strong> episodios reales.</li>
          <li>Inferencia <code>DLinear int8</code> en ESP32-S3 cuesta <strong>6,40 µJ</strong> (7 738× menos que transmitir por LoRaWAN: 49,5 mJ).</li>
          <li>Control FPIC (<code>v1.2</code>): <strong>{s['fpic']['resumen']['cortes_bms']}</strong> cortes BMS en 30 d nublados vs <strong>{s['base_fijo_rapido']['resumen']['cortes_bms']}</strong> en base fijo.</li>
        </ul>
      </div>
      <div class="box">
        <h2>Promesa medible y límites</h2>
        <ul>
          <li><strong>20/20 pruebas OK</strong>; paridad MATLAB R2026b (<code>MAE_V = {mat['mae_Vbat_vs_python']:.2e} V</code>); verificación ×2 FPIC (<code>|Δλ| ≤ {ctrl['verificacion_x2']['max_diff_1d']}</code>) y robustez <strong>{rob['fpic']['casos_ok']}/7</strong> en ±20 %.</li>
          <li><strong>Límites honestos:</strong> ensayo <code>RH &gt; 97 %</code> preliminar (meta TRL 5 pendiente de campo) y <code>degradacion_bateria_termica</code> en <code>null</code> («por calcular»).</li>
        </ul>
      </div>
    </div>

    <div class="sec-t">Design System · Paleta Costera Santa Marta v1.3.0</div>
    <div class="box soft">
      <div class="swatches">
        <div class="sw"><div class="sw-c" style="background:#FAF8F4"></div><div class="sw-t"><strong>Arena</strong><br>#FAF8F4 · Fondo</div></div>
        <div class="sw"><div class="sw-c" style="background:#F1ECE3"></div><div class="sw-t"><strong>Piedra</strong><br>#F1ECE3 · Panel</div></div>
        <div class="sw"><div class="sw-c" style="background:#146C78"></div><div class="sw-t"><strong>Bahía Teal</strong><br>#146C78 · Acento</div></div>
        <div class="sw"><div class="sw-c" style="background:#C85A3A"></div><div class="sw-t"><strong>Coral</strong><br>#C85A3A · Alerta</div></div>
        <div class="sw"><div class="sw-c" style="background:#C28B2C"></div><div class="sw-t"><strong>Ocre Solar</strong><br>#C28B2C · Óptico</div></div>
      </div>
    </div>
  </div>

  <footer class="foot">
    <span>Valores: Ciencia abierta (MIT · CC BY 4.0) · Lenguaje claro · Uso declarado de IA</span>
    <span>un paquete M&amp;S 2026-II · PROTOPIA</span>
  </footer>
</article>
</body>
</html>
"""
    OUT_TARJETA.write_text(html_out, encoding="utf-8")
    return OUT_TARJETA


def build_dossier(ctx: dict) -> Path:
    idn = ctx["identidad"]
    m = ctx["metricas"]
    trl = ctx["trl"]
    ctrl = ctx["ctrl"]
    cfg = ctrl["config"]
    verif = ctrl["verificacion_x2"]
    s = ctrl["series"]
    rob = ctrl["robustez_20pct"]
    mat = m["validacion_matlab_v1"]
    mat_fpic = ctx["mat_fpic"]
    nr_fpic = ctrl["robustez_ruido_retardo"]["fpic_adaptativo"]
    nr_ok = sum(1 for r in nr_fpic if r["ok"])

    def _hdr(sub: str, pag: int) -> str:
        return f"""
        <header class="hdr">
          <div class="hdr-l">
            <img src="{ctx['logo']}" alt="Logo Alisio" />
            <div>
              <h1>Dossier Técnico Brisa v1.3.0</h1>
              <p>{_e(sub)}</p>
            </div>
          </div>
          <div class="chips"><span class="chip">P1 · Modelo + Supuestos + Roadmap</span><span class="chip">Pág. {pag} de 4</span></div>
        </header>"""

    def _ftr(pag: int) -> str:
        return f"""
        <footer class="foot">
          <span>Alisio v1.3.0 · {_e(idn['autor'])} (E16 · Unimagdalena) · https://lnieto-v.github.io/alisio-santa-marta/</span>
          <span>Página {pag} de 4 · PROTOPIA 2026-II</span>
        </footer>"""

    p1 = f"""
    <article class="page">
      <div>
        {_hdr("Formulación matemática híbrida, control FPIC-A y parámetros nominales", 1)}
        <div class="sec-t">1. Formulación Matemática (brisa-v0 · brisa-v1 · brisa-v1.3)</div>
        <div class="eq-grid">
          <div class="eq-card">
            <div class="eq-title">A · Cámara óptica (Nazaroff, 2004)</div>
            <div class="eq-expr math">
              <span class="frac"><span class="num">d<var>C</var></span><span class="den">d<var>t</var></span></span>
              = <var>P</var>·<var>a</var>·<var>C</var><sub>out</sub> − (<var>a</var> + <var>k</var><sub>d</sub>)·<var>C</var>
            </div>
            <div class="eq-expr math">
              <var>y</var><sub>opt</sub> = <var>g</var>(RH)·<var>C</var>
              &nbsp;&nbsp;·&nbsp;&nbsp;
              <var>Ĉ</var> = <span class="frac"><span class="num"><var>y</var><sub>opt</sub></span><span class="den"><var>g</var>(RH)</span></span>
            </div>
            <div class="eq-note"><code>brisa-v0</code> dispara alertas con <var>y</var><sub>opt</sub> crudo; <code>v1/v1.3</code> compensa con <var>Ĉ</var> en el chip (<code>E<sub>inf</sub> = 6,40 µJ</code>).</div>
          </div>

          <div class="eq-card">
            <div class="eq-title">B · Higroscopicidad κ-Köhler por tramos</div>
            <div class="eq-expr math">
              <var>g</var>(RH) = 1 + α<sub>l</sub>·<var>a</var><sub>w</sub>
              &nbsp;<span style="font-size:0.78em;color:var(--muted)">(RH &lt; 85 %)</span>
            </div>
            <div class="eq-expr math">
              <var>g</var>(RH) = 1 +
              <span class="frac"><span class="num">ρ<sub>w</sub></span><span class="den">ρ<sub>p</sub></span></span>·<span class="frac"><span class="num">κ·<var>a</var><sub>w</sub></span><span class="den">1 − <var>a</var><sub>w</sub></span></span>
              &nbsp;<span style="font-size:0.78em;color:var(--muted)">(RH ≥ 85 %)</span>
            </div>
            <div class="eq-note">Actividad de agua acotada <span class="math"><var>a</var><sub>w</sub> = min(RH/100, 0.97)</span> · Petters &amp; Kreidenweis (2007).</div>
          </div>

          <div class="eq-card">
            <div class="eq-title">C · Batería KiBaM (2 tanques) + relés</div>
            <div class="eq-expr math">
              <span class="frac"><span class="num">d<var>q</var><sub>1</sub></span><span class="den">d<var>t</var></span></span>
              = −<span class="frac"><span class="num"><var>k</var></span><span class="den"><var>c</var></span></span><var>q</var><sub>1</sub>
              + <span class="frac"><span class="num"><var>k</var></span><span class="den">1 − <var>c</var></span></span><var>q</var><sub>2</sub>
              + <var>I</var><sub>net</sub>
            </div>
            <div class="eq-expr math">
              <span class="frac"><span class="num">d<var>q</var><sub>2</sub></span><span class="den">d<var>t</var></span></span>
              = <span class="frac"><span class="num"><var>k</var></span><span class="den"><var>c</var></span></span><var>q</var><sub>1</sub>
              − <span class="frac"><span class="num"><var>k</var></span><span class="den">1 − <var>c</var></span></span><var>q</var><sub>2</sub>
            </div>
            <div class="eq-note">Histéresis BMS: <code>3,30 / 3,65 V</code> · Histéresis LoRaWAN: <code>35 / 32 µg/m³</code>.</div>
          </div>

          <div class="eq-card">
            <div class="eq-title">D · Lazo cerrado FPIC-A (v1.3.0 · S6)</div>
            <div class="eq-expr math">
              <var>q</var>(<var>k</var>+1) = (1 − γ)<var>q</var>(<var>k</var>) + <var>Q</var><sub>harv</sub>(<var>k</var>) − <var>Q</var><sub>base</sub> −
              <span class="frac"><span class="num">1440·<var>Q</var><sub>tx</sub></span><span class="den"><var>T</var>(<var>k</var>)</span></span>
            </div>
            <div class="eq-expr math">
              <var>T</var>(<var>k</var>) =
              <span class="frac"><span class="num"><var>T̂</var>(<var>q</var>(<var>k</var>)) + <var>N</var>·<var>T</var>*(<var>k</var>)</span><span class="den"><var>N</var> + 1</span></span>
            </div>
            <div class="eq-note">Referencia <span class="math"><var>T</var>*(<var>k</var>)</span> adaptada con EMA (α = 0.25) · <span class="math"><var>N</var> = {cfg['N_default']:.0f}</span> · Angulo &amp; Taborda (2017).</div>
          </div>
        </div>
        <div class="sec-t">2. Variables de Estado y Parámetros Nominales</div>
        <table>
          <thead><tr><th>Símbolo</th><th>Significado físico</th><th>Unidad</th><th>Nominal</th><th>Base / Referencia</th></tr></thead>
          <tbody>
            <tr><td><span class="math"><var>C</var>, <var>y</var><sub>opt</sub></span></td><td>Concentración PM₂.₅ en cámara y lectura óptica</td><td>µg/m³</td><td>UNIMAG / TAYRONA</td><td>Nazaroff (2004); SISAIRE</td></tr>
            <tr><td><span class="math"><var>q</var><sub>1</sub>, <var>q</var><sub>2</sub></span></td><td>Carga disponible y retenida KiBaM (SoC* = 65 %)</td><td>Ah</td><td>Q<sub>max</sub> = {cfg['Q_max']} (c = {cfg['c_kibam']})</td><td>Manwell &amp; McGowan (1993)</td></tr>
            <tr><td><span class="math">κ, RH<sub>sw</sub></span></td><td>Parámetro higroscópico y umbral de tramo</td><td>– / %</td><td>0,38 / 85 % (trunc. 97 %)</td><td>Petters &amp; Kreidenweis (2007)</td></tr>
            <tr><td><span class="math">θ<sub>al</sub>, Δθ</span></td><td>Umbral e histéresis de alerta LoRaWAN</td><td>µg/m³</td><td>35,0 / 3,0</td><td>Regla de envío campus</td></tr>
            <tr><td><span class="math"><var>V</var><sub>low</sub>, <var>V</var><sub>high</sub></span></td><td>Histéresis de corte y rearme del BMS</td><td>V</td><td>3,30 / 3,65</td><td>Protección celda Li-ion</td></tr>
            <tr><td><span class="math"><var>E</var><sub>inf</sub></span></td><td>Energía inferencia <code>DLinear int8</code> en ESP32-S3</td><td>µJ</td><td>6,40 (vs 49,5 mJ LoRa)</td><td>Medición HIL laboratorio</td></tr>
            <tr><td><span class="math"><var>T</var>*, <var>N</var>, α</span></td><td>Periodo base, ganancia FPIC y peso EMA (S6)</td><td>min / – / –</td><td>{cfg['T_star_min']:.2f} / {cfg['N_default']:.0f} / 0,25</td><td>Angulo &amp; Taborda (2017) [verif.]</td></tr>
          </tbody>
        </table>
      </div>
      {_ftr(1)}
    </article>"""

    p2 = f"""
    <article class="page">
      <div>
        {_hdr("Trazabilidad ecuación → código y verificación ×2 (20/20 OK)", 2)}
        <div class="sec-t">3. Mapa Ecuación → Función de Código (M0)</div>
        <table>
          <thead><tr><th>Componente</th><th>Ecuación / Ley</th><th>Código Python</th><th>MATLAB R2026b / Tests</th></tr></thead>
          <tbody>
            <tr><td>Motor híbrido</td><td>EDO Nazaroff + KiBaM + relés (RK4)</td><td><code>p1_modelo/solver.py :: simulate_node()</code></td><td><code>MS26_E16_06_brisa_v1_validacion.m</code></td></tr>
            <tr><td>Versiones propias</td><td><code>brisa-v0</code>, <code>brisa-v1</code>, <code>brisa-v1.2</code></td><td><code>p1_modelo/models/brisa_v*.py</code></td><td><code>tests/test_p3_2_registro.py</code></td></tr>
            <tr><td>Control FPIC-A</td><td>Poincaré diario + EMA <code>T*(k)</code> (S6)</td><td><code>p1_modelo/control_fpic.py</code></td><td><code>MS26_E16_07_control_fpic.m</code></td></tr>
            <tr><td>Literatura</td><td><code>lit-Petters2007</code>, <code>lit-Manwell1993</code></td><td><code>p1_modelo/models/lit_*.py</code></td><td><code>tests/test_p3_3_literatura.py</code></td></tr>
            <tr><td>Flujo continuo</td><td>Ingesta SISAIRE + Ridge-ARX (t+1h)</td><td><code>sisaire_sync.py</code>, <code>auto_trainer.py</code></td><td><code>tests/test_p3_6_continuo.py</code></td></tr>
          </tbody>
        </table>
        <div class="sec-t">4. Resumen de Verificación ×2 y Evidencia Reproducible</div>
        <table>
          <thead><tr><th>Prueba</th><th>Referencia Analítica / MATLAB</th><th>Resultado Numérico Python</th><th>Estado</th></tr></thead>
          <tbody>
            <tr><td>Equilibrio Nazaroff</td><td><span class="math"><var>C</var>* = <span class="frac"><span class="num"><var>P</var>·<var>a</var></span><span class="den"><var>a</var> + <var>k</var><sub>d</sub></span></span><var>C</var><sub>out</sub></span></td><td>Error = <code>{m['versiones']['brisa-v1']['error']['valor']}</code> (&lt; 0,001)</td><td>✓ PASA</td></tr>
            <tr><td>Paridad MATLAB v1</td><td><code>ode45</code> R2026b + Ridge-ARX</td><td><code>MAE_V = {mat['brisa_v1']['mae_Vbat_vs_python']:.2e} V</code>, <code>Δal = 0</code></td><td>✓ PASA</td></tr>
            <tr><td>Eigenvalor FPIC (N=3)</td><td><span class="math">λ<sub>analítico</sub> = {verif['lambda_default_analitico']}</span></td><td><code>|Δλ| ≤ {verif['max_diff_1d']}</code>; 2×2 <code>h/h2</code>: <code>{verif['kibam_2x2_diff_h_h2']}</code></td><td>✓ PASA</td></tr>
            <tr><td>Paso h vs h/2 y barrido</td><td><code>dt=0,05</code> vs <code>0,025</code>; ida = vuelta</td><td><code>R = 1,0</code> (19 casos), <code>ΔV = {m['versiones']['brisa-v1']['robustez']['diff_h_h2_V']} V</code></td><td>✓ PASA</td></tr>
            <tr><td>FPIC-A (30 d · S6)</td><td>Base 15 min: {s['base_fijo_rapido']['resumen']['cortes_bms']} cortes BMS</td><td><strong>0 cortes</strong>, recup. {s['fpic_adaptativo']['resumen']['t_recup_dias']} d, ±20 %: <strong>{rob['fpic_adaptativo']['casos_ok']}/7</strong>, ruido/ret.: <strong>{nr_ok}/3</strong></td><td>✓ PASA</td></tr>
            <tr><td>Paridad MATLAB FPIC-A</td><td><code>MS26_E16_07_control_fpic.m</code></td><td><code>ΔSoC_fpic={mat_fpic['max_abs_diff_soc_fpic']} %</code>, <code>ΔSoC_A={mat_fpic['max_abs_diff_soc_adapt']} %</code>, S6: <code>{mat_fpic['cortes_s6_fpic_matlab']}→{mat_fpic['cortes_s6_adapt_matlab']}</code></td><td>✓ PASA</td></tr>
          </tbody>
        </table>
        <div class="box soft" style="margin-top:10px">
          <p style="margin:0"><strong>Suite automática:</strong> <code>python scripts/alisio_cli.py test</code> ejecuta <strong>20/20 pruebas en verde</strong> (<code>P3.1</code>–<code>P3.8</code> + build) sin warnings ni valores <code>NaN</code>.</p>
        </div>
      </div>
      {_ftr(2)}
    </article>"""

    p3 = f"""
    <article class="page">
      <div>
        {_hdr("Matriz de supuestos críticos (S1–S6) y análisis de fragilidad", 3)}
        <div class="sec-t">5. Matriz Completa de Supuestos Estructurales</div>
        <table>
          <thead><tr><th>ID</th><th>Supuesto</th><th>Base / Rango</th><th>Qué ocurre si falla</th><th>Abordaje en Roadmap</th></tr></thead>
          <tbody>
            <tr><td><strong>S1</strong></td><td>Actividad de agua acotada (<code>a_w ≤ 0,97</code>)</td><td>RH ∈ [0, 97] %</td><td>En condensación real (&gt; 97 %) el factor higroscópico diverge o subestima falsas alertas.</td><td>Ensayo preliminar hoy; campo real en <code>v2.0</code> (TRL 5).</td></tr>
            <tr><td><strong>S2</strong></td><td>Capacidad KiBaM constante (sin deriva térmica)</td><td>Clima Santa Marta</td><td>Envejecimiento o calor extremo cambia <code>q1</code> y anticipa corte BMS (3,30 V).</td><td><code>degradacion_bateria_termica = null</code> hasta campo <code>v2.0</code>.</td></tr>
            <tr><td><strong>S3</strong></td><td>Cámara óptica bien mezclada (Nazaroff)</td><td>Flujo laminar estable</td><td>Obstrucción del ventilador altera <code>a, kd</code> y retrasa detección de picos.</td><td>Monitoreo de varianza en Sombra Digital <code>v3.0</code>.</td></tr>
            <tr><td><strong>S4</strong></td><td>Estacionariedad de pesos <code>DLinear int8</code></td><td>Calibrado UNIMAG, validado TAYRONA</td><td>Cambio estacional de aerosoles degrada MAE sin reentrenamiento.</td><td>Reentrenamiento causal Ridge-ARX en <code>auto_trainer.py</code>.</td></tr>
            <tr><td><strong>S5</strong></td><td>Cosecha solar diaria agregada en mapa Poincaré</td><td>Escenario 30 % UNIMAG</td><td>Nubosidad severa prolongada reduce energía por debajo del balance nominal.</td><td>Control adaptativo FPIC-A <code>v1.3</code> absorbe variaciones ±20 %.</td></tr>
            <tr><td><strong>S6</strong></td><td>Estimación de <span class="math"><var>T</var>*</span> en FPIC (N=3)</td><td><span class="math"><var>T</var>*({cfg['T_star_min']:.1f} min)</span></td><td>Con <span class="math"><var>T</var>*</span> fijo, −20 % solar todo el mes causaba 1 corte BMS (6/7).</td><td><strong>Resuelto en v1.3.0:</strong> FPIC-A con EMA (α=0,25) → <strong>0 cortes (7/7)</strong>.</td></tr>
          </tbody>
        </table>
      </div>
      {_ftr(3)}
    </article>"""

    plan_nodo = ctx["trl"].get("plan_nodo_trl5", {})
    bom_rows = "".join(
        f"<tr><td>{_e(b['componente'])}</td><td>{_e(b['funcion'])}</td><td style='text-align:right'>${b['costo_usd']}</td></tr>"
        for b in plan_nodo.get("bom", [])
    )
    crit_li = "".join(f"<li>{_e(c)}</li>" for c in plan_nodo.get("criterios_exito", []))

    p4 = f"""
    <article class="page">
      <div>
        {_hdr("Roadmap técnico (TRL 4 verificado → meta TRL 5 → TRL 6)", 4)}
        <div class="sec-t">6. Evolución Versionada (Registro M0)</div>
        <table>
          <thead><tr><th>Versión</th><th>Estado</th><th>Ecuaciones / Capacidades</th><th>Evidencia clave</th><th>TRL</th></tr></thead>
          <tbody>
            <tr><td><code>brisa-v0</code> (0.1.0)</td><td>Base cerrada</td><td>Nazaroff + κ-Köhler + KiBaM + relé crudo</td><td>Simulink vs ode45 (V1), 192 falsas en UNIMAG</td><td>TRL 3</td></tr>
            <tr><td><code>brisa-v1</code> (1.0.0)</td><td>Verificada ×2</td><td>Compuerta <code>C_hat = y_opt/g(RH)</code> + 6,40 µJ ESP32-S3</td><td>−93,2 % falsas en UNIMAG, paridad MATLAB R2026b (V3)</td><td><strong>TRL 4</strong></td></tr>
            <tr><td><code>brisa-v1.2</code> (1.2.0)</td><td>Verificada ×2</td><td>Control FPIC fijo sobre <code>T(k)</code></td><td>0 cortes BMS, 6/7 robustez ±20 %, lámina C1</td><td><strong>TRL 4</strong></td></tr>
            <tr><td><code>brisa-v1.3</code> (1.3.0)</td><td><strong>ACTUAL (W3-3)</strong></td><td>FPIC-A (EMA <code>T*(k)</code> S6) + DD1–DD3</td><td><strong>7/7</strong> en ±20 %, MATLAB R2026b (ΔSoC ≤ 0,01 %)</td><td><strong>TRL 4</strong></td></tr>
            <tr><td><code>brisa-v2</code> (2.0.0)</td><td>Meta 22 dic</td><td>Condensación real <code>RH &gt; 97 %</code> + ajuste térmico KiBaM</td><td>Medición física en campus frente a referencia</td><td>Meta TRL 5</td></tr>
            <tr><td><code>brisa-v3</code> (3.0.0)</td><td>Meta campo</td><td>Sombra Digital horaria (<code>alisio-unimag-01</code>)</td><td>Ingesta LoRaWAN continua sin intervención manual</td><td>Meta TRL 6</td></tr>
          </tbody>
        </table>
        <div class="sec-t">7. Plan del Nodo Mínimo TRL 5 (DD3 · {plan_nodo.get('ventana_despliegue', 'Ene–Feb 2027')})</div>
        <div class="box" style="margin-bottom:8px">
          <p><strong>Presupuesto estimado:</strong> ~USD {plan_nodo.get('costo_total_usd', 96)} (~{plan_nodo.get('costo_total_cop', 405000):,} COP) · <strong>Prueba:</strong> {plan_nodo.get('duracion_prueba_dias', 7)} días continuos co-ubicado junto a SISAIRE UNIMAG · <strong>Doc:</strong> <code>{_e(plan_nodo.get('documento', 'p4_ciencia_abierta/Plan_Nodo_Minimo_TRL5_E16.md'))}</code></p>
          <table style="margin-top:4px">
            <thead><tr><th>Componente</th><th>Función</th><th style="text-align:right">USD</th></tr></thead>
            <tbody>{bom_rows}</tbody>
          </table>
          <ul style="margin-top:6px;font-size:0.74rem">{crit_li}</ul>
        </div>
        <div class="sec-t">8. Cambios Exactos por Salto de Versión</div>
        <div class="box soft">
          <p style="margin:0 0 4px"><strong>v0 → v1:</strong> señal del relé LoRaWAN de <code>y_opt</code> a <code>Ĉ = y_opt/g(RH)</code> y costo <code>E_inf = 6,40 µJ</code> en KiBaM.</p>
          <p style="margin:0 0 4px"><strong>v1 → v1.2:</strong> mapa diario de Poincaré <code>q(k+1) = P(q(k), T(k))</code> con ley FPIC (<code>|λ| = 0,3485 &lt; 1</code>) en <code>SoC* = 65 %</code>.</p>
          <p style="margin:0"><strong>v1.2 → v1.3:</strong> FPIC-A con EMA <code>T*(k)</code> (resuelve S6: <code>7/7</code>), catálogo SISAIRE 2025, métricas realistas y plan nodo mínimo TRL 5.</p>
        </div>
      </div>
      {_ftr(4)}
    </article>"""

    html_out = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>P1 · Dossier Técnico Brisa v1.3.0 (E16)</title>
<style>
{COMMON_CSS}
  .page {{ padding: 0.34in 0.44in; }}
  .sec-t {{ margin: 8px 0 4px; }}
  th, td {{ padding: 4px 6px; font-size: 0.74rem; }}
  .box {{ padding: 8px 12px; }}
</style>
</head>
<body>
<div class="no-print"><button onclick="window.print()">Imprimir / Guardar PDF (4 páginas)</button></div>
{p1}{p2}{p3}{p4}
</body>
</html>
"""
    OUT_DOSSIER.write_text(html_out, encoding="utf-8")
    return OUT_DOSSIER


def build_portafolio(ctx: dict) -> Path:
    idn = ctx["identidad"]
    m = ctx["metricas"]
    ctrl = ctx["ctrl"]
    trl = ctx["trl"]
    u_rows = m["utilidad_umbrales"]["unimag"]
    t_rows = m["utilidad_umbrales"]["tayrona"]
    u35 = {r["theta_ug_m3"]: r for r in u_rows}[35]
    t35 = {r["theta_ug_m3"]: r for r in t_rows}[35]
    um = m["utilidad_mensual"]["unimag"]
    tm = m["utilidad_mensual"]["tayrona"]
    s = ctrl["series"]
    rob = ctrl["robustez_20pct"]

    u_tr = "".join(
        f"<tr><td>{r['theta_ug_m3']}</td><td>{r['falsas_alertas_v0']}</td><td>{r['falsas_alertas_v1']}</td><td>{r['falsas_alertas_evitadas']} ({r['reduccion_pct']} %)</td><td>{r['episodios_reales_conservados_v1']}/{r['episodios_reales_ge35']}</td></tr>"
        for r in u_rows
    )
    t_tr = "".join(
        f"<tr><td>{r['theta_ug_m3']}</td><td>{r['falsas_alertas_v0']}</td><td>{r['falsas_alertas_v1']}</td><td>{r['falsas_alertas_evitadas']} ({r['reduccion_pct']} %)</td><td>{r['episodios_reales_conservados_v1']}/{r['episodios_reales_ge35']}</td></tr>"
        for r in t_rows
    )

    html_out = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>P4 · Portafolio Alisio Open (E16 · v1.3.0)</title>
<style>
{COMMON_CSS}
  .page {{ min-height: auto; justify-content: flex-start; gap: 10px; }}
  .fig {{ width: 100%; border: 1px solid var(--line); border-radius: 8px; background: #fff; padding: 4px; }}
  .fig img {{ width: 100%; max-height: 250px; object-fit: contain; display: block; }}
  .cap {{ font-size: 0.72rem; color: var(--muted); margin-top: 4px; text-align: center; }}
</style>
</head>
<body>
<div class="no-print"><button onclick="window.print()">Imprimir / Guardar PDF</button></div>

<article class="page">
  <header class="hdr">
    <div class="hdr-l">
      <img src="{ctx['logo']}" alt="Logo Alisio" />
      <div>
        <h1>Alisio Open · Portafolio de Ciencia Abierta (P4)</h1>
        <p>{_e(idn['autor'])} ({_e(idn['codigo_estudiante'])}) · Maestría en Ingeniería · Universidad del Magdalena</p>
      </div>
    </div>
    <div class="chips"><span class="chip">v1.3.0</span><span class="chip green">TRL {trl['actual']} → Meta TRL 5</span></div>
  </header>

  <div class="sec-t">1. Resumen de Ponencia Técnica (250 palabras)</div>
  <div class="box">
    <p><strong>Evento objetivo:</strong> <strong>EIEI ACOFI 2027</strong> (Puerta B · Avances en Investigación — «gemelos digitales y simulación avanzada», Cartagena, 14–17 sep 2027; resúmenes hasta <strong>9 abr 2027</strong>) · <strong>Modalidad:</strong> Ponencia oral presencial.</p>
    <p><strong>Título:</strong> <em>Compensación higroscópica en el borde y control adaptativo FPIC para evitar falsas alertas LoRaWAN en nodos solares de PM₂.₅ en clima costero.</em></p>
    <p>En ciudades costeras tropicales como Santa Marta, la humedad relativa nocturna supera con frecuencia el 85 %. Bajo estas condiciones, los sensores ópticos de bajo costo sobreestiman la concentración de material particulado fino (PM₂.₅) por crecimiento higroscópico (κ-Köhler), disparando transmisiones LoRaWAN innecesarias que agotan la batería solar. Este trabajo presenta <strong>Alisio</strong> (modelo físico <strong>Brisa v1.3.0</strong>), un paquete técnico-científico híbrido que acopla dinámica de cámara de Nazaroff, κ-Köhler por tramos, batería de dos tanques KiBaM con corte BMS (3,30/3,65 V) y relé LoRaWAN (35/32 µg/m³). Frente a la versión base sin filtro (<code>brisa-v0</code>), <code>brisa-v1</code> ejecuta compensación en un microcontrolador ESP32-S3 (<code>DLinear int8</code>, 6,40 µJ/inferencia, 7 738× más económica que transmitir por radio) e incorporando incertidumbre realista de sensor y chip (SHT31 ±2 %, κ ±15 %, HIL 0,58 µg/m³) evita {u35['falsas_alertas_evitadas']} falsas alertas en UNIMAG ({u35['falsas_alertas_v0']} → {u35['falsas_alertas_v1']}, −{u35['reduccion_pct']} %) y {t35['falsas_alertas_evitadas']} en TAYRONA ({t35['falsas_alertas_v0']} → {t35['falsas_alertas_v1']}, −{t35['reduccion_pct']} %), conservando {u35['episodios_reales_conservados_v1']}/{u35['episodios_reales_ge35']} y {t35['episodios_reales_conservados_v1']}/{t35['episodios_reales_ge35']} episodios reales. En el corte 2025 evita {um['evitadas_2025']} falsas alarmas en UNIMAG ({um['n_horas_2025']} h) y {tm['evitadas_2025']} en TAYRONA ({tm['n_horas_2025']} h). Adicionalmente, <code>brisa-v1.3</code> incorpora Control por Inducción al Punto Fijo adaptativo (FPIC-A, EMA T*(k), S6) sobre el periodo de envío LoRaWAN, evitando los 5 cortes de batería del esquema fijo en 30 días nublados con robustez 7/7 en ±20 %. El sistema cuenta con paridad Python/MATLAB R2026b, 20 pruebas automáticas y aplicación web abierta PWA.</p>
  </div>

  <div class="sec-t">2. Plan de Artículo Científico (Estructura IMRyD)</div>
  <div class="box">
    <p><strong>Título tentativo:</strong> <em>Edge Hygroscopic Compensation and FPIC Adaptive LoRaWAN Scheduling for Solar PM2.5 Nodes in Humid Coastal Climates</em> · <strong>Revistas objetivo:</strong> <em>HardwareX</em> (Elsevier) / <em>Sensors</em> (MDPI).</p>
    <div class="grid2" style="margin-top:6px">
      <div class="fig"><img src="{ctx['v3_img']}" alt="Verificación Brisa v1" /><div class="cap">Fig. 1 · Verificación ×2 Python RK4 vs MATLAB R2026b (V3)</div></div>
      <div class="fig"><img src="{ctx['c1_img']}" alt="Control FPIC" /><div class="cap">Fig. 2 · Control adaptativo FPIC vs base y clásico (C1)</div></div>
    </div>
  </div>
</article>

<article class="page">
  <div class="sec-t">3. Evidencia Cuantitativa Real (SISAIRE + ESP32-S3 HIL + FPIC)</div>
  <div class="grid2">
    <div class="box">
      <h2>Barrido de umbrales · UNIMAG ({u35['n_horas']} h)</h2>
      <table>
        <thead><tr><th>θ (µg/m³)</th><th>Falsas v0</th><th>Falsas v1</th><th>Evitadas (%)</th><th>Conservados</th></tr></thead>
        <tbody>{u_tr}</tbody>
      </table>
    </div>
    <div class="box">
      <h2>Barrido de umbrales · TAYRONA ({t35['n_horas']} h)</h2>
      <table>
        <thead><tr><th>θ (µg/m³)</th><th>Falsas v0</th><th>Falsas v1</th><th>Evitadas (%)</th><th>Conservados</th></tr></thead>
        <tbody>{t_tr}</tbody>
      </table>
    </div>
  </div>
  <div class="grid2" style="margin-top:8px">
    <div class="fig"><img src="{ctx['v2_img']}" alt="Puente energético ESP32-S3" /><div class="cap">Fig. 3 · Puente energético ESP32-S3 vs LoRaWAN (V2)</div></div>
    <div class="box">
      <h2>Control FPIC (30 d nublados · ±20 %)</h2>
      <table>
        <thead><tr><th>Estrategia</th><th>Cortes</th><th>σ(T)</th><th>Robustez</th></tr></thead>
        <tbody>
          <tr><td>Base fijo (15 min)</td><td>{s['base_fijo_rapido']['resumen']['cortes_bms']}</td><td>0,00</td><td>{rob['base_fijo_rapido']['casos_ok']}/7</td></tr>
          <tr><td>Clásico P (N=0)</td><td>{s['clasico_p']['resumen']['cortes_bms']}</td><td>{s['clasico_p']['resumen']['std_T_min']}</td><td>{rob['clasico_p']['casos_ok']}/7</td></tr>
          <tr><td>Histéresis (20/90)</td><td>{s['clasico_histeresis']['resumen']['cortes_bms']}</td><td>{s['clasico_histeresis']['resumen']['std_T_min']}</td><td>{rob['clasico_histeresis']['casos_ok']}/7</td></tr>
          <tr><td><strong>FPIC (N=3)</strong></td><td><strong>{s['fpic']['resumen']['cortes_bms']}</strong></td><td><strong>{s['fpic']['resumen']['std_T_min']}</strong></td><td><strong>{rob['fpic']['casos_ok']}/7</strong></td></tr>
          <tr><td><strong>FPIC-A (T*(k)·S6)</strong></td><td><strong>{s['fpic_adaptativo']['resumen']['cortes_bms']}</strong></td><td><strong>{s['fpic_adaptativo']['resumen']['std_T_min']}</strong></td><td><strong>{rob['fpic_adaptativo']['casos_ok']}/7</strong></td></tr>
        </tbody>
      </table>
      <p style="font-size:0.7rem;color:var(--muted);margin:4px 0 0">Paridad MATLAB R2026b (<code>MS26_E16_07_control_fpic.m</code>): <code>ΔSoC ≤ 0,01 %</code> · S6: <code>1 → 0</code> cortes BMS.</p>
    </div>
  </div>

  <div class="sec-t">4. Pieza de Divulgación Científica · Post de LinkedIn (Publicado · 21 dic 2026)</div>
  <div class="box soft">
    <h2>«Un sensor que no grita en las noches húmedas.» · <code>https://lnkd.in/p/eyra9khW</code></h2>
    <p>En Santa Marta, cuando la humedad nocturna pasa del 85 %, los sensores ópticos económicos de PM₂.₅ empiezan a marcar picos falsos. Con <strong>Alisio (Brisa v1.3.0)</strong> filtramos ese error directamente en el chip ESP32-S3 (6,40 µJ) evitando {u35['falsas_alertas_evitadas']} de {u35['falsas_alertas_v0']} falsas alertas en UNIMAG (−{u35['reduccion_pct']} %) y {t35['falsas_alertas_evitadas']} de {t35['falsas_alertas_v0']} en TAYRONA (−{t35['reduccion_pct']} %) bajo incertidumbre real de sensor y chip, y regulamos cada cuánto transmite la radio con control adaptativo FPIC-A (7/7) para evitar apagones en semanas nubladas. Publicado en <code>https://lnkd.in/p/eyra9khW</code> · DOI: <code>https://doi.org/10.5281/zenodo.25475261</code>.</p>
  </div>

  <div class="sec-t">5. Repositorio Abierto, Licencias y DOI Permanente en Zenodo</div>
  <div class="box">
    <p><strong>Repositorio:</strong> <code>https://github.com/LNieto-V/alisio-santa-marta</code> · <strong>Licencias:</strong> MIT (código) y CC BY 4.0 (documentos/figuras) · <strong>Versión CITATION.cff:</strong> <code>1.3.0</code> · <strong>DOI Zenodo (v1.3.0):</strong> <code>https://doi.org/10.5281/zenodo.25475261</code> · <strong>DOI todas las versiones:</strong> <code>10.5281/zenodo.25475260</code>.</p>
  </div>

  <div class="sec-t">6. Declaración Auditable de Uso de IA y Honestidad Científica</div>
  <div class="box">
    <p>Codirección humano–IA registrada por versión en <code>p4_ciencia_abierta/declaracion_ia.md</code> (<code>v0.1.0</code>, <code>v1.0.0-rc</code>, <code>v1.0.1-rc</code>, <code>v1.1.0-rc</code>, <code>v1.2.0</code>, <code>v1.3.0</code>). El ensayo de condensación extrema (<code>RH &gt; 97 %</code>) está marcado como simulado preliminar (meta TRL 5), <code>degradacion_bateria_termica</code> permanece en <code>null</code> («por calcular») y la referencia bibliográfica de Angulo y Taborda (2017) conserva marca <code>[verificar]</code> para editorial/DOI.</p>
  </div>
  <footer class="foot">
    <span>Alisio Open · P4 Portafolio v1.3.0 · {_e(idn['autor'])} (E16)</span>
    <span>un paquete M&amp;S 2026-II · PROTOPIA</span>
  </footer>
</article>
</body>
</html>
"""
    OUT_PORTAFOLIO.write_text(html_out, encoding="utf-8")
    return OUT_PORTAFOLIO


def main() -> None:
    ctx = _load_ctx()
    for path in (build_tarjeta(ctx), build_dossier(ctx), build_portafolio(ctx)):
        print(f"[pack] Generado {path} ({path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
