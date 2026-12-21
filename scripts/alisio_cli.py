#!/usr/bin/env python3
"""
CLI de automatización para el producto «Alisio by VeltSystem» (MS26_E16).

Subcomandos:
  simulate  Ejecuta todas las versiones registradas en REGISTRY, calcula métricas
            reales (error, tiempo, robustez, utilidad) y escribe JSON en p3_dashboard/data/.
  build     Ensambla el tablero autocontenido offline p3_dashboard/Alisio_by_VeltSystem_E16.html
            desde design-system/, p3_dashboard/modules/, p3_dashboard/data/, p2_atlas/laminas/
            y boveda_MS_2026-II/.
  test      Ejecuta la suite automática de pruebas P3.1–P3.5 y build en tests/.
  package   Empaqueta el entregable listo para Padlet Bitácora MC-26 en dist/.
  serve     Levanta un servidor HTTP local en 127.0.0.1:8000 para inspección.
  all       Ejecuta simulate -> build -> test -> package.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import functools
import http.server
import io
import json
import math
import re
import socketserver
import subprocess
import sys
import time
import unittest
import zipfile
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

DATA_REAL_DIR = BASE_DIR / "data" / "reales"
P3_DIR = BASE_DIR / "p3_dashboard"
P3_DATA_DIR = P3_DIR / "data"
P3_MOD_DIR = P3_DIR / "modules"
P3_LIT_DIR = P3_DIR / "literatura"
DS_DIR = BASE_DIR / "design-system"
LAMINAS_DIR = BASE_DIR / "p2_atlas" / "laminas"
BOVEDA_DIR = BASE_DIR / "boveda_MS_2026-II"
DIST_DIR = BASE_DIR / "dist"
OUTPUT_HTML = P3_DIR / "Alisio_by_VeltSystem_E16.html"
VERSION_TAG = "v1.2.0"


def _read_csv_dicts(path: Path) -> List[Dict[str, str]]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _load_ventana_7d() -> Dict[str, Any]:
    rows = _read_csv_dicts(DATA_REAL_DIR / "ventana_real_unimag_7d.csv")
    return {
        "rows": [
            {
                "t_h": float(r["t_h"]),
                "pm25_sisaire": float(r["pm25_sisaire"]),
                "pm25_nodo": float(r["pm25_nodo"]),
                "pm25_optico": float(r["pm25_optico"]),
                "rh_pct": float(r["rh_pct"]),
                "rglobal_wm2": float(r["rglobal_wm2"]),
                "v_bat": float(r["v_bat"]),
                "soc": float(r["soc"]),
                "alerta_lora": int(float(r["alerta_lora"])),
            }
            for r in rows
        ],
        "t_h": [float(r["t_h"]) for r in rows],
        "c_out": [float(r["pm25_sisaire"]) for r in rows],
        "rh_pct": [float(r["rh_pct"]) for r in rows],
        "g_wm2": [float(r["rglobal_wm2"]) for r in rows],
        "v_bat_sim": [float(r["v_bat"]) for r in rows],
        "y_opt_sim": [float(r["pm25_optico"]) for r in rows],
    }


def _load_station_series(filename: str) -> Dict[str, Any]:
    import numpy as np

    rows = _read_csv_dicts(DATA_REAL_DIR / filename)
    pm, rh, rg, ts_valid, ym_valid, years_valid = [], [], [], [], [], []
    for r in rows:
        try:
            p_v = float(r["pm25"])
            rh_v = float(r["rh_pct"])
            g_v = float(r["rglobal_wm2"])
        except (ValueError, KeyError):
            continue
        if math.isfinite(p_v) and math.isfinite(rh_v) and math.isfinite(g_v):
            ts = str(r.get("timestamp", "")).strip()
            parts = ts.split(" ")[0].split("-")
            if len(parts) == 3:
                yr = parts[2]
                ym = f"{parts[2]}-{parts[1]}"
            else:
                yr = ts[:4]
                ym = ts[:7]
            pm.append(p_v)
            rh.append(rh_v)
            rg.append(g_v)
            ts_valid.append(ts)
            ym_valid.append(ym)
            years_valid.append(yr)
    return {
        "archivo": f"data/reales/{filename}",
        "n_filas_brutas": len(rows),
        "periodo_inicio": ts_valid[0] if ts_valid else "",
        "periodo_fin": ts_valid[-1] if ts_valid else "",
        "pm25": np.asarray(pm, dtype=float),
        "rh_pct": np.asarray(rh, dtype=float),
        "g_wm2": np.asarray(rg, dtype=float),
        "timestamps": ts_valid,
        "ym": ym_valid,
        "years": years_valid,
    }


def _compute_g_vec(rh_pct: Any, kappa: float = 0.38, rho_p: float = 1.65) -> Any:
    import numpy as np

    aw = np.clip(rh_pct / 100.0, 0.0, 0.97)
    g_low = 1.0 + 0.15 * aw
    g_high = 1.0 + (1.0 / rho_p) * kappa * aw / np.maximum(1.0 - aw, 1e-6)
    return np.where(rh_pct < 85.0, g_low, g_high)


def _simulate_realistic_brisa_v1(station_data: Dict[str, Any], seed: int = 2026) -> tuple:
    """Calcula y_opt (v0) y c_hat realista (v1) con incertidumbre SHT31, kappa y HIL int8."""
    import numpy as np

    pm = station_data["pm25"]
    rh = station_data["rh_pct"]
    g_true = _compute_g_vec(rh)
    y_opt = g_true * pm

    rng = np.random.default_rng(seed)
    rh_meas = np.clip(rh + rng.normal(0.0, 2.0, size=len(rh)), 0.0, 99.5)
    kappa_eff = 0.38 * np.clip(1.0 + rng.normal(0.0, 0.15, size=len(rh)), 0.5, 1.5)
    g_est = _compute_g_vec(rh_meas, kappa=kappa_eff)
    eps_hil = rng.normal(0.0, 0.58 * math.sqrt(math.pi / 2.0), size=len(rh))
    c_hat = np.maximum(y_opt / g_est + eps_hil, 0.0)
    return y_opt, c_hat


def _build_data_catalog(unimag_st: Dict[str, Any], tayrona_st: Dict[str, Any]) -> Dict[str, Any]:
    """Construye la tabla maestra de datos reales (fuente, periodo, conteos, variables y unidades)."""
    estaciones = []
    for label, st in (("UNIMAG", unimag_st), ("TAYRONA", tayrona_st)):
        yrs = st["years"]
        yms = st["ym"]
        h24 = sum(1 for y in yrs if y == "2024")
        h25 = sum(1 for y in yrs if y == "2025")
        meses_activos = sorted(set(yms))
        meses_2025 = sorted(set(m for m in yms if m.startswith("2025-")))
        estaciones.append(
            {
                "estacion": label,
                "archivo": st["archivo"],
                "fuente": "SISAIRE · datos.gov.co (g4t8-zkc3)",
                "periodo": f"{st['periodo_inicio'].split(' ')[0]} → {st['periodo_fin'].split(' ')[0]}",
                "horas_brutas": int(st["n_filas_brutas"]),
                "horas_validas": int(len(st["pm25"])),
                "horas_2024": int(h24),
                "horas_2025": int(h25),
                "meses_activos": len(meses_activos),
                "meses_activos_2025": len(meses_2025),
            }
        )
    variables = [
        {"codigo": "pm25", "nombre": "Material particulado fino (PM2.5)", "unidad": "µg/m³", "uso": "Referencia SISAIRE y umbral de alerta (35/32 µg/m³)"},
        {"codigo": "rh_pct", "nombre": "Humedad relativa (HR)", "unidad": "%", "uso": "Crecimiento higroscópico κ-Köhler (> 85 % crítico)"},
        {"codigo": "rglobal_wm2", "nombre": "Radiación solar global", "unidad": "W/m²", "uso": "Cosecha fotovoltaica del panel solar"},
        {"codigo": "temp_c", "nombre": "Temperatura ambiente", "unidad": "°C", "uso": "Predictor meteorológico Ridge-ARX (t+1h)"},
        {"codigo": "vviento_ms", "nombre": "Velocidad del viento", "unidad": "m/s", "uso": "Contexto atmosférico (opcional en filtros)"},
    ]
    return {"estaciones": estaciones, "variables": variables}


def _sweep_thresholds(
    station_data: Dict[str, Any],
    thresholds=(25, 30, 35, 40, 45),
    seed: int = 2026,
) -> List[Dict[str, Any]]:
    """Cuantifica falsas alertas y episodios reales conservados por umbral θ con incertidumbre realista."""
    import numpy as np

    pm = station_data["pm25"]
    y_opt, c_hat = _simulate_realistic_brisa_v1(station_data, seed=seed)

    ref_episodios = int(np.sum(pm >= 35.0))
    out = []
    for th in thresholds:
        false_v0 = int(np.sum((y_opt >= th) & (pm < th)))
        false_v1 = int(np.sum((c_hat >= th) & (pm < th)))
        avoided = false_v0 - false_v1
        reduccion_pct = round(100.0 * avoided / max(false_v0, 1), 1)
        missed_real = int(np.sum((pm >= 35.0) & (c_hat < th)))
        kept_real = ref_episodios - missed_real
        recall_pct = round(100.0 * kept_real / max(ref_episodios, 1), 1)
        out.append(
            {
                "theta_ug_m3": int(th),
                "n_horas": int(len(pm)),
                "episodios_reales_ge35": ref_episodios,
                "falsas_alertas_v0": false_v0,
                "falsas_alertas_v1": false_v1,
                "falsas_alertas_evitadas": avoided,
                "reduccion_pct": reduccion_pct,
                "episodios_reales_conservados_v1": kept_real,
                "episodios_reales_perdidos_v1": missed_real,
                "recall_real_pct": recall_pct,
            }
        )
    return out


def _monthly_false_alarms(
    station_data: Dict[str, Any],
    theta: float = 35.0,
    seed: int = 2026,
) -> Dict[str, Any]:
    """Calcula el desglose mensual de falsas alarmas evitadas y el subtotal del corte 2025."""
    import numpy as np

    pm = station_data["pm25"]
    yms = station_data["ym"]
    y_opt, c_hat = _simulate_realistic_brisa_v1(station_data, seed=seed)

    meses_orden = list(dict.fromkeys(yms))
    mensual = []
    for ym in meses_orden:
        mask = np.array([x == ym for x in yms], dtype=bool)
        pm_m = pm[mask]
        fa0 = int(np.sum((y_opt[mask] >= theta) & (pm_m < theta)))
        fa1 = int(np.sum((c_hat[mask] >= theta) & (pm_m < theta)))
        reales = int(np.sum(pm_m >= theta))
        perdidos = int(np.sum((pm_m >= theta) & (c_hat[mask] < theta)))
        mensual.append(
            {
                "mes": ym,
                "n_horas": int(np.sum(mask)),
                "episodios_reales_ge35": reales,
                "falsas_v0": fa0,
                "falsas_v1": fa1,
                "evitadas": fa0 - fa1,
                "reales_conservados": reales - perdidos,
            }
        )

    rows_2025 = [r for r in mensual if r["mes"].startswith("2025-")]
    n_h_2025 = sum(r["n_horas"] for r in rows_2025)
    fa0_2025 = sum(r["falsas_v0"] for r in rows_2025)
    fa1_2025 = sum(r["falsas_v1"] for r in rows_2025)
    ev_2025 = fa0_2025 - fa1_2025
    n_m_2025 = max(len(rows_2025), 1)

    n_h_tot = sum(r["n_horas"] for r in mensual)
    ev_tot = sum(r["evitadas"] for r in mensual)
    n_m_tot = max(len(mensual), 1)

    return {
        "theta_ug_m3": float(theta),
        "n_horas_total": int(n_h_tot),
        "meses_activos_total": len(mensual),
        "evitadas_total": int(ev_tot),
        "evitadas_por_mes_activo_total": round(ev_tot / n_m_tot, 1),
        "evitadas_por_mes_720h_total": round(ev_tot / max(n_h_tot / 720.0, 1e-6), 1),
        "n_horas_2025": int(n_h_2025),
        "meses_activos_2025": len(rows_2025),
        "falsas_v0_2025": int(fa0_2025),
        "falsas_v1_2025": int(fa1_2025),
        "evitadas_2025": int(ev_2025),
        "evitadas_por_mes_activo_2025": round(ev_2025 / n_m_2025, 1),
        "evitadas_por_mes_720h_2025": round(ev_2025 / max(n_h_2025 / 720.0, 1e-6), 1),
        "mensual": mensual,
    }


def cmd_simulate(_args: argparse.Namespace) -> None:
    """Ejecuta simulaciones, verificación ×2, robustez y utilidad, y escribe los JSON en p3_dashboard/data/."""
    import numpy as np
    from p1_modelo.models import load_all_models
    from p1_modelo.solver import (
        analytical_equilibrium_pm25,
        compare_versions,
        extract_param_defaults,
        simulate_node,
    )

    registry = load_all_models()
    win = _load_ventana_7d()

    # 1. Correr las 4 versiones y medir tiempos (25 repeticiones por versión)
    sims_out: Dict[str, Any] = {}
    res_map: Dict[str, Dict[str, Any]] = {}
    timings: Dict[str, Dict[str, Any]] = {}
    for vid, mv in registry.items():
        durs_ms: List[float] = []
        res = None
        for _ in range(25):
            t0 = time.perf_counter()
            res = simulate_node(mv, win["t_h"], win["c_out"], win["rh_pct"], win["g_wm2"], dt=0.05)
            durs_ms.append((time.perf_counter() - t0) * 1000.0)
        assert res is not None
        res_map[vid] = res
        t50_ms = float(np.median(durs_ms))
        t95_ms = float(np.percentile(durs_ms, 95))
        timings[vid] = {
            "t50_ms": round(t50_ms, 3),
            "t95_ms": round(t95_ms, 3),
            "t50_s": round(t50_ms / 1000.0, 6),
            "t95_s": round(t95_ms / 1000.0, 6),
            "n": 25,
        }
        sims_out[vid] = {
            "id": mv.id,
            "semver": mv.semver,
            "ecuaciones": mv.ecuaciones,
            "supuestos": mv.supuestos,
            "cambios": mv.cambios,
            "fuente": mv.fuente,
            "params": {k: {"val": v[0], "unit": v[1], "min": v[2], "max": v[3]} for k, v in mv.params.items()},
            "series": {
                "t_h": [round(float(x), 2) for x in res["t_h"]],
                "C": [round(float(x), 3) for x in res["C"]],
                "y_opt": [round(float(x), 3) for x in res["y_opt"]],
                "V_bat": [round(float(x), 4) for x in res["V_bat"]],
                "alerta": [int(x) for x in res["alerta"]],
            },
            "resumen": {
                "horas_alerta": int(np.sum(res["alerta"])),
                "v_min": round(float(np.min(res["V_bat"])), 4),
                "v_fin": round(float(res["V_bat"][-1]), 4),
                "cortes_bms": int(np.sum(res["bms_on"] < 0.5)),
            },
        }

    # 2 y 3. Reevaluación independiente por cada versión (verificación x2, Simulink, RH>=85% y robustez)
    t_eq = np.linspace(0.0, 48.0, 97)
    mask_rh85 = np.asarray(win["rh_pct"], dtype=float) >= 85.0
    vbat_sim_ref = np.asarray(win["v_bat_sim"], dtype=float)
    yopt_sim_ref = np.asarray(win["y_opt_sim"], dtype=float)
    h_al_v0 = sims_out["brisa-v0"]["resumen"]["horas_alerta"]

    versiones_json: Dict[str, Any] = {}
    for vid, mv in registry.items():
        p_v = extract_param_defaults(mv)
        res_eq = simulate_node(
            mv,
            t_eq,
            np.full_like(t_eq, 20.0),
            np.full_like(t_eq, 60.0),
            np.full_like(t_eq, 300.0),
            dt=0.05,
        )
        c_star = analytical_equilibrium_pm25(20.0, p_v)
        err_analitico = float(abs(res_eq["C"][-1] - c_star))

        res_v = res_map[vid]
        mae_vbat_sim = float(np.mean(np.abs(np.asarray(res_v["V_bat"]) - vbat_sim_ref)))
        mae_yopt_sim = float(np.mean(np.abs(np.asarray(res_v["y_opt"]) - yopt_sim_ref)))
        mae_alerta_rh85 = (
            float(np.mean(np.abs(np.asarray(res_v["sig"])[mask_rh85] - np.asarray(res_v["C"])[mask_rh85])))
            if np.any(mask_rh85)
            else 0.0
        )

        res_h = simulate_node(mv, win["t_h"], win["c_out"], win["rh_pct"], win["g_wm2"], dt=0.05)
        res_h2 = simulate_node(mv, win["t_h"], win["c_out"], win["rh_pct"], win["g_wm2"], dt=0.025)
        diff_h_C = float(np.max(np.abs(res_h["C"] - res_h2["C"])))
        diff_h_V = float(np.max(np.abs(res_h["V_bat"] - res_h2["V_bat"])))

        casos_ok = 0
        casos_tot = 0
        for soc0 in (0.40, 0.70, 0.90):
            for mult in (0.80, 1.00, 1.20):
                casos_tot += 1
                r = simulate_node(
                    mv,
                    win["t_h"],
                    win["c_out"],
                    win["rh_pct"],
                    win["g_wm2"],
                    params={"SoC0": soc0, "kappa": p_v["kappa"] * mult, "I_max": p_v["I_max"] * mult},
                    dt=0.05,
                )
                if all(np.all(np.isfinite(arr)) for arr in r.values()):
                    casos_ok += 1

        ida_alertas, vuelta_alertas = [], []
        for th in (25.0, 30.0, 35.0, 40.0, 45.0):
            casos_tot += 1
            r = simulate_node(mv, win["t_h"], win["c_out"], win["rh_pct"], win["g_wm2"], params={"theta_al": th})
            ida_alertas.append(int(np.sum(r["alerta"])))
            if np.all(np.isfinite(r["V_bat"])):
                casos_ok += 1
        for th in (45.0, 40.0, 35.0, 30.0, 25.0):
            casos_tot += 1
            r = simulate_node(mv, win["t_h"], win["c_out"], win["rh_pct"], win["g_wm2"], params={"theta_al": th})
            vuelta_alertas.append(int(np.sum(r["alerta"])))
            if np.all(np.isfinite(r["V_bat"])):
                casos_ok += 1

        h_al_v = sims_out[vid]["resumen"]["horas_alerta"]
        versiones_json[vid] = {
            "error": {
                "valor": round(err_analitico, 8),
                "umbral": 1e-3,
                "mae_vbat_vs_simulink": round(mae_vbat_sim, 5),
                "mae_yopt_vs_simulink": round(mae_yopt_sim, 4),
                "mae_alerta_rh85_ug_m3": round(mae_alerta_rh85, 4),
                "script": "tests/test_p3_4_metricas.py",
                "def": "Error RK4 vs C*, MAE vs Simulink y sesgo de señal de alerta con RH>=85%",
            },
            "tiempo": timings[vid],
            "robustez": {
                "R": round(casos_ok / max(casos_tot, 1), 4),
                "N": casos_tot,
                "diff_h_h2_C": round(diff_h_C, 6),
                "diff_h_h2_V": round(diff_h_V, 6),
                "ida_vuelta_simetrico": ida_alertas == list(reversed(vuelta_alertas)),
                "casos": "h, h/2, 3 CI SoC0, +-20% kappa/I_max, barrido ida-vuelta theta_al",
            },
            "utilidad": {
                "cambia_decision": h_al_v != h_al_v0 if vid != "brisa-v0" else False,
                "falsas_alertas_evitadas_7d": max(h_al_v0 - h_al_v, 0),
                "horas_alerta_7d": h_al_v,
                "v_min_7d": sims_out[vid]["resumen"]["v_min"],
                "unidad": "horas de alerta / V mínimo en semana húmeda UNIMAG",
            },
        }

    # 4. Utilidad: catálogo de datos reales, barrido de umbrales y desglose mensual 2025
    unimag_st = _load_station_series("unimag_horario.csv")
    tayrona_st = _load_station_series("tayrona_horario.csv")
    datos_fuente = _build_data_catalog(unimag_st, tayrona_st)
    sweep_unimag = _sweep_thresholds(unimag_st, seed=2026)
    sweep_tayrona = _sweep_thresholds(tayrona_st, seed=2026)
    mensual_unimag = _monthly_false_alarms(unimag_st, theta=35.0, seed=2026)
    mensual_tayrona = _monthly_false_alarms(tayrona_st, theta=35.0, seed=2026)
    nota_met_fa = (
        "Evaluación realista determinística (semilla 2026): incorpora incertidumbre del sensor SHT31 "
        "(σ_RH = ±2,0 %), variabilidad estacional del aerosol (σ_κ/κ = ±15 %) y error residual HIL "
        "int8 del ESP32-S3 (MAE = 0,58 µg/m³, presupuesto_esp32.csv), reemplazando la inversión analítica ideal."
    )

    # Cargar tablas auxiliares reales para el tablero
    met_ent = [
        {
            "modelo": r["modelo"],
            "split": r["split"],
            "mae": round(float(r["MAE_ug_m3"]), 3),
            "rmse": round(float(r["RMSE_ug_m3"]), 3),
            "r2": round(float(r["R2"]), 3),
        }
        for r in _read_csv_dicts(DATA_REAL_DIR / "metricas_entrenamiento.csv")
    ]
    esp32_rows = [
        {
            "model": r["model"],
            "precision": r["precision"],
            "mae": round(float(r["mae_hil"]), 4),
            "lat_us": round(float(r["lat_us_s3"]), 2),
            "e_inf_uJ": round(float(r["E_inf_s3_uJ"]), 2),
            "ratio": round(float(r["ratio_Etx_sobre_Einf_s3"]), 1),
        }
        for r in _read_csv_dicts(DATA_REAL_DIR / "presupuesto_esp32.csv")
    ]

    trl5_res = cmd_trl5_eval(argparse.Namespace())
    matlab_v1_path = P3_DATA_DIR / "validacion_matlab_v1.json"
    matlab_v1 = (
        json.loads(matlab_v1_path.read_text(encoding="utf-8"))
        if matlab_v1_path.exists()
        else None
    )
    if matlab_v1 and "brisa-v1" in versiones_json:
        versiones_json["brisa-v1"]["error"]["mae_vbat_vs_matlab_v1"] = matlab_v1["brisa_v1"][
            "mae_Vbat_vs_python"
        ]

    metricas_payload = {
        "fecha": dt.date.today().isoformat(),
        "equipo": "Linux · Python 3.12 (NumPy RK4) + ESP32-S3 HIL",
        "versiones": versiones_json,
        "datos_fuente": datos_fuente,
        "utilidad_umbrales": {
            "unimag": sweep_unimag,
            "tayrona": sweep_tayrona,
        },
        "utilidad_mensual": {
            "unimag": mensual_unimag,
            "tayrona": mensual_tayrona,
        },
        "nota_metodologica_falsas_alertas": nota_met_fa,
        "validacion_trl5": {
            "condensacion_gt97_ensayo": trl5_res.get("mae_gt97"),
            "estado": trl5_res.get("estado"),
            "simulado": trl5_res.get("simulado", False),
        },
        "validacion_matlab_v1": matlab_v1,
        "pendientes_trl5": {
            "degradacion_bateria_termica": None,
        },
    }

    sim_payload = {
        "generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "versiones": sims_out,
        "ventana": win["rows"],
        "metricas_entrenamiento": met_ent,
        "esp32": esp32_rows,
        "comparacion_v0_vs_v1": {
            k: round(v, 6)
            for k, v in compare_versions("brisa-v0", "brisa-v1", win)["max_abs_diff"].items()
        },
    }

    P3_DATA_DIR.mkdir(parents=True, exist_ok=True)
    (P3_DATA_DIR / "metricas.json").write_text(
        json.dumps(metricas_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (P3_DATA_DIR / "simulaciones.json").write_text(
        json.dumps(sim_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[simulate] Escritos {P3_DATA_DIR / 'metricas.json'} y {P3_DATA_DIR / 'simulaciones.json'}")


def _parse_bibtex(bib_path: Path) -> List[Dict[str, str]]:
    """Convierte entradas .bib en referencias APA 7 simplificadas con DOI verificable."""
    txt = bib_path.read_text(encoding="utf-8")
    entries = re.split(r"@\w+\{", txt)[1:]
    refs: List[Dict[str, str]] = []
    for ent in entries:
        def _field(name: str) -> str:
            m = re.search(rf"{name}\s*=\s*\{{(.*?)\}}(?:,|\s*\n|\s*\}})", ent, re.S | re.I)
            if not m:
                return ""
            val = re.sub(r"\s+", " ", m.group(1)).strip()
            return val.replace("{", "").replace("}", "")

        author = _field("author")
        year = _field("year")
        title = _field("title")
        journal = _field("journal") or _field("booktitle") or _field("organization")
        doi = _field("doi")
        apa = f"{author} ({year}). {title}. {journal}."
        refs.append({"apa": apa, "doi": f"https://doi.org/{doi}" if doi else ""})
    return refs


def _extraer_grafo_boveda() -> Dict[str, Any]:
    """Extrae el grafo de conocimiento desde boveda_MS_2026-II/."""
    cat_colors = {
        "00_INDICE": "#002060",
        "01_PROBLEMA_Y_FARO": "#0f766e",
        "02_LITERATURA_Q1": "#1d4ed8",
        "03_MODELOS_DINAMICOS": "#7c3aed",
        "04_DATOS_Y_CALIBRACION": "#b45309",
        "05_ATLAS_Y_VERIFICACION": "#be123c",
        "06_TINYML_ESP32": "#047857",
        "07_ENTREGABLES": "#334155",
    }
    md_files = sorted(BOVEDA_DIR.rglob("*.md"))
    nodes_map: Dict[str, Dict[str, Any]] = {}
    raw_links: List[tuple] = []

    for f in md_files:
        rel = f.relative_to(BOVEDA_DIR)
        cat = rel.parts[0] if len(rel.parts) > 1 else "00_INDICE"
        nid = f.stem
        txt = f.read_text(encoding="utf-8", errors="ignore")
        title_m = re.search(r"^#\s+(.+)$", txt, re.M)
        title = (title_m.group(1).strip() if title_m else nid.replace("_", " ")).replace("MS26_S16", "MS26_E16")
        doi_m = re.search(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", txt)
        doi = f"https://doi.org/{doi_m.group(0).rstrip('.)]}"')}" if doi_m else ""
        # Resumen breve limpio
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip() and not ln.strip().startswith(("#", "---", "```", ">"))]
        summary = " ".join(lines[:3])[:260].replace("MS26_S16", "MS26_E16")
        nodes_map[nid] = {
            "id": nid,
            "title": title[:80],
            "cat": cat,
            "color": cat_colors.get(cat, "#475569"),
            "doi": doi,
            "summary": summary,
            "deg": 0,
        }
        for target in re.findall(r"\[\[([^\]|#]+)", txt):
            raw_links.append((nid, target.strip()))

    edges = []
    seen = set()
    for s, t in raw_links:
        if s in nodes_map and t in nodes_map and s != t:
            key = tuple(sorted((s, t)))
            if key not in seen:
                seen.add(key)
                edges.append({"s": s, "t": t, "same": nodes_map[s]["cat"] == nodes_map[t]["cat"]})
                nodes_map[s]["deg"] += 1
                nodes_map[t]["deg"] += 1

    return {"nodes": list(nodes_map.values()), "edges": edges}


def _img_to_jpeg_data_uri(path: Path, max_w: int = 1280, quality: int = 80) -> str:
    """Convierte una lámina PNG a data URI JPEG optimizada (o PNG directo si falta Pillow)."""
    try:
        from PIL import Image

        with Image.open(path) as im:
            rgb = im.convert("RGB")
            if rgb.width > max_w:
                h = int(rgb.height * (max_w / rgb.width))
                rgb = rgb.resize((max_w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=quality, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except ImportError:
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"


def cmd_build(_args: argparse.Namespace) -> None:
    """Ensambla p3_dashboard/Alisio_by_VeltSystem_E16.html desde módulos y datos."""
    tokens_css = (DS_DIR / "tokens.css").read_text(encoding="utf-8")
    styles_css = (P3_MOD_DIR / "styles.css").read_text(encoding="utf-8")
    landing_html = (P3_MOD_DIR / "landing.html").read_text(encoding="utf-8")
    lab_html = (P3_MOD_DIR / "lab.html").read_text(encoding="utf-8")
    app_js = (P3_MOD_DIR / "app.js").read_text(encoding="utf-8")

    identidad = json.loads((P3_DATA_DIR / "identidad.json").read_text(encoding="utf-8"))
    metricas = json.loads((P3_DATA_DIR / "metricas.json").read_text(encoding="utf-8"))
    trl = json.loads((P3_DATA_DIR / "trl.json").read_text(encoding="utf-8"))
    simulaciones = json.loads((P3_DATA_DIR / "simulaciones.json").read_text(encoding="utf-8"))
    status_path = P3_DATA_DIR / "pipeline_status.json"
    modelo_path = P3_DATA_DIR / "modelo_continuo.json"
    if not status_path.exists():
        from p1_modelo.sisaire_sync import sync_sisaire
        pipeline_status = sync_sisaire(DATA_REAL_DIR, status_path, limit_rows=500)
    else:
        pipeline_status = json.loads(status_path.read_text(encoding="utf-8"))
    if not modelo_path.exists():
        from p1_modelo.auto_trainer import retrain_ridge_arx
        modelo_continuo = retrain_ridge_arx(DATA_REAL_DIR, modelo_path)
    else:
        modelo_continuo = json.loads(modelo_path.read_text(encoding="utf-8"))
    trl5_path = P3_DATA_DIR / "validacion_campo_trl5.json"
    twin_path = P3_DATA_DIR / "gemelo_trl6.json"
    control_path = P3_DATA_DIR / "control_fpic.json"
    if not trl5_path.exists():
        from p1_modelo.campo_trl5 import analyze_field_csv
        analyze_field_csv(BASE_DIR / "data" / "campo" / "plantilla_campo_trl5.csv", trl5_path)
    if not twin_path.exists():
        from p1_modelo.digital_twin import build_initial_twin_state
        build_initial_twin_state(BASE_DIR / "data" / "campo" / "telemetria_nodo.jsonl", twin_path)
    if not control_path.exists():
        from p1_modelo.control_fpic import generate_control_artifacts
        control_fpic = generate_control_artifacts(out_json=control_path)
    else:
        control_fpic = json.loads(control_path.read_text(encoding="utf-8"))
    refs = _parse_bibtex(P3_LIT_DIR / "referencias_MS26_E16.bib")
    grafo = _extraer_grafo_boveda()

    figs = []
    for png_path in sorted(LAMINAS_DIR.glob("*.png")):
        figs.append([_img_to_jpeg_data_uri(png_path, max_w=1200, quality=80), png_path.stem.replace("_", " ")])

    grafo_png = BOVEDA_DIR / "grafo_conocimiento_boveda.png"
    grafo_uri = _img_to_jpeg_data_uri(grafo_png, max_w=1400, quality=80) if grafo_png.exists() else ""

    bundle_data = {
        "identidad": identidad,
        "metricas": metricas,
        "trl": trl,
        "simulaciones": simulaciones,
        "pipeline_status": pipeline_status,
        "modelo_continuo": modelo_continuo,
        "control_fpic": control_fpic,
        "refs": refs,
        "grafo": grafo,
        "figs": figs,
        "grafo_png": grafo_uri,
        "version_tag": VERSION_TAG,
    }

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{identidad['paquete']} · Dashboard {identidad['codigo_estudiante']}</title>
<style>
{tokens_css}
{styles_css}
</style>
</head>
<body>
<a class="skip" href="#demo">Saltar a la demo</a>
{landing_html}
{lab_html}
<div class="modal" id="modal" onclick="this.classList.remove('open')"><img id="modal_img" alt="Vista ampliada"></div>
<script>
const ALISIO_BUNDLE = {json.dumps(bundle_data, ensure_ascii=False)};
{app_js}
</script>
</body>
</html>
"""
    OUTPUT_HTML.write_text(html_doc, encoding="utf-8")
    size_mb = OUTPUT_HTML.stat().st_size / (1024 * 1024)
    print(f"[build] Generado {OUTPUT_HTML} ({size_mb:.2f} MB)")


