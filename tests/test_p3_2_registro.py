"""P3.2 · Registro sano y selector: valida p1_modelo/registry.py y compare_versions."""

import csv
import unittest
from pathlib import Path
import numpy as np

from p1_modelo.models import load_all_models
from p1_modelo.solver import compare_versions, simulate_node

BASE_DIR = Path(__file__).resolve().parents[1]
VENTANA_CSV = BASE_DIR / "data" / "reales" / "ventana_real_unimag_7d.csv"


def _load_ds():
    with open(VENTANA_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {
        "t_h": [float(r["t_h"]) for r in rows],
        "c_out": [float(r["pm25_sisaire"]) for r in rows],
        "rh_pct": [float(r["rh_pct"]) for r in rows],
        "g_wm2": [float(r["rglobal_wm2"]) for r in rows],
    }


class TestP32Registro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = load_all_models()
        cls.ds = _load_ds()

    def test_todas_versiones_corren_sin_nan_o_inf(self):
        self.assertGreaterEqual(len(self.reg), 4)
        for vid, mv in self.reg.items():
            res = simulate_node(mv, self.ds["t_h"], self.ds["c_out"], self.ds["rh_pct"], self.ds["g_wm2"])
            for k, arr in res.items():
                self.assertTrue(np.all(np.isfinite(arr)), f"{vid} produjo NaN/inf en {k}")

    def test_comparador_identidad_y_diferencia_v0_v1(self):
        for vid in self.reg:
            same = compare_versions(vid, vid, self.ds)
            self.assertLess(same["overall_max_diff"], 1e-12, f"{vid} vs {vid} no dio 0")

        diff = compare_versions("brisa-v0", "brisa-v1", self.ds)
        self.assertGreater(diff["max_abs_diff"]["alerta"], 0.0)


if __name__ == "__main__":
    unittest.main()
