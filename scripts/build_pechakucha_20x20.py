"""Genera la presentación oficial Pecha-Kucha 20×20 (6:40 min) para Shark Tank PROTOPIA (E16 · v1.2.0)."""

from __future__ import annotations

import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "p3_dashboard" / "data"
LAMINAS_DIR = BASE_DIR / "p2_atlas" / "laminas"
PUBLIC_DIR = BASE_DIR / "alisio-web" / "public"
PITCH_DIR = BASE_DIR / "p4_ciencia_abierta" / "pitch_20x20"

OUT_HTML = PITCH_DIR / "Presentacion_PechaKucha_20x20_Alisio_E16.html"
OUT_MD = PITCH_DIR / "Guion_PechaKucha_20x20_E16.md"


def _uri(path: Path, max_w: int = 1280, quality: int = 84) -> str:
    if path.suffix.lower() == ".webp":
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/webp;base64,{b64}"
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.width > max_w:
            nh = int(round(im.height * (max_w / im.width)))
            im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def _e(val: object) -> str:
    return html.escape(str(val), quote=True)


def _fmt_time(sec_start: int) -> str:
    m1, s1 = divmod(sec_start, 60)
    m2, s2 = divmod(sec_start + 20, 60)
    return f"{m1}:{s1:02d}–{m2}:{s2:02d}"


