"""Control adaptativo del periodo de envío LoRaWAN mediante FPIC (Angulo y Taborda, 2017)."""

from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

from p1_modelo.models.brisa_v1 import PARAMS_V1

BASE_DIR = Path(__file__).resolve().parents[1]
VENTANA_CSV = BASE_DIR / "data" / "reales" / "ventana_real_unimag_7d.csv"


def _load_daily_harvest_unimag(p: Dict[str, float]) -> Tuple[float, List[float]]:
    """Calcula la cosecha solar diaria (Ah/día) sobre la ventana real de UNIMAG."""
    with VENTANA_CSV.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    t_h = np.array([float(r["t_h"]) for r in rows], dtype=float)
    g_wm2 = np.maximum(np.array([float(r["rglobal_wm2"]) for r in rows], dtype=float), 0.0)
    i_harv = float(p["I_max"]) * g_wm2 / (g_wm2 + float(p["G_half"]))

    daily_ah: List[float] = []
    for d in range(7):
        mask = (t_h >= d * 24.0) & (t_h <= (d + 1) * 24.0)
        if np.sum(mask) >= 2:
            ah = float(np.trapezoid(i_harv[mask], t_h[mask]))
            daily_ah.append(ah)
    mean_ah = float(np.mean(daily_ah)) if daily_ah else 1.85
    return mean_ah, daily_ah


def build_fpic_config() -> Dict[str, float]:
    """Deriva la configuración física nominal del mapa diario de carga a partir de PARAMS_V1."""
    p = {k: float(v[0]) for k, v in PARAMS_V1.items()}
    q_harv_unimag_mean, _ = _load_daily_harvest_unimag(p)

    # Escenario de estrés solar / nubosidad costera (30 % de la cosecha media despejada)
    eta_sol = 0.30
    q_harv_nom = eta_sol * q_harv_unimag_mean
    q_base_day = 24.0 * p["I_base"]
    q_sleep_day = 24.0 * p["I_sleep"]
    gamma = 0.002  # autodescarga diaria (fracción/día)

    # Ventana activa por ciclo de telemetría (despertar + estabilización óptica + envío LoRaWAN)
    t_act_min = 5.0
    q_tx_pkt = p["I_tx"] * (t_act_min / 60.0)

    q_max = p["Q_max"]
    soc_star = 0.65
    q_star = soc_star * q_max
    q_budget = q_harv_nom - q_base_day - gamma * q_star
    if q_budget <= 0.0:
        raise ValueError("Balance energético diario negativo en el punto de operación.")

    t_star_min = 1440.0 * q_tx_pkt / q_budget
    t_min_min = 10.0
    t_max_min = 120.0

    # Ganancia proporcional agresiva (lambda_open = -1.60) para mostrar inestabilidad flip sin FPIC
    lambda_open = -1.60
    slope_t = (1440.0 * q_tx_pkt) / (t_star_min ** 2)
    k_t = ((1.0 - gamma) - lambda_open) / slope_t

    n_default = 3.0
    n_crit_ficha = abs(lambda_open) - 1.0
    n_crit_exact = (abs(lambda_open) - 1.0) / (2.0 - gamma)

    return {
        "Q_max": q_max,
        "c_kibam": p["c_kibam"],
        "k_kibam": p["k_kibam"],
        "V_min": p["V_min"],
        "V_max": p["V_max"],
        "V_low": p["V_low"],
        "V_high": p["V_high"],
        "I_base": p["I_base"],
        "I_tx": p["I_tx"],
        "I_sleep": p["I_sleep"],
        "eta_sol": eta_sol,
        "Q_harv_unimag_mean": q_harv_unimag_mean,
        "Q_harv_nom": q_harv_nom,
        "Q_base_day": q_base_day,
        "Q_sleep_day": q_sleep_day,
        "gamma": gamma,
        "t_act_min": t_act_min,
        "Q_tx_pkt": q_tx_pkt,
        "soc_star": soc_star,
        "q_star": q_star,
        "T_star_min": t_star_min,
        "T_min_min": t_min_min,
        "T_max_min": t_max_min,
        "lambda_open": lambda_open,
        "K_T": k_t,
        "N_default": n_default,
        "N_crit_ficha": n_crit_ficha,
        "N_crit_exact": n_crit_exact,
    }


