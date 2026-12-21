"""P3.5 · Roadmap TRL: valida acumulatividad, existencia real de evidencias e hitos futuros."""

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
TRL_PATH = BASE_DIR / "p3_dashboard" / "data" / "trl.json"


class TestP35Trl(unittest.TestCase):
    def test_trl_acumulativo_y_evidencias_existen(self):
        data = json.loads(TRL_PATH.read_text(encoding="utf-8"))
        actual = int(data["actual"])
        self.assertGreaterEqual(actual, 1)
        evidencias = data["evidencia"]
        for lvl in range(1, actual + 1):
            key = str(lvl)
            self.assertIn(key, evidencias, f"Falta evidencia para TRL {lvl}")
            rel_path = evidencias[key].split("#", 1)[0]
            self.assertTrue((BASE_DIR / rel_path).exists(), f"Archivo de evidencia no existe: {rel_path}")

        hitos = data["hitos"]
        self.assertGreaterEqual(len(hitos), 2)
        for h in hitos:
            self.assertGreater(int(h["trl"]), actual)
            self.assertTrue(h["fecha"].strip())
            self.assertTrue(h["criterio"].strip())
            if int(h["trl"]) == 5:
                self.assertIn("plan_nodo", h)
                self.assertTrue((BASE_DIR / h["plan_nodo"]).exists(), f"Falta plan nodo TRL 5: {h['plan_nodo']}")

        plan = data.get("plan_nodo_trl5")
        self.assertIsNotNone(plan, "Falta plan_nodo_trl5 en trl.json")
        self.assertGreater(plan["costo_total_usd"], 0)
        self.assertGreaterEqual(len(plan["bom"]), 5)
        self.assertGreaterEqual(len(plan["criterios_exito"]), 4)
        self.assertTrue((BASE_DIR / plan["documento"]).exists())


if __name__ == "__main__":
    unittest.main()
