"""Estimate EV charging time and grid energy; no external packages required."""
import argparse
import math


def estimate(capacity, start, target, power, efficiency):
    values = (capacity, start, target, power, efficiency)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("Todos los valores deben ser finitos.")
    if capacity <= 0 or power <= 0 or not 0 < efficiency <= 1:
        raise ValueError("Capacidad y potencia deben ser positivas; eficiencia entre 0 y 1.")
    if not 0 <= start < target <= 100:
        raise ValueError("Los porcentajes deben cumplir 0 ≤ inicial < final ≤ 100.")
    battery = capacity * (target - start) / 100
    grid = battery / efficiency
    return battery, grid, grid / power


def main():
    parser = argparse.ArgumentParser(description="Estimación simplificada de carga de un vehículo eléctrico")
    parser.add_argument("--bateria", type=float, required=True, help="Capacidad utilizable en kWh")
    parser.add_argument("--inicio", type=float, required=True, help="Carga inicial en porcentaje")
    parser.add_argument("--fin", type=float, required=True, help="Carga final en porcentaje")
    parser.add_argument("--potencia", type=float, required=True, help="Potencia de entrada constante en kW")
    parser.add_argument("--eficiencia", type=float, default=0.90, help="Fracción de energía que llega a la batería (por defecto 0.90)")
    parser.add_argument("--tarifa", type=float, help="Precio por kWh de energía de red en la moneda elegida")
    args = parser.parse_args()
    try:
        battery, grid, hours = estimate(args.bateria, args.inicio, args.fin, args.potencia, args.eficiencia)
    except ValueError as error:
        parser.error(str(error))
    if args.tarifa is not None and (not math.isfinite(args.tarifa) or args.tarifa < 0):
        parser.error("La tarifa debe ser finita y no negativa.")
    print(f"Energía a la batería: {battery:.2f} kWh")
    print(f"Energía desde la red: {grid:.2f} kWh")
    print(f"Tiempo estimado: {hours:.2f} h")
    if args.tarifa is not None:
        print(f"Costo estimado: {grid * args.tarifa:.2f} unidades monetarias")


if __name__ == "__main__":
    main()
