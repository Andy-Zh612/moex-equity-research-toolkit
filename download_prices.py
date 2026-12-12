"""Выгрузить нескорректированные цены закрытия одного тикера в CSV."""
from argparse import ArgumentParser
from pathlib import Path


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("ticker")
    parser.add_argument("--start", required=True, help="Дата начала, ГГГГ-ММ-ДД.")
    parser.add_argument("--end", required=True, help="Исключающая дата окончания, ГГГГ-ММ-ДД.")
    parser.add_argument("--output", type=Path, default=Path("downloaded-prices.csv"))
    args = parser.parse_args()

    try:
        import yfinance as yf
    except ImportError:
        parser.error("Установите yfinance отдельно: python -m pip install yfinance.")
    data = yf.download(args.ticker, start=args.start, end=args.end, interval="1d",
                       auto_adjust=False, progress=False)
    if data.empty or "Close" not in data:
        parser.error("Источник не вернул цены закрытия по заданным параметрам.")
    close = data["Close"]
    if getattr(close, "ndim", 1) == 2:
        close = close.iloc[:, 0]
    close.dropna().rename("close").to_csv(args.output, index_label="date")
    print(f"Записано: {args.output}")


if __name__ == "__main__":
    main()
