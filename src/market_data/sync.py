from src.market_data.database import (
    initialize_market_database,
    get_market_tickers
)

from src.market_data.downloader import download_ticker


BENCHMARKS = [
    "SPY",
    "QQQ",
    "^VIX"
]

def sync_market_data(full_refresh=False):
    initialize_market_database()
    stock_tickers = get_market_tickers()

    tickers = sorted(
        set(stock_tickers + BENCHMARKS)
    )

    print(f"\nMarket Data Synchronization")
    print(f"Total tickers: {len(tickers)}")

    report = []

    for ticker in tickers:
        try:
            result = download_ticker(
                ticker,
                full_refresh=full_refresh
            )

        except Exception as error:
            result = {
                "ticker": ticker,
                "status": "ERROR",
                "rows": 0,
                "error": str(error)
            }

        report.append(result)

        print(
            f"{result['ticker']}: "
            f"{result['status']} "
            f"({result['rows']} rows)"
        )

    successful = sum(
        1 for item in report
        if item["status"] == "OK"
    )

    failed = len(report) - successful

    print("\nSynchronization summary")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    return report
