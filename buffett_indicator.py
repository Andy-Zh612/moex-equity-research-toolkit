"""Рассчитать отношение капитализации рынка к годовому номинальному ВВП."""
from argparse import ArgumentParser
from math import isfinite


def ratio(market_cap: float, annual_gdp: float) -> float:
    if not all(isfinite(x) and x > 0 for x in (market_cap, annual_gdp)):
        raise ValueError("Капитализация и годовой ВВП должны быть положительными.")
    return 100 * market_cap / annual_gdp


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--market-cap", type=float, required=True, help="Капитализация в выбранных единицах валюты.")
    parser.add_argument("--gdp", type=float, required=True, help="Годовой номинальный ВВП в тех же единицах.")
    parser.add_argument("--as-of", required=True, help="Дата капитализации и период ВВП.")
    args = parser.parse_args()
    try:
        value = ratio(args.market_cap, args.gdp)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{args.as_of}: капитализация / ВВП = {value:.2f}%")


if __name__ == "__main__":
    main()
