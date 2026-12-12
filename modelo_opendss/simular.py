"""Run two OpenDSS scenarios and export per-node voltage data."""
import csv
from pathlib import Path

try:
    import opendssdirect as dss
except ImportError:
    raise SystemExit("Instale la dependencia: python -m pip install OpenDSSDirect.py")

HERE = Path(__file__).resolve().parent
MODEL = HERE / "red_sintetica.dss"
OUT = HERE / "resultados"


def run(enabled, name):
    # Compiling for each scenario ensures independence from previous circuit state.
    dss.Text.Command(f'compile "{MODEL}"')
    dss.Text.Command(f'edit load.cargadores enabled={"yes" if enabled else "no"}')
    dss.Solution.Solve()
    if not dss.Solution.Converged():
        raise RuntimeError(f"El flujo de potencia no convergió: {name}")
    nodes = dss.Circuit.AllNodeNames()
    voltages = dss.Circuit.AllBusMagPu()
    if not nodes or len(nodes) != len(voltages):
        raise RuntimeError("Los nodos y las tensiones no coinciden; revise el modelo.")
    rows = list(zip(nodes, voltages))
    OUT.mkdir(exist_ok=True)
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["nodo", "voltaje_pu"])
        writer.writerows((node, f"{v:.8f}") for node, v in rows)
    losses_kw = dss.Circuit.Losses()[0] / 1000
    minimum = min(rows, key=lambda row: row[1])
    return minimum, losses_kw


def main():
    print("Red sintética equilibrada, tensión nominal 23 kV")
    for enabled, name in ((False, "base"), (True, "con_cargadores")):
        minimum, losses = run(enabled, name)
        print(f"{name}: mínimo {minimum[1]:.6f} pu ({minimum[0]}); pérdidas activas {losses:.3f} kW")
    print(f"CSV escritos en: {OUT}")


if __name__ == "__main__":
    main()
