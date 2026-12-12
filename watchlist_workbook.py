"""Создать рабочую книгу для списка наблюдения по акциям."""
from argparse import ArgumentParser
from pathlib import Path
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("tickers", nargs="+", help="Тикеры для списка наблюдения.")
    parser.add_argument("--output", type=Path, default=Path("watchlist.xlsx"))
    args = parser.parse_args()
    tickers = list(dict.fromkeys(ticker.strip().upper() for ticker in args.tickers))
    if not all(re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]{0,15}", ticker) for ticker in tickers):
        parser.error("Некорректный формат тикера.")
    book = Workbook()
    sheet = book.active
    sheet.title = "Список наблюдения"
    sheet.append(("Тикер", "Объём", "Доходность", "Дата входа", "Цель 1", "Цель 2", "Цель 3"))
    for ticker in tickers:
        sheet.append((ticker,))
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="243553")
        cell.alignment = Alignment(horizontal="center")
        sheet.column_dimensions[cell.column_letter].width = 16
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = sheet.dimensions
    book.save(args.output)
    print(f"Записано: {args.output}")


if __name__ == "__main__":
    main()