def cmd_test(_args: argparse.Namespace) -> int:
    """Ejecuta la suite de pruebas P3.1–P3.5 + build."""
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(BASE_DIR / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def cmd_package(_args: argparse.Namespace) -> None:
    """Empaqueta el repositorio completo versionado (incluidas las 3 versiones de dashboard) en dist/."""
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DIST_DIR / f"MS26_E16_Alisio_{VERSION_TAG}.zip"
    excluded_parts = {".git", ".venv", "node_modules", "dist", ".astro", ".netlify", "__pycache__"}
    files_to_pack: List[Path] = []
    try:
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=BASE_DIR)
        for rel in tracked.decode("utf-8").split("\0"):
            if not rel:
                continue
            p = BASE_DIR / rel
            if p.is_file() and not any(part in excluded_parts for part in p.parts):
                files_to_pack.append(p)
    except (subprocess.SubprocessError, OSError):
        for p in sorted(BASE_DIR.rglob("*")):
            if p.is_file() and p.suffix != ".zip" and not any(part in excluded_parts for part in p.parts):
                files_to_pack.append(p)

    # Asegurar que el HTML compilado más reciente y JSONs clave siempre estén incluidos
    seen = {p.resolve() for p in files_to_pack}
    for extra in [
        OUTPUT_HTML,
        P3_DATA_DIR / "validacion_campo_trl5.json",
        P3_DATA_DIR / "gemelo_trl6.json",
        P3_DATA_DIR / "control_fpic.json",
        P3_DATA_DIR / "modelo_continuo.json",
        P3_DATA_DIR / "pipeline_status.json",
        BASE_DIR / "MANUAL_USUARIO.md",
        LAMINAS_DIR / "C1_control_fpic_vs_base.png",
    ]:
        if extra.exists() and extra.resolve() not in seen:
            files_to_pack.append(extra)
            seen.add(extra.resolve())

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(files_to_pack):
            zf.write(p, arcname=str(p.relative_to(BASE_DIR)))
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"[package] Empaquetado {zip_path} ({len(files_to_pack)} archivos, {size_mb:.2f} MB)")


