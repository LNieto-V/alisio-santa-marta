/* Lógica modular de Alisio by VeltSystem · Dashboard E16
   Toda cifra del P3 se hidrata desde ALISIO_BUNDLE (identidad, metricas, trl, simulaciones, refs, grafo). */
'use strict';

const B = ALISIO_BUNDLE;
const ID = B.identidad;
const MET = B.metricas;
const TRL = B.trl;
const SIM = B.simulaciones;
const DATA = {
  ventana: SIM.ventana,
  metricas: SIM.metricas_entrenamiento,
  esp32: SIM.esp32
};

// Accesibilidad: tamaño de fuente y tema claro/oscuro
let fsz = 100;
function sz(d) {
  fsz = Math.min(130, Math.max(85, fsz + d * 8));
  document.documentElement.style.fontSize = fsz + '%';
}
function th() {
  const r = document.documentElement;
  const dark = r.getAttribute('data-theme') === 'dark' ||
    (!r.getAttribute('data-theme') && window.matchMedia('(prefers-color-scheme: dark)').matches);
  r.setAttribute('data-theme', dark ? 'light' : 'dark');
}

// Hidratar Identidad y Propósito (P3.1)
document.getElementById('id_version').textContent = B.version_tag;
document.getElementById('id_proposito').textContent = ID.proposito;
document.getElementById('id_respaldo').textContent = ID.respaldo;
document.getElementById('sub_paraquien').textContent =
  `Usuario decisor: ${ID.usuario}. Decisión: ${ID.decision}.`;
document.getElementById('cta_meta').textContent =
  `${ID.respaldo} · Autor: ${ID.autor} (${ID.codigo_estudiante}).`;
document.getElementById('lab_badge').textContent =
  `${ID.modelo} ${SIM.versiones['brisa-v1'].semver} · TRL ${TRL.actual}`;
document.getElementById('lab_desc').textContent = ID.proposito;

// KPIs principales en landing calculados desde datos reales
(function renderLandingKpis() {
  const V = DATA.ventana;
  const rh85 = (V.filter(x => x.rh_pct > 85).length / V.length * 100).toFixed(1);
  const v0Alerts = SIM.versiones['brisa-v0'].resumen.horas_alerta;
  const v0FalsePct = (v0Alerts / V.length * 100).toFixed(1);
  const dl = DATA.esp32.find(x => x.model === 'DLinear' && x.precision === 'int8') || DATA.esp32[0];
  document.getElementById('kpi_stats').innerHTML = `
    <div><b>${rh85} %</b><span>de las horas de la semana húmeda UNIMAG superaron 85 % de humedad relativa.</span></div>
    <div><b>${v0FalsePct} %</b><span>de esa semana <code>brisa-v0</code> habría enviado alertas falsas (${v0Alerts} h sobre umbral).</span></div>
    <div><b>${Math.round(dl.ratio).toLocaleString('es-CO')}×</b><span>menos energía cuesta pensar (${dl.e_inf_uJ.toFixed(2)} µJ) que transmitir por LoRaWAN (49.5 mJ).</span></div>
  `;
})();

// Demo interactiva (landing)
function gFactor(rh) {
  const aw = Math.min(Math.max(rh / 100, 0), 0.97);
  return rh < 85 ? (1 + 0.15 * aw) : (1 + (1 / 1.65) * 0.38 * aw / (1 - aw));
}

(function initAirParticles() {
  const air = document.getElementById('air');
  if (!air) return;
  for (let i = 0; i < 24; i++) {
    const d = document.createElement('span');
    d.className = 'd ' + (i % 2 ? 'a' : 'b');
    d.style.left = ((i * 37) % 90 + 4) + '%';
    d.style.top = ((i * 53) % 82 + 8) + '%';
    d.style.setProperty('--dx', ((i % 5) - 2) * 12 + 'px');
    d.style.setProperty('--dy', ((i % 3) - 1) * 18 + 'px');
    d.style.setProperty('--t', (4 + (i % 4)) + 's');
    air.appendChild(d);
  }
})();

function demo() {
  const rh = +document.getElementById('s_rh').value;
  const pm = +document.getElementById('s_pm').value;
  const thVal = +document.getElementById('s_th').value;
  document.getElementById('l_rh').textContent = rh + ' %';
  document.getElementById('l_pm').textContent = pm + ' µg/m³';
  document.getElementById('l_th').textContent = thVal + ' µg/m³';

  const g = gFactor(rh);
  const y = g * pm;
  document.getElementById('w_o').style.transform = `scale(${Math.min(1 + (g - 1) * 0.7, 2.4).toFixed(2)})`;
  document.getElementById('b_r').setAttribute('width', Math.min(pm * 3, 240));
  document.getElementById('b_s').setAttribute('width', Math.min(y * 3, 240));
  document.getElementById('t_r').setAttribute('x', 68 + Math.min(pm * 3, 240));
  document.getElementById('t_r').textContent = `${pm} µg/m³`;
  document.getElementById('t_s').setAttribute('x', 68 + Math.min(y * 3, 240));
  document.getElementById('t_s').textContent = `${y.toFixed(1)} µg/m³`;

  const vd = document.getElementById('verdict');
  const vt = document.getElementById('v_t');
  const ve = document.getElementById('v_e');
  const fm = document.getElementById('fm');
  if (pm >= thVal) {
    vd.className = 'verdict re';
    vt.textContent = 'Alerta real · transmitir por LoRaWAN';
    ve.textContent = `PM2.5 real (${pm} µg/m³) ≥ umbral (${thVal}). Brisa confirma el episodio y envía la alerta.`;
    fm.setAttribute('d', 'M20 44q12-8 24 0');
  } else if (y >= thVal) {
    vd.className = 'verdict fa';
    vt.textContent = 'Falsa alerta evitada por Brisa';
    ve.textContent = `El sensor óptico marca ${y.toFixed(1)} µg/m³ por la humedad (${rh} %), pero el aire real está en ${pm} µg/m³. Brisa ahorra el envío.`;
    fm.setAttribute('d', 'M22 42h20');
  } else {
    vd.className = 'verdict ok';
    vt.textContent = 'Aire tranquilo · radio en reposo';
    ve.textContent = `Lectura real (${pm}) y óptica (${y.toFixed(1)}) bajo el umbral de ${thVal} µg/m³.`;
    fm.setAttribute('d', 'M20 40q12 10 24 0');
  }
  drawCurve(rh, pm, thVal, g);
}

