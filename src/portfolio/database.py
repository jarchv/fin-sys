import sqlite3

from pathlib import Path
from contextlib import closing

# Location of root directory of the project
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "investment.db"

def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)
    return connection

def initialize_database():
    with closing(get_connection()) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS stock_statistics (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    ticker TEXT NOT NULL,

                    total_gain REAL,
                    expected_value REAL,
                    volume REAL,
                    avg_holding_days REAL,
                    virtual_gain_after_sold REAL,

                    win_count INTEGER,
                    loss_count INTEGER,

                    win_sum REAL,
                    loss_sum REAL,

                    win_rate REAL,
                    profit_factor REAL,
                    roi REAL,

                    snapshot_at TEXT NOT NULL,

                    UNIQUE(ticker, snapshot_at)
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_stock_statistics_ticker
                ON stock_statistics(ticker, snapshot_at)
            """)


def get_statistics_count():

    with closing(get_connection()) as connection:
        result = connection.execute("""
            SELECT COUNT(*)
            FROM stock_statistics
        """).fetchone()

        return result[0]

def get_latest_statistics():
    with closing(get_connection()) as connection:
        rows = connection.execute("""
            SELECT
                s.ticker,
                s.total_gain,
                s.expected_value,
                s.volume,
                s.avg_holding_days,
                s.virtual_gain_after_sold,
                s.win_count,
                s.loss_count,
                s.win_sum,
                s.loss_sum,
                s.win_rate,
                s.profit_factor,
                s.roi,
                s.snapshot_at
            FROM stock_statistics s
            INNER JOIN (
                SELECT ticker, MAX(snapshot_at) AS latest_snapshot
                FROM stock_statistics
                GROUP BY ticker
            ) latest
                ON s.ticker = latest.ticker
                AND s.snapshot_at = latest.latest_snapshot
            ORDER BY s.ticker
        """).fetchall()

    return rows

def get_latest_statistics_by_ticker():
    with closing(get_connection()) as connection:
        rows = connection.execute("""
            SELECT
                s.ticker,
                s.total_gain,
                s.expected_value,
                s.volume,
                s.avg_holding_days,
                s.virtual_gain_after_sold,
                s.win_count,
                s.loss_count,
                s.win_sum,
                s.loss_sum,
                s.win_rate,
                s.profit_factor,
                s.roi
            FROM stock_statistics s
            INNER JOIN (
                SELECT ticker, MAX(snapshot_at) AS latest_snapshot
                FROM stock_statistics
                GROUP BY ticker
            ) latest
                ON s.ticker = latest.ticker
                AND s.snapshot_at = latest.latest_snapshot
        """).fetchall()

    return {
        row[0]: row[1:]
        for row in rows
    }