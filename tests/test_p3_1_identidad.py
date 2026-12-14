"""P3.1 · Identidad: valida p3_dashboard/data/identidad.json."""

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
IDENTIDAD_PATH = BASE_DIR / "p3_dashboard" / "data" / "identidad.json"


class TestP31Identidad(unittest.TestCase):
    def test_identidad_campos_y_proposito(self):
        data = json.loads(IDENTIDAD_PATH.read_text(encoding="utf-8"))
        for key in ("paquete", "modelo", "dashboard", "usuario", "decision", "proposito", "respaldo"):
            self.assertIn(key, data)
            self.assertIsInstance(data[key], str)
            self.assertTrue(data[key].strip(), f"Campo vacío: {key}")
            self.assertNotIn("POR DEFINIR", data[key].upper())

        palabras = data["proposito"].split()
        self.assertLessEqual(len(palabras), 35, f"Propósito excede 35 palabras: {len(palabras)}")
        self.assertIn("PROTOPIA", data["respaldo"])


if __name__ == "__main__":
    unittest.main()