function drawCurve(rh, pm, thVal, g) {
  const W = 420, H = 200, L = 38, R = 16, T = 16, Bpad = 30, gm = 4.5;
  const xs = r => L + (r - 40) / 57 * (W - L - R);
  const ys = v => H - Bpad - (Math.min(v, gm) - 1) / (gm - 1) * (H - T - Bpad);
  let d = '';
  for (let r = 40; r <= 97; r++) {
    d += (r === 40 ? 'M' : 'L') + xs(r).toFixed(1) + ',' + ys(gFactor(r)).toFixed(1);
  }
  const gs = thVal / Math.max(pm, 1);
  let rc = null;
  for (let r = 40; r <= 97; r += 0.25) {
    if (gFactor(r) >= gs) { rc = r; break; }
  }
  let o = '';
  for (let i = 1; i <= 4; i++) {
    o += `<line x1="${L}" x2="${W - R}" y1="${ys(i)}" y2="${ys(i)}" stroke="currentColor" opacity=".12"/><text class="mu" x="${L - 6}" y="${ys(i) + 4}" text-anchor="end">${i}</text>`;
  }
  for (let i = 40; i <= 90; i += 10) {
    o += `<text class="mu" x="${xs(i)}" y="${H - 12}" text-anchor="middle">${i}</text>`;
  }
  o += `<text class="mu" x="${W - R}" y="${H - 1}" text-anchor="end">humedad relativa (%)</text><text class="mu" x="2" y="10">g</text>`;
  if (rc !== null) {
    o += `<rect x="${xs(rc)}" y="${T}" width="${xs(97) - xs(rc)}" height="${H - Bpad - T}" fill="#f59e0b" opacity=".16"/><line x1="${xs(rc)}" x2="${xs(rc)}" y1="${T}" y2="${H - Bpad}" stroke="#b45309" stroke-width="1.5"/>`;
  }
  if (gs > 1 && gs <= gm) {
    o += `<line x1="${L}" x2="${W - R}" y1="${ys(gs)}" y2="${ys(gs)}" stroke="currentColor" stroke-dasharray="4 3"/><text class="mu" x="${L + 4}" y="${ys(gs) - 4}">g* = ${gs.toFixed(2)}</text>`;
  }
  o += `<path d="${d}" fill="none" stroke="#0f766e" stroke-width="2.5"/><circle cx="${xs(rh)}" cy="${ys(g)}" r="5.5" fill="#2563eb" stroke="#fff" stroke-width="2"/>`;
  document.getElementById('curve').innerHTML = o;
  document.getElementById('curve_t').textContent = pm >= thVal
    ? `El aire real ya supera el umbral (${pm} ≥ ${thVal} µg/m³).`
    : rc === null
      ? `Con PM2.5 = ${pm} µg/m³, ni al 97 % de humedad se cruza el umbral.`
      : `Con PM2.5 = ${pm} µg/m³, a partir de ${rc.toFixed(1)} % de humedad aparece falsa alarma sin corrección.`;
}

function toLab() {
  ['rh', 'pm', 'th'].forEach(k => {
    document.getElementById('sl_' + k).value = document.getElementById('s_' + k).value;
  });
  updateSim();
  jump('sim');
}

function jump(id) {
  const b = [].find.call(document.querySelectorAll('nav.tabs button'), x => x.getAttribute('onclick').includes(`'${id}'`));
  if (b) openTab(id, b);
  document.getElementById('lab').scrollIntoView({ behavior: 'smooth' });
}

// Evidencia (hidratada desde metricas.json + simulaciones.json + trl.json)
const mV1 = MET.versiones['brisa-v1'];
const dlInt8 = DATA.esp32.find(x => x.model === 'DLinear' && x.precision === 'int8') || DATA.esp32[0];
const sweep35 = MET.utilidad_umbrales.unimag.find(x => x.theta_ug_m3 === 35);
const EV = [
  {
    st: 'ok',
    t: 'Falsas alertas evitadas en semana húmeda',
    n: `${mV1.utilidad.falsas_alertas_evitadas_7d} h`,
    nl: 'evitadas en UNIMAG (7 días)',
    h: `Con filtro higroscópico, brisa-v1 reduce las alertas falsas de ${SIM.versiones['brisa-v0'].resumen.horas_alerta} h a ${SIM.versiones['brisa-v1'].resumen.horas_alerta} h.`,
    tab: 'm5'
  },
  {
    st: 'ok',
    t: 'Verificación ×2 (analítica vs RK4)',
    n: `${mV1.error.valor.toExponential(1)}`,
    nl: 'error estacionario vs C*',
    h: `MAE de V_bat frente a Simulink: ${mV1.error.mae_vbat_vs_simulink} V. Robustez R = ${mV1.robustez.R} sobre ${mV1.robustez.N} casos.`,
    tab: 'm7'
  },
  {
    st: 'ok',
    t: 'Episodios reales conservados en UNIMAG (θ = 35)',
    n: `${sweep35.episodios_reales_conservados_v1} / ${sweep35.episodios_reales_ge35}`,
    nl: `${sweep35.recall_real_pct} % de recall con brisa-v1`,
    h: `Sobre ${sweep35.n_horas} h válidas de UNIMAG, brisa-v1 evita ${sweep35.falsas_alertas_evitadas} falsas alertas (${sweep35.falsas_alertas_v0} → ${sweep35.falsas_alertas_v1}, −${sweep35.reduccion_pct} %) con incertidumbre real de sensor y chip.`,
    tab: 'm7'
  },
  {
    st: 'ok',
    t: 'Presupuesto energético ESP32-S3',
    n: `${Math.round(dlInt8.ratio).toLocaleString('es-CO')}×`,
    nl: `${dlInt8.e_inf_uJ.toFixed(2)} µJ vs 49.5 mJ LoRaWAN`,
    h: `Medido en hardware ESP32-S3 con ${dlInt8.model} ${dlInt8.precision} (MAE HIL ${dlInt8.mae} µg/m³).`,
    tab: 'esp32'
  },
  {
    st: 'ok',
    t: 'Base bibliográfica verificada',
    n: `${B.refs.length} refs`,
    nl: `con DOI y ${B.grafo.nodes.length} nodos en bóveda`,
    h: 'Incluye Petters & Kreidenweis (2007) y Manwell & McGowan (1993) integrados como modelos comparables.',
    tab: 'm6'
  },
  {
    st: 'pend',
    t: 'Condensación extrema (> 97 % RH)',
    n: 'por calcular',
    nl: 'pendiente validación en campo (TRL 5)',
    h: TRL.hitos[0].entregable + ' — Meta: ' + TRL.hitos[0].fecha,
    tab: 'm7'
  }
];

