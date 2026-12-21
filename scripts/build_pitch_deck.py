"""Genera la presentación visual 16:9 (HTML autocontenido + PDF imprimible) para la Feria Shark Tank PROTOPIA."""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "p3_dashboard" / "data"
LAMINAS_DIR = BASE_DIR / "p2_atlas" / "laminas"
PUBLIC_DIR = BASE_DIR / "alisio-web" / "public"
OUT_HTML = BASE_DIR / "p4_ciencia_abierta" / "pitch_20x20" / "Presentacion_Shark_Tank_Alisio_E16.html"


def _data_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/webp" if ext == "webp" else f"image/{ext}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def build_deck() -> Path:
    identidad = json.loads((DATA_DIR / "identidad.json").read_text(encoding="utf-8"))
    metricas = json.loads((DATA_DIR / "metricas.json").read_text(encoding="utf-8"))
    trl = json.loads((DATA_DIR / "trl.json").read_text(encoding="utf-8"))
    ctrl = json.loads((DATA_DIR / "control_fpic.json").read_text(encoding="utf-8"))

    img_logo = _data_uri(PUBLIC_DIR / "logo-alisio.webp")
    img_hero = _data_uri(PUBLIC_DIR / "hero-santa-marta.webp")
    img_v2 = _data_uri(LAMINAS_DIR / "V2_puente_esp32_energia.png")
    img_v3 = _data_uri(LAMINAS_DIR / "V3_verificacion_brisa_v1_matlab_vs_python.png")
    img_c1 = _data_uri(LAMINAS_DIR / "C1_control_fpic_vs_base.png")

    u_rows = {r["theta_ug_m3"]: r for r in metricas["utilidad_umbrales"]["unimag"]}
    t_rows = {r["theta_ug_m3"]: r for r in metricas["utilidad_umbrales"]["tayrona"]}
    u35, u40 = u_rows[35], u_rows[40]
    t35, t40 = t_rows[35], t_rows[40]

    mat_v1 = metricas["validacion_matlab_v1"]["brisa_v1"]
    cfg = ctrl["config"]
    verif = ctrl["verificacion_x2"]
    s = ctrl["series"]
    rob = ctrl["robustez_20pct"]

    lost_u40_pct = round(100.0 * u40["episodios_reales_perdidos_v1"] / u35["episodios_reales_ge35"], 1)
    lost_t40_pct = round(100.0 * t40["episodios_reales_perdidos_v1"] / t35["episodios_reales_ge35"], 1)

    # Notas habladas en lenguaje cotidiano (~20 s por slide)
    notes = [
        "1. Portada: Buenos días. Soy Luis Mateo Nieto y les presento Alisio, un sistema pensado para que los sensores solares de calidad del aire en Santa Marta no se engañen con la niebla ni se apaguen cuando está nublado.",
        "2. Problema: En nuestras noches costeras la humedad pasa del 85 %. Las gotitas de agua hinchan las partículas y el sensor barato cree que hay humo peligroso: manda alertas falsas por radio y vacía su batería.",
        "3. Identidad: Alisio ayuda al equipo de monitoreo del campus a programar una regla segura en el chip ESP32-S3. Como el colibrí en la noche, duerme la radio cuando no hace falta y solo despierta ante polvo real.",
        "4. Datos reales SISAIRE: En 2 804 horas reales de UNIMAG, un sensor sin filtro gritó 192 falsas alertas. Si alguien sube el umbral a 40 para ahorrar batería, sigue dando 157 falsas alarmas y pierde más de la mitad de los episodios reales.",
        "5. Costo en el chip: Pensar en el chip cuesta 6,40 microjulios, más de 7 700 veces menos energía que enviar un solo mensaje por radio LoRaWAN. Filtrar antes de hablar ahorra batería sin perder ni una alerta real.",
        "6. Verificación doble: Confirmamos las cuentas en Python y MATLAB R2026b con diferencia de millonésimas de voltio y 20 pruebas automáticas en verde.",
        "7. Control FPIC (Primera pregunta Shark Faro): Además de filtrar la humedad, en v1.2 ajustamos cada cuántos minutos habla el sensor. Con FPIC (N=3), la batería se mantiene alrededor del 65 % con cero apagones frente a cinco apagones del caso fijo.",
        "8. Robustez y límite honesto: En siete pruebas de variación ±20 %, FPIC supera seis sin cortes de batería. Su límite aparece si combinamos menos sol todo el mes con una racha nublada, porque la inducción limita el descanso máximo.",
        "9. Demo en vivo: Todo esto funciona hoy como aplicación instalable en celular con datos reales de SISAIRE, curva de error por humedad y el simulador de control abierto.",
        "10. Madurez TRL honesta: Hoy estamos en TRL 4 verificado en laboratorio y datos oficiales. La prueba de niebla extrema (> 97 %) usa un ensayo calibrado como meta hacia TRL 5, sin inventar datos de campo.",
        "11. Portafolio P4: Dejamos listos el artículo, la ponencia objetivo para IEEE LATINCOM o ColCom, el post de LinkedIn «Un sensor que no grita en las noches húmedas» y el código abierto listo para DOI en Zenodo.",
        "12. Pedido al Tanque: Pedimos Horas-Mentor PROTOPIA para validar el nodo físico en campo bajo lluvia y condensación real (> 97 % RH) rumbo a TRL 5 y TRL 6 este martes 22.",
    ]

    trl_pills = "".join(
        f'<div class="trl-box {"done" if lvl < trl["actual"] else "now" if lvl == trl["actual"] else "next" if lvl == 5 else ""}">{lvl}</div>'
        for lvl in range(1, 10)
    )

    rob_rows_html = ""
    for st in ("base_fijo_rapido", "clasico_p", "clasico_histeresis", "fpic"):
        r = s[st]["resumen"]
        rb = rob[st]
        hi = ' class="hi"' if st == "fpic" else ""
        rob_rows_html += (
            f"<tr{hi}>"
            f"<td><strong>{_esc(ctrl['etiquetas'][st])}</strong></td>"
            f"<td>{r['cortes_bms']}</td>"
            f"<td>{r['v_min']:.3f} V</td>"
            f"<td>{r['std_T_min']:.2f} min</td>"
            f"<td>{r['t_medio_min']:.1f} min</td>"
            f"<td><strong>{rb['casos_ok']}/{rb['total']}</strong></td>"
            f"</tr>"
        )

    slides_html = f"""
    <section class="slide active cover" data-note="{_esc(notes[0])}">
      <div class="cover-grid">
        <div>
          <div class="pill">Feria Shark Tank PROTOPIA · Turno 12 · Tanque B · 10:06–10:16</div>
          <div class="brand-row">
            <img src="{img_logo}" alt="Logo Alisio" class="logo-big" />
            <div>
              <h1>Alisio <span class="thin">by VeltSystem</span></h1>
              <p class="sub">Modelo Brisa <strong>v1.3.0</strong> · Aire limpio y batería viva en Santa Marta</p>
            </div>
          </div>
          <p class="hero-copy">Cómo evitar que un sensor solar de calidad del aire «grite» alertas falsas por niebla nocturna y se quede sin batería en semanas nubladas.</p>
          <div class="meta-bar">
            <span><strong>Autor:</strong> {_esc(identidad['autor'])} ({_esc(identidad['codigo_estudiante'])})</span>
            <span><strong>Decisor:</strong> Equipo de monitoreo del campus</span>
            <span><strong>Estado:</strong> TRL {trl['actual']} verificado → meta TRL 5</span>
          </div>
        </div>
        <div class="media-card">
          <img src="{img_hero}" alt="Bahía de Santa Marta y nodo solar" />
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[1])}">
      <span class="eyebrow">1 · El problema real en la costa</span>
      <h2>¿Por qué el sensor se equivoca de madrugada?</h2>
      <div class="grid2">
        <div class="card-lg">
          <h3>La trampa de la humedad (&gt; 85 % RH)</h3>
          <p>En Santa Marta el aire nocturno suele superar el <strong>85 % de humedad</strong>. Las partículas microscópicas absorben agua, crecen y dispersan más luz.</p>
          <p>Un sensor óptico económico confunde esa niebla con polvo peligroso, dispara transmisiones LoRaWAN innecesarias y descarga la batería.</p>
        </div>
        <div class="card-lg accent-soft">
          <h3>Lo que NO queremos que pase</h3>
          <ul class="clean-list">
            <li><strong>Falsas emergencias:</strong> alertas de contaminación cuando el aire del campus está limpio.</li>
            <li><strong>Apagones del nodo:</strong> cortes de protección del BMS por debajo de <strong>3,30 V</strong> en rachas nubladas.</li>
            <li><strong>Solución ingenua:</strong> subir el umbral de aviso sin filtrar hace perder episodios reales graves.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[2])}">
      <span class="eyebrow">2 · Identidad y biomimesis</span>
      <h2>Para quién decide y qué aprendimos del colibrí</h2>
      <div class="quote-box">«{_esc(identidad['proposito'])}»</div>
      <div class="grid3">
        <div class="kpi-box"><small>Quién decide</small><strong>Equipo del campus</strong><span>Regla de envío del ESP32-S3</span></div>
        <div class="kpi-box"><small>Inspiración natural</small><strong>Torpor del colibrí</strong><span>Ahorra energía cuando falta alimento</span></div>
        <div class="kpi-box"><small>Estaciones reales</small><strong>UNIMAG y TAYRONA</strong><span>Datos horarios oficiales SISAIRE</span></div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[3])}">
      <span class="eyebrow">3 · Evidencia con datos oficiales SISAIRE</span>
      <h2>Subir el umbral sin filtrar la humedad hace perder alertas reales</h2>
      <div class="grid2">
        <div class="card-lg">
          <h3>Estación UNIMAG ({u35['n_horas']} horas reales)</h3>
          <table class="tbl">
            <thead><tr><th>Regla en el nodo</th><th>Falsas alertas</th><th>Alertas reales perdidas</th></tr></thead>
            <tbody>
              <tr><td>Sin filtro · umbral 35 µg/m³ (v0)</td><td class="bad">{u35['falsas_alertas_v0']}</td><td>0 de {u35['episodios_reales_ge35']}</td></tr>
              <tr><td>Sin filtro · subir a 40 µg/m³</td><td class="bad">{u40['falsas_alertas_v0']}</td><td class="bad">{u40['episodios_reales_perdidos_v1']} ({lost_u40_pct} %)</td></tr>
              <tr class="hi"><td><strong>Con Brisa (v1/v1.2) · umbral 35</strong></td><td class="good"><strong>{u35['falsas_alertas_v1']}</strong></td><td class="good"><strong>0 de {u35['episodios_reales_ge35']}</strong></td></tr>
            </tbody>
          </table>
        </div>
        <div class="card-lg">
          <h3>Estación TAYRONA ({t35['n_horas']} horas · validación externa)</h3>
          <table class="tbl">
            <thead><tr><th>Regla en el nodo</th><th>Falsas alertas</th><th>Alertas reales perdidas</th></tr></thead>
            <tbody>
              <tr><td>Sin filtro · umbral 35 µg/m³ (v0)</td><td class="bad">{t35['falsas_alertas_v0']}</td><td>0 de {t35['episodios_reales_ge35']}</td></tr>
              <tr><td>Sin filtro · subir a 40 µg/m³</td><td class="bad">{t40['falsas_alertas_v0']}</td><td class="bad">{t40['episodios_reales_perdidos_v1']} ({lost_t40_pct} %)</td></tr>
              <tr class="hi"><td><strong>Con Brisa (v1/v1.2) · umbral 35</strong></td><td class="good"><strong>{t35['falsas_alertas_v1']}</strong></td><td class="good"><strong>0 de {t35['episodios_reales_ge35']}</strong></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[4])}">
      <span class="eyebrow">4 · Eficiencia en el hardware ESP32-S3</span>
      <h2>Pensar en el chip cuesta 7 738× menos energía que hablar por radio</h2>
      <div class="split-fig">
        <div class="fig-wrap"><img src="{img_v2}" alt="Puente energético ESP32-S3" /></div>
        <div class="side-stack">
          <div class="kpi-box"><small>Modelo seleccionado</small><strong>DLinear int8</strong><span>Ejecutado en el borde (ESP32-S3)</span></div>
          <div class="kpi-box"><small>Costo de inferencia</small><strong>6,40 µJ</strong><span>Frente a 49,5 mJ por paquete LoRaWAN</span></div>
          <div class="kpi-box"><small>Beneficio directo</small><strong>−93,2 % falsas</strong><span>179/192 evitadas en UNIMAG (incertidumbre real)</span></div>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[5])}">
      <span class="eyebrow">5 · Verificación cruzada ×2</span>
      <h2>Mismos resultados en Python (RK4) y MATLAB R2026b (ode45)</h2>
      <div class="split-fig">
        <div class="fig-wrap"><img src="{img_v3}" alt="Verificación cruzada MATLAB vs Python" /></div>
        <div class="side-stack">
          <div class="kpi-box"><small>Diferencia en voltaje</small><strong>{mat_v1['mae_Vbat_vs_python']:.2e} V</strong><span>Paridad numérica verificada</span></div>
          <div class="kpi-box"><small>Diferencia en alertas</small><strong>{mat_v1['diff_alertas_vs_python']}</strong><span>0 vs 26 horas de falsa alarma</span></div>
          <div class="kpi-box"><small>Pruebas automáticas</small><strong>20 / 20 OK</strong><span>Identidad, física, literatura, TRL y control</span></div>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[6])}">
      <span class="eyebrow">6 · NUEVA LÁMINA · Objetivo de control FPIC (v1.2)</span>
      <h2>¿Cada cuánto debe hablar el sensor para no apagarse?</h2>
      <div class="quote-box small"><strong>Pregunta de control:</strong> Mantener la carga cerca del <strong>65 %</strong> (0 cortes &lt; 3,30 V) ajustando cada cuántos minutos envía datos (<strong>T* = {cfg['T_star_min']:.1f} min</strong>, suavidad <strong>N = {cfg['N_default']:.0f}</strong>) sin perder alertas reales.</div>
      <div class="split-fig">
        <div class="fig-wrap"><img src="{img_c1}" alt="Control FPIC frente a caso base y control clásico" /></div>
        <div class="side-stack">
          <div class="kpi-box"><small>Caso base fijo (15 min)</small><strong class="bad">{s['base_fijo_rapido']['resumen']['cortes_bms']} cortes BMS</strong><span>Se apaga en semanas nubladas</span></div>
          <div class="kpi-box"><small>Control clásico P (N=0)</small><strong>±{s['clasico_p']['resumen']['std_T_min']:.1f} min</strong><span>Oscila de un extremo a otro</span></div>
          <div class="kpi-box hi-box"><small>FPIC (Brisa v1.2, N=3)</small><strong class="good">0 cortes · |λ| = {abs(verif['lambda_default_analitico']):.3f}</strong><span>Variación 4× más suave (±{s['fpic']['resumen']['std_T_min']:.1f} min)</span></div>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[7])}">
      <span class="eyebrow">7 · Comparación justa y robustez ±20 %</span>
      <h2>Misma batería, misma racha nublada y verificación de límites</h2>
      <table class="tbl">
        <thead><tr><th>Estrategia</th><th>Cortes BMS</th><th>Voltaje mín.</th><th>Variación de ritmo</th><th>Ritmo medio</th><th>Robustez ±20 %</th></tr></thead>
        <tbody>{rob_rows_html}</tbody>
      </table>
      <div class="card-lg" style="margin-top:16px">
        <p><strong>Verificación ×2 del eigenvalor:</strong> diferencia máxima analítico vs. diferencias finitas = <code>{verif['max_diff_1d']}</code>; jacobiano KiBaM 2×2 = <code>{verif['kibam_2x2_max_eig_default']}</code> (&lt; 1).</p>
        <p><strong>Límite honesto:</strong> FPIC supera <strong>{rob['fpic']['casos_ok']}/7</strong> escenarios sin apagones; solo sufre 1 corte si hay −20 % de sol todo el mes sumado a nubosidad extra, porque la inducción acota el descanso máximo.</p>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[8])}">
      <span class="eyebrow">8 · Producto usable por cualquier persona</span>
      <h2>App Web instalable (PWA) conectada a SISAIRE</h2>
      <div class="grid2">
        <div class="card-lg">
          <h3>Pantallas pensadas para público general y equipo técnico</h3>
          <ul class="clean-list">
            <li><strong>Hoy (/):</strong> semáforo simple del aire y ahorro de batería.</li>
            <li><strong>En vivo (/en-vivo/):</strong> datos reales de SISAIRE + curva de error y pico máximo con % RH (sugerencia de bina E02).</li>
            <li><strong>Control FPIC (/control/):</strong> perillas interactivas para probar suavidad N y nubosidad.</li>
            <li><strong>Manual (/manual/):</strong> guía clara paso a paso e instalación como App.</li>
          </ul>
        </div>
        <div class="card-lg accent-soft">
          <h3>Enlace en línea</h3>
          <p class="mono-big">lnieto-v.github.io/alisio-santa-marta/</p>
          <p>Funciona en celular o computador sin costo de servidores y guarda copia offline para abrirla incluso con mala conexión.</p>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[9])}">
      <span class="eyebrow">9 · Honestidad científica y madurez tecnológica</span>
      <h2>Hoy estamos en TRL {trl['actual']} verificado, con TRL 5 como meta activa</h2>
      <div class="trl-row">{trl_pills}</div>
      <div class="grid2" style="margin-top:18px">
        <div class="card-lg">
          <h3>Lo que SÍ está probado (TRL 4)</h3>
          <p>{_esc(trl['nota'])}</p>
        </div>
        <div class="card-lg">
          <h3>Lo que declaramos como meta o «por calcular»</h3>
          <ul class="clean-list">
            <li><strong>Condensación &gt; 97 % RH:</strong> ensayo simulado calibrado (MAE 1,39 µg/m³), pendiente de nodo real en campo.</li>
            <li><strong>Desgaste térmico de batería:</strong> en <code>null</code> («por calcular») hasta tener meses de campo.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[10])}">
      <span class="eyebrow">10 · Portafolio de Ciencia Abierta (P4)</span>
      <h2>Primera versión lista para publicar y citar</h2>
      <div class="grid2">
        <div class="kpi-box"><small>Artículo científico</small><strong>Sensors / HardwareX</strong><span>Compensación en el borde + control FPIC</span></div>
        <div class="kpi-box"><small>Ponencia</small><strong>IEEE LATINCOM / ColCom</strong><span>Convocatoria 2027-I (por confirmar fechas)</span></div>
        <div class="kpi-box"><small>Post de LinkedIn</small><strong>«Un sensor que no grita...»</strong><span>Divulgación en lenguaje cotidiano lista</span></div>
        <div class="kpi-box"><small>Ciencia abierta</small><strong>MIT + CC BY 4.0 + DOI</strong><span>Release v1.3.0 en GitHub + Zenodo el 22 dic</span></div>
      </div>
    </section>

    <section class="slide" data-note="{_esc(notes[11])}">
      <span class="eyebrow">11 · Pedido al Tanque PROTOPIA y cierre</span>
      <h2>Qué pedimos hoy y qué entregamos el martes 22</h2>
      <div class="grid2">
        <div class="card-lg accent-soft">
          <h3>Pedido al Tanque</h3>
          <p><strong>Horas-Mentor PROTOPIA</strong> y acceso a ventana de campo en el campus UNIMAG para capturar eventos reales de condensación (&gt; 97 % RH) y confirmar el salto de <strong>TRL 4 a TRL 5 / TRL 6</strong>.</p>
        </div>
        <div class="card-lg">
          <h3>Due Diligence · Martes 22 de diciembre</h3>
          <ul class="clean-list">
            <li>Modelo <code>brisa-v1.2</code> + paridad MATLAB + 20/20 pruebas en verde.</li>
            <li>Reporte V1 con lámina <code>C1</code>, reflexión 3 roles y Ficha T2 v2 completa.</li>
            <li>PWA en línea, Manual de Usuario y archivo abierto con DOI en Zenodo.</li>
          </ul>
        </div>
      </div>
    </section>
    """

    doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Presentación Shark Tank · Alisio v1.3.0 (E16)</title>
<style>
  :root {{
    --bg: #FAF8F4; --surface: #FFFFFF; --surface-2: #F1ECE3; --ink: #132A2E;
    --muted: #4D6266; --accent: #146C78; --coral: #C85A3A; --ochre: #C28B2C;
    --line: #DFD8CC; --good: #166534; --bad: #B91C1C;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    background: #102024; color: var(--ink); min-height: 100vh;
    display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 14px;
  }}
  .toolbar {{
    width: 100%; max-width: 1120px; display: flex; flex-wrap: wrap; gap: 8px;
    align-items: center; justify-content: space-between; margin-bottom: 10px; color: #E6F0F2;
  }}
  .toolbar .grp {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
  button {{
    border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.1);
    color: #fff; padding: 6px 12px; border-radius: 999px; cursor: pointer; font-weight: 600; font-size: 0.85rem;
  }}
  button:hover {{ background: var(--accent); border-color: var(--accent); }}
  .deck {{
    width: 100%; max-width: 1120px; aspect-ratio: 16 / 9; background: var(--bg);
    border-radius: 16px; box-shadow: 0 22px 60px rgba(0,0,0,0.45); overflow: hidden;
    position: relative; display: flex; flex-direction: column;
  }}
  .slide {{
    display: none; width: 100%; height: 100%; padding: 36px 46px 44px; overflow-y: auto;
    flex-direction: column; justify-content: center;
  }}
  .slide.active {{ display: flex; }}
  .eyebrow {{
    font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--accent); margin-bottom: 6px;
  }}
  h1 {{ font-size: 2.5rem; margin: 0; line-height: 1.1; }}
  .thin {{ font-weight: 400; color: var(--muted); }}
  h2 {{ font-size: 1.75rem; margin: 0 0 18px; line-height: 1.18; color: var(--ink); }}
  h3 {{ font-size: 1.08rem; margin: 0 0 10px; color: var(--accent); }}
  p, li {{ font-size: 0.98rem; line-height: 1.48; margin: 0 0 8px; }}
  .cover-grid {{ display: grid; grid-template-columns: 1.25fr 0.95fr; gap: 28px; align-items: center; }}
  .brand-row {{ display: flex; gap: 16px; align-items: center; margin: 14px 0; }}
  .logo-big {{ width: 64px; height: 64px; border-radius: 14px; object-fit: cover; }}
  .sub {{ color: var(--muted); font-size: 1.05rem; margin: 4px 0 0; }}
  .hero-copy {{ font-size: 1.12rem; margin: 16px 0; }}
  .pill {{
    display: inline-block; background: var(--surface-2); border: 1px solid var(--line);
    padding: 4px 12px; border-radius: 999px; font-size: 0.82rem; font-weight: 700; color: var(--accent);
  }}
  .meta-bar {{ display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.85rem; color: var(--muted); margin-top: 12px; }}
  .media-card img {{ width: 100%; border-radius: 14px; border: 1px solid var(--line); display: block; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
  .grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
  .card-lg {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px;
  }}
  .accent-soft {{ background: var(--surface-2); }}
  .quote-box {{
    background: var(--surface); border-left: 5px solid var(--accent); padding: 16px 20px;
    border-radius: 10px; font-size: 1.08rem; margin-bottom: 18px; border: 1px solid var(--line); border-left-width: 5px;
  }}
  .quote-box.small {{ font-size: 0.96rem; padding: 12px 16px; margin-bottom: 12px; }}
  .kpi-box {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px;
    display: flex; flex-direction: column; gap: 4px;
  }}
  .kpi-box small {{ font-size: 0.78rem; color: var(--muted); font-weight: 700; text-transform: uppercase; }}
  .kpi-box strong {{ font-size: 1.38rem; color: var(--ink); }}
  .kpi-box span {{ font-size: 0.86rem; color: var(--muted); }}
  .hi-box {{ border-color: var(--accent); background: #EDF6F7; }}
  .split-fig {{ display: grid; grid-template-columns: 1.45fr 0.75fr; gap: 16px; align-items: center; }}
  .fig-wrap img {{ width: 100%; max-height: 360px; object-fit: contain; border-radius: 10px; border: 1px solid var(--line); background: #fff; }}
  .side-stack {{ display: flex; flex-direction: column; gap: 10px; }}
  .tbl {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; background: var(--surface); border-radius: 10px; overflow: hidden; }}
  .tbl th, .tbl td {{ padding: 9px 11px; border-bottom: 1px solid var(--line); text-align: left; }}
  .tbl th {{ background: var(--surface-2); font-size: 0.78rem; color: var(--muted); }}
  .tbl tr.hi {{ background: #EDF6F7; }}
  .good {{ color: var(--good); }}
  .bad {{ color: var(--bad); }}
  .clean-list {{ padding-left: 18px; margin: 0; }}
  .mono-big {{ font-family: monospace; font-size: 1.1rem; font-weight: 700; color: var(--accent); word-break: break-all; }}
  .trl-row {{ display: grid; grid-template-columns: repeat(9, 1fr); gap: 8px; }}
  .trl-box {{
    text-align: center; padding: 10px 0; border-radius: 10px; border: 1px solid var(--line);
    background: var(--surface); font-weight: 700; color: var(--muted);
  }}
  .trl-box.done {{ background: #E3F2F4; color: var(--accent); border-color: var(--accent); }}
  .trl-box.now {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .trl-box.next {{ border-style: dashed; border-color: var(--ochre); color: var(--ochre); }}
  .progress {{ height: 5px; background: var(--line); width: 100%; position: absolute; bottom: 0; left: 0; }}
  .progress > div {{ height: 100%; background: var(--accent); transition: width 0.2s ease; }}
  .notes-panel {{
    width: 100%; max-width: 1120px; margin-top: 10px; background: rgba(255,255,255,0.08);
    color: #F4F7F8; padding: 12px 16px; border-radius: 12px; font-size: 0.94rem; line-height: 1.45;
  }}
  @media print {{
    @page {{ size: 13.33in 7.5in; margin: 0; }}
    body {{ background: #fff; padding: 0; display: block; }}
    .toolbar, .notes-panel, .progress {{ display: none !important; }}
    .deck {{ max-width: none; aspect-ratio: auto; box-shadow: none; border-radius: 0; }}
    .slide {{ display: flex !important; page-break-after: always; height: 7.5in; }}
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <div class="grp">
      <strong>Alisio v1.3.0 · Turno 12 Tanque B</strong>
      <span id="slide_idx">1 / 12</span>
      <span id="timer_lbl">20s</span>
    </div>
    <div class="grp">
      <button id="btn_prev">← Anterior</button>
      <button id="btn_next">Siguiente →</button>
      <button id="btn_timer">▶ Timer 20s</button>
      <button id="btn_notes">Ocultar notas</button>
      <button onclick="window.print()">Imprimir / PDF</button>
    </div>
  </div>
  <div class="deck">
    {slides_html}
    <div class="progress"><div id="prog_bar" style="width:8.33%"></div></div>
  </div>
  <div class="notes-panel" id="notes_panel"></div>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let cur = 0, sec = 20, timerId = null;
    function show(i) {{
      cur = Math.max(0, Math.min(slides.length - 1, i));
      slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
      document.getElementById('slide_idx').textContent = `${{cur + 1}} / ${{slides.length}}`;
      document.getElementById('prog_bar').style.width = `${{((cur + 1) / slides.length) * 100}}%`;
      document.getElementById('notes_panel').textContent = slides[cur].dataset.note || '';
      sec = 20;
      document.getElementById('timer_lbl').textContent = '20s';
    }}
    document.getElementById('btn_prev').onclick = () => show(cur - 1);
    document.getElementById('btn_next').onclick = () => show(cur + 1);
    document.getElementById('btn_notes').onclick = () => {{
      const p = document.getElementById('notes_panel');
      p.hidden = !p.hidden;
      document.getElementById('btn_notes').textContent = p.hidden ? 'Mostrar notas' : 'Ocultar notas';
    }};
    document.getElementById('btn_timer').onclick = () => {{
      if (timerId) {{
        clearInterval(timerId); timerId = null;
        document.getElementById('btn_timer').textContent = '▶ Timer 20s';
        return;
      }}
      document.getElementById('btn_timer').textContent = '⏸ Pausar';
      timerId = setInterval(() => {{
        sec--;
        if (sec <= 0) {{
          if (cur < slides.length - 1) show(cur + 1);
          else {{ clearInterval(timerId); timerId = null; document.getElementById('btn_timer').textContent = '▶ Timer 20s'; }}
        }} else {{
          document.getElementById('timer_lbl').textContent = `${{sec}}s`;
        }}
      }}, 1000);
    }};
    window.addEventListener('keydown', (e) => {{
      if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); show(cur + 1); }}
      if (e.key === 'ArrowLeft') {{ e.preventDefault(); show(cur - 1); }}
    }});
    show(0);
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    return OUT_HTML


if __name__ == "__main__":
    out = build_deck()
    print(f"[pitch] Generado {out} ({out.stat().st_size / 1024:.1f} KB)")