def t_hat_p(q: float, cfg: Dict[str, float], t_star_override: float | None = None) -> float:
    """Ley proporcional saturada sin FPIC: acorta T si sobra carga, alarga si falta."""
    t_star = cfg["T_star_min"] if t_star_override is None else float(t_star_override)
    raw = t_star - cfg["K_T"] * (float(q) - cfg["q_star"])
    return float(np.clip(raw, cfg["T_min_min"], cfg["T_max_min"]))


def t_fpic_law(
    q: float,
    cfg: Dict[str, float],
    n_fpic: float | None = None,
    t_star_override: float | None = None,
) -> float:
    """Ley FPIC: T(k) = (T_hat(q(k)) + N * T*) / (N + 1)."""
    n_val = cfg["N_default"] if n_fpic is None else float(n_fpic)
    t_star = cfg["T_star_min"] if t_star_override is None else float(t_star_override)
    th = t_hat_p(q, cfg, t_star_override=t_star)
    val = (th + n_val * t_star) / (n_val + 1.0)
    return float(np.clip(val, cfg["T_min_min"], cfg["T_max_min"]))


def poincare_charge_step(
    q: float,
    t_period_min: float,
    q_harv_day: float,
    cfg: Dict[str, float],
    bms_on: bool = True,
    q_tx_pkt_override: float | None = None,
) -> Tuple[float, float, bool, float]:
    """Un paso diario del mapa de Poincaré a medianoche q(k+1) = P(q(k), T(k))."""
    q_pkt = cfg["Q_tx_pkt"] if q_tx_pkt_override is None else float(q_tx_pkt_override)
    v_cur = cfg["V_min"] + (cfg["V_max"] - cfg["V_min"]) * np.clip(q / cfg["Q_max"], 0.0, 1.0)

    bms_next = bms_on
    if bms_on and v_cur <= cfg["V_low"]:
        bms_next = False
    elif (not bms_on) and v_cur >= cfg["V_high"]:
        bms_next = True

    if bms_next:
        q_tx_day = (1440.0 / max(t_period_min, 1e-6)) * q_pkt
        q_load = cfg["Q_base_day"] + q_tx_day
    else:
        q_tx_day = 0.0
        q_load = cfg["Q_sleep_day"]

    q_next = (1.0 - cfg["gamma"]) * float(q) + float(q_harv_day) - q_load
    q_next = float(np.clip(q_next, 0.0, cfg["Q_max"]))
    v_next = cfg["V_min"] + (cfg["V_max"] - cfg["V_min"]) * (q_next / cfg["Q_max"])
    return q_next, float(v_next), bms_next, float(q_tx_day)


def analytical_eigenvalue(n_fpic: float, cfg: Dict[str, float]) -> float:
    """Valor propio analítico del mapa 1D en el punto fijo q* bajo FPIC."""
    return (cfg["lambda_open"] + float(n_fpic) * (1.0 - cfg["gamma"])) / (float(n_fpic) + 1.0)


def numerical_eigenvalue(n_fpic: float, cfg: Dict[str, float], delta: float = 1e-6) -> float:
    """Derivada numérica central dP/dq en q* para verificación ×2."""
    q_star = cfg["q_star"]
    t_plus = t_fpic_law(q_star + delta, cfg, n_fpic=n_fpic)
    t_minus = t_fpic_law(q_star - delta, cfg, n_fpic=n_fpic)
    q_plus, _, _, _ = poincare_charge_step(q_star + delta, t_plus, cfg["Q_harv_nom"], cfg, bms_on=True)
    q_minus, _, _, _ = poincare_charge_step(q_star - delta, t_minus, cfg["Q_harv_nom"], cfg, bms_on=True)
    return float((q_plus - q_minus) / (2.0 * delta))