let evF = 'all', evI = 0;
function evDraw() {
  const l = document.getElementById('evl');
  l.innerHTML = '';
  EV.forEach((e, i) => {
    if (evF !== 'all' && e.st !== evF) return;
    const li = document.createElement('li');
    const b = document.createElement('button');
    b.setAttribute('aria-pressed', i === evI);
    b.innerHTML = `<span class="chip ${e.st}">${e.st === 'ok' ? '✓ Verificada' : '○ Pendiente'}</span><span>${e.t}</span>`;
    b.onclick = () => { evI = i; evDraw(); };
    li.appendChild(b);
    l.appendChild(li);
  });
  const e = EV[evI];
  document.getElementById('evd').innerHTML =
    `<span class="chip ${e.st}">${e.st === 'ok' ? '✓ Verificada' : '○ Pendiente'}</span>` +
    `<h3>${e.t}</h3><div class="big">${e.n}</div><div class="bl">${e.nl}</div>` +
    `<p>${e.h}</p><button class="btn" onclick="jump('${e.tab}')">Ver en el laboratorio</button>`;
}
document.getElementById('evf').onclick = ev => {
  const f = ev.target.getAttribute && ev.target.getAttribute('data-f');
  if (!f) return;
  evF = f;
  [].forEach.call(ev.currentTarget.children, b => b.setAttribute('aria-pressed', b.getAttribute('data-f') === f));
  evI = EV.findIndex(x => f === 'all' || x.st === f);
  if (evI < 0) evI = 0;
  evDraw();
};

// Roadmap TRL (M8, hidratado desde trl.json)
(function renderTRL() {
  const bar = document.getElementById('trl_bar');
  const nextTrl = TRL.hitos[0] ? TRL.hitos[0].trl : TRL.actual + 1;
  let barHtml = '';
  for (let i = 1; i <= 9; i++) {
    const cls = i < TRL.actual ? 'done' : (i === TRL.actual ? 'now' : (i === nextTrl ? 'next' : ''));
    barHtml += `<div class="${cls}">${i}</div>`;
  }
  bar.innerHTML = barHtml;

  const cards = document.getElementById('trl_cards');
  let cardsHtml = `<div class="pc"><h3>Hoy · TRL ${TRL.actual}</h3><p>${TRL.nota}</p><span class="tag on">Verificado</span></div>`;
  TRL.hitos.forEach(h => {
    cardsHtml += `<div class="pc"><h3>Meta · TRL ${h.trl} (${h.fecha})</h3><p>${h.entregable}</p><p class="tip"><b>Criterio:</b> ${h.criterio}</p><span class="tag">Riesgo: ${h.riesgo}</span></div>`;
  });
  cards.innerHTML = cardsHtml;

  const evUl = document.getElementById('trl_evidencia');
  evUl.innerHTML = Object.entries(TRL.evidencia)
    .map(([lvl, path]) => `<li><b>TRL ${lvl}:</b> <code>${path}</code></li>`)
    .join('');
})();

// Tabs del laboratorio
function openTab(id, btn) {
  document.querySelectorAll('section.tab').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  if (btn) btn.classList.add('active');
}
function zoomImg(src) {
  document.getElementById('modal_img').src = src;
  document.getElementById('modal').classList.add('open');
}

// Simulador (Tab 1)
const int8Mdls = DATA.esp32.filter(r => r.precision === 'int8');
const selMdl = document.getElementById('sel_mdl');
int8Mdls.forEach((m, i) => {
  const opt = document.createElement('option');
  opt.value = i;
  opt.textContent = `${m.model} (MAE ${m.mae}, ${m.e_inf_uJ} µJ)`;
  if (m.model === 'DLinear') opt.selected = true;
  selMdl.appendChild(opt);
});

function setSim(rh, pm, thVal, btn) {
  document.getElementById('sl_rh').value = rh;
  document.getElementById('sl_pm').value = pm;
  document.getElementById('sl_th').value = thVal;
  updateSim();
  document.querySelectorAll('.sc button').forEach(b => b.setAttribute('aria-pressed', b === btn));
}

function updateSim() {
  const rh = +document.getElementById('sl_rh').value;
  const pm = +document.getElementById('sl_pm').value;
  const thVal = +document.getElementById('sl_th').value;
  const mdl = int8Mdls[+selMdl.value];
  document.getElementById('lbl_rh').textContent = rh + ' %';
  document.getElementById('lbl_pm').textContent = pm + ' µg/m³';
  document.getElementById('lbl_th').textContent = thVal + ' µg/m³';

  const g = gFactor(rh);
  const y = g * pm;
  document.getElementById('out_g').textContent = g.toFixed(2) + '×';
  document.getElementById('out_y').textContent = y.toFixed(1) + ' µg/m³';
  document.getElementById('out_einf').textContent = mdl.e_inf_uJ.toFixed(2) + ' µJ';
  document.getElementById('out_rat').textContent = Math.round(mdl.ratio).toLocaleString('es-CO') + '×';

  const st = document.getElementById('out_estado');
  const ex = document.getElementById('out_explica');
  if (pm >= thVal) {
    st.className = 'pill bad'; st.textContent = 'Alerta real';
    ex.textContent = `Aire real (${pm} µg/m³) ≥ umbral (${thVal}): el nodo transmite la alerta por LoRaWAN.`;
  } else if (y >= thVal) {
    st.className = 'pill warn'; st.textContent = 'Falsa alarma evitada';
    ex.textContent = `Sensor óptico marca ${y.toFixed(1)} µg/m³ por humedad (${rh} %), pero aire real es ${pm} µg/m³. Brisa (${mdl.model} int8) evita el envío.`;
  } else {
    st.className = 'pill ok'; st.textContent = 'Todo tranquilo';
    ex.textContent = `Ni aire real ni lectura óptica (${y.toFixed(1)} µg/m³) cruzan ${thVal} µg/m³.`;
  }

  const ux = v => 96 + Math.min(v, 120) / 120 * 300;
  document.getElementById('sim_story').innerHTML =
    `<svg class="simbars" viewBox="0 0 420 90"><text x="0" y="28">Aire real</text><rect x="96" y="14" width="${ux(pm) - 96}" height="18" rx="5" fill="#2563eb"/><text x="0" y="62">Sensor</text><rect x="96" y="48" width="${ux(y) - 96}" height="18" rx="5" fill="#f59e0b"/><line x1="${ux(thVal)}" x2="${ux(thVal)}" y1="6" y2="74" stroke="currentColor" stroke-width="2" stroke-dasharray="4 3"/><text class="mu" x="${ux(thVal)}" y="86" text-anchor="middle">umbral ${thVal}</text></svg>`;
}

