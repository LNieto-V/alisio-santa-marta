"""Ingesta en tiempo real desde SISAIRE (datos.gov.co, dataset g4t8-zkc3) para Santa Marta (47001)."""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

SISAIRE_DATASET_ID = "g4t8-zkc3"
SISAIRE_URL = f"https://www.datos.gov.co/resource/{SISAIRE_DATASET_ID}.json"
MUNICIPIO_SANTA_MARTA = "47001"
ESTACIONES_OBJETIVO = ("UNIMAG", "TAYRONA")
VAR_MAP = {
    "PM2.5": "pm25",
    "HAire2": "rh_pct",
    "RGlobal": "rglobal_wm2",
    "TAire2": "temp_c",
    "VViento": "vviento_ms",
}
CSV_COLS = ["timestamp", "pm25", "rh_pct", "rglobal_wm2", "temp_c", "vviento_ms"]
PHYSICAL_BOUNDS = {
    "pm25": (0.0, 250.0),
    "rh_pct": (10.0, 100.0),
    "temp_c": (10.0, 45.0),
    "rglobal_wm2": (0.0, 1400.0),
    "vviento_ms": (0.0, 40.0),
}


def _parse_any_ts(ts_str: str) -> Optional[dt.datetime]:
    s = (ts_str or "").strip()
    if not s:
        return None
    for fmt in ("%d-%b-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def _format_matlab_ts(d: dt.datetime) -> str:
    """Formatea fecha como '01-Mar-2024 00:00:00' para compatibilidad con MATLAB/CSV existente."""
    return d.strftime("%d-%b-%Y %H:%M:%S")


def fetch_latest_sisaire(
    limit_rows: int = 2000,
    since_iso: Optional[str] = None,
    timeout: int = 20,
) -> List[Dict[str, Any]]:
    """Consulta la API SODA de datos.gov.co (g4t8-zkc3) para UNIMAG y TAYRONA."""
    where = (
        f"codigo_municipio='{MUNICIPIO_SANTA_MARTA}' "
        "AND nombre_est in('UNIMAG','TAYRONA') AND duraci_n <= 120"
    )
    if since_iso:
        where += f" AND med_fecha_inicio >= '{since_iso}'"

    params = {
        "$select": "nombre_est,msfl_code,med_concentracion_estandar,med_fecha_inicio",
        "$where": where,
        "$order": "med_fecha_inicio DESC",
        "$limit": int(limit_rows),
    }
    url = f"{SISAIRE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Alisio-VeltSystem-E16/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pivot_sisaire_records(records: List[Dict[str, Any]], station: str) -> List[Dict[str, Any]]:
    """Agrupa registros crudos de SISAIRE por hora, aplica cotas físicas y ordena cronológicamente."""
    buckets: Dict[dt.datetime, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        if r.get("nombre_est") != station:
            continue
        col = VAR_MAP.get(str(r.get("msfl_code", "")).strip())
        if not col:
            continue
        ts = _parse_any_ts(str(r.get("med_fecha_inicio", "")))
        if ts is None:
            continue
        ts_hour = ts.replace(minute=0, second=0, microsecond=0)
        try:
            val = float(r["med_concentracion_estandar"])
        except (TypeError, ValueError, KeyError):
            continue
        lo, hi = PHYSICAL_BOUNDS[col]
        if math.isfinite(val) and lo <= val <= hi:
            buckets[ts_hour][col].append(val)

    rows: List[Dict[str, Any]] = []
    for ts_hour in sorted(buckets.keys()):
        row: Dict[str, Any] = {"timestamp": _format_matlab_ts(ts_hour), "_dt": ts_hour}
        for col in ("pm25", "rh_pct", "rglobal_wm2", "temp_c", "vviento_ms"):
            vals = buckets[ts_hour].get(col)
            row[col] = round(sum(vals) / len(vals), 4) if vals else "NaN"
        rows.append(row)
    return rows


def _merge_station_csv(csv_path: Path, new_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Fusiona filas nuevas sin duplicar timestamps en el CSV horario de la estación."""
    existing_by_dt: Dict[dt.datetime, Dict[str, Any]] = {}
    if csv_path.exists():
        with open(csv_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d = _parse_any_ts(r.get("timestamp", ""))
                if d is not None:
                    existing_by_dt[d] = {c: r.get(c, "NaN") for c in CSV_COLS}

    added = 0
    for nr in new_rows:
        d = nr["_dt"]
        if d not in existing_by_dt:
            added += 1
        existing_by_dt[d] = {c: nr[c] for c in CSV_COLS}

    ordered = [existing_by_dt[d] for d in sorted(existing_by_dt.keys())]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLS)
        writer.writeheader()
        writer.writerows(ordered)

    last_ts = ordered[-1]["timestamp"] if ordered else None
    recent = [
        {
            "timestamp": r["timestamp"],
            "pm25": None if r["pm25"] == "NaN" else float(r["pm25"]),
            "rh_pct": None if r["rh_pct"] == "NaN" else float(r["rh_pct"]),
            "rglobal_wm2": None if r["rglobal_wm2"] == "NaN" else float(r["rglobal_wm2"]),
            "temp_c": None if r["temp_c"] == "NaN" else float(r["temp_c"]),
        }
        for r in ordered[-48:]
    ]
    return {"total_horas": len(ordered), "nuevas_horas": added, "ultimo_timestamp": last_ts, "recientes_48h": recent}


def sync_sisaire(data_real_dir: Path, status_path: Path, limit_rows: int = 2000) -> Dict[str, Any]:
    """Sincroniza UNIMAG y TAYRONA desde datos.gov.co (o reporta modo offline_cache sin fallar)."""
    now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    station_files = {"UNIMAG": "unimag_horario.csv", "TAYRONA": "tayrona_horario.csv"}

    try:
        records = fetch_latest_sisaire(limit_rows=limit_rows)
        estado = "online_sisaire"
        error_msg = None
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        records = []
        estado = "offline_cache"
        error_msg = str(exc)

    resumen_estaciones: Dict[str, Any] = {}
    for st, fname in station_files.items():
        pivoted = pivot_sisaire_records(records, st) if records else []
        resumen_estaciones[st] = _merge_station_csv(data_real_dir / fname, pivoted)

    payload = {
        "ultima_sincronizacion": now_iso,
        "dataset_id": SISAIRE_DATASET_ID,
        "endpoint": SISAIRE_URL,
        "estado_conexion": estado,
        "error": error_msg,
        "registros_api_recibidos": len(records),
        "estaciones": resumen_estaciones,
    }
    status_path.parent.mkdir(parents=True, exist_ok=True)
    status_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload
