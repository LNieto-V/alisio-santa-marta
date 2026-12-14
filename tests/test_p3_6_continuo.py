"""Pruebas de ingesta SISAIRE y auto-entrenamiento continuo Ridge-ARX."""

import json
import math
import tempfile
import unittest
from pathlib import Path

from p1_modelo.auto_trainer import retrain_ridge_arx
from p1_modelo.sisaire_sync import pivot_sisaire_records

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_REAL_DIR = BASE_DIR / "data" / "reales"
HTML_PATH = BASE_DIR / "p3_dashboard" / "Alisio_by_VeltSystem_E16.html"


class TestP36Continuo(unittest.TestCase):
    def test_pivot_sisaire_records_filtra_fisica_y_ordena(self):
        sample = [
            {"nombre_est": "UNIMAG", "msfl_code": "PM2.5", "med_concentracion_estandar": "14.2", "med_fecha_inicio": "2025-12-31 22:00:00"},
            {"nombre_est": "UNIMAG", "msfl_code": "PM2.5", "med_concentracion_estandar": "9999", "med_fecha_inicio": "2025-12-31 22:00:00"},
            {"nombre_est": "UNIMAG", "msfl_code": "HAire2", "med_concentracion_estandar": "88.5", "med_fecha_inicio": "2025-12-31 21:00:00"},
            {"nombre_est": "TAYRONA", "msfl_code": "PM2.5", "med_concentracion_estandar": "11.0", "med_fecha_inicio": "2025-12-31 22:00:00"},
        ]
        rows = pivot_sisaire_records(sample, "UNIMAG")
        self.assertEqual(len(rows), 2)
        self.assertLess(rows[0]["_dt"], rows[1]["_dt"])
        self.assertEqual(rows[0]["rh_pct"], 88.5)
        self.assertEqual(rows[1]["pm25"], 14.2)

    def test_retrain_ridge_arx_champion_challenger(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "modelo_continuo.json"
            res1 = retrain_ridge_arx(DATA_REAL_DIR, out_path)
            self.assertEqual(res1["decision_ultima"], "promovido")
            self.assertTrue(math.isfinite(res1["metricas"]["UNIMAG_Test"]["mae"]))
            self.assertTrue(math.isfinite(res1["metricas"]["TAYRONA_0shot"]["r2"]))

            res2 = retrain_ridge_arx(DATA_REAL_DIR, out_path)
            self.assertEqual(len(res2["historial"]), 2)
            self.assertIn(res2["decision_ultima"], ("promovido", "retenido_anterior"))

    def test_html_incluye_flujo_continuo(self):
        txt = HTML_PATH.read_text(encoding="utf-8")
        self.assertIn("pipeline_status", txt)
        self.assertIn("modelo_continuo", txt)
        self.assertIn('id="live"', txt)


if __name__ == "__main__":
    unittest.main()
