"""P3.8 · Control adaptativo FPIC (brisa-v1.2): punto fijo, verificación ×2, KiBaM 2×2 y robustez."""

import json
import unittest
from pathlib import Path

import numpy as np

from p1_modelo.control_fpic import (
    analytical_eigenvalue,
    build_fpic_config,
    kibam_2x2_jacobian_max_eig,
    numerical_eigenvalue,
    poincare_charge_step,
    t_fpic_law,
)
from p1_modelo.models import load_all_models
from p1_modelo.solver import compare_versions

BASE_DIR = Path(__file__).resolve().parents[1]
CONTROL_JSON = BASE_DIR / "p3_dashboard" / "data" / "control_fpic.json"
MATLAB_FPIC_JSON = BASE_DIR / "p3_dashboard" / "data" / "validacion_matlab_fpic.json"
LAMINA_C1 = BASE_DIR / "p2_atlas" / "laminas" / "C1_control_fpic_vs_base.png"


class TestP38ControlFpic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = load_all_models()
        cls.cfg = build_fpic_config()

    def test_brisa_v1_2_registrado_y_distinto_de_v1(self):
        self.assertIn("brisa-v1.2", self.reg)
        self.assertEqual(self.reg["brisa-v1.2"].semver, "1.2.0")

        import csv
        with (BASE_DIR / "data" / "reales" / "ventana_real_unimag_7d.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        ds = {
            "t_h": [float(r["t_h"]) for r in rows],
            "c_out": [float(r["pm25_sisaire"]) for r in rows],
            "rh_pct": [float(r["rh_pct"]) for r in rows],
            "g_wm2": [float(r["rglobal_wm2"]) for r in rows],
        }
        diff = compare_versions("brisa-v1", "brisa-v1.2", ds)
        self.assertGreater(diff["max_abs_diff"]["V_bat"], 1e-4)
        self.assertEqual(diff["max_abs_diff"]["alerta"], 0.0)

    def test_punto_fijo_preservado_y_verificacion_x2(self):
        q_star = self.cfg["q_star"]
        t_eq = t_fpic_law(q_star, self.cfg)
        self.assertAlmostEqual(t_eq, self.cfg["T_star_min"], places=6)

        q_next, _, bms_next, _ = poincare_charge_step(q_star, t_eq, self.cfg["Q_harv_nom"], self.cfg)
        self.assertTrue(bms_next)
        self.assertAlmostEqual(q_next, q_star, places=6)

        for n_val in (0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 10.0):
            la = analytical_eigenvalue(n_val, self.cfg)
            ln = numerical_eigenvalue(n_val, self.cfg)
            self.assertLess(abs(la - ln), 1e-5, f"Falla verificación ×2 para N={n_val}")

        self.assertLess(abs(analytical_eigenvalue(self.cfg["N_default"], self.cfg)), 1.0)
        self.assertLess(kibam_2x2_jacobian_max_eig(self.cfg["N_default"], self.cfg), 1.0)

    def test_artefactos_y_metricas_control_fpic(self):
        self.assertTrue(CONTROL_JSON.exists(), f"No existe {CONTROL_JSON}")
        self.assertTrue(LAMINA_C1.exists(), f"No existe {LAMINA_C1}")
        self.assertGreater(LAMINA_C1.stat().st_size, 10_000)

        data = json.loads(CONTROL_JSON.read_text(encoding="utf-8"))
        fpic_res = data["series"]["fpic"]["resumen"]
        p_res = data["series"]["clasico_p"]["resumen"]
        base_res = data["series"]["base_fijo_rapido"]["resumen"]

        self.assertGreater(base_res["cortes_bms"], 0)
        self.assertEqual(fpic_res["cortes_bms"], 0)
        self.assertLess(fpic_res["std_T_min"], p_res["std_T_min"])

        # En 6/7 escenarios de robustez ±20 % (incluyendo nominal y variaciones ±20 % de Q_tx/T*), FPIC evita cortes BMS
        self.assertGreaterEqual(data["robustez_20pct"]["fpic"]["casos_ok"], 6)
        self.assertEqual(data["robustez_20pct"]["base_fijo_rapido"]["casos_ok"], 0)
        det = {r["caso"]: r for r in data["robustez_20pct"]["fpic"]["detalle"]}
        for caso in ("nominal", "solar_+20", "qtx_-20", "qtx_+20", "tstar_-20", "tstar_+20"):
            self.assertTrue(det[caso]["ok"], f"FPIC falló en {caso}")

        # FPIC adaptativo (S6: T*(k) estimado con EMA) alcanza 7/7 sin cortes BMS
        self.assertIn("fpic_adaptativo", data["series"])
        adapt_res = data["series"]["fpic_adaptativo"]["resumen"]
        self.assertEqual(adapt_res["cortes_bms"], 0)
        self.assertEqual(adapt_res["dias_apagado_bms"], 0)
        self.assertIsNotNone(fpic_res["t_recup_dias"])
        self.assertIsNotNone(adapt_res["t_recup_dias"])
        self.assertEqual(data["robustez_20pct"]["fpic_adaptativo"]["casos_ok"], 7)

        # Robustez ante ruido ±30 mV y retardo de 1 día + verificación h vs h/2 en KiBaM 2×2
        self.assertLess(data["verificacion_x2"]["kibam_2x2_diff_h_h2"], 1e-4)
        for st in ("fpic", "fpic_adaptativo"):
            for r in data["robustez_ruido_retardo"][st]:
                self.assertTrue(r["ok"], f"{st} falló en {r['caso']}")

        # Paridad Python <-> MATLAB R2026b para control FPIC y FPIC-A
        self.assertTrue(MATLAB_FPIC_JSON.exists(), f"No existe {MATLAB_FPIC_JSON}")
        mat = json.loads(MATLAB_FPIC_JSON.read_text(encoding="utf-8"))
        self.assertLess(mat["max_abs_diff_soc_fpic"], 0.02)
        self.assertLess(mat["max_abs_diff_soc_adapt"], 0.02)
        self.assertEqual(mat["cortes_s6_adapt_matlab"], 0)


if __name__ == "__main__":
    unittest.main()
