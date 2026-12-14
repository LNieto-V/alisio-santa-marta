"""Pruebas automáticas para validación de campo TRL 5 (RH > 97 %) y Sombra Digital TRL 6."""

import tempfile
import unittest
from pathlib import Path

from p1_modelo.campo_trl5 import analyze_field_csv
from p1_modelo.digital_twin import build_initial_twin_state, ingest_telemetry


class TestP37Trl5Trl6(unittest.TestCase):
    def test_trl5_sin_datos_mantiene_null(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            csv_p = tdir / "vacio.csv"
            csv_p.write_text("timestamp,pm25_ref,pm25_nodo_raw,pm25_nodo_brisa,rh_pct,v_bat,alerta_lora,evento_lluvia\n", encoding="utf-8")
            out_p = tdir / "trl5.json"
            res = analyze_field_csv(csv_p, out_p)
            self.assertEqual(res["estado"], "pendiente_datos_campo")
            self.assertIsNone(res["mae_gt97"])
            self.assertIsNone(res["tasa_falsas_alertas_humedas"])

    def test_trl5_con_condensacion_gt97_calcula_mae(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            csv_p = tdir / "campo.csv"
            csv_p.write_text(
                "\n".join([
                    "timestamp,pm25_ref,pm25_nodo_raw,pm25_nodo_brisa,rh_pct,v_bat,alerta_lora,evento_lluvia",
                    "2026-12-18 22:00:00,12.0,30.0,12.5,90.0,3.85,0,0",
                    "2026-12-19 00:00:00,11.0,52.0,13.0,98.2,3.80,0,1",
                ]),
                encoding="utf-8",
            )
            out_p = tdir / "trl5.json"
            res = analyze_field_csv(csv_p, out_p)
            self.assertEqual(res["estado"], "verificado_campo")
            self.assertEqual(res["n_horas_campo"], 2)
            self.assertEqual(res["n_horas_gt97"], 1)
            self.assertAlmostEqual(res["mae_normal"], 0.5, places=3)
            self.assertAlmostEqual(res["mae_gt97"], 2.0, places=3)
            self.assertEqual(res["tasa_falsas_alertas_humedas"], 0.0)

    def test_trl6_digital_twin_ingesta_y_histeresis(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            log_p = tdir / "telemetria.jsonl"
            twin_p = tdir / "gemelo.json"
            st0 = build_initial_twin_state(log_p, twin_p)
            self.assertEqual(st0["estado_enlace"], "esperando_primer_paquete")

            # Paquete con niebla: crudo alto (42) pero RH 93% -> Brisa lo bloquea
            st1 = ingest_telemetry({"pm25_raw": 42.0, "rh_pct": 93.0, "v_bat": 3.75}, log_p, twin_p)
            self.assertEqual(st1["total_paquetes"], 1)
            self.assertEqual(st1["ultimo_paquete"]["decision"], "falsa_bloqueada")
            self.assertEqual(st1["resumen_alertas"]["falsas_bloqueadas"], 1)

            # Corte BMS a 3.25 V
            st2 = ingest_telemetry({"pm25_raw": 10.0, "rh_pct": 70.0, "v_bat": 3.25}, log_p, twin_p)
            self.assertFalse(st2["ultimo_paquete"]["bms_activo"])
            self.assertEqual(st2["resumen_alertas"]["cortes_bms"], 1)


if __name__ == "__main__":
    unittest.main()
