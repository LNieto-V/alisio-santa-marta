"""P3.4 · Métricas y artefactos: verificación ×2, robustez h vs h/2, histéresis y esquema metricas.json."""

import csv
import json
import math
import unittest
from pathlib import Path
import numpy as np

from p1_modelo.models import load_all_models
from p1_modelo.solver import analytical_equilibrium_pm25, extract_param_defaults, simulate_node

BASE_DIR = Path(__file__).resolve().parents[1]
METRICAS_PATH = BASE_DIR / "p3_dashboard" / "data" / "metricas.json"
VENTANA_CSV = BASE_DIR / "data" / "reales" / "ventana_real_unimag_7d.csv"


class TestP34Metricas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = load_all_models()
        with open(VENTANA_CSV, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        cls.ds = {
            "t_h": [float(r["t_h"]) for r in rows],
            "c_out": [float(r["pm25_sisaire"]) for r in rows],
            "rh_pct": [float(r["rh_pct"]) for r in rows],
            "g_wm2": [float(r["rglobal_wm2"]) for r in rows],
        }

    def test_verificacion_x2_analitica_vs_rk4(self):
        mv = self.reg["brisa-v1"]
        p = extract_param_defaults(mv)
        t_eq = np.linspace(0.0, 48.0, 97)
        res = simulate_node(mv, t_eq, np.full_like(t_eq, 20.0), np.full_like(t_eq, 60.0), np.full_like(t_eq, 300.0))
        c_star = analytical_equilibrium_pm25(20.0, p)
        self.assertLess(abs(res["C"][-1] - c_star), 1e-3)

    def test_robustez_paso_h_vs_h2(self):
        mv = self.reg["brisa-v1"]
        r_h = simulate_node(mv, self.ds["t_h"], self.ds["c_out"], self.ds["rh_pct"], self.ds["g_wm2"], dt=0.05)
        r_h2 = simulate_node(mv, self.ds["t_h"], self.ds["c_out"], self.ds["rh_pct"], self.ds["g_wm2"], dt=0.025)
        self.assertLess(float(np.max(np.abs(r_h["V_bat"] - r_h2["V_bat"]))), 0.01)

    def test_metricas_json_valido_sin_nan(self):
        data = json.loads(METRICAS_PATH.read_text(encoding="utf-8"))
        self.assertIn("versiones", data)
        self.assertIn("brisa-v0", data["versiones"])
        self.assertIn("brisa-v1", data["versiones"])
        v0 = data["versiones"]["brisa-v0"]
        v1 = data["versiones"]["brisa-v1"]
        self.assertTrue(math.isfinite(v1["error"]["valor"]))
        self.assertLess(v1["error"]["valor"], v1["error"]["umbral"])
        self.assertGreater(v1["tiempo"]["t50_ms"], 0.0)
        self.assertEqual(v1["robustez"]["R"], 1.0)
        self.assertGreater(v0["error"]["mae_alerta_rh85_ug_m3"], v1["error"]["mae_alerta_rh85_ug_m3"])
        self.assertLess(v1["error"]["mae_alerta_rh85_ug_m3"], 1e-6)
        self.assertNotEqual(v0["error"]["mae_vbat_vs_simulink"], v1["error"]["mae_vbat_vs_simulink"])
        self.assertIsNotNone(data["validacion_trl5"]["condensacion_gt97_ensayo"])
        self.assertTrue(math.isfinite(data["validacion_trl5"]["condensacion_gt97_ensayo"]))
        self.assertIsNotNone(data.get("validacion_matlab_v1"))
        self.assertLess(data["validacion_matlab_v1"]["brisa_v1"]["mae_Vbat_vs_python"], 0.01)
        self.assertIsNone(data["pendientes_trl5"]["degradacion_bateria_termica"])

        # Due diligence T3: tabla maestra de datos y falsas alarmas mensuales realistas
        self.assertIn("datos_fuente", data)
        est = {e["estacion"]: e for e in data["datos_fuente"]["estaciones"]}
        self.assertIn("UNIMAG", est)
        self.assertIn("TAYRONA", est)
        self.assertGreater(est["UNIMAG"]["horas_2025"], 0)
        self.assertGreater(est["TAYRONA"]["horas_2025"], 0)
        self.assertGreaterEqual(len(data["datos_fuente"]["variables"]), 5)

        for st in ("unimag", "tayrona"):
            u35 = {r["theta_ug_m3"]: r for r in data["utilidad_umbrales"][st]}[35]
            self.assertLess(u35["falsas_alertas_v1"], u35["falsas_alertas_v0"])
            self.assertEqual(u35["falsas_alertas_evitadas"], u35["falsas_alertas_v0"] - u35["falsas_alertas_v1"])
            self.assertIn(st, data["utilidad_mensual"])
            self.assertGreater(data["utilidad_mensual"][st]["n_horas_2025"], 0)
            self.assertGreaterEqual(data["utilidad_mensual"][st]["evitadas_2025"], 0)


if __name__ == "__main__":
    unittest.main()
