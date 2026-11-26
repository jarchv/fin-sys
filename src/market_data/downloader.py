from datetime import datetime, timezone, timedelta

import pandas as pd
import yfinance as yf

from src.market_data.database import (
    get_latest_market_date,
    save_market_prices
)

def download_ticker(ticker, full_refresh=False):
    """
    Descarga precios diarios ajustados.

    Primera descarga: últimos 10 años.
    Actualizaciones: últimos días para capturar
    nuevas sesiones y posibles correcciones.
    """

    latest_date = get_latest_market_date(ticker)

    if full_refresh or latest_date is None:
        download_args = {"period": "10y"}
    else:
        start_date = (
            pd.Timestamp(latest_date) - timedelta(days=7)
        ).strftime("%Y-%m-%d")

        download_args = {"start": start_date}

    data = yf.download(
        ticker,
        interval="1d",
        auto_adjust=True,
        progress=False,
        threads=False,
        **download_args
    )

    if data.empty:
        return {
            "ticker": ticker,
            "status": "No data",
            "rows": 0
        }

    # Compatibilidad con columnas MultiIndex
    # de distintas versiones de yfinance.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    required_columns = [
        "Open", "High", "Low", "Close", "Volume"
    ]

    missing = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"{ticker}: columnas faltantes: {missing}"
        )

    data = data[required_columns].copy()

    # Normalizar fechas
    data.index = pd.to_datetime(data.index)

    if data.index.tz is not None:
        data.index = data.index.tz_localize(None)

    data.index = data.index.normalize()

    # Validar precios
    data = data.dropna(
        subset=["Open", "High", "Low", "Close"]
    )

    data = data[
        (data["Open"] > 0) &
        (data["High"] > 0) &
        (data["Low"] > 0) &
        (data["Close"] > 0)
    ]

    data = data[~data.index.duplicated(keep="last")]

    downloaded_at = datetime.now(
        timezone.utc
    ).isoformat()

    saved_rows = save_market_prices(
        ticker,
        data,
        downloaded_at
    )

    return {
        "ticker": ticker,
        "status": "OK",
        "rows": saved_rows
    }
