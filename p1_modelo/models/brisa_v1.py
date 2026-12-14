"""Brisa v1: planta física + filtro higroscópico κ-Köhler en el borde (DLinear int8 ESP32-S3)."""

from __future__ import annotations

from p1_modelo.models.brisa_v0 import PARAMS_V0, rhs_coupled
from p1_modelo.registry import ModelVersion, register

PARAMS_V1 = dict(PARAMS_V0)
PARAMS_V1["E_inf_uJ"] = (6.40, "uJ", 0.1, 100.0)

mv_brisa_v1 = ModelVersion(
    id="brisa-v1",
    semver="1.0.0",
    rhs=rhs_coupled,
    params=PARAMS_V1,
    ecuaciones=(
        "dC/dt = P*a*C_out - (a+kd)*C; "
        "y_opt = g(RH)*C; C_hat = y_opt / g(RH); "
        "dq1/dt = -(k/c)*q1 + (k/(1-c))*q2 + I_net; "
        "Alerta LoRaWAN sobre C_hat corregido (>= theta_al, histéresis 35/32 ug/m^3)."
    ),
    supuestos=[
        "Cámara del sensor bien mezclada (Nazaroff ODE).",
        "Corrección higroscópica κ-Köhler inversa ejecutada en el ESP32-S3 (6.40 uJ/inferencia).",
        "Truncamiento de humedad en RH = 97 % (condensación extrema pendiente para TRL 5).",
        "Capacidad KiBaM constante en v1.",
    ],
    cambios=(
        "Respecto a brisa-v0: incorpora compuerta de corrección higroscópica en el borde "
        "(dispara el relé LoRaWAN sobre C_hat = y_opt/g(RH) en lugar de y_opt crudo), "
        "eliminando falsas alertas en madrugadas húmedas (> 85 % RH)."
    ),
    fuente="propio",
)
mv_brisa_v1.opt_mode = "piecewise"
mv_brisa_v1.control_mode = "corrected"
mv_brisa_v1.use_bms = True
mv_brisa_v1.use_lora_events = True

register(mv_brisa_v1)
