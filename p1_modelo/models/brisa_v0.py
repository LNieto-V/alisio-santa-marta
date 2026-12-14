"""Brisa v0 (semilla): planta física acoplada sin corrección higroscópica en la regla de envío."""

from __future__ import annotations

from typing import Dict, Sequence
import numpy as np

from p1_modelo.registry import ModelVersion, register

PARAMS_V0: Dict[str, tuple] = {
    "a": (0.35, "1/h", 0.05, 2.0),
    "kd": (0.10, "1/h", 0.01, 1.0),
    "P": (0.90, "-", 0.50, 1.0),
    "rho_w": (1.00, "g/cm^3", 0.99, 1.01),
    "rho_p": (1.65, "g/cm^3", 1.20, 2.20),
    "kappa": (0.38, "-", 0.05, 0.80),
    "alpha_l": (0.15, "-", 0.0, 0.50),
    "RH_sw": (85.0, "%", 70.0, 92.0),
    "Q_max": (3.50, "Ah", 1.0, 10.0),
    "c_kibam": (0.65, "-", 0.30, 0.90),
    "k_kibam": (0.25, "1/h", 0.05, 1.0),
    "V_min": (3.00, "V", 2.80, 3.20),
    "V_max": (4.20, "V", 4.00, 4.30),
    "I_max": (0.28, "A", 0.05, 1.0),
    "G_half": (250.0, "W/m^2", 50.0, 600.0),
    "I_base": (0.012, "A", 0.002, 0.05),
    "I_tx": (0.100, "A", 0.02, 0.25),
    "I_sleep": (0.0005, "A", 0.0001, 0.005),
    "theta_al": (35.0, "ug/m^3", 15.0, 75.0),
    "d_theta": (3.0, "ug/m^3", 0.5, 10.0),
    "V_low": (3.30, "V", 3.05, 3.50),
    "V_high": (3.65, "V", 3.45, 3.90),
    "SoC0": (0.70, "-", 0.10, 1.0),
}


def rhs_coupled(t: float, x: Sequence[float], p: Dict[str, float]) -> np.ndarray:
    """EDO acoplada: microambiente Nazaroff (C) + batería KiBaM de dos pozos (q1, q2)."""
    C, q1, q2 = float(x[0]), float(x[1]), float(x[2])
    a = float(p["a"])
    kd = float(p["kd"])
    P = float(p["P"])
    c_out = float(p.get("_C_out", C))
    dC = P * a * c_out - (a + kd) * C

    c_k = float(p["c_kibam"])
    k_k = float(p["k_kibam"])
    Qmax = float(p["Q_max"])
    I_net = float(p.get("_I_harv", 0.0)) - float(p.get("_I_load", 0.0))
    q_tot = q1 + q2
    if q_tot >= Qmax and I_net > 0.0:
        I_net = 0.0
    elif q_tot <= 0.0 and I_net < 0.0:
        I_net = 0.0

    dq1 = -(k_k / c_k) * q1 + (k_k / (1.0 - c_k)) * q2 + I_net
    dq2 = (k_k / c_k) * q1 - (k_k / (1.0 - c_k)) * q2
    return np.array([dC, dq1, dq2], dtype=float)


mv_brisa_v0 = ModelVersion(
    id="brisa-v0",
    semver="0.1.0",
    rhs=rhs_coupled,
    params=PARAMS_V0,
    ecuaciones=(
        "dC/dt = P*a*C_out - (a+kd)*C; "
        "y_opt = g(RH)*C; "
        "dq1/dt = -(k/c)*q1 + (k/(1-c))*q2 + I_net; "
        "dq2/dt = (k/c)*q1 - (k/(1-c))*q2; "
        "Alerta LoRaWAN sobre y_opt crudo (>= theta_al)."
    ),
    supuestos=[
        "Cámara del sensor bien mezclada (Nazaroff ODE).",
        "Crecimiento higroscópico por tramos con corte en RH = 85 % y truncamiento en 97 %.",
        "Capacidad total KiBaM constante (sin degradación térmica).",
        "Relé LoRaWAN dispara sobre y_opt crudo (sin filtro de humedad).",
    ],
    cambios="Versión semilla calibrada con datos UNIMAG (equivale al modelo Simulink v0).",
    fuente="propio",
)
mv_brisa_v0.opt_mode = "piecewise"
mv_brisa_v0.control_mode = "raw_y"
mv_brisa_v0.use_bms = True
mv_brisa_v0.use_lora_events = True

register(mv_brisa_v0)
