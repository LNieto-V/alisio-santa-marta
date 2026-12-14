"""Prueba de integración del tablero ensamblado Alisio_by_VeltSystem_E16.html."""

import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
HTML_PATH = BASE_DIR / "p3_dashboard" / "Alisio_by_VeltSystem_E16.html"


class TestP3Build(unittest.TestCase):
    def test_html_ensamblado_valido_y_sin_residuos(self):
        self.assertTrue(HTML_PATH.exists(), f"No existe {HTML_PATH}")
        txt = HTML_PATH.read_text(encoding="utf-8")
        self.assertIn("ALISIO_BUNDLE", txt)
        self.assertIn("Alisio by VeltSystem", txt)
        self.assertIn("PROTOPIA", txt)
        self.assertNotIn("{{", txt)
        self.assertNotIn("MS26_S16", txt)


if __name__ == "__main__":
    unittest.main()