def cmd_sync(args: argparse.Namespace) -> Dict[str, Any]:
    """Sincroniza datos horarios reales desde SISAIRE (datos.gov.co g4t8-zkc3)."""
    from p1_modelo.sisaire_sync import sync_sisaire

    limit = getattr(args, "limit", 2000)
    res = sync_sisaire(DATA_REAL_DIR, P3_DATA_DIR / "pipeline_status.json", limit_rows=limit)
    u = res["estaciones"]["UNIMAG"]
    t = res["estaciones"]["TAYRONA"]
    print(
        f"[sync] estado={res['estado_conexion']} api={res['registros_api_recibidos']} | "
        f"UNIMAG={u['total_horas']}h (+{u['nuevas_horas']}) ultimo={u['ultimo_timestamp']} | "
        f"TAYRONA={t['total_horas']}h (+{t['nuevas_horas']})"
    )
    return res


def cmd_retrain(_args: argparse.Namespace) -> Dict[str, Any]:
    """Reentrena el modelo continuo Ridge-ARX (t+1h) y aplica compuerta Champion/Challenger."""
    from p1_modelo.auto_trainer import retrain_ridge_arx

    res = retrain_ridge_arx(DATA_REAL_DIR, P3_DATA_DIR / "modelo_continuo.json")
    mt = res["metricas"]["UNIMAG_Test"]
    mtay = res["metricas"]["TAYRONA_0shot"]
    print(
        f"[retrain] decision={res['decision_ultima']} | "
        f"UNIMAG_Test MAE={mt['mae']} R2={mt['r2']} | TAYRONA_0shot MAE={mtay['mae']} R2={mtay['r2']}"
    )
    return res