// M5: Selector y comparador de versiones
(function initM5() {
  const ids = Object.keys(SIM.versiones);
  const selA = document.getElementById('sel_va');
  const selB = document.getElementById('sel_vb');
  ids.forEach(id => {
    const v = SIM.versiones[id];
    const lbl = `${id} (${v.semver})`;
    selA.add(new Option(lbl, id));
    selB.add(new Option(lbl, id));
  });
  selA.value = 'brisa-v0';
  selB.value = 'brisa-v1';
})();

function quickM5(a, b) {
  document.getElementById('sel_va').value = a;
  document.getElementById('sel_vb').value = b;
  renderM5();
}

function renderM5() {
  const idA = document.getElementById('sel_va').value;
  const idB = document.getElementById('sel_vb').value;
  const vA = SIM.versiones[idA];
  const vB = SIM.versiones[idB];

  const maxDiffV = Math.max(...vA.series.V_bat.map((x, i) => Math.abs(x - vB.series.V_bat[i])));
  const maxDiffAl = Math.max(...vA.series.alerta.map((x, i) => Math.abs(x - vB.series.alerta[i])));
  const maxDiffY = Math.max(...vA.series.y_opt.map((x, i) => Math.abs(x - vB.series.y_opt[i])));
  const maxAll = Math.max(maxDiffV, maxDiffAl, maxDiffY);

  document.getElementById('m5_kpis').innerHTML = `
    <div class="kpi"><small>max|A − B| (V<sub>bat</sub> / total)</small><strong>${maxAll.toExponential(2)}</strong></div>
    <div class="kpi"><small>Horas alerta (${idA} vs ${idB})</small><strong>${vA.resumen.horas_alerta} h vs ${vB.resumen.horas_alerta} h</strong></div>
    <div class="kpi"><small>Voltaje mínimo (${idA} vs ${idB})</small><strong>${vA.resumen.v_min.toFixed(3)} V vs ${vB.resumen.v_min.toFixed(3)} V</strong></div>
  `;

  const svg = document.getElementById('svg_m5');
  const W = 900, H = 280, padL = 52, padR = 20, padT = 26, padB = 34;
  const t = vA.series.t_h;
  const x = ti => padL + (ti / 168) * (W - padL - padR);
  const yV = v => H - padB - ((v - 3.2) / (4.25 - 3.2)) * (H - padT - padB);
  const pA = t.map((ti, i) => (i ? 'L' : 'M') + x(ti).toFixed(1) + ',' + yV(vA.series.V_bat[i]).toFixed(1)).join(' ');
  const pB = t.map((ti, i) => (i ? 'L' : 'M') + x(ti).toFixed(1) + ',' + yV(vB.series.V_bat[i]).toFixed(1)).join(' ');
  svg.innerHTML = `
    <path d="${pA}" fill="none" stroke="#2A7DB8" stroke-width="2.4"/>
    <path d="${pB}" fill="none" stroke="#C2566B" stroke-width="2.0" stroke-dasharray="6,4"/>
    <text x="${padL + 6}" y="18" font-size="12" fill="#2A7DB8" font-weight="700">― V_bat ${idA}</text>
    <text x="${padL + 190}" y="18" font-size="12" fill="#C2566B" font-weight="700">-- V_bat ${idB}</text>
    <text x="${W / 2}" y="${H - 8}" font-size="11" fill="#475569" text-anchor="middle">Horas de la semana real UNIMAG (0–168 h)</text>
  `;

  const cardMeta = (v, label) => `
    <div class="kpi">
      <h3>${label}: ${v.id} (${v.semver})</h3>
      <p class="tip"><b>Cambios:</b> ${v.cambios}</p>
      <p class="tip"><b>Fuente:</b> ${v.fuente}</p>
      <details class="how"><summary>Ver ecuaciones</summary><p><code>${v.ecuaciones}</code></p></details>
    </div>`;
  document.getElementById('m5_meta').innerHTML = cardMeta(vA, 'Versión A') + cardMeta(vB, 'Versión B');
}

// M6: Contraste con literatura
(function renderM6() {
  const tb = document.querySelector('#tbl_m6 tbody');
  tb.innerHTML = Object.values(SIM.versiones).map(v => `
    <tr>
      <td><code>${v.id}</code></td>
      <td>${v.semver}</td>
      <td>${v.fuente}</td>
      <td>${v.resumen.horas_alerta}</td>
      <td>${v.resumen.v_min.toFixed(4)}</td>
      <td>${v.cambios}</td>
    </tr>`).join('');
})();

// M7: Métricas de desempeño
function fmtVal(val, suffix = '') {
  if (val === null || val === undefined) return '<span class="por-calcular">por calcular</span>';
  return `${val}${suffix}`;
}