def kibam_2x2_jacobian_max_eig(n_fpic: float, cfg: Dict[str, float], dt: float = 0.1) -> float:
    """Verifica el modo dominante del mapa diario KiBaM 2×2 (q1, q2) integrado con RK4."""
    c_k = cfg["c_kibam"]
    k_k = cfg["k_kibam"]
    q_max = cfg["Q_max"]
    i_harv_const = cfg["Q_harv_nom"] / 24.0
    n_steps = int(round(24.0 / dt))
    h = 24.0 / n_steps

    def step_day(q1_0: float, q2_0: float) -> np.ndarray:
        t_per = t_fpic_law(q1_0 + q2_0, cfg, n_fpic=n_fpic)
        i_tx_avg = (cfg["Q_tx_pkt"] * (1440.0 / t_per)) / 24.0
        i_net = i_harv_const - (cfg["I_base"] + i_tx_avg) - cfg["gamma"] * (q1_0 + q2_0) / 24.0

        def rhs(st: np.ndarray) -> np.ndarray:
            q1, q2 = float(st[0]), float(st[1])
            dq1 = -(k_k / c_k) * q1 + (k_k / (1.0 - c_k)) * q2 + i_net
            dq2 = (k_k / c_k) * q1 - (k_k / (1.0 - c_k)) * q2
            return np.array([dq1, dq2], dtype=float)

        x = np.array([q1_0, q2_0], dtype=float)
        for _ in range(n_steps):
            k1 = rhs(x)
            k2 = rhs(x + 0.5 * h * k1)
            k3 = rhs(x + 0.5 * h * k2)
            k4 = rhs(x + h * k3)
            x = np.clip(x + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 0.0, q_max)
        return x

    q1_star = c_k * cfg["q_star"]
    q2_star = (1.0 - c_k) * cfg["q_star"]
    eps = 1e-5
    j_mat = np.zeros((2, 2), dtype=float)
    j_mat[:, 0] = (step_day(q1_star + eps, q2_star) - step_day(q1_star - eps, q2_star)) / (2.0 * eps)
    j_mat[:, 1] = (step_day(q1_star, q2_star + eps) - step_day(q1_star, q2_star - eps)) / (2.0 * eps)
    eigs = np.linalg.eigvals(j_mat)
    return float(np.max(np.abs(eigs)))