def cmd_watch(args: argparse.Namespace) -> None:
    """Ejecuta ciclo continuo sync -> retrain -> simulate -> build cada --interval segundos."""
    interval = max(int(getattr(args, "interval", 3600)), 10)
    print(f"[watch] Iniciando ciclo continuo cada {interval}s (Ctrl+C para detener)")
    while True:
        cmd_sync(args)
        cmd_retrain(args)
        cmd_simulate(args)
        cmd_build(args)
        time.sleep(interval)


def cmd_control_eval(_args: argparse.Namespace) -> Dict[str, Any]:
    """Ejecuta el módulo de control FPIC (brisa-v1.2), exporta control_fpic.json y lámina C1."""
    from p1_modelo.control_fpic import generate_control_artifacts

    out_json = P3_DATA_DIR / "control_fpic.json"
    out_fig = LAMINAS_DIR / "C1_control_fpic_vs_base.png"
    res = generate_control_artifacts(out_json=out_json, out_fig=out_fig)
    print(
        f"[control-eval] T*={res['config']['T_star_min']:.2f} min "
        f"| lambda_fpic={res['verificacion_x2']['lambda_default_analitico']:.4f} "
        f"| kibam_2x2={res['verificacion_x2']['kibam_2x2_max_eig_default']:.4f}"
    )
    return res


