"""Auto-entrenador continuo Ridge-ARX (t+1h) sin fuga cronológica con compuerta Champion/Challenger."""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

from p1_modelo.sisaire_sync import _parse_any_ts

FEATURE_NAMES = [
    "pm25_t",
    "pm25_t_1",
    "rh_pct_t",
    "temp_c_t",
    "rglobal_wm2_t",
    "sin_hour",
    "cos_hour",
]


def _safe_float(val: Any) -> float:
    try:
        x = float(val)
        return x if math.isfinite(x) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def build_causal_arx_dataset(csv_path: Path) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """Construye ventanas causales estrictas (0 NaN) para predecir pm25(t+1h)."""
    rows: List[Tuple[dt.datetime, float, float, float, float]] = []
    with open(csv_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = _parse_any_ts(r.get("timestamp", ""))
            if d is None:
                continue
            rows.append(
                (
                    d,
                    _safe_float(r.get("pm25")),
                    _safe_float(r.get("rh_pct")),
                    _safe_float(r.get("temp_c")),
                    _safe_float(r.get("rglobal_wm2")),
                )
            )
    rows.sort(key=lambda x: x[0])

    xs, ys, ts_out = [], [], []
    for i in range(1, len(rows) - 1):
        d_prev, pm_prev, _, _, _ = rows[i - 1]
        d_curr, pm_curr, rh_curr, temp_curr, rg_curr = rows[i]
        d_next, pm_next, _, _, _ = rows[i + 1]

        # Verificar continuidad horaria estricta (sin saltos ni NaNs)
        if abs((d_curr - d_prev).total_seconds() - 3600.0) > 60.0:
            continue
        if abs((d_next - d_curr).total_seconds() - 3600.0) > 60.0:
            continue

        vals = (pm_curr, pm_prev, rh_curr, temp_curr, rg_curr, pm_next)
        if not all(math.isfinite(v) for v in vals):
            continue

        ang = 2.0 * math.pi * (d_curr.hour / 24.0)
        xs.append([pm_curr, pm_prev, rh_curr, temp_curr, rg_curr, math.sin(ang), math.cos(ang)])
        ys.append(pm_next)
        ts_out.append(d_curr.isoformat())

    return np.asarray(xs, dtype=float), np.asarray(ys, dtype=float), ts_out


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    err = y_pred - y_true
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    ss_res = float(np.sum(err ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "r2": round(r2, 4)}


def retrain_ridge_arx(data_real_dir: Path, model_path: Path, lam: float = 10.0) -> Dict[str, Any]:
    """Reentrena Ridge-ARX (t+1h) sobre UNIMAG (70/30) + TAYRONA 0-shot con compuerta Champion/Challenger."""
    X_uni, y_uni, ts_uni = build_causal_arx_dataset(data_real_dir / "unimag_horario.csv")
    X_tay, y_tay, _ = build_causal_arx_dataset(data_real_dir / "tayrona_horario.csv")

    if len(X_uni) < 20:
        raise ValueError(f"Muestras insuficientes en UNIMAG para reentrenar: {len(X_uni)}")

    n_train = int(0.70 * len(X_uni))
    X_tr, y_tr = X_uni[:n_train], y_uni[:n_train]
    X_te, y_te = X_uni[n_train:], y_uni[n_train:]

    mu = np.mean(X_tr, axis=0)
    sd = np.std(X_tr, axis=0, ddof=0)
    sd[sd < 1e-8] = 1.0

    Z_tr = (X_tr - mu) / sd
    Z_te = (X_te - mu) / sd
    Z_tay = (X_tay - mu) / sd

    Phi_tr = np.column_stack([np.ones(len(Z_tr)), Z_tr])
    Phi_te = np.column_stack([np.ones(len(Z_te)), Z_te])
    Phi_tay = np.column_stack([np.ones(len(Z_tay)), Z_tay])

    I_reg = np.eye(Phi_tr.shape[1])
    I_reg[0, 0] = 0.0  # no regularizar sesgo
    w = np.linalg.solve(Phi_tr.T @ Phi_tr + lam * I_reg, Phi_tr.T @ y_tr)

    yhat_tr = np.maximum(Phi_tr @ w, 0.0)
    yhat_te = np.maximum(Phi_te @ w, 0.0)
    yhat_tay = np.maximum(Phi_tay @ w, 0.0)

    m_tr = _metrics(y_tr, yhat_tr)
    m_te = _metrics(y_te, yhat_te)
    m_tay = _metrics(y_tay, yhat_tay)

    prev_data: Dict[str, Any] = {}
    if model_path.exists():
        try:
            prev_data = json.loads(model_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            prev_data = {}

    prev_mae = prev_data.get("metricas", {}).get("UNIMAG_Test", {}).get("mae")
    promovido = (prev_mae is None) or (m_te["mae"] <= float(prev_mae) + 1e-6)

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    run_entry = {
        "fecha": now_iso,
        "n_train": int(len(X_tr)),
        "n_test": int(len(X_te)),
        "n_tayrona": int(len(X_tay)),
        "mae_test": m_te["mae"],
        "mae_tayrona": m_tay["mae"],
        "r2_tayrona": m_tay["r2"],
        "decision": "promovido" if promovido else "retenido_anterior",
    }
    historial = list(prev_data.get("historial", []))
    historial.append(run_entry)
    historial = historial[-15:]

    if promovido:
        champion_weights = [round(float(x), 6) for x in w]
        champion_mu = [round(float(x), 6) for x in mu]
        champion_sd = [round(float(x), 6) for x in sd]
        champion_metrics = {
            "UNIMAG_Train": m_tr,
            "UNIMAG_Test": m_te,
            "TAYRONA_0shot": m_tay,
        }
    else:
        champion_weights = prev_data["pesos"]
        champion_mu = prev_data["scaler"]["mean"]
        champion_sd = prev_data["scaler"]["std"]
        champion_metrics = prev_data["metricas"]

    payload = {
        "modelo": "Ridge_ARX_continuo",
        "horizonte": "t+1h",
        "lambda": lam,
        "ultima_actualizacion": now_iso,
        "decision_ultima": run_entry["decision"],
        "rango_unimag": {"inicio": ts_uni[0], "fin": ts_uni[-1], "muestras_validas": int(len(X_uni))},
        "features": FEATURE_NAMES,
        "pesos": champion_weights,
        "scaler": {"mean": champion_mu, "std": champion_sd},
        "metricas": champion_metrics,
        "metricas_candidato": {"UNIMAG_Train": m_tr, "UNIMAG_Test": m_te, "TAYRONA_0shot": m_tay},
        "historial": historial,
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload
