import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "carga_vehiculo"))
from estimar import estimate


class ProyectosTest(unittest.TestCase):
    def test_calculo_carga(self):
        battery, grid, hours = estimate(60, 20, 80, 7.2, 0.9)
        self.assertAlmostEqual(battery, 36)
        self.assertAlmostEqual(grid, 40)
        self.assertAlmostEqual(hours, 40 / 7.2)

    def test_carga_rechaza_entrada_invalida(self):
        for args in [(60, 80, 20, 7, .9), (60, 20, 80, 7, 0), (float('nan'), 0, 80, 7, .9)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                estimate(*args)

    def test_csv_identifica_tension_fuera_de_rango(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "datos.csv"
            path.write_text("nodo,voltaje_pu\na,1.0\nb,0.94\n", encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "revision_tensiones/revisar.py"), str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("b: 0.9400 pu", result.stdout)

    @unittest.skipUnless(importlib.util.find_spec("opendssdirect"), "OpenDSSDirect.py no está instalado")
    def test_comparacion_de_escenarios(self):
        script = ROOT / "modelo_opendss/comparar.py"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "resultados.csv"
            result = subprocess.run([sys.executable, str(script), "--salida", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = {row["escenario"]: row for row in csv.DictReader(f)}
            self.assertEqual(len(rows), 5)
            self.assertAlmostEqual(float(rows["base"]["incremento_perdidas_kw"]), 0.0)
            self.assertGreater(float(rows["b2_300"]["perdidas_kw"]), float(rows["b1_300"]["perdidas_kw"]))
            self.assertLess(float(rows["b2_300"]["tension_min_pu"]), float(rows["b1_300"]["tension_min_pu"]))
            self.assertGreater(float(rows["b1_300"]["corriente_max_a"]), float(rows["base"]["corriente_max_a"]))
            bad = Path(temp) / "mal.csv"
            bad.write_text("escenario,barra,potencia_kw\nx,barra2,nan\n", encoding="utf-8")
            rejected = subprocess.run([sys.executable, str(script), "--escenarios", str(bad), "--salida", str(Path(temp) / "bad_out.csv")], capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertFalse((Path(temp) / "bad_out.csv").exists())
            same = subprocess.run([sys.executable, str(script), "--escenarios", str(bad), "--salida", str(bad)], capture_output=True, text=True)
            self.assertNotEqual(same.returncode, 0)
            self.assertIn("nan", bad.read_text(encoding="utf-8"))

    @unittest.skipUnless(importlib.util.find_spec("opendssdirect"), "OpenDSSDirect.py no está instalado")
    def test_flujo_y_exportacion(self):
        result = subprocess.run([sys.executable, str(ROOT / "modelo_opendss/simular.py")], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        path = ROOT / "modelo_opendss/resultados"
        def read(name):
            with (path / name).open(encoding="utf-8", newline="") as f:
                return {row["nodo"]: float(row["voltaje_pu"]) for row in csv.DictReader(f)}
        base, charging = read("base.csv"), read("con_cargadores.csv")
        self.assertEqual(base.keys(), charging.keys())
        self.assertLess(min(charging.values()), min(base.values()))
        checked = subprocess.run([sys.executable, str(ROOT / "revision_tensiones/revisar.py"), str(path / "con_cargadores.csv")], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn("Registros: 9", checked.stdout)


if __name__ == "__main__":
    unittest.main()