def simulate_strategy(
    strategy: str,
    cfg: Dict[str, float],
    days: int = 30,
    soc0: float = 0.50,
    n_fpic: float | None = None,
    solar_scale: float = 1.0,
    q_tx_scale: float = 1.0,
    t_star_scale: float = 1.0,
    cloud_drop_days: Tuple[int, int] = (10, 14),
    cloud_drop_factor: float = 0.80,
    ema_alpha: float = 0.25,
    meas_noise_v: float = 0.0,
    meas_delay_days: int = 0,
    seed: int = 2026,
) -> Dict[str, Any]:
    """Simula una estrategia durante `days` días sobre el mapa diario de Poincaré."""
    q = float(soc0) * cfg["Q_max"]
    bms_on = True
    hyst_fast = False
    t_star_eff = cfg["T_star_min"] * t_star_scale
    q_pkt_eff = cfg["Q_tx_pkt"] * q_tx_scale
    q_harv_est = cfg["Q_harv_nom"]
    rng = np.random.default_rng(seed)
    v_span = max(cfg["V_max"] - cfg["V_min"], 1e-6)

    q_hist: List[float] = []
    soc_hist: List[float] = []
    v_hist: List[float] = []
    t_hist: List[float] = []
    bms_hist: List[int] = []
    envios_tot = 0.0
    energia_tx_wh = 0.0
    cortes_bms = 0

    for k in range(days):
        soc = q / cfg["Q_max"]
        v_cur = cfg["V_min"] + v_span * soc
        q_hist.append(q)

        # Medición con posible retardo (días) y ruido de voltaje (±meas_noise_v)
        if meas_delay_days > 0 and k >= meas_delay_days:
            q_obs = q_hist[k - meas_delay_days]
        else:
            q_obs = q
        if meas_noise_v > 0.0:
            dq_noise = float(rng.normal(0.0, meas_noise_v)) / v_span * cfg["Q_max"]
            q_obs = float(np.clip(q_obs + dq_noise, 0.0, cfg["Q_max"]))
        soc_obs = q_obs / cfg["Q_max"]

        if strategy == "base_fijo_rapido":
            t_k = 15.0
        elif strategy == "clasico_p":
            t_k = t_hat_p(q_obs, cfg, t_star_override=t_star_eff)
        elif strategy == "clasico_histeresis":
            if (not hyst_fast) and soc_obs >= 0.68:
                hyst_fast = True
            elif hyst_fast and soc_obs <= 0.62:
                hyst_fast = False
            t_k = 20.0 if hyst_fast else 90.0
        elif strategy == "fpic":
            t_k = t_fpic_law(q_obs, cfg, n_fpic=n_fpic, t_star_override=t_star_eff)
        elif strategy == "fpic_adaptativo":
            q_bud = max(q_harv_est - cfg["Q_base_day"] - cfg["gamma"] * cfg["q_star"], 1e-3)
            t_star_k = float(np.clip(1440.0 * q_pkt_eff / q_bud, cfg["T_min_min"], cfg["T_max_min"])) * t_star_scale
            t_k = t_fpic_law(q_obs, cfg, n_fpic=n_fpic, t_star_override=t_star_k)
        else:
            raise ValueError(f"Estrategia desconocida: {strategy}")

        q_harv_k = cfg["Q_harv_nom"] * solar_scale
        if cloud_drop_days[0] <= k <= cloud_drop_days[1]:
            q_harv_k *= cloud_drop_factor

        soc_hist.append(round(soc * 100.0, 2))
        v_hist.append(round(v_cur, 4))
        t_hist.append(round(t_k, 2))
        bms_hist.append(1 if bms_on else 0)

        prev_bms = bms_on
        q_next, _, bms_next, q_tx_day = poincare_charge_step(
            q, t_k, q_harv_k, cfg, bms_on=bms_on, q_tx_pkt_override=q_pkt_eff
        )
        if prev_bms and (not bms_next):
            cortes_bms += 1
        if bms_next:
            envios_tot += 1440.0 / t_k
            energia_tx_wh += q_tx_day * v_cur
        q = q_next
        bms_on = bms_next
        q_harv_est = (1.0 - ema_alpha) * q_harv_est + ema_alpha * q_harv_k

    soc_arr = np.array(soc_hist, dtype=float)
    t_arr = np.array(t_hist, dtype=float)
    v_arr = np.array(v_hist, dtype=float)
    soc_star_pct = cfg["soc_star"] * 100.0

    # Días de recuperación tras el escalón de nubosidad (banda ±2 % en torno a SoC*)
    t_recup_dias = None
    start_rec = cloud_drop_days[1] + 1
    for k in range(start_rec, days):
        if np.all(np.abs(soc_arr[k:] - soc_star_pct) <= 2.0):
            t_recup_dias = int(k - cloud_drop_days[1])
            break

    dias_apagado_bms = int(sum(1 for b in bms_hist if b == 0))
    # Tasa empírica UNIMAG: 70 episodios reales >= 35 ug/m3 en 2 804 h (~0.599 episodios/día)
    episodios_perd_est = round(dias_apagado_bms * (70.0 / (2804.0 / 24.0)), 2)

    resumen = {
        "cortes_bms": int(cortes_bms),
        "dias_apagado_bms": dias_apagado_bms,
        "episodios_reales_perdidos_est": episodios_perd_est,
        "t_recup_dias": t_recup_dias,
        "v_min": round(float(np.min(v_arr)), 4),
        "soc_min_pct": round(float(np.min(soc_arr)), 2),
        "soc_final_pct": round(float(soc_arr[-1]), 2),
        "mae_soc_star_pct": round(float(np.mean(np.abs(soc_arr - soc_star_pct))), 2),
        "rmse_soc_star_pct": round(float(np.sqrt(np.mean((soc_arr - soc_star_pct) ** 2))), 2),
        "t_medio_min": round(float(np.mean(t_arr)), 2),
        "std_T_min": round(float(np.std(t_arr)), 2),
        "envios_totales": int(round(envios_tot)),
        "energia_tx_wh": round(float(energia_tx_wh), 4),
    }
    return {
        "soc_pct": soc_hist,
        "v_bat": v_hist,
        "T_min": t_hist,
        "bms_on": bms_hist,
        "resumen": resumen,
    }


