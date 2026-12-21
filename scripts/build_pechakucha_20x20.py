"""Genera la presentación Pecha-Kucha 20×20 con estética y ritmo real de Shark Tank (E16 · v1.2.0)."""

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
    shots_dir = PITCH_DIR / "capturas"
    img_shot_home = _uri(shots_dir / "home.png", max_w=1000, quality=82)
    img_shot_envivo = _uri(shots_dir / "en_vivo.png", max_w=1000, quality=82)
    img_shot_ctrl = _uri(shots_dir / "control.png", max_w=1000, quality=82)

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

    slides_spec = [
        (
            "dark",
            "Shark Faro",
            "01 · EL GANCHO",
            "De noche, la humedad engaña al sensor y apaga la estación.",
            f"""
            <div class="cover-split">
              <div>
                <div class="brand-lockup">
                  <img src="{img_logo}" alt="Logo Alisio" />
                  <div>
                    <div class="brand-kicker">SHARK TANK PROTOPIA · TURNO 12 · TANQUE B</div>
                    <div class="brand-title">Alisio <span>by VeltSystem</span></div>
                  </div>
                </div>
                <p class="hero-line">Hacemos que un sensor solar de aire en Santa Marta <strong>deje de gritar falsas alarmas</strong> y <strong>sobreviva semanas nubladas</strong>.</p>
                <div class="tag-strip">
                  <span>Modelo Brisa <strong>v1.2.0</strong></span>
                  <span>{_e(identidad['autor'])} · E16</span>
                  <span class="gold">TRL {trl['actual']} verificado → Meta TRL 5</span>
                </div>
              </div>
              <div class="hero-frame"><img src="{img_hero}" alt="Bahía de Santa Marta" /></div>
            </div>""",
            "¿Cuántas veces le harían caso a una alarma de humo… que suena cuando no hay fuego? Eso pasa cada madrugada en Santa Marta: la niebla engaña a los sensores de aire, manda alertas falsas y les acaba la batería. Soy Luis Mateo Nieto y esto es Alisio.",
        ),
        (
            "dark",
            "Shark Faro",
            "02 · EL DOLOR",
            "¿Quién paga el error cuando el aire está limpio?",
            f"""
            <div class="big-stat-row">
              <div class="big-stat"><div class="num coral">{u35['falsas_alertas_v0']}</div><div class="lbl">falsas alertas en UNIMAG</div></div>
              <div class="big-stat"><div class="num coral">{t35['falsas_alertas_v0']}</div><div class="lbl">falsas alertas en TAYRONA</div></div>
              <div class="big-stat"><div class="num gold">3,30 V</div><div class="lbl">corte donde el nodo se apaga</div></div>
            </div>
            <div class="dark-card">
              <strong>Decisor real:</strong> {_e(identidad['usuario'])}.<br/>
              <strong>Inspiración natural:</strong> el <em>colibrí en torpor</em> duerme de noche para ahorrar energía; Alisio silencia el radio y solo despierta si hay polvo real.
            </div>""",
            "Y no es un cuento: con datos reales de la ciudad, un sensor sin filtro dio ciento noventa y dos falsas alarmas en UNIMAG y doscientas treinta en TAYRONA. Por eso, igual que un colibrí que descansa de noche para guardar energía, Alisio se queda callado hasta que el peligro es real.",
        ),
        (
            "deal",
            "Shark Capital",
            "03 · LA OFERTA",
            "Buscamos un socio para dar el salto a campo real.",
            """
            <div class="deal-card">
              <div class="deal-eyebrow">PEDIDO DE INVERSIÓN · PROTOPIA</div>
              <div class="deal-numbers">
                <div class="deal-val"><span class="gold">40</span><small>HMP (Horas-Mentor)</small></div>
                <div class="deal-div">×</div>
                <div class="deal-val"><span class="teal">12%</span><small>de mi Roadmap</small></div>
              </div>
              <div class="deal-rate">Valoración implícita: <strong>3,33 HMP por cada 1 %</strong> · Respaldo: <strong>TRL 4 verificado + 20/20 pruebas OK</strong></div>
            </div>
            <div class="deal-uses">
              <div><strong>Uso 1 · Campo TRL 5:</strong> pruebas nocturnas reales &gt; 97 % RH</div>
              <div><strong>Uso 2 · Batería real:</strong> calibración térmica KiBaM</div>
              <div><strong>Uso 3 · Due diligence:</strong> auditable el 22 de diciembre</div>
            </div>""",
            "Por eso hoy vengo a pedir cuarenta Horas-Mentor por el doce por ciento de mi plan de trabajo. No les estoy vendiendo una idea en el aire: ya todo funciona en el computador con veinte pruebas aprobadas, y esas horas me sirven para probarlo en la calle de verdad.",
        ),
        (
            "light",
            "Shark Axioma",
            "04 · CÓMO FUNCIONA",
            "Cuatro piezas físicas conectadas, cero magia negra.",
            f"""
            <div class="split-ev">
              <div class="fig-frame"><img src="{img_a0}" alt="Diagrama Simulink A0" /></div>
              <div class="ev-stack">
                <div class="step-card"><span>1</span><div><strong>Cámara Nazaroff</strong><small>El polvo real entra al sensor</small></div></div>
                <div class="step-card"><span>2</span><div><strong>Humedad κ-Köhler</strong><small>El agua infla la lectura (&gt; 85 %)</small></div></div>
                <div class="step-card"><span>3</span><div><strong>Batería KiBaM (q₁, q₂)</strong><small>Corte/rearme BMS: 3,30 / 3,65 V</small></div></div>
                <div class="step-card"><span>4</span><div><strong>Relé LoRaWAN + FPIC</strong><small>Filtra antes de transmitir (35/32)</small></div></div>
              </div>
            </div>""",
            "La idea por dentro es muy sencilla y tiene cuatro pasos: entra el aire con polvo, la humedad hace que se vea más grande de lo que es, una batería guarda la energía del sol, y dos interruptores deciden cuándo avisar y cuándo dormir para no apagarse.",
        ),
        (
            "dark",
            "Shark Axioma",
            "05 · SUPUESTOS CRÍTICOS",
            "Sabemos exactamente dónde puede romperse el modelo.",
            """
            <div class="risk-grid6">
              <div class="rk"><span class="dot red"></span><strong>S1 · Humedad &gt; 97 %</strong><p>Gotas reales divergen → se prueba en campo v2.</p></div>
              <div class="rk"><span class="dot red"></span><strong>S2 · Calor en batería</strong><p>Deriva térmica aún en <code>null</code> → campo v2.</p></div>
              <div class="rk"><span class="dot amber"></span><strong>S3 · Flujo del ventilador</strong><p>Obstrucción cambia la respuesta → Sombra v3.</p></div>
              <div class="rk"><span class="dot amber"></span><strong>S4 · Aerosoles por época</strong><p>Deriva estacional → reentrenamiento ARX.</p></div>
              <div class="rk"><span class="dot green"></span><strong>S5 · Cosecha solar diaria</strong><p>Nubosidad puntual → FPIC la absorbe.</p></div>
              <div class="rk"><span class="dot amber"></span><strong>S6 · T* fijo en FPIC</strong><p>−20 % sol fijo + nubes → 1 corte en 30 d.</p></div>
            </div>""",
            "Ahora, siendo sincero, nadie hace un modelo perfecto a la primera. Aquí tenemos anotadas seis cosas que podrían fallar. Las dos más importantes son la lluvia o gotas reales en el sensor, y cuánto le afecta el calor a la batería. Para cada una ya tenemos un siguiente paso claro.",
        ),
        (
            "dark",
            "Shark Axioma",
            "06 · NO ES HUMO, ES CÓDIGO",
            "Una sola fuente de verdad. Veinte pruebas en verde.",
            """
            <div class="big-hero-num">
              <div class="num-mega teal">20 / 20</div>
              <div class="mega-sub">pruebas automáticas aprobadas sin un solo <code>NaN</code></div>
            </div>
            <div class="code-pills">
              <div><strong>Registro M0</strong><span><code>p1_modelo/registry.py</code></span></div>
              <div><strong>Motor RK4</strong><span><code>p1_modelo/solver.py</code></span></div>
              <div><strong>Control FPIC</strong><span><code>p1_modelo/control_fpic.py</code></span></div>
              <div><strong>Paridad MATLAB</strong><span><code>MS26_E16_06_*.m</code></span></div>
            </div>""",
            "Para que no haya dudas, cada cálculo vive en un solo programa bien ordenado, sin copias regadas por ahí. Además, le pusimos veinte pruebas automáticas que revisan que las cuentas salgan bien de principio a fin, y todas pasan sin un solo error.",
        ),
        (
            "dark",
            "Shark Axioma",
            "07 · HOJA DE RUTA",
            "De la semilla a la nube sin romper una sola versión.",
            """
            <div class="road-track">
              <div class="rnode done"><small>v0.1.0</small><strong>Semilla</strong><span>Simulink · TRL 3</span></div>
              <div class="rnode done"><small>v1.0.0</small><strong>Filtro Chip</strong><span>6,40 µJ · TRL 4</span></div>
              <div class="rnode now"><small>v1.2.0 · HOY</small><strong>FPIC</strong><span>0 cortes · TRL 4</span></div>
              <div class="rnode next"><small>v2.0.0</small><strong>Campo Real</strong><span>&gt;97 % RH · TRL 5</span></div>
              <div class="rnode"><small>v3.0.0</small><strong>Gemelo</strong><span>Horario · TRL 6</span></div>
            </div>
            <div class="dark-card" style="margin-top:20px;text-align:center">
              Ninguna versión sobrescribe a la anterior: <strong>v0</strong>, <strong>v1</strong> y <strong>v1.2</strong> corren lado a lado en el mismo simulador para demostrar cada mejora.
            </div>""",
            "El proyecto creció paso a paso sin borrar lo anterior. Empezamos probando la idea base, después metimos el filtro de humedad dentro del pequeño computador del sensor, y hoy sumamos el ahorro inteligente de batería. Lo que sigue es sacarlo a la intemperie.",
        ),
        (
            "light",
            "Shark Épsilon",
            "08 · ATLAS · ENERGÍA",
            "Las dos fronteras donde la batería vive o se apaga.",
            f"""
            <div class="dual-fig">
              <div class="fig-frame"><img src="{img_a1}" alt="A1 Codim 1 suave" /><div class="cap">A1 · Cosecha solar (codim 1 suave)</div></div>
              <div class="fig-frame"><img src="{img_a5}" alt="A5 Galería regímenes" /><div class="cap">A5 · Tres semanas reales en Santa Marta</div></div>
            </div>
            <div class="chip-bar">
              <span>Inanición: <strong>&lt; 0,05 Wh/ciclo</strong></span>
              <span>Saturación: <strong>0,143 Wh/ciclo</strong></span>
              <span class="coral-c">Semana húmeda: <strong>15,5 % falsas alertas</strong></span>
            </div>""",
            "¿Y qué pasa con la batería? Si hay muy poco sol, no le alcanza ni para encenderse. Si hay mucho, se llena rápido y ya no cabe más. En el medio está el punto ideal, y ahí es donde la niebla nos robó quince de cada cien alertas.",
        ),
        (
            "light",
            "Shark Épsilon",
            "09 · ATLAS · NO SUAVE",
            "El salto del 85 % de humedad manda en el sistema.",
            f"""
            <div class="dual-fig">
              <div class="fig-frame"><img src="{img_a2}" alt="A2 Codim 1 no suave" /><div class="cap">A2 · Escalón del 85 % de humedad</div></div>
              <div class="fig-frame"><img src="{img_a4}" alt="A4 Codim 2 no suave" /><div class="cap">A4 · Mapa humedad vs umbral</div></div>
            </div>
            <div class="chip-bar">
              <span>Barrido ida = vuelta (sin biestabilidad espuria)</span>
              <span>Si suavizas mal el escalón, el modelo miente</span>
            </div>""",
            "Lo más curioso pasa justo cuando la humedad toca el ochenta y cinco por ciento: el error pega un brinco repentino, como prender la luz. Si uno redondea ese brinco para que la gráfica se vea bonita, se engaña solo. Nosotros lo dejamos tal cual es en la vida real.",
        ),
        (
            "light",
            "Shark Épsilon",
            "10 · DOBLE AUDITORÍA",
            "Mismos números en Simulink, MATLAB R2026b y Python.",
            f"""
            <div class="dual-fig">
              <div class="fig-frame"><img src="{img_v1}" alt="V1 Simulink vs ode45" /><div class="cap">V1 · Simulink vs ode45</div></div>
              <div class="fig-frame"><img src="{img_v3}" alt="V3 MATLAB vs Python" /><div class="cap">V3 · Brisa v1: MATLAB R2026b vs Python RK4</div></div>
            </div>
            <div class="chip-bar">
              <span>Error voltaje: <strong>{mat_v1['mae_Vbat_vs_python']:.2e} V</strong></span>
              <span>Δ alertas: <strong>{mat_v1['diff_alertas_vs_python']}</strong></span>
              <span>Paso h vs h/2: <strong>0,95 mV</strong></span>
            </div>""",
            "Para estar seguros de no habernos equivocado en ninguna cuenta, corrimos lo mismo en dos programas distintos: MATLAB y Python. ¿El resultado? Los números coinciden prácticamente idénticos y dan exactamente las mismas alertas. Aquí no hay nada maquillado.",
        ),
        (
            "light",
            "Shark Épsilon",
            "11 · EL GOLPE DE GRACIA (v1.2)",
            "FPIC baja los apagones de 5 a 0 y suaviza el ritmo 4×.",
            f"""
            <div class="split-ev">
              <div class="fig-frame"><img src="{img_c1}" alt="C1 Control FPIC" /><div class="cap">C1 · 30 días nublados · Caso base vs Clásico P vs Histéresis vs FPIC</div></div>
              <div class="ev-stack">
                <div class="metric-pill bad-p"><small>Base fijo (15 min)</small><strong>{s['base_fijo_rapido']['resumen']['cortes_bms']} cortes BMS</strong></div>
                <div class="metric-pill"><small>Clásico P (N = 0)</small><strong>±{s['clasico_p']['resumen']['std_T_min']:.1f} min</strong></div>
                <div class="metric-pill win-p"><small>FPIC · v1.2 (N = 3)</small><strong>0 cortes · ±{s['fpic']['resumen']['std_T_min']:.1f} min</strong></div>
                <div class="metric-pill"><small>Estabilidad |λ| (&lt; 1)</small><strong>{abs(verif['lambda_default_analitico']):.3f} · T* = {cfg['T_star_min']:.1f} m</strong></div>
              </div>
            </div>""",
            "Y aquí está la mejor parte de nuestra nueva versión. Cuando llegan días nublados, mandar datos todo el tiempo cada quince minutos apaga el sensor cinco veces. Con nuestro ajuste suave, el equipo espacia sus envíos solito y pasa de cinco apagones a cero, sin saltos bruscos.",
        ),
        (
            "light",
            "Shark Capital",
            "12 · PRODUCTO REAL",
            "Así se ve Alisio PWA funcionando hoy.",
            f"""
            <div class="shot-grid3">
              <div class="shot-card">
                <div class="shot-bar"><span></span><span></span><span></span><small>/</small></div>
                <img src="{img_shot_home}" alt="Captura pantalla Hoy de Alisio" />
                <div class="shot-cap"><strong>Hoy</strong> · Semáforo ciudadano simple</div>
              </div>
              <div class="shot-card">
                <div class="shot-bar"><span></span><span></span><span></span><small>/en-vivo/</small></div>
                <img src="{img_shot_envivo}" alt="Captura pantalla En vivo SISAIRE" />
                <div class="shot-cap"><strong>En vivo</strong> · SISAIRE + pico % RH (E02)</div>
              </div>
              <div class="shot-card">
                <div class="shot-bar"><span></span><span></span><span></span><small>/control/</small></div>
                <img src="{img_shot_ctrl}" alt="Captura pantalla Control FPIC" />
                <div class="shot-cap"><strong>Control FPIC</strong> · Simulador M4 (v1.2)</div>
              </div>
            </div>
            <div class="chip-bar" style="margin-top:12px">
              <span class="url-pill">lnieto-v.github.io/alisio-santa-marta/</span>
              <span>Instalable como App (PWA)</span>
              <span>Manual incluido (<code>/manual/</code>)</span>
            </div>""",
            "Y para que no quede solo en papel, así se ve Alisio hoy en un computador o un celular. Cualquiera puede ver el semáforo del aire, revisar los datos oficiales de la ciudad con el error por humedad, y jugar con la perilla de ahorro de batería.",
        ),
        (
            "light",
            "Shark Capital",
            "13 · DATOS REALES",
            "Entrenado en UNIMAG. Probado sin trampa en TAYRONA.",
            f"""
            <div class="split-ev">
              <div class="fig-frame"><img src="{img_v0}" alt="V0 datos reales" /><div class="cap">V0 · Series oficiales SISAIRE (sin datos inventados)</div></div>
              <div class="ev-stack">
                <div class="metric-pill win-p"><small>UNIMAG · {u35['n_horas']} h</small><strong>{u35['falsas_alertas_v0']} → {u35['falsas_alertas_v1']} falsas (−{u35['reduccion_pct']} %)</strong></div>
                <div class="metric-pill win-p"><small>TAYRONA · {t35['n_horas']} h</small><strong>{t35['falsas_alertas_v0']} → {t35['falsas_alertas_v1']} falsas (−{t35['reduccion_pct']} %)</strong></div>
                <div class="metric-pill"><small>Reales conservados (θ=35)</small><strong>{u35['episodios_reales_conservados_v1']}/{u35['episodios_reales_ge35']} · {t35['episodios_reales_conservados_v1']}/{t35['episodios_reales_ge35']}</strong></div>
                <div class="metric-pill"><small>Contraste externo .bib</small><strong>Petters &amp; Manwell</strong></div>
              </div>
            </div>""",
            "Todo esto lo probamos con casi seis mil horas de aire real medido en Santa Marta. Ajustamos el sistema en la universidad y lo pusimos a prueba en Tayrona sin hacer trampa: quitó ciento noventa y dos y doscientas treinta falsas alarmas, sin perder ni una alerta real.",
        ),
        (
            "dark",
            "Shark Capital",
            "14 · LA VENTAJA INJUSTA",
            "Pensar en el chip cuesta 7 738 veces menos que hablar por radio.",
            f"""
            <div class="split-ev">
              <div class="fig-frame"><img src="{img_v2}" alt="V2 puente ESP32-S3" /></div>
              <div class="ev-stack">
                <div class="big-stat left"><div class="num teal">7 738×</div><div class="lbl">más barato pensar (6,40 µJ) que transmitir (49,5 mJ)</div></div>
                <div class="dark-card bad-border"><strong>¿Y si solo subes el umbral a 40?</strong><br/>Pierdes <strong>{lost_u40} %</strong> de episodios reales en UNIMAG y <strong>{lost_t40} %</strong> en TAYRONA.</div>
              </div>
            </div>""",
            "A veces alguien pregunta: ¿por qué no simplemente subir el límite de la alarma para que no moleste? Porque si haces eso, te pierdes más de la mitad de los días realmente contaminados. En cambio, filtrar el agua dentro del chip gasta siete mil veces menos batería que mandar un mensaje.",
        ),
        (
            "dark",
            "Shark Capital",
            "15 · TRL HONESTO",
            "No vendemos humo: TRL 4 verificado, TRL 5 es la meta.",
            f"""
            <div class="trl-row">{trl_pills}</div>
            <div class="two-dark" style="margin-top:20px">
              <div class="dark-card win-border"><h3>✓ Hoy verificado · TRL 4</h3><p>Laboratorio, SISAIRE real, paridad MATLAB/Python, FPIC ×2 y 20/20 pruebas automáticas en verde.</p></div>
              <div class="dark-card amber-border"><h3>→ Meta activa · TRL 5 y 6</h3><p>Condensación &gt; 97 % RH usa hoy un ensayo calibrado preliminar; desgaste térmico permanece en <code>null</code> hasta medir campo real.</p></div>
            </div>""",
            "Ahora les hablo con total franqueza: hoy estamos en nivel cuatro de madurez, probado en laboratorio y con datos oficiales, pero no en nivel cinco todavía. Una simulación no reemplaza la lluvia real sobre el lente. Justo para dar ese paso es que estoy aquí.",
        ),
        (
            "light",
            "Shark Ágora",
            "16 · ESCALA CIENTÍFICA",
            "Del campus a revistas indexadas y congresos IEEE.",
            """
            <div class="three-cards">
              <div class="step-big"><small>ARTÍCULO Q1/Q2</small><strong>HardwareX / Sensors</strong><p>Compensación en el borde + control FPIC con figuras <code>V3</code> y <code>C1</code>.</p></div>
              <div class="step-big"><small>PONENCIA 2027-I</small><strong>IEEE LATINCOM / ColCom</strong><p>Resumen de 250 palabras listo (fechas por confirmar).</p></div>
              <div class="step-big accent-c"><small>DIVULGACIÓN</small><strong>LinkedIn listo</strong><p><em>«Un sensor que no grita en las noches húmedas.»</em></p></div>
            </div>""",
            "La idea es que esto no se quede guardado en un cajón. Ya tenemos listo el plan para compartirlo en una revista científica, presentarlo en un congreso de ingeniería, y hasta un texto corto para LinkedIn escrito para que lo entienda cualquier vecino de Santa Marta.",
        ),
        (
            "dark",
            "Shark Ágora",
            "17 · CIENCIA ABIERTA",
            "Abierto, citable y auditable desde el primer día.",
            """
            <div class="open-grid">
              <div class="dark-card"><h3>Repositorio público</h3><div class="mono-teal">github.com/LNieto-V/alisio-santa-marta</div><p>Licencias <strong>MIT</strong> (código) y <strong>CC BY 4.0</strong> (documentos y láminas).</p></div>
              <div class="dark-card"><h3>Cita y DOI</h3><div class="mono-teal">CITATION.cff v1.2.0</div><p>Release listo para generar <strong>DOI permanente en Zenodo</strong> el 22 de diciembre.</p></div>
            </div>
            <div class="dark-card" style="margin-top:14px;text-align:center">
              <strong>Declaración de IA auditable:</strong> qué decidí yo y qué delegué a la IA en cada versión (<code>v0.1.0 → v1.2.0</code>).
            </div>""",
            "Además, todo está abierto para quien quiera revisarlo o mejorarlo: el código y los documentos están en GitHub, listos para tener su enlace permanente el veintidós de diciembre, y dejamos escrito con claridad qué decidí yo y en qué me ayudó la inteligencia artificial.",
        ),
        (
            "dark",
            "Shark Épsilon",
            "18 · DUE DILIGENCE / DEMONIOS",
            "Cuatro cosas que pueden fallar y cómo las atrapamos.",
            """
            <div class="risk-grid4">
              <div class="rk"><span class="dot red"></span><strong>1 · Gotas &gt; 97 % RH</strong><p>Lente empañado.<br/><em>Detector:</em> error real en <code>/campo-trl5/</code>.</p></div>
              <div class="rk"><span class="dot red"></span><strong>2 · Calor costero</strong><p>Deriva térmica KiBaM.<br/><em>Detector:</em> caída antes de 3,30 V.</p></div>
              <div class="rk"><span class="dot amber"></span><strong>3 · FPIC (6/7 en ±20 %)</strong><p>−20 % sol fijo + nubes.<br/><em>Detector:</em> T_max efectivo en 64 min.</p></div>
              <div class="rk"><span class="dot amber"></span><strong>4 · Cambio de polvo</strong><p>Deriva estacional.<br/><em>Detector:</em> monitoreo Ridge-ARX.</p></div>
            </div>""",
            "Y si me preguntan qué podría salir mal, ya tenemos cuatro alarmas pensadas: gotas de agua pegadas al lente, calor afectando la batería, un mes muy nublado donde la batería sí se acerca al límite, y polvo distinto según la época del año. Sabemos cómo darnos cuenta a tiempo.",
        ),
        (
            "dark",
            "Todos",
            "19 · POR QUÉ ESTE COUNCIL",
            "Qué se lleva cada Shark si entra al trato hoy.",
            """
            <div class="council-rows">
              <div><span class="sk">FARO</span>Una decisión clara y honesta para que el campus no apague su red ni alarme en vano.</div>
              <div><span class="sk">AXIOMA</span>Modelo híbrido trazable, supuestos S1–S6 y hoja de ruta limpia v0 → v3.</div>
              <div><span class="sk">ÉPSILON</span>Paridad MATLAB/Python, FPIC |Δλ| ≤ 4,9e-10 y límites sin maquillar.</div>
              <div><span class="sk">CAPITAL</span>Eficiencia 7 738×, PWA funcional en línea y ruta real a TRL 5/6.</div>
              <div><span class="sk">ÁGORA</span>Ciencia abierta MIT/CC BY, artículo IMRyD y DOI en Zenodo.</div>
            </div>""",
            "Aquí todos ganan algo concreto: quien cuida el campus tiene alertas en las que sí puede confiar; los expertos ven cuentas limpias, pruebas dobles y límites sinceros; el proyecto ahorra miles de veces en energía; y el conocimiento queda abierto para toda la comunidad.",
        ),
        (
            "deal",
            "Shark Faro",
            "20 · ¿QUIÉN ENTRA?",
            "No dejemos que la niebla apague Santa Marta.",
            f"""
            <div class="deal-card big">
              <div class="brand-inline"><img src="{img_logo}" alt="Logo" /><span>ALISIO · v1.2.0</span></div>
              <div class="deal-numbers">
                <div class="deal-val"><span class="gold">40</span><small>HMP</small></div>
                <div class="deal-div">por el</div>
                <div class="deal-val"><span class="teal">12%</span><small>de mi Roadmap</small></div>
              </div>
              <div class="deal-rate">Due diligence verificable el <strong>martes 22 de diciembre</strong> · 20/20 pruebas · PWA · DOI Zenodo</div>
            </div>
            <div class="cta-line">Turno 12 · Tanque B · <strong>¿Quién invierte en Alisio?</strong></div>""",
            "Así que cierro con una invitación simple: acompáñenme con cuarenta Horas-Mentor por el doce por ciento de mi plan de trabajo, para sacar a Alisio a la calle y cuidar el aire de Santa Marta sin falsas alarmas ni apagones. ¿Quién se suma?",
        ),
    ]

    assert len(slides_spec) == 20

    slides_html = []
    md_lines = [
        "# Guion Pecha-Kucha 20×20 · Shark Tank PROTOPIA (`E16 · Alisio v1.2.0`)",
        "",
        "> **Duración:** `6:40` min (`20` láminas × `20` s) · **Turno:** 12 · **Tanque:** B (`10:06–10:16`, sáb 19 dic 2026)  ",
        "> **Presentación:** [Presentacion_PechaKucha_20x20_Alisio_E16.html](file:///home/tensei/ms_maestria/p4_ciencia_abierta/pitch_20x20/Presentacion_PechaKucha_20x20_Alisio_E16.html) · **Oferta:** `40 HMP` por el `12 %` (`3.33 HMP / 1 %`).",
        "",
        "| # | Tiempo | Shark | Titular | Guion hablado (20 s) |",
        "|---:|---|---|---|---|",
    ]

    for idx, (theme, shark, badge, title, body, note) in enumerate(slides_spec, start=1):
        t_range = _fmt_time((idx - 1) * 20)
        act = " active" if idx == 1 else ""
        slides_html.append(
            f"""
            <section class="slide {theme}{act}" data-note="{_e(note)}" data-range="{t_range}" data-shark="{_e(shark)}">
              <div class="slide-top">
                <span class="badge-top">{_e(badge)}</span>
                <span class="shark-pill">{_e(shark)} · {t_range}</span>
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
<title>Shark Tank 20×20 · Alisio v1.2.0 (E16)</title>
<style>
  :root {{
    --stage: #0B1C20; --stage-2: #123138; --bg: #FAF8F4; --surface: #FFFFFF;
    --ink: #132A2E; --muted: #4D6266; --teal: #2BB5C0; --teal-dk: #146C78;
    --gold: #F2B84B; --coral: #E06B4B; --line: #DFD8CC; --good: #22C55E;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    background: #061013; color: #fff; min-height: 100vh;
    display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 12px;
  }}
  .toolbar {{
    width: 100%; max-width: 1120px; display: flex; flex-wrap: wrap; gap: 8px;
    align-items: center; justify-content: space-between; margin-bottom: 8px; color: #CBD9DC;
  }}
  .toolbar .grp {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; font-size: 0.88rem; }}
  button {{
    border: 1px solid rgba(255,255,255,0.2); background: rgba(255,255,255,0.08);
    color: #fff; padding: 6px 12px; border-radius: 999px; cursor: pointer; font-weight: 700; font-size: 0.82rem;
  }}
  button:hover {{ background: var(--teal-dk); border-color: var(--teal); }}
  .deck {{
    width: 100%; max-width: 1120px; aspect-ratio: 16 / 9;
    border-radius: 16px; box-shadow: 0 24px 70px rgba(0,0,0,0.65); overflow: hidden;
    position: relative; background: var(--stage);
  }}
  .slide {{
    display: none; width: 100%; height: 100%; padding: 30px 46px 34px;
    flex-direction: column; justify-content: flex-start;
  }}
  .slide.active {{ display: flex; }}
  .slide.dark {{ background: radial-gradient(circle at 85% 15%, #163E47 0%, #0B1C20 62%); color: #F5F9FA; }}
  .slide.deal {{ background: radial-gradient(circle at 50% 0%, #194A54 0%, #081518 70%); color: #FFFFFF; }}
  .slide.light {{ background: var(--bg); color: var(--ink); }}

  .slide-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
  .badge-top {{
    font-size: 0.78rem; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase; color: var(--gold);
  }}
  .slide.light .badge-top {{ color: var(--teal-dk); }}
  .shark-pill {{
    font-size: 0.76rem; font-weight: 700; padding: 4px 12px; border-radius: 999px;
    background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); color: #E8F3F5;
  }}
  .slide.light .shark-pill {{ background: #ECE6DC; border-color: var(--line); color: var(--ink); }}

  h2 {{ font-size: 2.05rem; margin: 0 0 18px; line-height: 1.12; letter-spacing: -0.02em; max-width: 960px; }}
  .slide.light h2 {{ font-size: 1.72rem; margin-bottom: 14px; }}
  .slide-body {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}

  .cover-split {{ display: grid; grid-template-columns: 1.2fr 0.95fr; gap: 28px; align-items: center; }}
  .brand-lockup {{ display: flex; align-items: center; gap: 14px; margin-bottom: 16px; }}
  .brand-lockup img {{ width: 62px; height: 62px; border-radius: 14px; background: #fff; padding: 2px; }}
  .brand-kicker {{ font-size: 0.72rem; letter-spacing: 0.1em; color: var(--gold); font-weight: 800; }}
  .brand-title {{ font-size: 2.2rem; font-weight: 800; line-height: 1.05; }}
  .brand-title span {{ font-weight: 400; color: #9BB8BE; font-size: 1.4rem; }}
  .hero-line {{ font-size: 1.24rem; line-height: 1.45; color: #D9E8EB; margin: 0 0 18px; }}
  .hero-frame img {{ width: 100%; border-radius: 14px; border: 1px solid rgba(255,255,255,0.18); display: block; }}
  .tag-strip {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .tag-strip span {{
    background: rgba(255,255,255,0.09); border: 1px solid rgba(255,255,255,0.18);
    padding: 5px 12px; border-radius: 999px; font-size: 0.82rem;
  }}
  .tag-strip span.gold {{ border-color: var(--gold); color: var(--gold); font-weight: 700; }}

  .big-stat-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-bottom: 18px; }}
  .big-stat {{
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14);
    border-radius: 14px; padding: 20px; text-align: center;
  }}
  .big-stat.left {{ text-align: left; }}
  .num {{ font-size: 3.1rem; font-weight: 900; line-height: 1.02; letter-spacing: -0.03em; }}
  .num.coral {{ color: var(--coral); }} .num.gold {{ color: var(--gold); }} .num.teal {{ color: var(--teal); }}
  .lbl {{ font-size: 0.92rem; color: #C5D7DB; margin-top: 6px; }}
  .big-hero-num {{ text-align: center; margin-bottom: 24px; }}
  .num-mega {{ font-size: 5rem; font-weight: 900; line-height: 1; letter-spacing: -0.04em; }}
  .mega-sub {{ font-size: 1.15rem; color: #CBE0E4; margin-top: 8px; }}

  .deal-card {{
    background: rgba(255,255,255,0.06); border: 2px solid var(--gold);
    border-radius: 18px; padding: 28px 34px; text-align: center;
    box-shadow: 0 0 50px rgba(242,184,75,0.12);
  }}
  .deal-card.big {{ padding: 34px 36px; }}
  .deal-eyebrow {{ font-size: 0.78rem; letter-spacing: 0.14em; color: var(--gold); font-weight: 800; margin-bottom: 10px; }}
  .deal-numbers {{ display: flex; align-items: center; justify-content: center; gap: 36px; margin: 6px 0 12px; }}
  .deal-val {{ display: flex; flex-direction: column; align-items: center; }}
  .deal-val span {{ font-size: 4.4rem; font-weight: 900; line-height: 1; }}
  .deal-val span.gold {{ color: var(--gold); }} .deal-val span.teal {{ color: var(--teal); }}
  .deal-val small {{ font-size: 0.98rem; color: #D4E4E8; margin-top: 6px; font-weight: 600; }}
  .deal-div {{ font-size: 1.8rem; color: #90AEB5; font-weight: 700; }}
  .deal-rate {{ font-size: 1rem; color: #E2EEF0; }}
  .deal-uses {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 16px; }}
  .deal-uses div {{
    background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.14);
    border-radius: 10px; padding: 12px 14px; font-size: 0.88rem; text-align: center;
  }}
  .brand-inline {{ display: inline-flex; align-items: center; gap: 10px; font-weight: 800; letter-spacing: 0.1em; color: var(--gold); margin-bottom: 8px; }}
  .brand-inline img {{ width: 32px; height: 32px; border-radius: 8px; }}
  .cta-line {{ text-align: center; font-size: 1.3rem; margin-top: 20px; color: #E5F1F3; }}

  .dark-card {{
    background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px; padding: 14px 18px; font-size: 0.96rem; line-height: 1.48;
  }}
  .dark-card h3 {{ margin: 0 0 6px; font-size: 1.04rem; color: var(--gold); }}
  .dark-card p {{ margin: 0; color: #DCE9EC; }}
  .dark-card.bad-border {{ border-left: 5px solid var(--coral); }}
  .dark-card.win-border {{ border-left: 5px solid var(--good); }}
  .dark-card.amber-border {{ border-left: 5px solid var(--gold); }}
  .two-dark {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .open-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .mono-teal {{ font-family: monospace; font-size: 1.05rem; font-weight: 700; color: var(--teal); margin: 4px 0 8px; word-break: break-all; }}

  .split-ev {{ display: grid; grid-template-columns: 1.48fr 0.72fr; gap: 16px; align-items: center; }}
  .dual-fig {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: center; }}
  .fig-frame {{ background: #FFFFFF; border: 1px solid var(--line); border-radius: 12px; padding: 6px; }}
  .fig-frame img {{ width: 100%; max-height: 365px; object-fit: contain; display: block; margin: 0 auto; }}
  .cap {{ font-size: 0.74rem; color: var(--muted); text-align: center; margin-top: 4px; font-weight: 600; }}
  .ev-stack {{ display: flex; flex-direction: column; gap: 10px; }}
  .step-card {{
    display: flex; align-items: center; gap: 12px; background: #fff; border: 1px solid var(--line);
    border-radius: 10px; padding: 10px 12px;
  }}
  .step-card span {{
    width: 28px; height: 28px; border-radius: 50%; background: var(--teal-dk); color: #fff;
    display: grid; place-items: center; font-weight: 800; flex-shrink: 0;
  }}
  .step-card small {{ display: block; color: var(--muted); font-size: 0.78rem; }}
  .metric-pill {{
    background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px;
    display: flex; flex-direction: column; gap: 2px;
  }}
  .metric-pill small {{ font-size: 0.72rem; text-transform: uppercase; color: var(--muted); font-weight: 700; }}
  .metric-pill strong {{ font-size: 1.25rem; color: var(--ink); }}
  .metric-pill.win-p {{ border-left: 5px solid var(--teal-dk); background: #EDF7F8; }}
  .metric-pill.bad-p {{ border-left: 5px solid var(--coral); background: #FDF2EE; }}
  .chip-bar {{ display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-top: 12px; }}
  .chip-bar span {{
    background: #fff; border: 1px solid var(--line); padding: 6px 14px; border-radius: 999px;
    font-size: 0.84rem; font-weight: 600; color: var(--ink);
  }}
  .chip-bar span.coral-c {{ border-color: var(--coral); color: #9F3E23; }}

  .risk-grid6 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .risk-grid4 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; }}
  .rk {{
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14);
    border-radius: 12px; padding: 14px 16px; position: relative;
  }}
  .rk p {{ margin: 6px 0 0; font-size: 0.86rem; color: #C6D8DC; }}
  .dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }}
  .dot.red {{ background: #EF4444; }} .dot.amber {{ background: var(--gold); }} .dot.green {{ background: var(--good); }}

  .code-pills {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
  .code-pills div {{
    background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 10px; padding: 12px; text-align: center;
  }}
  .code-pills strong {{ display: block; color: var(--gold); font-size: 0.86rem; margin-bottom: 4px; }}
  .code-pills span {{ font-size: 0.78rem; color: #DCE9EC; }}
  .road-track {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  .rnode {{
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px; padding: 18px 12px; text-align: center; display: flex; flex-direction: column; gap: 6px;
  }}
  .rnode.done {{ border-color: var(--teal); background: rgba(43,181,192,0.14); }}
  .rnode.now {{ border: 2px solid var(--gold); background: rgba(242,184,75,0.16); }}
  .rnode.next {{ border-style: dashed; border-color: var(--gold); }}
  .rnode small {{ font-size: 0.72rem; color: var(--gold); font-weight: 800; }}
  .rnode strong {{ font-size: 1.12rem; }}
  .rnode span {{ font-size: 0.82rem; color: #C5D7DB; }}

  .pwa-hero {{ text-align: center; }}
  .pwa-url {{
    display: inline-block; font-family: monospace; font-size: 1.38rem; font-weight: 800;
    color: var(--teal); background: rgba(43,181,192,0.12); border: 1px solid var(--teal);
    padding: 10px 24px; border-radius: 999px; margin-bottom: 18px;
  }}
  .pwa-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
  .pwa-grid div {{
    background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px; padding: 16px 12px; display: flex; flex-direction: column; gap: 6px;
  }}
  .pwa-grid strong {{ color: var(--gold); font-size: 0.96rem; }}
  .pwa-grid span {{ font-size: 0.84rem; color: #D4E4E8; }}
  .shot-grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; align-items: stretch; }}
  .shot-card {{
    background: #fff; border: 1px solid var(--line); border-radius: 12px; overflow: hidden;
    box-shadow: 0 8px 22px rgba(19,42,46,0.1); display: flex; flex-direction: column;
  }}
  .shot-bar {{
    background: #ECE6DC; padding: 6px 10px; display: flex; align-items: center; gap: 5px;
    border-bottom: 1px solid var(--line);
  }}
  .shot-bar span {{ width: 8px; height: 8px; border-radius: 50%; background: #B8B0A4; display: inline-block; }}
  .shot-bar small {{ margin-left: 6px; font-family: monospace; font-size: 0.72rem; color: var(--muted); }}
  .shot-card img {{ width: 100%; height: 290px; object-fit: cover; object-position: top center; display: block; }}
  .shot-cap {{ padding: 8px 10px; font-size: 0.8rem; text-align: center; color: var(--ink); border-top: 1px solid var(--line); background: #FAF8F4; }}
  .chip-bar span.url-pill {{ border-color: var(--teal-dk); color: var(--teal-dk); font-family: monospace; font-weight: 800; }}
  .three-cards {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
  .step-big {{
    background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 22px 18px;
    display: flex; flex-direction: column; gap: 8px;
  }}
  .step-big.accent-c {{ border-top: 5px solid var(--teal-dk); background: #EDF7F8; }}
  .step-big small {{ font-size: 0.74rem; color: var(--teal-dk); font-weight: 800; letter-spacing: 0.08em; }}
  .step-big strong {{ font-size: 1.25rem; color: var(--ink); }}
  .step-big p {{ margin: 0; font-size: 0.9rem; color: var(--muted); }}

  .council-rows {{ display: flex; flex-direction: column; gap: 10px; }}
  .council-rows div {{
    background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.15);
    border-radius: 10px; padding: 12px 18px; font-size: 1rem; display: flex; align-items: center; gap: 14px;
  }}
  .sk {{
    min-width: 92px; text-align: center; background: var(--gold); color: #0B1C20;
    font-weight: 900; font-size: 0.78rem; padding: 4px 10px; border-radius: 999px; letter-spacing: 0.06em;
  }}
  .trl-row {{ display: grid; grid-template-columns: repeat(9, 1fr); gap: 8px; }}
  .trl-box {{
    text-align: center; padding: 14px 0; border-radius: 10px; border: 1px solid rgba(255,255,255,0.18);
    background: rgba(255,255,255,0.05); font-weight: 800; font-size: 1.15rem; color: #7E9AA1;
  }}
  .trl-box.done {{ background: rgba(43,181,192,0.22); color: #fff; border-color: var(--teal); }}
  .trl-box.now {{ background: var(--gold); color: #0B1C20; border-color: var(--gold); }}
  .trl-box.next {{ border-style: dashed; border-color: var(--teal); color: var(--teal); }}

  code {{ font-family: monospace; color: var(--teal); font-size: 0.9em; }}
  .slide.light code {{ color: var(--teal-dk); }}
  .progress {{ height: 6px; background: rgba(255,255,255,0.12); width: 100%; position: absolute; bottom: 0; left: 0; }}
  .progress > div {{ height: 100%; background: var(--gold); transition: width 0.2s linear; }}
  .slide-timer {{ height: 4px; background: rgba(224,107,75,0.2); width: 100%; position: absolute; top: 0; left: 0; }}
  .slide-timer > div {{ height: 100%; background: var(--coral); width: 0%; }}
  .notes-panel {{
    width: 100%; max-width: 1120px; margin-top: 8px; background: #0E2328;
    border: 1px solid rgba(255,255,255,0.12); color: #E8F3F5; padding: 11px 16px;
    border-radius: 12px; font-size: 0.92rem; line-height: 1.44;
  }}
  @media print {{
    @page {{ size: 13.33in 7.5in; margin: 0; }}
    body {{ background: #fff; padding: 0; display: block; }}
    .toolbar, .notes-panel, .progress, .slide-timer {{ display: none !important; }}
    .deck {{ max-width: none; aspect-ratio: auto; box-shadow: none; border-radius: 0; }}
    .slide {{ display: flex !important; page-break-after: always; height: 7.5in; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    .slide:last-of-type {{ page-break-after: auto; }}
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <div class="grp">
      <strong>Shark Tank 20×20 · Alisio v1.2.0</strong>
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