def cmd_trl5_eval(_args: argparse.Namespace) -> Dict[str, Any]:
    """Evalúa mediciones de campo o, en su ausencia, el ensayo calibrado de condensación (> 97 % RH)."""
    from p1_modelo.campo_trl5 import analyze_field_csv

    campo_csv = BASE_DIR / "data" / "campo" / "plantilla_campo_trl5.csv"
    ensayo_csv = BASE_DIR / "data" / "sinteticos" / "ensayo_condensacion_gt97_trl5.csv"
    out_json = P3_DATA_DIR / "validacion_campo_trl5.json"

    use_ensayo = False
    if not campo_csv.exists():
        use_ensayo = True
    else:
        lines = [ln for ln in campo_csv.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if len(lines) <= 1 and ensayo_csv.exists():
            use_ensayo = True

    if use_ensayo:
        res = analyze_field_csv(
            ensayo_csv,
            out_json,
            is_simulated=True,
            origen_datos="ensayo_simulado_condensacion_unimag",
        )
    else:
        res = analyze_field_csv(campo_csv, out_json)

    print(f"[trl5-eval] estado={res['estado']} n_campo={res['n_horas_campo']} n_gt97={res['n_horas_gt97']}")
    return res


def cmd_twin_status(_args: argparse.Namespace) -> Dict[str, Any]:
    """Construye o consulta el estado de la Sombra Digital Nivel 2 (TRL 6)."""
    from p1_modelo.digital_twin import build_initial_twin_state

    res = build_initial_twin_state(
        BASE_DIR / "data" / "campo" / "telemetria_nodo.jsonl",
        P3_DATA_DIR / "gemelo_trl6.json",
    )
    print(f"[twin-status] enlace={res['estado_enlace']} paquetes={res['total_paquetes']}")
    return res


def cmd_serve(args: argparse.Namespace) -> None:
    """Sirve p3_dashboard/ y expone /api/status, /api/sync-sisaire, /api/retrain, /api/telemetry, /api/twin."""

    class AlisioHTTPHandler(http.server.SimpleHTTPRequestHandler):
        def _send_json(self, payload: Any, status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self) -> None:
            if self.path == "/api/status":
                status_p = P3_DATA_DIR / "pipeline_status.json"
                model_p = P3_DATA_DIR / "modelo_continuo.json"
                self._send_json(
                    {
                        "pipeline_status": json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else {},
                        "modelo_continuo": json.loads(model_p.read_text(encoding="utf-8")) if model_p.exists() else {},
                    }
                )
                return
            if self.path == "/api/twin":
                self._send_json(cmd_twin_status(argparse.Namespace()))
                return
            super().do_GET()

        def do_POST(self) -> None:
            if self.path == "/api/sync-sisaire":
                res = cmd_sync(argparse.Namespace(limit=2000))
                self._send_json(res)
                return
            if self.path == "/api/retrain":
                try:
                    res = cmd_retrain(argparse.Namespace())
                    cmd_simulate(argparse.Namespace())
                    cmd_build(argparse.Namespace())
                    self._send_json({"ok": True, "modelo_continuo": res})
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=500)
                return
            if self.path == "/api/telemetry":
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    pkt = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
                    from p1_modelo.digital_twin import ingest_telemetry
                    state = ingest_telemetry(
                        pkt,
                        BASE_DIR / "data" / "campo" / "telemetria_nodo.jsonl",
                        P3_DATA_DIR / "gemelo_trl6.json",
                    )
                    self._send_json({"ok": True, "gemelo": state})
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                return
            self._send_json({"error": "Endpoint no encontrado"}, status=404)

    class ReusableTCPServer(socketserver.TCPServer):
        allow_reuse_address = True

    handler = functools.partial(AlisioHTTPHandler, directory=str(P3_DIR))
    with ReusableTCPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"[serve] http://127.0.0.1:{args.port}/Alisio_by_VeltSystem_E16.html (Ctrl+C para salir)")
        httpd.serve_forever()