function renderM7() {
  const tbVer = document.querySelector('#tbl_m7_ver tbody');
  tbVer.innerHTML = Object.entries(MET.versiones).map(([vid, m]) => `
    <tr>
      <td><code>${vid}</code></td>
      <td>${fmtVal(m.error.valor)}</td>
      <td>${fmtVal(m.error.mae_vbat_vs_simulink, ' V')}</td>
      <td>${fmtVal(m.tiempo.t50_ms)} / ${fmtVal(m.tiempo.t95_ms)}</td>
      <td>${fmtVal(m.robustez.R)} (${m.robustez.N})</td>
      <td>${m.robustez.ida_vuelta_simetrico ? '✓ Simétrico' : '✗ Asimétrico'}</td>
    </tr>`).join('');

  const tbF = document.querySelector('#tbl_m7_fuentes tbody');
  if (tbF && MET.datos_fuente) {
    tbF.innerHTML = MET.datos_fuente.estaciones.map(e => `
      <tr>
        <td><b>${e.estacion}</b><br><code style="font-size:.78em">${e.archivo}</code></td>
        <td>${e.fuente}</td>
        <td>${e.periodo}</td>
        <td>${e.horas_brutas}</td>
        <td><b>${e.horas_validas}</b> (${e.horas_2024} / ${e.horas_2025})</td>
        <td>${e.meses_activos} (${e.meses_activos_2025})</td>
      </tr>`).join('');
  }
  const tbV = document.querySelector('#tbl_m7_vars tbody');
  if (tbV && MET.datos_fuente) {
    tbV.innerHTML = MET.datos_fuente.variables.map(v => `
      <tr><td><code>${v.codigo}</code></td><td>${v.nombre}</td><td>${v.unidad}</td><td>${v.uso}</td></tr>`).join('');
  }
  const notaEl = document.getElementById('m7_nota_met');
  if (notaEl && MET.nota_metodologica_falsas_alertas) {
    notaEl.textContent = MET.nota_metodologica_falsas_alertas;
  }

  const st = document.getElementById('sel_st_m7').value;
  const rows = MET.utilidad_umbrales[st];
  document.querySelector('#tbl_m7_util tbody').innerHTML = rows.map(r => `
    <tr>
      <td><b>${r.theta_ug_m3}</b></td>
      <td>${r.n_horas}</td>
      <td>${r.episodios_reales_ge35}</td>
      <td>${r.falsas_alertas_v0}</td>
      <td>${r.falsas_alertas_v1}</td>
      <td><b>${r.falsas_alertas_evitadas}</b> (${r.reduccion_pct} %)</td>
      <td>${r.episodios_reales_conservados_v1}/${r.episodios_reales_ge35} (${r.recall_real_pct} %)</td>
    </tr>`).join('');

  if (MET.utilidad_mensual && MET.utilidad_mensual[st]) {
    const m = MET.utilidad_mensual[st];
    const sEl = document.getElementById('m7_mensual_sum');
    if (sEl) {
      sEl.innerHTML = `Total: <b>${m.evitadas_total}</b> evitadas (${m.evitadas_por_mes_activo_total}/mes activo · ${m.evitadas_por_mes_720h_total}/720 h). <b>Corte 2025 (${m.n_horas_2025} h):</b> ${m.falsas_v0_2025} → ${m.falsas_v1_2025} (<b>${m.evitadas_2025} evitadas</b>, ${m.evitadas_por_mes_activo_2025}/mes activo).`;
    }
    const tbM = document.querySelector('#tbl_m7_mensual tbody');
    if (tbM) {
      tbM.innerHTML = m.mensual.map(r => `
        <tr>
          <td><b>${r.mes}</b></td><td>${r.n_horas}</td><td>${r.episodios_reales_ge35}</td>
          <td>${r.falsas_v0}</td><td>${r.falsas_v1}</td><td><b>${r.evitadas}</b></td>
          <td>${r.reales_conservados}/${r.episodios_reales_ge35}</td>
        </tr>`).join('');
    }
  }

  document.getElementById('m7_pend').innerHTML = Object.entries(MET.pendientes_trl5).map(([k, v]) => `
    <div class="kpi"><small>${k}</small><strong>${fmtVal(v)}</strong></div>`).join('');
}

// Datos SISAIRE (Tab 5)
function drawWinChart() {
  const svg = document.getElementById('svg_win');
  const rows = DATA.ventana;
  const W = 900, H = 280, padL = 48, padR = 20, padT = 18, padB = 30, maxY = 85;
  const x = t => padL + (t / 168) * (W - padL - padR);
  const y = v => H - padB - (Math.min(v, maxY) / maxY) * (H - padT - padB);
  const pathReal = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(r.pm25_sisaire).toFixed(1)).join(' ');
  const pathOpt = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(r.pm25_optico).toFixed(1)).join(' ');
  const yTh = y(35).toFixed(1);

  let htmlSvg = `
    <line x1="${padL}" y1="${yTh}" x2="${W - padR}" y2="${yTh}" stroke="#64748b" stroke-dasharray="5,4"/>
    <text x="${W - padR - 110}" y="${yTh - 5}" font-size="11" fill="#475569">Umbral 35 µg/m³</text>
    <path d="${pathOpt}" fill="none" stroke="#d97706" stroke-width="1.8"/>
    <path d="${pathReal}" fill="none" stroke="#1d4ed8" stroke-width="2"/>
    <text x="${padL + 6}" y="20" font-size="12" fill="#1d4ed8" font-weight="700">― PM2.5 Real (SISAIRE UNIMAG)</text>
    <text x="${padL + 230}" y="20" font-size="12" fill="#d97706" font-weight="700">― Lectura Óptica con Humedad</text>
    <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#94a3b8"/>
    <text x="${W / 2}" y="${H - 6}" font-size="11" fill="#475569" text-anchor="middle">Horas de la semana (0 a 168 h)</text>
  `;
  rows.forEach((r, idx) => {
    if (idx % 2 === 0) {
      htmlSvg += `<circle cx="${x(r.t_h).toFixed(1)}" cy="${y(r.pm25_optico).toFixed(1)}" r="5" fill="transparent" data-idx="${idx}" onmouseover="hoverWin(this)"/>`;
    }
  });
  svg.innerHTML = htmlSvg;

  const o = rows.filter(x => x.pm25_optico >= 35).length;
  const t = rows.filter(x => x.pm25_sisaire >= 35).length;
  const mx = Math.max(...rows.map(x => x.pm25_sisaire));
  document.getElementById('win_insight').innerHTML =
    `<b>Semana húmeda UNIMAG:</b> el aire real nunca superó ${mx} µg/m³ (${t} h ≥ 35), mientras la lectura óptica lo superó ${o} h.`;
}

function hoverWin(el) {
  const r = DATA.ventana[+el.dataset.idx];
  document.getElementById('win_hover').textContent =
    `Hora ${r.t_h} h | PM2.5 real: ${r.pm25_sisaire} µg/m³ | Óptico: ${r.pm25_optico} µg/m³ | RH: ${r.rh_pct} % | Batería: ${r.v_bat} V`;
}

document.querySelector('#tbl_met tbody').innerHTML = DATA.metricas.map(m =>
  `<tr><td>${m.modelo}</td><td>${m.split}</td><td>${m.mae}</td><td>${m.rmse}</td><td>${m.r2}</td></tr>`
).join('');

// Galería MATLAB/Simulink
document.getElementById('gal').innerHTML = B.figs.map(([src, cap]) =>
  `<div class="fig" onclick="zoomImg('${src}')"><img src="${src}" alt="${cap}"><p>${cap}</p></div>`
).join('');

// ESP32-S3
function renderEsp32() {
  const p = document.getElementById('sel_prec').value;
  const rows = DATA.esp32.filter(r => r.precision === p);
  document.querySelector('#tbl_esp tbody').innerHTML = rows.map(r => `
    <tr>
      <td><b>${r.model}</b></td>
      <td>${r.mae}</td>
      <td>${r.lat_us}</td>
      <td>${r.e_inf_uJ}</td>
      <td>${Math.round(r.ratio).toLocaleString('es-CO')}×</td>
    </tr>`).join('');
  const a = rows.reduce((m, x) => x.mae < m.mae ? x : m);
  const b = rows.reduce((m, x) => x.e_inf_uJ < m.e_inf_uJ ? x : m);
  document.getElementById('esp_insight').innerHTML =
    `<b>En ${p}:</b> menor error es ${a.model} (${a.mae} µg/m³) y menor energía es ${b.model} (${b.e_inf_uJ} µJ).`;
}

