"""Brisa v1.2: planta física + filtro higroscópico + periodo de envío adaptativo FPIC."""

from __future__ import annotations

from p1_modelo.control_fpic import build_fpic_config
from p1_modelo.models.brisa_v0 import rhs_coupled
from p1_modelo.models.brisa_v1 import PARAMS_V1
from p1_modelo.registry import ModelVersion, register

_CFG = build_fpic_config()

PARAMS_V1_2 = dict(PARAMS_V1)
PARAMS_V1_2["T_min_min"] = (_CFG["T_min_min"], "min", 5.0, 60.0)
PARAMS_V1_2["T_max_min"] = (_CFG["T_max_min"], "min", 30.0, 240.0)
PARAMS_V1_2["T_star_min"] = (round(_CFG["T_star_min"], 4), "min", 15.0, 120.0)
PARAMS_V1_2["N_fpic"] = (_CFG["N_default"], "-", 0.0, 15.0)
PARAMS_V1_2["K_T_fpic"] = (round(_CFG["K_T"], 4), "min/Ah", 1.0, 500.0)
PARAMS_V1_2["soc_star"] = (_CFG["soc_star"], "-", 0.30, 0.90)
PARAMS_V1_2["t_act_min"] = (_CFG["t_act_min"], "min", 0.5, 15.0)

mv_brisa_v1_2 = ModelVersion(
    id="brisa-v1.2",
    semver="1.2.0",
    rhs=rhs_coupled,
    params=PARAMS_V1_2,
    ecuaciones=(
        "dC/dt = P*a*C_out - (a+kd)*C; "
        "y_opt = g(RH)*C; C_hat = y_opt / g(RH); "
        "dq1/dt = -(k/c)*q1 + (k/(1-c))*q2 + I_net; "
        "Mapa diario Poincare q(k+1)=P(q(k), T(k)); "
        "T(k) = (T_hat(q(k)) + N*T*)/(N+1) (FPIC, Angulo & Taborda 2017)."
    ),
    supuestos=[
        "Cámara del sensor bien mezclada (Nazaroff ODE).",
        "Corrección higroscópica κ-Köhler inversa ejecutada en el ESP32-S3 (6.40 uJ/inferencia).",
        "Periodo de envío periódico LoRaWAN T(k) actualizado diariamente vía FPIC en el mapa de carga.",
        "Truncamiento de humedad en RH = 97 % (meta TRL 5 pendiente de campo real).",
    ],
    cambios=(
        "Respecto a brisa-v1: añade control por inducción al punto fijo (FPIC) sobre el periodo "
        "de envío LoRaWAN T(k) para sostener el balance de carga en semanas nubladas sin cortes BMS."
    ),
    fuente="propio",
)
mv_brisa_v1_2.opt_mode = "piecewise"
mv_brisa_v1_2.control_mode = "corrected"
mv_brisa_v1_2.use_bms = True
mv_brisa_v1_2.use_lora_events = True
mv_brisa_v1_2.adaptive_period = True

register(mv_brisa_v1_2)
