"""Оценить бету акции по синхронным ценам акции и рыночного индекса."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd


def beta_from_prices(prices: pd.DataFrame) -> tuple[float, int]:
    data = prices.loc[:, ["date", "asset", "benchmark"]].copy()
    data["date"] = pd.to_datetime(data["date"], format="%Y-%m-%d", errors="raise")
    data = data.sort_values("date")
    if data["date"].isna().any() or data["date"].duplicated().any():
        raise ValueError("Даты должны быть заполненными и уникальными.")
    prices_only = data[["asset", "benchmark"]].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(prices_only.to_numpy()).all() or (prices_only <= 0).any().any():
        raise ValueError("Цены должны быть конечными и положительными.")
    returns = prices_only.pct_change(fill_method=None).iloc[1:]
    if len(returns) < 3 or returns["benchmark"].var() == 0:
        raise ValueError("Нужно не менее трёх сопоставимых доходностей и изменяющийся индекс.")
    value = returns["asset"].cov(returns["benchmark"]) / returns["benchmark"].var()
    return float(value), len(returns)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=Path, help="CSV с колонками date, asset, benchmark.")
    args = parser.parse_args()
    try:
        beta, samples = beta_from_prices(pd.read_csv(args.prices))
    except (OSError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Бета: {beta:.4f}. Сопоставимых наблюдений: {samples}.")


if __name__ == "__main__":
    main()