// Referencias APA 7
document.getElementById('ul_refs').innerHTML = B.refs.map(r =>
  `<li>${r.apa} ${r.doi ? `<a href="${r.doi}" target="_blank" rel="noopener">${r.doi}</a>` : ''}</li>`
).join('');

if (B.grafo_png) {
  document.getElementById('dash_pngbox').innerHTML =
    `<img src="${B.grafo_png}" alt="Grafo de conocimiento HD" style="max-width:100%;border-radius:10px;border:1px solid var(--line)">`;
}

// Grafo HEB interactivo
function initHEB(prefix, GRAPH) {
  const svg = document.getElementById(prefix + '_svg');
  const catsEl = document.getElementById(prefix + '_cats');
  const nodes = GRAPH.nodes, edges = GRAPH.edges;
  const N = nodes.length;
  const R_NODE = 335, R_ARC = 352, R_LBL = 364;
  const pos = {}, adj = {};
  nodes.forEach(n => { adj[n.id] = []; });
  edges.forEach(e => { adj[e.s].push(e.t); adj[e.t].push(e.s); });

  const catList = [...new Set(nodes.map(n => n.cat))];
  const gapRad = 0.045;
  const step = (2 * Math.PI - gapRad * catList.length) / Math.max(N, 1);
  let ang = -Math.PI / 2;
  const catArcs = [];
  catList.forEach(c => {
    const grp = nodes.filter(n => n.cat === c);
    const aStart = ang;
    grp.forEach(n => {
      pos[n.id] = { x: R_NODE * Math.cos(ang), y: R_NODE * Math.sin(ang), ang, node: n };
      ang += step;
    });
    catArcs.push({ cat: c, color: grp[0].color, a0: aStart, a1: ang - step });
    ang += gapRad;
  });

  let activeCat = 'ALL', lockedId = null, tx = 0, ty = 0, scale = 1;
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
  catArcs.forEach(ca => mkCatBtn(ca.cat.replace(/^\d+_/, ''), ca.cat, ca.color));

  const NS = 'http://www.w3.org/2000/svg';
  const gRoot = document.createElementNS(NS, 'g');
  svg.appendChild(gRoot);

  const edgeEls = [];
  edges.forEach(e => {
    const p1 = pos[e.s], p2 = pos[e.t];
    if (!p1 || !p2) return;
    const beta = 0.78;
    const d = `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${(p1.x * (1 - beta)).toFixed(1)} ${(p1.y * (1 - beta)).toFixed(1)}, ${(p2.x * (1 - beta)).toFixed(1)} ${(p2.y * (1 - beta)).toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', d);
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', e.same ? p1.node.color : '#94a3b8');
    path.setAttribute('stroke-width', e.same ? '1.3' : '0.9');
    path.setAttribute('opacity', e.same ? '0.42' : '0.26');
    gRoot.appendChild(path);
    edgeEls.push({ el: path, s: e.s, t: e.t, same: e.same, c: p1.node.color });
  });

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
    lbl.setAttribute('fill', 'currentColor');
    lbl.setAttribute('dominant-baseline', 'middle');
    lbl.setAttribute('text-anchor', flip ? 'end' : 'start');
    lbl.setAttribute('transform', `rotate(${(flip ? deg + 180 : deg).toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)})`);
    lbl.textContent = n.id.length > 34 ? n.id.slice(0, 32) + '…' : n.id;
    g.appendChild(lbl);

    g.addEventListener('click', ev => {
      ev.stopPropagation();
      lockedId = (lockedId === n.id) ? null : n.id;
      if (lockedId) highlightNode(lockedId); else applyVisualState();
    });
    gRoot.appendChild(g);
    nodeEls[n.id] = { circ, lbl, node: n };
  });

  function showInfo(n) {
    document.getElementById(prefix + '_title').textContent = n.title;
    document.getElementById(prefix + '_cat').textContent = `${n.cat.replace(/^\d+_/, '')} · ${n.deg} conexiones`;
    document.getElementById(prefix + '_sum').textContent = n.summary;
    document.getElementById(prefix + '_doi').innerHTML = n.doi ? `<a href="${n.doi}" target="_blank" rel="noopener">Abrir DOI ↗</a>` : '';
    const neighEl = document.getElementById(prefix + '_neigh');
    neighEl.innerHTML = '';
    (adj[n.id] || []).forEach(nid => {
      const chip = document.createElement('button');
      chip.className = 'heb-chip';
      chip.textContent = nid.length > 28 ? nid.slice(0, 26) + '…' : nid;
      chip.onclick = ev => { ev.stopPropagation(); lockedId = nid; highlightNode(nid); };
      neighEl.appendChild(chip);
    });
  }

  function highlightNode(id) {
    showInfo(pos[id].node);
    const nb = new Set(adj[id] || []); nb.add(id);
    edgeEls.forEach(e => {
      const hit = (e.s === id || e.t === id);
      e.el.setAttribute('opacity', hit ? '0.92' : '0.04');
      e.el.setAttribute('stroke-width', hit ? '2.4' : '0.7');
    });
    Object.values(nodeEls).forEach(({ circ, lbl, node }) => {
      const keep = nb.has(node.id);
      circ.setAttribute('opacity', keep ? '1' : '0.18');
      lbl.setAttribute('opacity', keep ? '1' : '0.16');
    });
  }

  function applyVisualState() {
    const q = (document.getElementById(prefix + '_q').value || '').trim().toLowerCase();
    const visible = new Set();
    nodes.forEach(n => {
      if ((activeCat === 'ALL' || n.cat === activeCat) && (!q || n.id.toLowerCase().includes(q) || n.title.toLowerCase().includes(q))) {
        visible.add(n.id);
      }
    });
    document.getElementById(prefix + '_stats').textContent = `${visible.size} de ${N} notas visibles · ${edges.length} conexiones`;
    edgeEls.forEach(e => e.el.setAttribute('opacity', (visible.has(e.s) && visible.has(e.t)) ? '0.35' : '0.03'));
    Object.values(nodeEls).forEach(({ circ, lbl, node }) => {
      const ok = visible.has(node.id);
      circ.setAttribute('opacity', ok ? '1' : '0.14');
      lbl.setAttribute('opacity', ok ? '1' : '0.14');
    });
  }

  function updateTransform() {
    gRoot.setAttribute('transform', `translate(${tx.toFixed(1)}, ${ty.toFixed(1)}) scale(${scale.toFixed(3)})`);
  }
  window['hebZoom_' + prefix] = f => { scale = Math.min(Math.max(scale * f, 0.5), 4.5); updateTransform(); };
  window['hebReset_' + prefix] = () => { tx = 0; ty = 0; scale = 1; lockedId = null; updateTransform(); applyVisualState(); };
  window['hebFilter_' + prefix] = () => { lockedId = null; applyVisualState(); };
  applyVisualState();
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

// ==============================================================================
// TAB 0: EN VIVO · REPRODUCTOR, WHAT-IF Y PIPELINE CONTINUO SISAIRE
// ==============================================================================
let liveIdx = 0;
let liveTimer = null;

function renderLiveFrame(idx) {
  const rows = DATA.ventana;
  const i = Math.max(0, Math.min(idx, rows.length - 1));
  liveIdx = i;
  const r = rows[i];
  document.getElementById('sl_hour').value = i;
  document.getElementById('live_clock').textContent = `Hora ${r.t_h} / 168`;
  document.getElementById('live_sky').textContent = r.rglobal_wm2 > 40 ? '☀️' : (r.rh_pct >= 85 ? '🌫️' : '🌙');
  document.getElementById('live_sub').textContent = `RH ${r.rh_pct.toFixed(1)} % · Irradiancia ${r.rglobal_wm2.toFixed(0)} W/m²`;
  document.getElementById('live_pm').textContent = `${r.pm25_sisaire.toFixed(1)} µg/m³`;
  document.getElementById('live_opt').textContent = `${r.pm25_optico.toFixed(1)} µg/m³`;
  document.getElementById('live_vbat').textContent = `${r.v_bat.toFixed(2)} V`;

  const pct = Math.max(0, Math.min(100, ((r.v_bat - 3.0) / 1.2) * 100));
  const fill = document.getElementById('live_bat_fill');
  fill.style.width = `${pct.toFixed(0)}%`;
  fill.style.background = r.v_bat < 3.4 ? '#b91c1c' : (r.v_bat < 3.65 ? '#b45309' : 'var(--accent)');

  const vEl = document.getElementById('live_verdict');
  if (r.pm25_sisaire >= 35) {
    vEl.textContent = 'Alerta real · Transmitiendo LoRaWAN';
    vEl.style.color = 'var(--red)';
  } else if (r.pm25_optico >= 35) {
    vEl.textContent = 'Falsa alerta por niebla bloqueada por Brisa';
    vEl.style.color = 'var(--amber)';
  } else {
    vEl.textContent = 'Aire limpio · Radio en reposo';
    vEl.style.color = 'var(--accent)';
  }

  let saved = 0, sent = 0, vmin = 5.0;
  for (let k = 0; k <= i; k++) {
    const row = rows[k];
    if (row.pm25_sisaire >= 35) sent++;
    else if (row.pm25_optico >= 35) saved++;
    if (row.v_bat < vmin) vmin = row.v_bat;
  }
  document.getElementById('live_saved').textContent = `${saved} h`;
  document.getElementById('live_sent').textContent = `${sent} h`;
  document.getElementById('live_vmin').textContent = `${vmin.toFixed(2)} V`;
}

function togglePlay() {
  const btn = document.getElementById('btn_play');
  if (liveTimer) {
    clearInterval(liveTimer);
    liveTimer = null;
    btn.textContent = '▶ Reproducir';
    return;
  }
  btn.textContent = '⏸ Pausar';
  const stepMs = +document.getElementById('sel_speed').value;
  liveTimer = setInterval(() => {
    const next = (liveIdx + 1) % DATA.ventana.length;
    renderLiveFrame(next);
  }, stepMs);
}

function resetPlay() {
  if (liveTimer) togglePlay();
  renderLiveFrame(0);
}

function seekPlay(val) {
  renderLiveFrame(val);
}

function renderWhatIf() {
  const th = +document.getElementById('wf_th').value;
  const kappa = +document.getElementById('wf_ka').value / 100.0;
  document.getElementById('wf_th_lbl').textContent = `${th} µg/m³`;
  document.getElementById('wf_ka_lbl').textContent = kappa.toFixed(2);

  const rows = DATA.ventana;
  let falsasV0 = 0, perdidosV1 = 0, alertasReales = 0;
  const yOptNew = rows.map(r => {
    const aw = Math.min(Math.max(r.rh_pct / 100, 0), 0.97);
    const g = r.rh_pct < 85 ? (1 + 0.15 * aw) : (1 + (1 / 1.65) * kappa * aw / (1 - aw));
    const y = g * r.pm25_sisaire;
    if (y >= th && r.pm25_sisaire < th) falsasV0++;
    if (r.pm25_sisaire >= 35 && r.pm25_sisaire < th) perdidosV1++;
    if (r.pm25_sisaire >= th) alertasReales++;
    return y;
  });

  document.getElementById('wf_kpis').innerHTML = `
    <div class="kpi"><small>Falsas alertas sin filtro (v0)</small><strong>${falsasV0} h</strong></div>
    <div class="kpi"><small>Alertas reales confirmadas</small><strong>${alertasReales} h</strong></div>
    <div class="kpi"><small>Episodios ≥35 perdidos (Brisa v1)</small><strong>${perdidosV1} h</strong></div>
  `;

  const svg = document.getElementById('svg_whatif');
  const W = 900, H = 220, L = 44, R = 16, T = 16, Bpad = 26, maxY = 90;
  const x = t => L + (t / 168) * (W - L - R);
  const y = v => H - Bpad - (Math.min(v, maxY) / maxY) * (H - T - Bpad);
  const pOpt = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(yOptNew[i]).toFixed(1)).join(' ');
  const pReal = rows.map((r, i) => (i ? 'L' : 'M') + x(r.t_h).toFixed(1) + ',' + y(r.pm25_sisaire).toFixed(1)).join(' ');
  svg.innerHTML = `
    <line x1="${L}" y1="${y(th).toFixed(1)}" x2="${W - R}" y2="${y(th).toFixed(1)}" stroke="#b91c1c" stroke-dasharray="5,4" stroke-width="1.8"/>
    <path d="${pOpt}" fill="none" stroke="#d97706" stroke-width="1.8"/>
    <path d="${pReal}" fill="none" stroke="#2A7DB8" stroke-width="2.2"/>
    <text x="${L + 6}" y="18" font-size="11" fill="#2A7DB8" font-weight="700">― PM2.5 Real</text>
    <text x="${L + 110}" y="18" font-size="11" fill="#d97706" font-weight="700">― Óptico (κ=${kappa.toFixed(2)})</text>
    <text x="${W - R - 4}" y="${y(th) - 5}" font-size="11" fill="#b91c1c" text-anchor="end">Umbral θ=${th}</text>
  `;
}

function renderPipelinePanel(statusData, modelData) {
  const st = statusData || B.pipeline_status || {};
  const mc = modelData || B.modelo_continuo || {};
  const u = (st.estaciones && st.estaciones.UNIMAG) || {};
  const badge = document.getElementById('sync_badge');
  const online = st.estado_conexion === 'online_sisaire';
  badge.className = 'pill ' + (online ? 'ok' : 'warn');
  badge.innerHTML = `<span class="pulse-dot" style="background:${online ? '#16a34a' : '#b45309'}"></span>${online ? 'SISAIRE en línea' : 'Caché local'}`;
  document.getElementById('sync_msg').textContent =
    `Última sincronización: ${st.ultima_sincronizacion || '–'} · UNIMAG: ${u.total_horas || '–'} h (último dato: ${u.ultimo_timestamp || '–'}) · Modelo: ${mc.ultima_actualizacion || '–'}`;

  const mt = (mc.metricas && mc.metricas.UNIMAG_Test) || {};
  const mtay = (mc.metricas && mc.metricas.TAYRONA_0shot) || {};
  document.getElementById('cont_kpis').innerHTML = `
    <div class="kpi"><small>MAE UNIMAG Test (t+1h)</small><strong>${mt.mae !== undefined ? mt.mae.toFixed(3) + ' µg/m³' : '–'}</strong></div>
    <div class="kpi"><small>MAE TAYRONA 0-shot</small><strong>${mtay.mae !== undefined ? mtay.mae.toFixed(3) + ' µg/m³' : '–'}</strong></div>
    <div class="kpi"><small>Decisión Champion/Challenger</small><strong>${mc.decision_ultima || '–'}</strong></div>
  `;

  const rec = (u.recientes_48h || []).slice(-8).reverse();
  document.querySelector('#tbl_live_sisaire tbody').innerHTML = rec.map(r => `
    <tr>
      <td>${r.timestamp}</td>
      <td>${r.pm25 !== null ? r.pm25.toFixed(2) : '–'}</td>
      <td>${r.rh_pct !== null ? r.rh_pct.toFixed(1) : '–'}</td>
      <td>${r.temp_c !== null ? r.temp_c.toFixed(1) : '–'}</td>
    </tr>`).join('');

  const hist = (mc.historial || []).slice(-6).reverse();
  document.querySelector('#tbl_hist_train tbody').innerHTML = hist.map(h => `
    <tr>
      <td>${(h.fecha || '').slice(0, 19).replace('T', ' ')}</td>
      <td>${h.mae_test}</td>
      <td>${h.mae_tayrona}</td>
      <td>${h.r2_tayrona}</td>
      <td><span class="pill ${h.decision === 'promovido' ? 'ok' : 'warn'}">${h.decision}</span></td>
    </tr>`).join('');
}

async function syncSisaireLive() {
  const btn = document.getElementById('btn_sync');
  btn.disabled = true;
  btn.textContent = 'Sincronizando...';
  try {
    if (location.protocol.startsWith('http')) {
      const r = await fetch('/api/sync-sisaire', { method: 'POST' });
      if (r.ok) {
        const data = await r.json();
        B.pipeline_status = data;
        renderPipelinePanel(data, B.modelo_continuo);
        return;
      }
    }
    // Fallback directo en navegador a datos.gov.co (Socrata JSON)
    const url = 'https://www.datos.gov.co/resource/g4t8-zkc3.json?' + new URLSearchParams({
      '$select': 'nombre_est,msfl_code,med_concentracion_estandar,med_fecha_inicio',
      '$where': "codigo_municipio='47001' AND nombre_est='UNIMAG' AND msfl_code in('PM2.5','HAire2','TAire2')",
      '$order': 'med_fecha_inicio DESC',
      '$limit': '24'
    });
    const resp = await fetch(url);
    const rows = await resp.json();
    const byTs = {};
    rows.forEach(x => {
      const t = x.med_fecha_inicio;
      byTs[t] = byTs[t] || { timestamp: t, pm25: null, rh_pct: null, temp_c: null };
      if (x.msfl_code === 'PM2.5') byTs[t].pm25 = +x.med_concentracion_estandar;
      if (x.msfl_code === 'HAire2') byTs[t].rh_pct = +x.med_concentracion_estandar;
      if (x.msfl_code === 'TAire2') byTs[t].temp_c = +x.med_concentracion_estandar;
    });
    const rec = Object.values(byTs).sort((a, b) => a.timestamp.localeCompare(b.timestamp));
    B.pipeline_status.estado_conexion = 'online_sisaire';
    B.pipeline_status.ultima_sincronizacion = new Date().toISOString().slice(0, 19) + 'Z';
    B.pipeline_status.estaciones.UNIMAG.recientes_48h = rec;
    renderPipelinePanel(B.pipeline_status, B.modelo_continuo);
  } catch (e) {
    document.getElementById('sync_msg').textContent = 'Sin conexión a datos.gov.co; mostrando caché local.';
  } finally {
    btn.disabled = false;
    btn.textContent = '🔄 Sincronizar SISAIRE ahora';
  }
}

async function retrainLive() {
  const btn = document.getElementById('btn_retrain');
  if (!location.protocol.startsWith('http')) {
    document.getElementById('sync_msg').textContent =
      'Para auto-entrenar en Python inicia el servidor con: python3 scripts/alisio_cli.py serve --port 8000';
    return;
  }
  btn.disabled = true;
  btn.textContent = 'Entrenando...';
  try {
    const r = await fetch('/api/retrain', { method: 'POST' });
    const data = await r.json();
    if (data.ok) {
      B.modelo_continuo = data.modelo_continuo;
      renderPipelinePanel(B.pipeline_status, data.modelo_continuo);
    }
  } finally {
    btn.disabled = false;
    btn.textContent = '🧠 Auto-entrenar Ridge-ARX';
  }
}

// Inicialización completa
demo();
evDraw();
renderLiveFrame(0);
renderWhatIf();
renderPipelinePanel(B.pipeline_status, B.modelo_continuo);
updateSim();
renderM5();
renderM7();
drawWinChart();
renderEsp32();
initHEB('dash', B.grafo);
