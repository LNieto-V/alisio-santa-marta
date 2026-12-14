"""Referente externo de literatura: Manwell & McGowan (1993), modelo KiBaM clásico."""

from __future__ import annotations

from p1_modelo.models.brisa_v0 import PARAMS_V0, rhs_coupled
from p1_modelo.registry import ModelVersion, register

mv_manwell = ModelVersion(
    id="lit-Manwell1993",
    semver="1993.1.0",
    rhs=rhs_coupled,
    params=dict(PARAMS_V0),
    ecuaciones=(
        "dq1/dt = -(k/c)*q1 + (k/(1-c))*q2 + I_harv - I_base; "
        "dq2/dt = (k/c)*q1 - (k/(1-c))*q2 (carga base constante sin corte BMS ni ráfagas LoRaWAN)."
    ),
    supuestos=[
        "Batería de dos pozos (carga disponible q1 y retenida q2) con conductancia interna k.",
        "Consumo eléctrico constante I_base sin histéresis BMS ni transmisiones por evento.",
    ],
    cambios="Referente clásico KiBaM de Manwell & McGowan (1993) para contrastar la autonomía sin histéresis.",
    fuente=(
        "Manwell, J. F., & McGowan, J. G. (1993). Lead acid battery storage model for hybrid "
        "energy systems. Solar Energy, 50(5), 399–405. "
        "https://doi.org/10.1016/0038-092X(93)90060-2"
    ),
)
mv_manwell.opt_mode = "piecewise"
mv_manwell.control_mode = "raw_y"
mv_manwell.use_bms = False
mv_manwell.use_lora_events = False

register(mv_manwell)
