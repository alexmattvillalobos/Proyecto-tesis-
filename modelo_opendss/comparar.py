"""Compare independent snapshot scenarios on the synthetic two-line feeder."""
import argparse
import csv
import math
import re
from pathlib import Path

try:
    import opendssdirect as dss
except ImportError:
    raise SystemExit("Instale la dependencia: python -m pip install OpenDSSDirect.py==0.9.4")

HERE = Path(__file__).resolve().parent
MODEL = HERE / "red_sintetica.dss"
DEFAULT_CASES = HERE / "escenarios.csv"
DEFAULT_OUTPUT = HERE / "resultados" / "comparacion.csv"


def read_cases(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"escenario", "barra", "potencia_kw"}.issubset(reader.fieldnames):
            raise ValueError("Se requieren las columnas escenario, barra y potencia_kw.")
        cases, seen = [], set()
        for line, row in enumerate(reader, 2):
            name = (row.get("escenario") or "").strip()
            bus = (row.get("barra") or "").strip().lower()
            try:
                power = float(row.get("potencia_kw") or "")
            except ValueError:
                raise ValueError(f"Línea {line}: potencia inválida.") from None
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name) or name.lower() == "base":
                raise ValueError(f"Línea {line}: identificador inválido o reservado (base).")
            if name.lower() in seen:
                raise ValueError(f"Línea {line}: identificador repetido.")
            if bus not in {"barra1", "barra2"} or not math.isfinite(power) or power <= 0:
                raise ValueError(f"Línea {line}: barra debe ser barra1 o barra2; potencia finita y positiva.")
            seen.add(name.lower())
            cases.append((name, bus, power))
    if not cases:
        raise ValueError("El archivo no contiene escenarios.")
    return cases


def solve(name, bus=None, power=0):
    dss.Text.Command(f'compile "{MODEL}"')
    if bus:
        # The bus is checked against a fixed allow-list before it reaches OpenDSS.
        dss.Text.Command(f"edit load.cargadores bus1={bus} kw={power:.12g} enabled=yes")
    dss.Solution.Solve()
    if not dss.Solution.Converged():
        raise RuntimeError(f"No convergió el escenario {name}.")
    nodes, values = dss.Circuit.AllNodeNames(), dss.Circuit.AllBusMagPu()
    if not nodes or len(nodes) != len(values) or not all(math.isfinite(v) and v > 0 for v in values):
        raise RuntimeError(f"Tensiones inválidas en el escenario {name}.")
    node, minimum = min(zip(nodes, values), key=lambda pair: pair[1])
    max_deviation = max(abs(1.0 - v) for v in values)
    largest_current, line_name = -1.0, ""
    for line in ("tramo1", "tramo2"):
        if dss.Circuit.SetActiveElement(f"Line.{line}") < 0:
            raise RuntimeError(f"No existe la línea {line}.")
        currents = dss.CktElement.CurrentsMagAng()
        for current in currents[::2]:
            if current > largest_current:
                largest_current, line_name = current, line
    return {"escenario": name, "barra": bus or "-", "potencia_kw": power,
            "tension_min_pu": minimum, "nodo_min": node,
            "desviacion_max_pu": max_deviation, "perdidas_kw": dss.Circuit.Losses()[0] / 1000,
            "corriente_max_a": largest_current, "linea_max": line_name}


def main():
    parser = argparse.ArgumentParser(description="Comparar escenarios sintéticos de carga de VE")
    parser.add_argument("--escenarios", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--salida", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        if args.escenarios.resolve() == args.salida.resolve():
            raise ValueError("El archivo de salida debe ser distinto del archivo de escenarios.")
        cases = read_cases(args.escenarios)
        results = [solve("base")] + [solve(name, bus, power) for name, bus, power in cases]
        base = results[0]
        for row in results:
            row["incremento_perdidas_kw"] = row["perdidas_kw"] - base["perdidas_kw"]
            row["cambio_tension_min_pu"] = row["tension_min_pu"] - base["tension_min_pu"]
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        with args.salida.open("w", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print("Escenario       Barra       kW      Vmin (pu)    Pérdidas (kW)   I máx. (A)")
    for row in results:
        print(f"{row['escenario']:<15} {row['barra']:<8} {row['potencia_kw']:>6.0f}     {row['tension_min_pu']:.6f}          {row['perdidas_kw']:.3f}          {row['corriente_max_a']:.2f}")
    print(f"Tabla guardada en: {args.salida}")


if __name__ == "__main__":
    main()