def generate_control_artifacts(
    out_json: Path | None = None,
    out_fig: Path | None = None,
) -> Dict[str, Any]:
    """Genera control_fpic.json y la lámina C1_control_fpic_vs_base.png."""
    cfg = build_fpic_config()
    strategies = ("base_fijo_rapido", "clasico_p", "clasico_histeresis", "fpic", "fpic_adaptativo")
    labels = {
        "base_fijo_rapido": "Base fijo (15 min)",
        "clasico_p": "Clásico P (N = 0)",
        "clasico_histeresis": "Histéresis (20 / 90 min)",
        "fpic": f"FPIC (N = {cfg['N_default']:.0f})",
        "fpic_adaptativo": "FPIC adaptativo (T*(k) · S6)",
    }

    # Verificación ×2 del valor propio lambda(N)
    n_grid = [0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 10.0]
    verif_x2 = []
    for n_val in n_grid:
        lam_a = analytical_eigenvalue(n_val, cfg)
        lam_n = numerical_eigenvalue(n_val, cfg)
        verif_x2.append(
            {
                "N": n_val,
                "lambda_analitico": round(lam_a, 6),
                "lambda_numerico": round(lam_n, 6),
                "abs_lambda": round(abs(lam_a), 6),
                "diff": float(f"{abs(lam_a - lam_n):.2e}"),
                "estable": abs(lam_a) < 1.0,
            }
        )

    eig_2x2_default = kibam_2x2_jacobian_max_eig(cfg["N_default"], cfg, dt=0.1)
    eig_2x2_h2 = kibam_2x2_jacobian_max_eig(cfg["N_default"], cfg, dt=0.05)
    eig_2x2_diff = abs(eig_2x2_default - eig_2x2_h2)

    # Simulación nominal 30 días (SoC0 = 50%, días 10-14 -20% sol)
    series = {st: simulate_strategy(st, cfg) for st in strategies}

    # Robustez ante ruido de medición (±30 mV) y retardo (1 día)
    nr_cases = [
        ("ruido_30mV", 0.03, 0),
        ("retardo_1d", 0.0, 1),
        ("ruido_30mV_retardo_1d", 0.03, 1),
    ]
    robustez_nr: Dict[str, Any] = {}
    for st in ("fpic", "fpic_adaptativo"):
        det = []
        for cname, nv, dl in nr_cases:
            sim_nr = simulate_strategy(st, cfg, meas_noise_v=nv, meas_delay_days=dl, seed=2026)
            r = sim_nr["resumen"]
            det.append(
                {
                    "caso": cname,
                    "ruido_mv": int(round(nv * 1000)),
                    "retardo_dias": dl,
                    "cortes_bms": r["cortes_bms"],
                    "v_min": r["v_min"],
                    "mae_soc_star_pct": r["mae_soc_star_pct"],
                    "std_T_min": r["std_T_min"],
                    "ok": r["cortes_bms"] == 0 and r["v_min"] > cfg["V_low"],
                }
            )
        robustez_nr[st] = det

    # Robustez ±20 % en 7 casos
    cases = [
        ("nominal", 1.0, 1.0, 1.0),
        ("solar_-20", 0.8, 1.0, 1.0),
        ("solar_+20", 1.2, 1.0, 1.0),
        ("qtx_-20", 1.0, 0.8, 1.0),
        ("qtx_+20", 1.0, 1.2, 1.0),
        ("tstar_-20", 1.0, 1.0, 0.8),
        ("tstar_+20", 1.0, 1.0, 1.2),
    ]
    robustez: Dict[str, Any] = {}
    for st in strategies:
        rows_r = []
        ok_count = 0
        for cname, s_sc, q_sc, t_sc in cases:
            sim_c = simulate_strategy(
                st, cfg, solar_scale=s_sc, q_tx_scale=q_sc, t_star_scale=t_sc
            )
            r = sim_c["resumen"]
            ok = r["cortes_bms"] == 0 and r["v_min"] > cfg["V_low"]
            if ok:
                ok_count += 1
            rows_r.append(
                {
                    "caso": cname,
                    "cortes_bms": r["cortes_bms"],
                    "v_min": r["v_min"],
                    "mae_soc_star_pct": r["mae_soc_star_pct"],
                    "std_T_min": r["std_T_min"],
                    "ok": ok,
                }
            )
        robustez[st] = {
            "casos_ok": ok_count,
            "total": len(cases),
            "R": round(ok_count / len(cases), 4),
            "detalle": rows_r,
        }

    payload = {
        "generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "referencia": "Angulo y Taborda (2017) · Control por Inducción al Punto Fijo (FPIC) [editorial/DOI: verificar]",
        "ecuacion_lazo_cerrado": "q(k+1) = (1 - γ)·q(k) + Q_harv(k) - Q_base - (1440·Q_tx) / clip((T_hat(q(k)) + N·T*(k))/(N + 1), T_min, T_max)",
        "config": {k: round(v, 6) for k, v in cfg.items()},
        "horizonte_dias": 30,
        "perturbacion_dias": [10, 14],
        "perturbacion_factor": 0.80,
        "soc0_pct": 50.0,
        "etiquetas": labels,
        "verificacion_x2": {
            "lambda_default_analitico": round(analytical_eigenvalue(cfg["N_default"], cfg), 6),
            "lambda_default_numerico": round(numerical_eigenvalue(cfg["N_default"], cfg), 6),
            "max_diff_1d": max(r["diff"] for r in verif_x2),
            "kibam_2x2_max_eig_default": round(eig_2x2_default, 6),
            "kibam_2x2_max_eig_h2": round(eig_2x2_h2, 6),
            "kibam_2x2_diff_h_h2": float(f"{eig_2x2_diff:.2e}"),
            "barrido_N": verif_x2,
        },
        "series": series,
        "robustez_20pct": robustez,
        "robustez_ruido_retardo": robustez_nr,
    }

    if out_json is None:
        out_json = BASE_DIR / "p3_dashboard" / "data" / "control_fpic.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    if out_fig is None:
        out_fig = BASE_DIR / "p2_atlas" / "laminas" / "C1_control_fpic_vs_base.png"
    _plot_lamina_c1(payload, out_fig)
    return payload


def _plot_lamina_c1(payload: Dict[str, Any], out_fig: Path) -> None:
    """Genera la lámina Atlas C1_control_fpic_vs_base.png a 300 DPI."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = payload["config"]
    series = payload["series"]
    verif = payload["verificacion_x2"]["barrido_N"]
    rob = payload["robustez_20pct"]
    days = np.arange(1, payload["horizonte_dias"] + 1)

    colors = {
        "base_fijo_rapido": "#C85A3A",
        "clasico_p": "#C28B2C",
        "clasico_histeresis": "#64748B",
        "fpic": "#146C78",
        "fpic_adaptativo": "#166534",
    }
    labels = payload["etiquetas"]

    fig, axes = plt.subplots(2, 2, figsize=(12.0, 8.2), dpi=300)
    fig.patch.set_facecolor("#FAF8F4")

    # (A) SoC diario
    ax = axes[0, 0]
    ax.axvspan(11, 15, color="#94A3B8", alpha=0.18, label="Nubosidad −20 %")
    for st in ("base_fijo_rapido", "clasico_p", "clasico_histeresis", "fpic", "fpic_adaptativo"):
        ax.plot(
            days,
            series[st]["soc_pct"],
            label=labels[st],
            color=colors[st],
            ls="--" if st == "fpic_adaptativo" else "-",
            lw=2.0 if st in ("fpic", "fpic_adaptativo") else 1.5,
        )
    ax.axhline(25.0, color="#B91C1C", ls="--", lw=1.1, label="Corte BMS (3.30 V)")
    ax.axhline(cfg["soc_star"] * 100.0, color="#146C78", ls=":", lw=1.0, alpha=0.8)
    ax.set_title("A · Carga de batería a medianoche (SoC %)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Día")
    ax.set_ylabel("Estado de carga (%)")
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.5, loc="lower left", ncol=2)

    # (B) Periodo adaptativo T(k)
    ax = axes[0, 1]
    ax.axvspan(11, 15, color="#94A3B8", alpha=0.18)
    for st in ("base_fijo_rapido", "clasico_p", "clasico_histeresis", "fpic", "fpic_adaptativo"):
        ax.plot(
            days,
            series[st]["T_min"],
            label=labels[st],
            color=colors[st],
            ls="--" if st == "fpic_adaptativo" else "-",
            lw=2.0 if st in ("fpic", "fpic_adaptativo") else 1.4,
        )
    ax.axhline(cfg["T_star_min"], color="#146C78", ls=":", lw=1.2, label=f"T* = {cfg['T_star_min']:.1f} min")
    ax.set_title("B · Periodo de envío LoRaWAN T(k)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Día")
    ax.set_ylabel("Periodo T (min)")
    ax.set_ylim(0, 130)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.5, loc="upper right")

    # (C) Verificación ×2: |λ(N)| analítico vs numérico
    ax = axes[1, 0]
    ns = [r["N"] for r in verif]
    la = [r["abs_lambda"] for r in verif]
    ln = [abs(r["lambda_numerico"]) for r in verif]
    ax.plot(ns, la, color="#146C78", lw=2.0, label="Analítico |λ(N)|")
    ax.scatter(ns, ln, color="#C85A3A", s=36, zorder=4, label="Numérico (dif. finitas)")
    ax.axhline(1.0, color="#B91C1C", ls="--", lw=1.1, label="Límite estabilidad |λ|=1")
    ax.axvline(cfg["N_crit_ficha"], color="#64748B", ls=":", lw=1.1, label=f"N > {cfg['N_crit_ficha']:.2f}")
    ax.set_title("C · Verificación ×2 del valor propio |λ(N)|", fontsize=11, fontweight="bold")
    ax.set_xlabel("Parámetro de inducción N (FPIC)")
    ax.set_ylabel("|λ| en el punto fijo q*")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)

    # (D) Robustez ±20 % (7 casos): cortes BMS y dispersión de T
    ax = axes[1, 1]
    sts = ["base_fijo_rapido", "clasico_p", "clasico_histeresis", "fpic", "fpic_adaptativo"]
    x_pos = np.arange(len(sts))
    casos_ok = [rob[st]["casos_ok"] for st in sts]
    mae_nom = [series[st]["resumen"]["mae_soc_star_pct"] for st in sts]
    bars = ax.bar(x_pos, casos_ok, color=[colors[s] for s in sts], width=0.55)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(["Base\nfijo", "Clásico\nP (N=0)", "Histéresis\n20/90", f"FPIC\n(N={cfg['N_default']:.0f})", "FPIC-A\n(S6)"], fontsize=8.0)
    ax.set_ylim(0, 8.2)
    ax.set_ylabel("Casos sin corte BMS (de 7)")
    ax.set_title("D · Robustez ±20 % (7 escenarios)", fontsize=11, fontweight="bold")
    ax.grid(axis="y", alpha=0.25)
    for bar, ok_v, mae_v in zip(bars, casos_ok, mae_nom):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.18,
            f"{ok_v}/7\n(MAE {mae_v:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=7.5,
        )

    fig.suptitle(
        "Alisio (Brisa v1.2) · Control adaptativo FPIC vs. Caso base y control clásico",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out_fig.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_fig, dpi=300)
    plt.close(fig)