def main() -> int:
    parser = argparse.ArgumentParser(description="Automatización Alisio by VeltSystem (MS26_E16)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_sync = sub.add_parser("sync", help="Sincroniza datos reales desde SISAIRE (datos.gov.co)")
    p_sync.add_argument("--limit", type=int, default=2000)
    sub.add_parser("retrain", help="Reentrena Ridge-ARX continuo (t+1h) y evalúa Champion/Challenger")
    p_watch = sub.add_parser("watch", help="Ciclo continuo sync -> retrain -> simulate -> build")
    p_watch.add_argument("--interval", type=int, default=3600)
    sub.add_parser("trl5-eval", help="Evalúa datos reales de campo y condensación (RH > 97 pct) para TRL 5")
    sub.add_parser("control-eval", help="Evalúa control adaptativo FPIC (brisa-v1.2) y genera lámina C1")
    sub.add_parser("twin-status", help="Construye o consulta el estado de la Sombra Digital Nivel 2 (TRL 6)")
    sub.add_parser("simulate", help="Corre modelos en REGISTRY y calcula metricas.json y simulaciones.json")
    sub.add_parser("build", help="Ensambla Alisio_by_VeltSystem_E16.html desde módulos")
    sub.add_parser("test", help="Ejecuta pruebas P3.1–P3.6 y build")
    sub.add_parser("package", help="Genera ZIP de entrega en dist/")
    p_srv = sub.add_parser("serve", help="Sirve p3_dashboard/ y API REST local")
    p_srv.add_argument("--port", type=int, default=8000)
    sub.add_parser("all", help="Ejecuta simulate -> build -> test -> package")

    args = parser.parse_args()
    if args.cmd == "sync":
        cmd_sync(args)
        return 0
    if args.cmd == "retrain":
        cmd_retrain(args)
        return 0
    if args.cmd == "watch":
        cmd_watch(args)
        return 0
    if args.cmd == "trl5-eval":
        cmd_trl5_eval(args)
        return 0
    if args.cmd == "control-eval":
        cmd_control_eval(args)
        return 0
    if args.cmd == "twin-status":
        cmd_twin_status(args)
        return 0
    if args.cmd == "simulate":
        cmd_simulate(args)
        return 0
    if args.cmd == "build":
        cmd_build(args)
        return 0
    if args.cmd == "test":
        return cmd_test(args)
    if args.cmd == "package":
        cmd_package(args)
        return 0
    if args.cmd == "serve":
        cmd_serve(args)
        return 0
    if args.cmd == "all":
        cmd_simulate(args)
        cmd_build(args)
        rc = cmd_test(args)
        if rc != 0:
            print("[all] Pruebas fallaron; abortando empaquetado.", file=sys.stderr)
            return rc
        cmd_package(args)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
