from contextlib import closing

from src.portfolio.database import get_connection

import pandas as pd

def initialize_market_database():
    with closing(get_connection()) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS market_prices (
                ticker TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER,
                downloaded_at TEXT NOT NULL,

                PRIMARY KEY (ticker, date)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_market_prices_date
            ON market_prices(date)
        """)

        connection.commit()

def get_market_tickers():
    """
    Obtiene los símbolos que aparecen en el historial
    de estadísticas de acciones operadas.
    """
    with closing(get_connection()) as connection:
        rows = connection.execute("""
            SELECT DISTINCT ticker
            FROM stock_statistics
            WHERE ticker IS NOT NULL
              AND TRIM(ticker) != ''
            ORDER BY ticker
        """).fetchall()

    return [row[0] for row in rows]

def get_latest_market_date(ticker):
    with closing(get_connection()) as connection:
        row = connection.execute("""
            SELECT MAX(date)
            FROM market_prices
            WHERE ticker = ?
        """, (ticker,)).fetchone()

    return row[0] if row else None

def save_market_prices(ticker, dataframe, downloaded_at):
    if dataframe.empty:
        return 0

    records = []

    for date, row in dataframe.iterrows():
        records.append((
            ticker,
            date.strftime("%Y-%m-%d"),
            float(row["Open"]),
            float(row["High"]),
            float(row["Low"]),
            float(row["Close"]),
            int(row["Volume"]) if pd.notna(row["Volume"]) else None,
            downloaded_at
        ))

    with closing(get_connection()) as connection:
        connection.executemany("""
            INSERT INTO market_prices (
                ticker,
                date,
                open,
                high,
                low,
                close,
                volume,
                downloaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(ticker, date)
            DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                volume = excluded.volume,
                downloaded_at = excluded.downloaded_at
        """, records)

        connection.commit()

    return len(records)