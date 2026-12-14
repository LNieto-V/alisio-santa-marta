"""Sombra Digital Nivel 2 (TRL 6) para ingesta horaria continua del nodo real ESP32-S3 / LoRaWAN."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any, Dict, List


def _g_factor(rh_pct: float, kappa: float = 0.38) -> float:
    aw = min(max(float(rh_pct) / 100.0, 0.0), 0.97)
    if rh_pct < 85.0:
        return 1.0 + 0.15 * aw
    return 1.0 + (1.0 / 1.65) * kappa * aw / max(1.0 - aw, 1e-6)


def _read_jsonl(log_path: Path) -> List[Dict[str, Any]]:
    if not log_path.exists():
        return []
    out: List[Dict[str, Any]] = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            out.append(json.loads(s))
        except json.JSONDecodeError:
            continue
    return out


def _compute_link_status(last_ts_iso: str | None) -> Dict[str, Any]:
    if not last_ts_iso:
        return {"estado_enlace": "esperando_primer_paquete", "latencia_min": None}
    try:
        t_pkt = dt.datetime.fromisoformat(last_ts_iso.replace("Z", "+00:00"))
        if t_pkt.tzinfo is None:
            t_pkt = t_pkt.replace(tzinfo=dt.timezone.utc)
        delta_min = (dt.datetime.now(dt.timezone.utc) - t_pkt).total_seconds() / 60.0
    except ValueError:
        return {"estado_enlace": "en_linea", "latencia_min": 0.0}

    if delta_min <= 90.0:
        st = "en_linea"
    elif delta_min <= 180.0:
        st = "latencia_alta"
    else:
        st = "desconectado"
    return {"estado_enlace": st, "latencia_min": round(max(delta_min, 0.0), 1)}


def _build_state_from_entries(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not entries:
        return {
            "trl_objetivo": 6,
            "fecha_meta": "2026-12-22",
            "device_id": "alisio-unimag-01",
            "estado_enlace": "esperando_primer_paquete",
            "latencia_min": None,
            "total_paquetes": 0,
            "ultimo_paquete": None,
            "resumen_alertas": {"alertas_reales": 0, "falsas_bloqueadas": 0, "cortes_bms": 0},
            "recientes": [],
        }

    last = entries[-1]
    link = _compute_link_status(last.get("timestamp"))
    return {
        "trl_objetivo": 6,
        "fecha_meta": "2026-12-22",
        "device_id": last.get("device_id", "alisio-unimag-01"),
        "estado_enlace": link["estado_enlace"],
        "latencia_min": link["latencia_min"],
        "total_paquetes": len(entries),
        "ultimo_paquete": last,
        "resumen_alertas": {
            "alertas_reales": sum(1 for e in entries if e.get("decision") == "alerta_real"),
            "falsas_bloqueadas": sum(1 for e in entries if e.get("decision") == "falsa_bloqueada"),
            "cortes_bms": sum(1 for e in entries if not e.get("bms_activo", True)),
        },
        "recientes": entries[-24:],
    }


def build_initial_twin_state(log_path: Path, twin_json: Path) -> Dict[str, Any]:
    """Construye o refresca gemelo_trl6.json a partir de telemetria_nodo.jsonl."""
    entries = _read_jsonl(log_path)
    state = _build_state_from_entries(entries)
    twin_json.parent.mkdir(parents=True, exist_ok=True)
    twin_json.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    return state


def ingest_telemetry(packet: Dict[str, Any], log_path: Path, twin_json: Path) -> Dict[str, Any]:
    """Ingesta un paquete horario del ESP32-S3/LoRaWAN, aplica Brisa + histéresis + BMS y persiste."""
    entries = _read_jsonl(log_path)
    prev_alerta = bool(entries[-1].get("alerta_lora", False)) if entries else False
    prev_bms = bool(entries[-1].get("bms_activo", True)) if entries else True

    pm_raw = float(packet["pm25_raw"])
    rh = float(packet["rh_pct"])
    v_bat = float(packet["v_bat"])
    g = _g_factor(rh)
    pm_corr = round(pm_raw / max(g, 1e-6), 2)

    # Relé LoRaWAN con histéresis 35 / 32 ug/m3
    if not prev_alerta and pm_corr >= 35.0:
        alerta_lora = True
    elif prev_alerta and pm_corr <= 32.0:
        alerta_lora = False
    else:
        alerta_lora = prev_alerta

    # Relé BMS con histéresis 3.30 / 3.65 V
    if prev_bms and v_bat <= 3.30:
        bms_activo = False
    elif not prev_bms and v_bat >= 3.65:
        bms_activo = True
    else:
        bms_activo = prev_bms

    if alerta_lora:
        decision = "alerta_real"
    elif pm_raw >= 35.0:
        decision = "falsa_bloqueada"
    else:
        decision = "reposo"

    ts = str(packet.get("timestamp") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
    entry = {
        "device_id": str(packet.get("device_id", "alisio-unimag-01")),
        "timestamp": ts,
        "pm25_raw": round(pm_raw, 2),
        "rh_pct": round(rh, 1),
        "g_rh": round(g, 3),
        "pm25_corregido": pm_corr,
        "v_bat": round(v_bat, 3),
        "rssi_dbm": packet.get("rssi_dbm", -95),
        "alerta_lora": alerta_lora,
        "bms_activo": bms_activo,
        "decision": decision,
        "simulado": bool(packet.get("simulado", False)),
    }

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    entries.append(entry)
    state = _build_state_from_entries(entries)
    twin_json.parent.mkdir(parents=True, exist_ok=True)
    twin_json.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    return state
