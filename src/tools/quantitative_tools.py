from typing import Any
from langchain_core.tools import tool

from src.portfolio.database import get_latest_statistics


STAT_COLUMNS = [
    "ticker",
    "total_gain",
    "expected_value",
    "volume",
    "avg_holding_days",
    "virtual_gain_after_sold",
    "win_count",
    "loss_count",
    "win_sum",
    "loss_sum",
    "win_rate",
    "profit_factor",
    "roi",
    "snapshot_at"
]

@tool
def get_stock_statistics(tickers: list[str]) -> dict[str, Any]:
    """
    Obtiene las estadísticas cuantitativas mas recientes
    de una o varias acciones operadas por el usuario.

    Si tickers está vacío, devuelve todas las acciones.
    No realiza cálculos ni modifica los datos originales.
    """

    requested = list(dict.fromkeys(
        ticker.strip().upper()
        for ticker in tickers
        if ticker.strip()
    ))

    rows = get_latest_statistics()

    stocks = []

    for row in rows:
        data = dict(zip(STAT_COLUMNS, row))
        if not requested or data["ticker"] in requested:
            stocks.append(data)

    found = {stock["ticker"] for stock in stocks}

    return {
        "stocks": stocks,
        "not_found": [
            ticker for ticker in requested
            if ticker not in found
        ],
        "total_found": len(stocks)
    }
