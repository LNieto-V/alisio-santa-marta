"""Referente externo de literatura: Petters & Kreidenweis (2007), κ-Köhler continuo."""

from __future__ import annotations

from p1_modelo.models.brisa_v0 import PARAMS_V0, rhs_coupled
from p1_modelo.registry import ModelVersion, register

mv_petters = ModelVersion(
    id="lit-Petters2007",
    semver="2007.1.0",
    rhs=rhs_coupled,
    params=dict(PARAMS_V0),
    ecuaciones=(
        "g(RH) = 1 + (rho_w/rho_p) * kappa * aw / (1 - aw), aw = min(RH/100, 0.97) "
        "en todo el rango de humedad (sin tramo lineal bajo 85 %)."
    ),
    supuestos=[
        "Crecimiento higroscópico continuo de parámetro único κ = 0.38 en todo RH.",
        "Sin conmutación por tramos en RH = 85 %.",
        "Regla de envío LoRaWAN sobre lectura óptica y_opt sin compensación.",
    ],
    cambios="Implementación fiel del factor de crecimiento κ-Köhler continuo de Petters & Kreidenweis (2007).",
    fuente=(
        "Petters, M. D., & Kreidenweis, S. M. (2007). A single parameter representation of "
        "hygroscopic growth and cloud condensation nucleus activity. Atmospheric Chemistry and "
        "Physics, 7(8), 1961–1971. https://doi.org/10.5194/acp-7-1961-2007"
    ),
)
mv_petters.opt_mode = "continuous_kappa"
mv_petters.control_mode = "raw_y"
mv_petters.use_bms = True
mv_petters.use_lora_events = True

register(mv_petters)
