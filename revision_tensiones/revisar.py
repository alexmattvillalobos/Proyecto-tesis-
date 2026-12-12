"""Summarize per-unit voltages exported to a simple CSV file."""
import argparse
import csv
import math
import sys


def main():
    parser = argparse.ArgumentParser(description="Revisar tensiones por unidad desde un CSV")
    parser.add_argument("archivo", help="CSV con columnas nodo y voltaje_pu")
    parser.add_argument("--minimo", type=float, default=0.95)
    parser.add_argument("--maximo", type=float, default=1.05)
    args = parser.parse_args()
    if not all(math.isfinite(v) for v in (args.minimo, args.maximo)) or args.minimo >= args.maximo:
        parser.error("Los límites deben ser finitos y mínimo debe ser menor que máximo.")
    try:
        with open(args.archivo, encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            if not reader.fieldnames or not {"nodo", "voltaje_pu"}.issubset(reader.fieldnames):
                raise ValueError("El CSV debe contener las columnas nodo y voltaje_pu.")
            rows = []
            for line, row in enumerate(reader, start=2):
                try:
                    node = row["nodo"].strip()
                    voltage = float(row["voltaje_pu"])
                    if not node or not math.isfinite(voltage) or voltage <= 0:
                        raise ValueError()
                except (ValueError, TypeError, AttributeError):
                    raise ValueError(f"Datos inválidos en la línea {line}.") from None
                rows.append((node, voltage))
        if not rows:
            raise ValueError("El archivo no contiene registros.")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(f"Registros: {len(rows)}")
    low = min(rows, key=lambda row: row[1])
    high = max(rows, key=lambda row: row[1])
    print(f"Mínimo: {low[1]:.4f} pu ({low[0]})")
    print(f"Máximo: {high[1]:.4f} pu ({high[0]})")
    outside = [(n, v) for n, v in rows if not args.minimo <= v <= args.maximo]
    print(f"Fuera de [{args.minimo:.4f}, {args.maximo:.4f}] pu: {len(outside)}")
    for node, voltage in outside:
        print(f"  {node}: {voltage:.4f} pu")
    return 0


if __name__ == "__main__":
    sys.exit(main())
