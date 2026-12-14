"""P3.3 · Contraste con literatura: valida citas en .bib y reproducción física de lit-*."""

import re
import unittest
from pathlib import Path
import numpy as np

from p1_modelo.models import load_all_models
from p1_modelo.solver import _compute_g_rh, extract_param_defaults, simulate_node

BASE_DIR = Path(__file__).resolve().parents[1]
BIB_PATH = BASE_DIR / "p3_dashboard" / "literatura" / "referencias_MS26_E16.bib"


class TestP33Literatura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = load_all_models()
        cls.bib_txt = BIB_PATH.read_text(encoding="utf-8")

    def test_citas_lit_verificadas_en_bib(self):
        lit_models = [mv for vid, mv in self.reg.items() if vid.startswith("lit-")]
        self.assertGreaterEqual(len(lit_models), 2)
        for mv in lit_models:
            m = re.search(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", mv.fuente)
            self.assertIsNotNone(m, f"{mv.id} no tiene DOI en fuente")
            doi = m.group(0)
            self.assertIn(doi, self.bib_txt, f"DOI {doi} de {mv.id} no está en {BIB_PATH.name}")

    def test_reproduccion_petters2007_monotonia(self):
        mv = self.reg["lit-Petters2007"]
        p = extract_param_defaults(mv)
        g_vals = [_compute_g_rh(rh, p, mode="continuous_kappa") for rh in (40, 60, 80, 90, 95, 97)]
        self.assertTrue(all(g_vals[i] < g_vals[i + 1] for i in range(len(g_vals) - 1)))
        self.assertGreater(g_vals[0], 1.0)

    def test_reproduccion_manwell1993_conservacion_carga(self):
        mv = self.reg["lit-Manwell1993"]
        p = extract_param_defaults(mv)
        t = np.linspace(0.0, 24.0, 49)
        res = simulate_node(mv, t, np.full_like(t, 10.0), np.full_like(t, 70.0), np.zeros_like(t))
        q_tot = res["q1"] + res["q2"]
        self.assertTrue(np.all(q_tot >= 0.0))
        self.assertTrue(np.all(q_tot <= p["Q_max"] + 1e-9))
        self.assertTrue(np.all(res["alerta"] == 0))


if __name__ == "__main__":
    unittest.main()
