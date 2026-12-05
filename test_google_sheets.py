import os
from src.portfolio.google_sheets import read_range
from dotenv import load_dotenv

from src.portfolio.database import (
    initialize_database,
    get_statistics_count,
    get_latest_statistics
)
from src.portfolio.sync import sync_stock_statistics

def main():
    # Get the spreadsheet ID and range from environment variables or hardcode them here
    load_dotenv()

    spreadsheet_id = os.getenv("GOOGLE_SPREADSHEET_ID")
    range_name = os.getenv("RANGE_NAME")

    sync_stock_statistics(spreadsheet_id, range_name)

    print("\nTotal de registros:", get_statistics_count())
    print("\nPrimeras 10 acciones:")

    for stock in get_latest_statistics():
        print(stock)

if __name__ == "__main__":
    main()