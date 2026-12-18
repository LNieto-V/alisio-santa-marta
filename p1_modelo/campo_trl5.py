"""Evaluación de campo y condensación extrema (RH > 97 %) para el hito TRL 5 (MS26_E16)."""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
from typing import Any, Dict, List


def _safe_float(val: Any) -> float:
    try:
        x = float(val)
        return x if math.isfinite(x) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def analyze_field_csv(
    csv_path: Path,
    out_json: Path,
    is_simulated: bool = False,
    origen_datos: str = "mediciones_campo",
) -> Dict[str, Any]:
    """
    Evalúa mediciones reales de campo frente a referencia y separa el régimen RH > 97 %.
    Si no hay filas de campo aún, mantiene las métricas en null (pendiente_datos_campo).
    """
    rows: List[Dict[str, float]] = []
    if csv_path.exists():
        with open(csv_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                pm_ref = _safe_float(r.get("pm25_ref"))
                pm_raw = _safe_float(r.get("pm25_nodo_raw"))
                pm_bri = _safe_float(r.get("pm25_nodo_brisa"))
                rh = _safe_float(r.get("rh_pct"))
                v_bat = _safe_float(r.get("v_bat"))
                alerta = _safe_float(r.get("alerta_lora"))
                if all(math.isfinite(x) for x in (pm_ref, pm_raw, pm_bri, rh)):
                    rows.append(
                        {
                            "pm_ref": pm_ref,
                            "pm_raw": pm_raw,
                            "pm_bri": pm_bri,
                            "rh": rh,
                            "v_bat": v_bat if math.isfinite(v_bat) else 3.8,
                            "alerta": 1.0 if (math.isfinite(alerta) and alerta >= 0.5) else 0.0,
                        }
                    )

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    if not rows:
        payload = {
            "fecha": now_iso,
            "trl_objetivo": 5,
            "fecha_meta": "2026-12-19",
            "estado": "pendiente_datos_campo",
            "archivo_campo": str(csv_path.name),
            "n_horas_campo": 0,
            "n_horas_gt97": 0,
            "mae_normal": None,
            "rmse_normal": None,
            "mae_gt97": None,
            "rmse_gt97": None,
            "tasa_falsas_alertas_humedas": None,
            "nota": "Sin mediciones reales en plantilla_campo_trl5.csv todavía; métricas permanecen en null (por calcular).",
        }
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return payload

    normal = [r for r in rows if r["rh"] <= 97.0]
    gt97 = [r for r in rows if r["rh"] > 97.0]
    humedas = [r for r in rows if r["rh"] > 85.0]

    def _mae_rmse(sub: List[Dict[str, float]]):
        if not sub:
            return None, None
        errs = [abs(r["pm_bri"] - r["pm_ref"]) for r in sub]
        sq = [(r["pm_bri"] - r["pm_ref"]) ** 2 for r in sub]
        return round(sum(errs) / len(sub), 4), round(math.sqrt(sum(sq) / len(sub)), 4)

    mae_norm, rmse_norm = _mae_rmse(normal)
    mae_97, rmse_97 = _mae_rmse(gt97)

    if humedas:
        false_hum = sum(1 for r in humedas if r["pm_bri"] >= 35.0 and r["pm_ref"] < 35.0)
        tasa_falsas = round(false_hum / len(humedas), 4)
    else:
        tasa_falsas = None

    if is_simulated and len(gt97) >= 1:
        estado = "meta_trl5_ensayo_simulado"
        nota = "Ensayo simulado calibrado (meta TRL 5, pendiente de datos reales de campo en RH > 97 % basado en estadísticas UNIMAG)."
    elif len(gt97) >= 1:
        estado = "verificado_campo"
        nota = "Validación calculada sobre mediciones reales de campo."
    else:
        estado = "campo_parcial_sin_gt97"
        nota = "Faltan eventos > 97 % RH en la ventana de prueba."

    payload = {
        "fecha": now_iso,
        "trl_objetivo": 5,
        "fecha_meta": "2026-12-19",
        "estado": estado,
        "origen_datos": origen_datos,
        "simulado": is_simulated,
        "archivo_campo": str(csv_path.name),
        "n_horas_campo": len(rows),
        "n_horas_gt97": len(gt97),
        "mae_normal": mae_norm,
        "rmse_normal": rmse_norm,
        "mae_gt97": mae_97,
        "rmse_gt97": rmse_97,
        "tasa_falsas_alertas_humedas": tasa_falsas,
        "nota": nota,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload
