"""Integrador RK4 y utilidades de verificación para el Paquete Técnico-científico M&S v1 (E16)."""

from __future__ import annotations

from typing import Any, Dict, Iterable, Optional
import numpy as np

from p1_modelo.registry import REGISTRY, ModelVersion


def extract_param_defaults(mv: ModelVersion) -> Dict[str, float]:
    """Extrae el diccionario nombre -> valor por defecto desde ModelVersion.params."""
    return {k: float(v[0]) for k, v in mv.params.items()}


def _clean_series(arr: Iterable[float], fallback: float = 0.0) -> np.ndarray:
    """Convierte a float64 y rellena NaN/inf mediante interpolación lineal."""
    a = np.asarray(list(arr), dtype=float)
    bad = ~np.isfinite(a)
    if np.all(bad):
        return np.full_like(a, fallback, dtype=float)
    if np.any(bad):
        idx = np.arange(len(a))
        a[bad] = np.interp(idx[bad], idx[~bad], a[~bad])
    return a


def analytical_equilibrium_pm25(c_out_const: float, p: Dict[str, float]) -> float:
    """Solución analítica exacta del equilibrio de Nazaroff: C* = (P * a / (a + kd)) * C_out."""
    a = float(p["a"])
    kd = float(p["kd"])
    P = float(p["P"])
    return (P * a / (a + kd)) * float(c_out_const)


def _compute_g_rh(rh_pct: float, p: Dict[str, float], mode: str = "piecewise") -> float:
    """Factor de crecimiento higroscópico g(RH) por tramos (v0/v1) o continuo (Petters 2007)."""
    aw = min(max(float(rh_pct) / 100.0, 0.0), 0.97)
    kappa = float(p.get("kappa", 0.38))
    rho_w = float(p.get("rho_w", 1.0))
    rho_p = float(p.get("rho_p", 1.65))
    if mode == "continuous_kappa":
        return 1.0 + (rho_w / rho_p) * kappa * aw / max(1.0 - aw, 1e-6)
    rh_sw = float(p.get("RH_sw", 85.0))
    alpha_l = float(p.get("alpha_l", 0.15))
    if rh_pct < rh_sw:
        return 1.0 + alpha_l * aw
    return 1.0 + (rho_w / rho_p) * kappa * aw / max(1.0 - aw, 1e-6)