def build_pechakucha() -> None:
    identidad = json.loads((DATA_DIR / "identidad.json").read_text(encoding="utf-8"))
    metricas = json.loads((DATA_DIR / "metricas.json").read_text(encoding="utf-8"))
    trl = json.loads((DATA_DIR / "trl.json").read_text(encoding="utf-8"))
    ctrl = json.loads((DATA_DIR / "control_fpic.json").read_text(encoding="utf-8"))

    img_logo = _uri(PUBLIC_DIR / "logo-alisio.webp")
    img_hero = _uri(PUBLIC_DIR / "hero-santa-marta.webp")
    img_a0 = _uri(LAMINAS_DIR / "A0_diagrama_simulink.png")
    img_a1 = _uri(LAMINAS_DIR / "A1_codim1_suave.png")
    img_a2 = _uri(LAMINAS_DIR / "A2_codim1_nosuave.png")
    img_a4 = _uri(LAMINAS_DIR / "A4_codim2_nosuave.png")
    img_a5 = _uri(LAMINAS_DIR / "A5_galeria_regimenes_simulink.png")
    img_v0 = _uri(LAMINAS_DIR / "V0_entrenamiento_datos_reales.png")
    img_v1 = _uri(LAMINAS_DIR / "V1_verificacion_simulink_vs_ode45.png")
    img_v2 = _uri(LAMINAS_DIR / "V2_puente_esp32_energia.png")
    img_v3 = _uri(LAMINAS_DIR / "V3_verificacion_brisa_v1_matlab_vs_python.png")
    img_c1 = _uri(LAMINAS_DIR / "C1_control_fpic_vs_base.png")

    u_rows = {r["theta_ug_m3"]: r for r in metricas["utilidad_umbrales"]["unimag"]}
    t_rows = {r["theta_ug_m3"]: r for r in metricas["utilidad_umbrales"]["tayrona"]}
    u35, u40 = u_rows[35], u_rows[40]
    t35, t40 = t_rows[35], t_rows[40]
    lost_u40 = round(100.0 * u40["episodios_reales_perdidos_v1"] / u35["episodios_reales_ge35"], 1)
    lost_t40 = round(100.0 * t40["episodios_reales_perdidos_v1"] / t35["episodios_reales_ge35"], 1)

    mat_v1 = metricas["validacion_matlab_v1"]["brisa_v1"]
    cfg = ctrl["config"]
    verif = ctrl["verificacion_x2"]
    s = ctrl["series"]
    rob = ctrl["robustez_20pct"]

    trl_pills = "".join(
        f'<div class="trl-box {"done" if lvl < trl["actual"] else "now" if lvl == trl["actual"] else "next" if lvl == 5 else ""}">{lvl}</div>'
        for lvl in range(1, 10)
    )

    # 20 láminas oficiales según sección 4.5 de W3-2_Guia_Shark_Tank_PROTOPIA_MS_2026-II
    slides_spec = [
        (
            "Shark Faro",
            "Gancho · 1/20",
            "Alisio by VeltSystem",
            f"""
            <div class="cover-grid">
              <div>
                <div class="pill">Pecha-Kucha 20×20 · Turno 12 · Tanque B · 10:06–10:16</div>
                <div class="brand-row">
                  <img src="{img_logo}" alt="Logo Alisio" class="logo-big" />
                  <div>
                    <h1>Alisio <span class="thin">by VeltSystem</span></h1>
                    <p class="sub">Modelo Brisa <strong>v1.2.0</strong> · Aire limpio y batería viva en Santa Marta</p>
                  </div>
                </div>
                <p class="hero-copy">Cómo evitar que un sensor solar de calidad del aire «grite» alertas falsas por niebla nocturna y se apague en semanas nubladas.</p>
                <div class="meta-bar">
                  <span><strong>{_e(identidad['autor'])}</strong> (E16)</span>
                  <span>Unimagdalena · Maestría en Ingeniería</span>
                  <span><strong>TRL {trl['actual']}</strong> verificado → meta TRL 5</span>
                </div>
              </div>
              <div class="media-card"><img src="{img_hero}" alt="Bahía de Santa Marta" /></div>
            </div>""",
            "Buenos días. En Santa Marta, cuando la humedad nocturna pasa del 85 %, la niebla engaña a los sensores económicos de aire y descarga su batería solar. Soy Luis Mateo Nieto y les presento Alisio v1.2.0: una solución probada con datos reales para que el sensor hable solo cuando importa.",
        ),
        (
            "Shark Faro",
            "Decisión · 2/20",
            "La Pregunta Faro y quién decide",
            f"""
            <div class="quote-box">«{_e(identidad['proposito'])}»</div>
            <div class="grid3">
              <div class="kpi-box"><small>Quién decide</small><strong>Equipo del campus</strong><span>Regla de envío del ESP32-S3</span></div>
              <div class="kpi-box"><small>Qué no queremos</small><strong>Apagones ni falsas</strong><span>Cortes &lt; 3,30 V o ruido por niebla</span></div>
              <div class="kpi-box"><small>Inspiración natural</small><strong>Torpor del colibrí</strong><span>Ahorra energía de noche y despierta si urge</span></div>
            </div>""",
            "Nuestro usuario real es el equipo de monitoreo de calidad del aire del campus, que debe programar una regla segura en el chip ESP32-S3. Igual que un colibrí duerme de noche para ahorrar energía, Alisio apaga el radio en calma y despierta solo ante polvo real.",
        ),
        (
            "Shark Capital",
            "El pedido · 3/20",
            "Nuestro pedido al Tanque PROTOPIA",
            """
            <div class="ask-banner">
              <div class="ask-main">Pido <strong>40 HMP</strong> por el <strong>12 %</strong> de mi Roadmap</div>
              <div class="ask-sub">Valoración implícita: <strong>3,33 HMP por cada 1 %</strong> · Respaldado por TRL 4 verificado y 20/20 pruebas en verde</div>
            </div>
            <div class="grid3" style="margin-top:14px">
              <div class="kpi-box"><small>Para qué van las HMP</small><strong>Campo real &gt; 97 % RH</strong><span>Validación nocturna junto a referencia</span></div>
              <div class="kpi-box"><small>Qué gana el Council</small><strong>Voz en v2 y v3</strong><span>Calibración térmica KiBaM y gemelo</span></div>
              <div class="kpi-box"><small>Due diligence · 22 dic</small><strong>100 % verificable</strong><span>Código abierto, PWA y 20 pruebas</span></div>
            </div>""",
            "Hoy pido cuarenta Horas-Mentor PROTOPIA a cambio del doce por ciento de mi Roadmap: tres coma tres horas por cada uno por ciento. Ese valor se sostiene en TRL 4 verificado y veinte pruebas automáticas. Las horas irán a validar el sensor físico en noches húmedas reales sobre noventa y siete por ciento.",
        ),
        (
            "Shark Axioma",
            "Modelo · 4/20",
            "Arquitectura híbrida: planta física + relés",
            f"""
            <div class="split-fig">
              <div class="fig-wrap"><img src="{img_a0}" alt="Diagrama Simulink A0" /></div>
              <div class="side-stack">
                <div class="kpi-box"><small>Aire y humedad</small><strong>Nazaroff + κ-Köhler</strong><span>Corte por tramos en RH = 85 %</span></div>
                <div class="kpi-box"><small>Batería solar</small><strong>KiBaM (q₁, q₂)</strong><span>Corte/rearme BMS: 3,30 / 3,65 V</span></div>
                <div class="kpi-box"><small>Alerta LoRaWAN</small><strong>Relé 35 / 32 µg/m³</strong><span>Filtra C_hat = y_opt / g(RH) en v1</span></div>
              </div>
            </div>""",
            "Nuestro modelo híbrido une cuatro bloques claros: la dinámica de la cámara de Nazaroff, la ley higroscópica kappa-Köhler por tramos al ochenta y cinco por ciento, una batería KiBaM de dos tanques y dos interruptores con histéresis para la batería y el radio LoRaWAN.",
        ),
        (
            "Shark Axioma",
            "Supuestos · 5/20",
            "Seis supuestos críticos (S1–S6) y qué pasa si fallan",
            """
            <table class="tbl compact">
              <thead><tr><th>ID</th><th>Supuesto estructural</th><th>Impacto si falla</th><th>Versión que lo aborda</th></tr></thead>
              <tbody>
                <tr><td><strong>S1</strong></td><td>Actividad de agua acotada (a_w ≤ 0,97)</td><td>Subestima falsas alertas en condensación real</td><td>v2 (campo TRL 5)</td></tr>
                <tr><td><strong>S2</strong></td><td>Capacidad KiBaM constante (sin calor)</td><td>Degradación térmica anticipa corte BMS</td><td>v2 (null hoy)</td></tr>
                <tr><td><strong>S3</strong></td><td>Cámara óptica bien mezclada</td><td>Obstrucción del ventilador retrasa picos</td><td>v3 (Sombra Digital)</td></tr>
                <tr><td><strong>S4</strong></td><td>Pesos DLinear int8 estacionarios</td><td>Deriva estacional cambia error MAE</td><td>Reentrenamiento ARX</td></tr>
                <tr><td><strong>S5</strong></td><td>Cosecha solar agregada diaria (Poincaré)</td><td>Nubosidad severa baja el balance nominal</td><td>FPIC v1.2 (±20 %)</td></tr>
                <tr><td><strong>S6</strong></td><td>Estimación nominal de T* en FPIC</td><td>−20 % solar fijo + nubes causa 1 corte</td><td>v2 (T* adaptativo)</td></tr>
              </tbody>
            </table>""",
            "No escondemos los límites: documentamos seis supuestos críticos. Los más sensibles son el corte de humedad al noventa y siete por ciento, el desgaste térmico de la batería que sigue en null, y la estimación de T estrella en días muy nublados. Cada uno tiene su versión asignada.",
        ),
        (
            "Shark Axioma",
            "Trazabilidad · 6/20",
            "Mapa ecuación → código en arquitectura modular M0",
            """
            <table class="tbl">
              <thead><tr><th>Componente</th><th>Código Python (Fuente única)</th><th>MATLAB / Pruebas</th></tr></thead>
              <tbody>
                <tr><td>Registro modular (M0)</td><td><code>p1_modelo/registry.py</code> + <code>models/brisa_v*.py</code></td><td><code>test_p3_2_registro.py</code></td></tr>
                <tr><td>Motor RK4 + relés</td><td><code>p1_modelo/solver.py :: simulate_node()</code></td><td><code>MS26_E16_06_brisa_v1_validacion.m</code></td></tr>
                <tr><td>Control adaptativo FPIC</td><td><code>p1_modelo/control_fpic.py</code></td><td><code>test_p3_8_control_fpic.py</code></td></tr>
                <tr><td>Contraste literatura</td><td><code>models/lit_petters2007.py</code>, <code>lit_manwell1993.py</code></td><td><code>test_p3_3_literatura.py</code></td></tr>
                <tr><td>Flujo SISAIRE continuo</td><td><code>sisaire_sync.py</code>, <code>auto_trainer.py</code></td><td><code>test_p3_6_continuo.py</code></td></tr>
              </tbody>
            </table>
            <div class="pill-row"><span>20 / 20 pruebas automáticas en verde</span><span>Cero números inventados en interfaz</span><span>ID y script por cada figura</span></div>""",
            "Cada ecuación tiene su función exacta en Python y su prueba en MATLAB. Usamos un registro modular único en p1_modelo: nada se duplica en el tablero. Veinte pruebas automáticas verifican identidad, física, literatura, métricas, TRL y control FPIC sin un solo valor inválido.",
        ),
        (
            "Shark Axioma",
            "Roadmap · 7/20",
            "Evolución versionada sin rupturas: v0 → v3",
            """
            <div class="road-grid">
              <div class="road-card done"><small>brisa-v0 · 0.1.0</small><strong>Semilla</strong><span>Simulink + relé crudo · TRL 3</span></div>
              <div class="road-card done"><small>brisa-v1 · 1.0.0</small><strong>Filtro borde</strong><span>C_hat + 6,40 µJ · TRL 4</span></div>
              <div class="road-card now"><small>brisa-v1.2 · 1.2.0</small><strong>ACTUAL (Feria)</strong><span>Control FPIC · TRL 4</span></div>
              <div class="road-card next"><small>brisa-v2 · 2.0.0</small><strong>Campo real</strong><span>RH &gt; 97 % + térmico · TRL 5</span></div>
              <div class="road-card"><small>brisa-v3 · 3.0.0</small><strong>Gemelo Digital</strong><span>Ingesta horaria · TRL 6</span></div>
            </div>
            <div class="card-lg" style="margin-top:16px">
              <p style="margin:0"><strong>Disciplina SemVer:</strong> nunca sobrescribimos resultados previos. <code>v0</code>, <code>v1</code> y <code>v1.2</code> corren en paralelo dentro del mismo selector para que cualquier revisor compruebe qué mejoró en cada salto.</p>
            </div>""",
            "Así evoluciona nuestro modelo sin romper nada: de la semilla v0 pasamos al filtro higroscópico en el chip v1, y hoy presentamos v1.2 con control adaptativo FPIC. El siguiente salto, v2, busca validar condensación real en campo para alcanzar TRL 5.",
        ),
        (
            "Shark Épsilon",
            "Atlas · 8/20",
            "Fenómeno suave: cosecha solar y saturación de batería",
            f"""
            <div class="grid2">
              <div class="fig-wrap"><img src="{img_a1}" alt="Codim 1 suave A1" /><div class="cap">A1 · Barrido de cosecha solar (codim 1 suave)</div></div>
              <div class="fig-wrap"><img src="{img_a5}" alt="Galería de regímenes A5" /><div class="cap">A5 · Tres regímenes reales en Santa Marta</div></div>
            </div>
            <div class="pill-row"><span>Inanición: &lt; 0,05 Wh/ciclo</span><span>Saturación: 0,143 Wh/ciclo</span><span>Semana húmeda: 15,5 % falsas alertas</span></div>""",
            "En el Atlas, al mover la energía solar vemos dos fronteras claras: bajo cero coma cero cinco vatios-hora el nodo no alcanza a muestrear, y sobre cero coma ciento cuarenta y tres satura la batería. En una semana húmeda real, la niebla disparó quince coma cinco por ciento de falsas alertas.",
        ),
        (
            "Shark Épsilon",
            "Atlas · 9/20",
            "Fenómeno no suave: salto del 85 % RH y mapa codim 2",
            f"""
            <div class="grid2">
              <div class="fig-wrap"><img src="{img_a2}" alt="Codim 1 no suave A2" /><div class="cap">A2 · Efecto del escalón al 85 % de humedad</div></div>
              <div class="fig-wrap"><img src="{img_a4}" alt="Codim 2 no suave A4" /><div class="cap">A4 · Mapa humedad vs umbral de alerta</div></div>
            </div>
            <div class="pill-row"><span>Barrido ida = vuelta (sin biestabilidad solar espuria)</span><span>La humedad &gt; 85 % domina las falsas transmisiones</span></div>""",
            "Las láminas A2 y A4 muestran el corazón no suave del problema: el escalón del ochenta y cinco por ciento de humedad. Cuando el umbral es bajo y la humedad sube, las transmisiones falsas se disparan. Además, reportamos con honestidad que el barrido de ida y vuelta resultó simétrico.",
        ),
        (
            "Shark Épsilon",
            "Verificación ×2 · 10/20",
            "Verificado por dos vías: Simulink, MATLAB R2026b y Python",
            f"""
            <div class="grid2">
              <div class="fig-wrap"><img src="{img_v1}" alt="Simulink vs ode45 V1" /><div class="cap">V1 · Simulink vs ode45 (error en microvoltios)</div></div>
              <div class="fig-wrap"><img src="{img_v3}" alt="MATLAB vs Python V3" /><div class="cap">V3 · Brisa v1: MATLAB R2026b vs Python RK4</div></div>
            </div>
            <div class="pill-row"><span>MAE V_bat: {mat_v1['mae_Vbat_vs_python']:.2e} V</span><span>Δ alertas: {mat_v1['diff_alertas_vs_python']}</span><span>Robustez paso h vs h/2: 0,95 mV</span></div>""",
            "Probamos nuestras cuentas por dos caminos independientes: primero Simulink frente a ode45, y luego Brisa v1 en MATLAB R2026b frente a Python RK4. La diferencia de voltaje es de apenas catorce millonésimas de voltio y cero diferencia en alertas, superando las pruebas de paso h contra h medios.",
        ),
        (
            "Shark Épsilon",
            "Control FPIC · 11/20",
            "Intervención v1.2: FPIC evita cortes y suaviza el ritmo",
            f"""
            <div class="split-fig">
              <div class="fig-wrap"><img src="{img_c1}" alt="Control FPIC C1" /><div class="cap">C1 · Caso base vs clásico P vs histéresis vs FPIC (300 DPI)</div></div>
              <div class="side-stack">
                <div class="kpi-box"><small>Caso base (15 min)</small><strong class="bad">{s['base_fijo_rapido']['resumen']['cortes_bms']} cortes BMS</strong><span>0/7 robustos en ±20 %</span></div>
                <div class="kpi-box"><small>Clásico P (N = 0)</small><strong>±{s['clasico_p']['resumen']['std_T_min']:.1f} min</strong><span>Oscilación brusca</span></div>
                <div class="kpi-box hi-box"><small>FPIC (N = 3 · T* = {cfg['T_star_min']:.1f} m)</small><strong class="good">0 cortes · |λ| = {abs(verif['lambda_default_analitico']):.3f}</strong><span>4× más suave (±{s['fpic']['resumen']['std_T_min']:.1f} min)</span></div>
              </div>
            </div>""",
            "Esta es nuestra nueva lámina de control. En treinta días nublados, transmitir fijo cada quince minutos apaga la batería cinco veces. Con FPIC y suavidad N igual a tres, mantenemos la carga cerca del sesenta y cinco por ciento con cero apagones, cuatro veces más suave que un control proporcional clásico.",
        ),
        (
            "Shark Capital",
            "Dashboard P3 · 12/20",
            "Alisio PWA: un producto usable por cualquier persona",
            """
            <div class="grid2">
              <div class="card-lg">
                <h3>Ocho rutas activas e instalables (PWA)</h3>
                <ul class="clean-list">
                  <li><strong>Hoy (/):</strong> semáforo del aire simple para todo público.</li>
                  <li><strong>En vivo (/en-vivo/):</strong> SISAIRE en tiempo real y pico de error con % RH (bina E02).</li>
                  <li><strong>Explorar y Control (/control/):</strong> simulador FPIC interactivo (M4).</li>
                  <li><strong>Ciencia y Manual (/manual/):</strong> métricas, TRL y guía cotidiana.</li>
                </ul>
              </div>
              <div class="card-lg accent-soft">
                <h3>En línea y sin costo de servidor</h3>
                <p class="mono-big">lnieto-v.github.io/alisio-santa-marta/</p>
                <p>Desplegado en GitHub Pages, con caché offline, <code>0</code> hallazgos en auditoría UX (<code>detect.js</code>) y respaldo HTML autocontenido.</p>
              </div>
            </div>""",
            "Alisio no es un archivo estático: es una aplicación web instalable en celular con ocho rutas en GitHub Pages. Incluye datos oficiales de SISAIRE en vivo, la curva de error sugerida por mi bina E02, el simulador interactivo de control FPIC y un manual escrito para cualquier persona.",
        ),
        (
            "Shark Capital",
            "Literatura · 13/20",
            "Datos reales UNIMAG/TAYRONA y contraste externo",
            f"""
            <div class="split-fig">
              <div class="fig-wrap"><img src="{img_v0}" alt="Entrenamiento con datos reales V0" /><div class="cap">V0 · Entrenamiento en UNIMAG y validación 0-shot en TAYRONA</div></div>
              <div class="side-stack">
                <div class="kpi-box"><small>UNIMAG ({u35['n_horas']} h)</small><strong>{u35['falsas_alertas_v0']} → 0 falsas</strong><span>0 episodios reales perdidos</span></div>
                <div class="kpi-box"><small>TAYRONA ({t35['n_horas']} h)</small><strong>{t35['falsas_alertas_v0']} → 0 falsas</strong><span>Validación sin reentrenar</span></div>
                <div class="kpi-box"><small>Referentes .bib</small><strong>Petters &amp; Manwell</strong><span>DOIs verificados en tests P3.3</span></div>
              </div>
            </div>""",
            "No usamos series inventadas. Calibramos en casi tres mil horas de la estación UNIMAG y validamos sin reentrenar en TAYRONA. Eliminamos ciento noventa y dos falsas alertas en UNIMAG y doscientas treinta en TAYRONA, contrastando siempre contra los modelos clásicos de Petters y Manwell.",
        ),
        (
            "Shark Capital",
            "Métricas · 14/20",
            "Por qué filtrar en el chip y no subir el umbral",
            f"""
            <div class="split-fig">
              <div class="fig-wrap"><img src="{img_v2}" alt="Puente energético ESP32-S3 V2" /><div class="cap">V2 · Costo de inferencia ESP32-S3 vs radio LoRaWAN</div></div>
              <div class="side-stack">
                <div class="kpi-box"><small>Subir umbral a 40 µg/m³</small><strong class="bad">−{lost_u40} % / −{lost_t40} %</strong><span>Pierde alertas reales en ambas</span></div>
                <div class="kpi-box"><small>DLinear int8 (ESP32-S3)</small><strong>6,40 µJ</strong><span>7 738× menos que LoRaWAN</span></div>
                <div class="kpi-box"><small>Radio LoRaWAN</small><strong>49,5 mJ / envío</strong><span>Pensar cuesta casi nada</span></div>
              </div>
            </div>""",
            "¿Por qué no subir simplemente el umbral a cuarenta para ahorrar pila? Porque perderíamos más de la mitad de las alertas reales en UNIMAG y sesenta y cinco por ciento en TAYRONA. En cambio, filtrar en el chip cuesta seis coma cuatro microjulios: más de siete mil veces menos que transmitir.",
        ),
        (
            "Shark Capital",
            "TRL · 15/20",
            "Madurez tecnológica honesta: TRL 4 verificado → meta TRL 5",
            f"""
            <div class="trl-row">{trl_pills}</div>
            <div class="grid2" style="margin-top:16px">
              <div class="card-lg">
                <h3>Verificado hoy (TRL 4)</h3>
                <p>Laboratorio, datos oficiales SISAIRE, paridad Python/MATLAB R2026b, control FPIC verificado ×2 y 20/20 pruebas automáticas en verde.</p>
              </div>
              <div class="card-lg accent-soft">
                <h3>Meta activa (TRL 5 → TRL 6)</h3>
                <p>La prueba &gt; 97 % RH usa hoy un ensayo calibrado preliminar; no declaramos TRL 5 hasta medir con el nodo físico en campo. Desgaste térmico sigue en <code>null</code>.</p>
              </div>
            </div>""",
            "Hoy declaramos con honestidad TRL cuatro verificado, no TRL cinco. Una simulación calibrada no reemplaza el campo real. Por eso nuestro hito TRL cinco exige instalar el sensor físico en una noche de condensación sobre noventa y siete por ciento, y el desgaste térmico sigue en por calcular.",
        ),
        (
            "Shark Ágora",
            "Ciencia abierta · 16/20",
            "Artículo IMRyD y ponencia en preparación",
            f"""
            <div class="grid2">
              <div class="card-lg">
                <h3>Plan de artículo científico (IMRyD)</h3>
                <p><strong>Revistas objetivo:</strong> <em>HardwareX</em> (Elsevier) o <em>Sensors</em> (MDPI).</p>
                <p><strong>Figuras principales:</strong> verificación cruzada <code>V3</code> y control adaptativo <code>C1</code> (300 DPI).</p>
                <p><strong>Ponencia objetivo:</strong> <strong>IEEE LATINCOM / ColCom</strong> (2027-I).</p>
              </div>
              <div class="card-lg accent-soft">
                <h3>Divulgación para todo público</h3>
                <p><strong>Post de LinkedIn listo:</strong></p>
                <p style="font-size:1.05rem;font-weight:700">«Un sensor que no grita en las noches húmedas.»</p>
                <p>Cero ecuaciones, enfocado en gestores ambientales de Santa Marta.</p>
              </div>
            </div>""",
            "Para llevar este trabajo fuera del aula ya tenemos el portafolio P4: el plan de artículo para Sensors o HardwareX con las figuras V3 y C1, la ponencia objetivo para IEEE LATINCOM o ColCom, y un post listo para LinkedIn en lenguaje cotidiano.",
        ),
        (
            "Shark Ágora",
            "Repositorio · 17/20",
            "Código abierto, licencias y plan DOI en Zenodo",
            """
            <div class="grid2">
              <div class="kpi-box"><small>Repositorio público</small><strong style="font-size:1.05rem">github.com/LNieto-V/alisio-santa-marta</strong><span>Con licencias MIT (código) y CC BY 4.0 (docs)</span></div>
              <div class="kpi-box"><small>Cita estándar</small><strong>CITATION.cff v1.2.0</strong><span>Listo para activar DOI en Zenodo el 22 dic</span></div>
            </div>
            <div class="card-lg" style="margin-top:14px">
              <h3>Transparencia de IA y reproducibilidad</h3>
              <p>Declaración auditable por versión en <code>p4_ciencia_abierta/declaracion_ia.md</code> (<code>v0.1.0 → v1.2.0</code>), Dossier P1 de 4 páginas, Tarjeta de Identidad y Manual de Usuario.</p>
            </div>""",
            "Todo es abierto y reproducible: el repositorio en GitHub tiene licencias MIT y Creative Commons, archivo CITATION versión uno punto dos punto cero listo para generar DOI en Zenodo el martes veintidós, y una declaración transparente de qué decidí yo y qué delegué a la IA.",
        ),
        (
            "Shark Épsilon",
            "Riesgos · 18/20",
            "Anticipamos a los demonios: qué puede fallar",
            """
            <div class="grid2">
              <div class="kpi-box"><small>Riesgo 1 · Condensación &gt; 97 % RH</small><strong>Gotas sobre el lente</strong><span>Cómo lo sabríamos: error real en /campo-trl5/</span></div>
              <div class="kpi-box"><small>Riesgo 2 · Calor costero</small><strong>Deriva térmica KiBaM</strong><span>Cómo lo sabríamos: voltaje cae antes de 3,30 V</span></div>
              <div class="kpi-box"><small>Riesgo 3 · FPIC (6/7 en ±20 %)</small><strong>−20 % sol fijo + nubes</strong><span>Cómo lo sabríamos: T_max efectivo acotado a 64 min</span></div>
              <div class="kpi-box"><small>Riesgo 4 · Cambio de aerosoles</small><strong>Deriva estacional ML</strong><span>Cómo lo sabríamos: monitoreo continuo Ridge-ARX</span></div>
            </div>""",
            "Anticipando a los demonios, estos son cuatro riesgos reales: gotas sobre el lente sobre noventa y siete por ciento, calor sobre la batería, caída solar extrema donde FPIC llega a seis de siete escenarios, y cambio estacional del polvo. Para todos ya definimos cómo detectarlos.",
        ),
        (
            "Todos",
            "El Council · 19/20",
            "Qué gana cada Shark si invierte en Alisio",
            """
            <div class="council-grid">
              <div class="c-item"><strong>Shark Faro:</strong> una regla clara y verificada para que el campus no apague su red ni alarme en vano.</div>
              <div class="c-item"><strong>Shark Axioma:</strong> modelo híbrido con supuestos explícitos, registro M0 y hoja de ruta limpia v0 → v3.</div>
              <div class="c-item"><strong>Shark Épsilon:</strong> verificación ×2 en MATLAB/Python, FPIC |Δλ| ≤ 4,9e-10 y riesgos declarados.</div>
              <div class="c-item"><strong>Shark Capital:</strong> ahorro energético de 7 738×, PWA funcional y ruta concreta hacia TRL 5/6.</div>
              <div class="c-item"><strong>Shark Ágora:</strong> ciencia abierta real con MIT, CC BY 4.0, artículo IMRyD y DOI en Zenodo.</div>
            </div>""",
            "Cada Shark gana algo concreto: el Faro tiene una decisión simple para el campus; Axioma, ecuaciones limpias; Épsilon, pruebas dobles sin maquillar límites; Capital, eficiencia energética brutal y producto real; y Ágora, ciencia abierta lista para publicar y citar.",
        ),
        (
            "Shark Faro",
            "Cierre · 20/20",
            "Decisión solicitada hoy",
            """
            <div class="ask-banner">
              <div class="ask-main">40 HMP por el 12 % del Roadmap de Alisio</div>
              <div class="ask-sub">Meta: confirmar TRL 5 con el nodo físico en condensación real (&gt; 97 % RH) y activar la Sombra Digital (TRL 6)</div>
            </div>
            <div class="grid2" style="margin-top:16px">
              <div class="card-lg"><h3>Lo que verifican el 22 de diciembre</h3><p><code>brisa-v1.2</code>, lámina <code>C1</code>, 20/20 pruebas en verde, Reporte V1, PWA en línea y DOI en Zenodo.</p></div>
              <div class="card-lg accent-soft"><h3>Gracias · Turno 12 · Tanque B</h3><p>Listo para sus preguntas con evidencia en pantalla.</p></div>
            </div>""",
            "Cerrando: pido cuarenta Horas-Mentor PROTOPIA por el doce por ciento de mi Roadmap para llevar Alisio de TRL cuatro verificado a TRL cinco y seis en campo real. Todo lo prometido se audita el martes veintidós. Muchas gracias, quedo listo para sus preguntas.",
        ),
    ]

    assert len(slides_spec) == 20, f"Deben ser 20 láminas, hay {len(slides_spec)}"

    slides_html = []
    md_lines = [
        "# Guion Pecha-Kucha 20×20 · Feria Shark Tank PROTOPIA (`E16 · Alisio v1.2.0`)",
        "",
        "> **Duración exacta:** `6:40` minutos (`20` láminas × `20` segundos) · **Turno:** 12 · **Tanque:** B (`10:06–10:16`, sáb 19 dic 2026)  ",
        "> **Presentación visual:** [Presentacion_PechaKucha_20x20_Alisio_E16.html](file:///home/tensei/ms_maestria/p4_ciencia_abierta/pitch_20x20/Presentacion_PechaKucha_20x20_Alisio_E16.html) · **Pedido:** `40 HMP` por el `12 %` del Roadmap (`3.33 HMP / 1 %`).",
        "",
        "| # | Tiempo | Shark | Título | Guion hablado (~45–55 palabras) |",
        "|---:|---|---|---|---|",
    ]

    for idx, (shark, badge, title, body, note) in enumerate(slides_spec, start=1):
        t_range = _fmt_time((idx - 1) * 20)
        act = " active" if idx == 1 else ""
        slides_html.append(
            f"""
            <section class="slide{act}" data-note="{_e(note)}" data-range="{t_range}" data-shark="{_e(shark)}">
              <div class="slide-top">
                <span class="eyebrow">{_e(badge)}</span>
                <span class="shark-chip">{_e(shark)} · {t_range}</span>
              </div>
              <h2>{_e(title)}</h2>
              <div class="slide-body">{body}</div>
            </section>"""
        )
        md_lines.append(f"| {idx} | `{t_range}` | {shark} | {title} | {note} |")

    doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Pecha-Kucha 20×20 · Alisio v1.2.0 (E16)</title>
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
    display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 12px;
  }}
  .toolbar {{
    width: 100%; max-width: 1120px; display: flex; flex-wrap: wrap; gap: 8px;
    align-items: center; justify-content: space-between; margin-bottom: 8px; color: #E6F0F2;
  }}
  .toolbar .grp {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; font-size: 0.9rem; }}
  button {{
    border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.1);
    color: #fff; padding: 6px 12px; border-radius: 999px; cursor: pointer; font-weight: 600; font-size: 0.84rem;
  }}
  button:hover {{ background: var(--accent); border-color: var(--accent); }}
  .deck {{
    width: 100%; max-width: 1120px; aspect-ratio: 16 / 9; background: var(--bg);
    border-radius: 16px; box-shadow: 0 22px 60px rgba(0,0,0,0.45); overflow: hidden;
    position: relative; display: flex; flex-direction: column;
  }}
  .slide {{
    display: none; width: 100%; height: 100%; padding: 28px 42px 34px;
    flex-direction: column; justify-content: flex-start;
  }}
  .slide.active {{ display: flex; }}
  .slide-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
  .eyebrow {{ font-size: 0.78rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: var(--accent); }}
  .shark-chip {{
    font-size: 0.76rem; font-weight: 700; color: var(--ink); background: var(--surface-2);
    border: 1px solid var(--line); border-radius: 999px; padding: 3px 10px;
  }}
  h1 {{ font-size: 2.35rem; margin: 0; line-height: 1.08; }}
  .thin {{ font-weight: 400; color: var(--muted); }}
  h2 {{ font-size: 1.62rem; margin: 0 0 14px; line-height: 1.15; color: var(--ink); }}
  h3 {{ font-size: 1.02rem; margin: 0 0 8px; color: var(--accent); }}
  .slide-body {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
  p, li {{ font-size: 0.94rem; line-height: 1.44; margin: 0 0 7px; }}
  .cover-grid {{ display: grid; grid-template-columns: 1.25fr 0.95fr; gap: 24px; align-items: center; }}
  .brand-row {{ display: flex; gap: 14px; align-items: center; margin: 12px 0; }}
  .logo-big {{ width: 58px; height: 58px; border-radius: 12px; }}
  .sub {{ color: var(--muted); font-size: 1rem; margin: 4px 0 0; }}
  .hero-copy {{ font-size: 1.06rem; margin: 14px 0; }}
  .pill {{
    display: inline-block; background: var(--surface-2); border: 1px solid var(--line);
    padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; color: var(--accent);
  }}
  .meta-bar {{ display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.84rem; color: var(--muted); margin-top: 10px; }}
  .media-card img {{ width: 100%; border-radius: 12px; border: 1px solid var(--line); display: block; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: center; }}
  .grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  .card-lg {{ background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 16px 18px; }}
  .accent-soft {{ background: var(--surface-2); }}
  .quote-box {{
    background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--accent);
    padding: 18px 22px; border-radius: 10px; font-size: 1.15rem; margin-bottom: 18px; font-weight: 500;
  }}
  .ask-banner {{
    background: linear-gradient(125deg, #132A2E 0%, #146C78 100%); color: #fff;
    padding: 22px 26px; border-radius: 14px; text-align: center;
  }}
  .ask-main {{ font-size: 2rem; font-weight: 800; }}
  .ask-sub {{ font-size: 0.96rem; opacity: 0.92; margin-top: 6px; }}
  .kpi-box {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 13px 15px;
    display: flex; flex-direction: column; gap: 3px;
  }}
  .kpi-box small {{ font-size: 0.72rem; color: var(--muted); font-weight: 700; text-transform: uppercase; }}
  .kpi-box strong {{ font-size: 1.24rem; color: var(--ink); }}
  .kpi-box span {{ font-size: 0.82rem; color: var(--muted); }}
  .hi-box {{ border-color: var(--accent); background: #EDF6F7; }}
  .split-fig {{ display: grid; grid-template-columns: 1.48fr 0.72fr; gap: 14px; align-items: center; }}
  .fig-wrap {{ background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 6px; }}
  .fig-wrap img {{ width: 100%; max-height: 365px; object-fit: contain; display: block; margin: 0 auto; }}
  .cap {{ font-size: 0.72rem; color: var(--muted); text-align: center; margin-top: 4px; }}
  .side-stack {{ display: flex; flex-direction: column; gap: 10px; }}
  .tbl {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; background: var(--surface); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }}
  .tbl.compact th, .tbl.compact td {{ padding: 7px 10px; font-size: 0.82rem; }}
  .tbl th, .tbl td {{ padding: 9px 11px; border-bottom: 1px solid var(--line); text-align: left; }}
  .tbl th {{ background: var(--surface-2); font-size: 0.76rem; color: var(--muted); }}
  .pill-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; justify-content: center; }}
  .pill-row span {{
    background: #EDF6F7; color: var(--accent); border: 1px solid var(--accent);
    padding: 4px 12px; border-radius: 999px; font-size: 0.8rem; font-weight: 700;
  }}
  .road-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  .road-card {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 14px 12px;
    display: flex; flex-direction: column; gap: 4px; text-align: center;
  }}
  .road-card.done {{ background: #E3F2F4; border-color: var(--accent); }}
  .road-card.now {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .road-card.now small, .road-card.now span {{ color: rgba(255,255,255,0.9); }}
  .road-card.next {{ border-style: dashed; border-color: var(--ochre); }}
  .road-card small {{ font-size: 0.72rem; color: var(--muted); font-weight: 700; }}
  .road-card span {{ font-size: 0.78rem; color: var(--muted); }}
  .council-grid {{ display: flex; flex-direction: column; gap: 10px; }}
  .c-item {{
    background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--accent);
    border-radius: 10px; padding: 11px 16px; font-size: 0.98rem;
  }}
  .trl-row {{ display: grid; grid-template-columns: repeat(9, 1fr); gap: 8px; }}
  .trl-box {{
    text-align: center; padding: 12px 0; border-radius: 10px; border: 1px solid var(--line);
    background: var(--surface); font-weight: 800; font-size: 1.05rem; color: var(--muted);
  }}
  .trl-box.done {{ background: #E3F2F4; color: var(--accent); border-color: var(--accent); }}
  .trl-box.now {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .trl-box.next {{ border-style: dashed; border-color: var(--ochre); color: var(--ochre); }}
  .good {{ color: var(--good); }} .bad {{ color: var(--bad); }}
  .clean-list {{ padding-left: 18px; margin: 0; }}
  .mono-big {{ font-family: monospace; font-size: 1.02rem; font-weight: 700; color: var(--accent); word-break: break-all; }}
  code {{ font-family: monospace; font-size: 0.88em; color: var(--accent); }}
  .progress {{ height: 6px; background: var(--line); width: 100%; position: absolute; bottom: 0; left: 0; }}
  .progress > div {{ height: 100%; background: var(--accent); transition: width 0.2s linear; }}
  .slide-timer {{ height: 4px; background: rgba(200,90,58,0.18); width: 100%; position: absolute; top: 0; left: 0; }}
  .slide-timer > div {{ height: 100%; background: var(--coral); width: 0%; }}
  .notes-panel {{
    width: 100%; max-width: 1120px; margin-top: 8px; background: rgba(255,255,255,0.09);
    color: #F4F7F8; padding: 11px 16px; border-radius: 12px; font-size: 0.92rem; line-height: 1.44;
  }}
  @media print {{
    @page {{ size: 13.33in 7.5in; margin: 0; }}
    body {{ background: #fff; padding: 0; display: block; }}
    .toolbar, .notes-panel, .progress, .slide-timer {{ display: none !important; }}
    .deck {{ max-width: none; aspect-ratio: auto; box-shadow: none; border-radius: 0; }}
    .slide {{ display: flex !important; page-break-after: always; height: 7.5in; }}
    .slide:last-of-type {{ page-break-after: auto; }}
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <div class="grp">
      <strong>Pecha-Kucha 20×20 · Alisio v1.2.0</strong>
      <span id="slide_idx">1 / 20</span>
      <span id="range_lbl">0:00–0:20</span>
      <span id="timer_lbl">20s</span>
    </div>
    <div class="grp">
      <button id="btn_prev">← Anterior</button>
      <button id="btn_next">Siguiente →</button>
      <button id="btn_timer">▶ Iniciar 20×20 (6:40)</button>
      <button id="btn_notes">Ocultar notas</button>
      <button onclick="window.print()">Imprimir / PDF (20 págs.)</button>
    </div>
  </div>
  <div class="deck">
    <div class="slide-timer"><div id="tbar"></div></div>
    {''.join(slides_html)}
    <div class="progress"><div id="prog_bar" style="width:5%"></div></div>
  </div>
  <div class="notes-panel" id="notes_panel"></div>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let cur = 0, sec = 20, timerId = null;
    function show(i) {{
      cur = Math.max(0, Math.min(slides.length - 1, i));
      slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
      document.getElementById('slide_idx').textContent = `${{cur + 1}} / ${{slides.length}}`;
      document.getElementById('range_lbl').textContent = slides[cur].dataset.range || '';
      document.getElementById('prog_bar').style.width = `${{((cur + 1) / slides.length) * 100}}%`;
      document.getElementById('notes_panel').textContent = slides[cur].dataset.note || '';
      sec = 20;
      document.getElementById('timer_lbl').textContent = '20s';
      document.getElementById('tbar').style.width = '0%';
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
        document.getElementById('btn_timer').textContent = '▶ Iniciar 20×20 (6:40)';
        return;
      }}
      document.getElementById('btn_timer').textContent = '⏸ Pausar';
      timerId = setInterval(() => {{
        sec--;
        document.getElementById('tbar').style.width = `${{((20 - sec) / 20) * 100}}%`;
        if (sec <= 0) {{
          if (cur < slides.length - 1) show(cur + 1);
          else {{
            clearInterval(timerId); timerId = null;
            document.getElementById('btn_timer').textContent = '▶ Iniciar 20×20 (6:40)';
            document.getElementById('timer_lbl').textContent = 'FIN';
          }}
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
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[20x20] Generado {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")
    print(f"[20x20] Generado {OUT_MD} ({OUT_MD.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_pechakucha()