def simulate_node(
    mv: ModelVersion,
    t_h: Iterable[float],
    c_out: Iterable[float],
    rh_pct: Iterable[float],
    g_wm2: Iterable[float],
    params: Optional[Dict[str, float]] = None,
    dt: float = 0.05,
) -> Dict[str, np.ndarray]:
    """
    Simula el sistema híbrido acoplado (Nazaroff + κ-Köhler + KiBaM + relés LoRaWAN/BMS)
    usando RK4 de paso fijo `dt` sobre la malla temporal `t_h`, muestreando en los instantes `t_h`.
    """
    t_arr = np.asarray(list(t_h), dtype=float)
    c_arr = _clean_series(c_out, fallback=10.0)
    rh_arr = _clean_series(rh_pct, fallback=75.0)
    g_arr = _clean_series(g_wm2, fallback=0.0)

    p = extract_param_defaults(mv)
    if params:
        p.update({k: float(v) for k, v in params.items()})

    n_out = len(t_arr)
    t0, t_end = float(t_arr[0]), float(t_arr[-1])
    n_steps = max(int(round((t_end - t0) / dt)), 1)
    dt_eff = (t_end - t0) / n_steps if t_end > t0 else dt

    # Estado inicial
    C = float(p.get("C0", c_arr[0]))
    q1 = float(p["c_kibam"] * p["SoC0"] * p["Q_max"])
    q2 = float((1.0 - p["c_kibam"]) * p["SoC0"] * p["Q_max"])

    alerta = 0.0
    bms_on = 1.0

    # Buffers de salida en la malla fina para luego interpolar/muestrear en t_arr
    t_fine = np.linspace(t0, t_end, n_steps + 1)
    c_fine = np.interp(t_fine, t_arr, c_arr)
    rh_fine = np.interp(t_fine, t_arr, rh_arr)
    g_fine = np.interp(t_fine, t_arr, g_arr)

    out_C = np.zeros(n_steps + 1, dtype=float)
    out_y = np.zeros(n_steps + 1, dtype=float)
    out_sig = np.zeros(n_steps + 1, dtype=float)
    out_g = np.zeros(n_steps + 1, dtype=float)
    out_q1 = np.zeros(n_steps + 1, dtype=float)
    out_q2 = np.zeros(n_steps + 1, dtype=float)
    out_V = np.zeros(n_steps + 1, dtype=float)
    out_soc = np.zeros(n_steps + 1, dtype=float)
    out_alerta = np.zeros(n_steps + 1, dtype=float)
    out_bms = np.zeros(n_steps + 1, dtype=float)
    out_iload = np.zeros(n_steps + 1, dtype=float)
    out_iharv = np.zeros(n_steps + 1, dtype=float)

    opt_mode = str(getattr(mv, "opt_mode", "piecewise"))
    control_mode = str(getattr(mv, "control_mode", "raw_y"))
    use_bms = bool(getattr(mv, "use_bms", True))
    use_lora_events = bool(getattr(mv, "use_lora_events", True))
    adaptive_period = bool(getattr(mv, "adaptive_period", False))
    last_day_idx = -1
    t_period_cur = float(p.get("T_star_min", 45.0))

    Qmax = float(p["Q_max"])
    Vmin = float(p["V_min"])
    Vmax = float(p["V_max"])
    theta_al = float(p["theta_al"])
    theta_off = theta_al - float(p["d_theta"])
    V_low = float(p["V_low"])
    V_high = float(p["V_high"])

    def eval_step_inputs(C_val: float, q1_val: float, q2_val: float, rh_val: float, g_val: float,
                         al_state: float, bms_state: float, t_per_min: float):
        g_rh = _compute_g_rh(rh_val, p, mode=opt_mode)
        y_opt = g_rh * max(C_val, 0.0)
        soc = min(max((q1_val + q2_val) / Qmax, 0.0), 1.0)
        V_bat = Vmin + (Vmax - Vmin) * soc

        # Actualizar relé BMS con histéresis
        if use_bms:
            if bms_state > 0.5 and V_bat <= V_low:
                bms_next = 0.0
            elif bms_state <= 0.5 and V_bat >= V_high:
                bms_next = 1.0
            else:
                bms_next = bms_state
        else:
            bms_next = 1.0

        # Señal de disparo para alerta LoRaWAN
        if control_mode == "corrected":
            sig = y_opt / max(g_rh, 1e-6)
        else:
            sig = y_opt

        if use_lora_events:
            if al_state <= 0.5 and sig >= theta_al:
                al_next = 1.0
            elif al_state > 0.5 and sig <= theta_off:
                al_next = 0.0
            else:
                al_next = al_state
        else:
            al_next = 0.0

        G_pos = max(g_val, 0.0)
        I_harv = float(p["I_max"]) * G_pos / (G_pos + float(p["G_half"]))
        if bms_next > 0.5:
            i_inf = (
                (float(p.get("E_inf_uJ", 0.0)) * 1e-6) / max(V_bat * 3600.0, 1e-6)
                if control_mode == "corrected"
                else 0.0
            )
            i_periodic = (
                float(p["I_tx"]) * (float(p.get("t_act_min", 5.0)) / max(t_per_min, 1e-6))
                if adaptive_period
                else 0.0
            )
            I_load = float(p["I_base"]) + i_inf + i_periodic + (float(p["I_tx"]) if al_next > 0.5 else 0.0)
        else:
            I_load = float(p["I_sleep"])

        return g_rh, y_opt, sig, soc, V_bat, al_next, bms_next, I_harv, I_load

    for i in range(n_steps + 1):
        if adaptive_period:
            day_idx = int(t_fine[i] // 24.0)
            if day_idx != last_day_idx:
                last_day_idx = day_idx
                q_tot_cur = q1 + q2
                q_star_cur = float(p.get("soc_star", 0.65)) * Qmax
                t_star_v = float(p.get("T_star_min", 45.0))
                k_t_v = float(p.get("K_T_fpic", 20.0))
                n_fpic_v = float(p.get("N_fpic", 3.0))
                t_min_v = float(p.get("T_min_min", 10.0))
                t_max_v = float(p.get("T_max_min", 120.0))
                t_hat_v = min(max(t_star_v - k_t_v * (q_tot_cur - q_star_cur), t_min_v), t_max_v)
                t_period_cur = min(max((t_hat_v + n_fpic_v * t_star_v) / (n_fpic_v + 1.0), t_min_v), t_max_v)

        g_rh, y_opt, sig, soc, V_bat, alerta, bms_on, I_harv, I_load = eval_step_inputs(
            C, q1, q2, rh_fine[i], g_fine[i], alerta, bms_on, t_period_cur
        )
        out_C[i] = C
        out_y[i] = y_opt
        out_sig[i] = sig
        out_g[i] = g_rh
        out_q1[i] = q1
        out_q2[i] = q2
        out_V[i] = V_bat
        out_soc[i] = soc
        out_alerta[i] = alerta
        out_bms[i] = bms_on
        out_iload[i] = I_load
        out_iharv[i] = I_harv

        if i == n_steps:
            break

        # Paso RK4 manteniendo entradas y estados discretos constantes en [t_i, t_{i+1}]
        p_step = dict(p)
        p_step["_C_out"] = float(c_fine[i])
        p_step["_I_harv"] = float(I_harv)
        p_step["_I_load"] = float(I_load)

        x = np.array([C, q1, q2], dtype=float)
        t_cur = float(t_fine[i])
        k1 = np.asarray(mv.rhs(t_cur, x, p_step), dtype=float)
        k2 = np.asarray(mv.rhs(t_cur + 0.5 * dt_eff, x + 0.5 * dt_eff * k1, p_step), dtype=float)
        k3 = np.asarray(mv.rhs(t_cur + 0.5 * dt_eff, x + 0.5 * dt_eff * k2, p_step), dtype=float)
        k4 = np.asarray(mv.rhs(t_cur + dt_eff, x + dt_eff * k3, p_step), dtype=float)
        x_next = x + (dt_eff / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        C = max(float(x_next[0]), 0.0)
        q1 = max(float(x_next[1]), 0.0)
        q2 = max(float(x_next[2]), 0.0)
        q_tot = q1 + q2
        if q_tot > Qmax and q_tot > 0.0:
            scale = Qmax / q_tot
            q1 *= scale
            q2 *= scale

    # Muestrear exactamente en t_arr
    if n_out == len(t_fine) and np.allclose(t_arr, t_fine, atol=1e-12):
        return {
            "t_h": t_arr,
            "C": out_C,
            "y_opt": out_y,
            "sig": out_sig,
            "g_rh": out_g,
            "q1": out_q1,
            "q2": out_q2,
            "V_bat": out_V,
            "soc": out_soc,
            "alerta": out_alerta,
            "bms_on": out_bms,
            "I_load": out_iload,
            "I_harv": out_iharv,
        }

    return {
        "t_h": t_arr,
        "C": np.interp(t_arr, t_fine, out_C),
        "y_opt": np.interp(t_arr, t_fine, out_y),
        "sig": np.interp(t_arr, t_fine, out_sig),
        "g_rh": np.interp(t_arr, t_fine, out_g),
        "q1": np.interp(t_arr, t_fine, out_q1),
        "q2": np.interp(t_arr, t_fine, out_q2),
        "V_bat": np.interp(t_arr, t_fine, out_V),
        "soc": np.interp(t_arr, t_fine, out_soc),
        "alerta": np.round(np.interp(t_arr, t_fine, out_alerta)),
        "bms_on": np.round(np.interp(t_arr, t_fine, out_bms)),
        "I_load": np.interp(t_arr, t_fine, out_iload),
        "I_harv": np.interp(t_arr, t_fine, out_iharv),
    }


def compare_versions(
    id_a: str,
    id_b: str,
    dataset: Dict[str, Any],
    params_a: Optional[Dict[str, float]] = None,
    params_b: Optional[Dict[str, float]] = None,
    dt: float = 0.05,
) -> Dict[str, Any]:
    """Corre dos versiones registradas en REGISTRY sobre `dataset` y mide sus diferencias máximas."""
    mv_a = REGISTRY[id_a]
    mv_b = REGISTRY[id_b]

    res_a = simulate_node(
        mv_a,
        dataset["t_h"],
        dataset["c_out"],
        dataset["rh_pct"],
        dataset["g_wm2"],
        params=params_a,
        dt=dt,
    )
    res_b = simulate_node(
        mv_b,
        dataset["t_h"],
        dataset["c_out"],
        dataset["rh_pct"],
        dataset["g_wm2"],
        params=params_b,
        dt=dt,
    )

    diffs = {}
    for key in ("C", "y_opt", "V_bat", "alerta"):
        diffs[key] = float(np.max(np.abs(res_a[key] - res_b[key])))

    return {
        "id_a": id_a,
        "id_b": id_b,
        "res_a": res_a,
        "res_b": res_b,
        "max_abs_diff": diffs,
        "overall_max_diff": float(max(diffs.values())),
    }
