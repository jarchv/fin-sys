from src.portfolio.google_sheets import read_range
from math import isclose
from src.portfolio.database import get_latest_statistics_by_ticker

def parse_number(value):
    if value is None or value == "":
        return None
    if isinstance(value, str) and value.startswith("#"):
        return None
    return float(value)

def parse_integer(value):
    if value is None or value == "":
        return None
    if isinstance(value, str) and value.startswith("#"):
        return None
    return int(float(value))

def parse_percentage(value):
    if value is None or value == "":
        return None
    if isinstance(value, str) and value.startswith("#"):
        return None
    return float(value.replace("%",""))/100.

def transform_statistics_row(row):

    return {
        "ticker": row[0],
        "total_gain": parse_number(row[1]),
        "expected_value": parse_number(row[2]),
        "volume": parse_number(row[3]),
        "avg_holding_days": parse_number(row[4]),
        "virtual_gain_after_sold": parse_number(row[5]),
        "win_count": parse_integer(row[6]),
        "loss_count": parse_integer(row[7]),
        "win_sum": parse_number(row[8]),
        "loss_sum": parse_number(row[9]),
        "win_rate": parse_percentage(row[10]),
        "profit_factor": parse_number(row[11]),
        "roi": parse_percentage(row[12])
    }


from datetime import datetime, timezone

from src.portfolio.database import get_connection


def save_statistics(records):
    snapshot_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as connection:
        for record in records:
            connection.execute("""
                INSERT INTO stock_statistics (
                    ticker,
                    total_gain,
                    expected_value,
                    volume,
                    avg_holding_days,
                    virtual_gain_after_sold,
                    win_count,
                    loss_count,
                    win_sum,
                    loss_sum,
                    win_rate,
                    profit_factor,
                    roi,
                    snapshot_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record["ticker"],
                record["total_gain"],
                record["expected_value"],
                record["volume"],
                record["avg_holding_days"],
                record["virtual_gain_after_sold"],
                record["win_count"],
                record["loss_count"],
                record["win_sum"],
                record["loss_sum"],
                record["win_rate"],
                record["profit_factor"],
                record["roi"],
                snapshot_at
            ))

def statistics_changed(current, previous):
    fields = [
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
        "roi"
    ]

    for field in fields:
        current_value = current[field]
        previous_value = previous[fields.index(field)]

        if current_value is None or previous_value is None:
            if current_value != previous_value:
                return True
        elif not isclose(
            current_value,
            previous_value,
            rel_tol=1e-9,
            abs_tol=1e-9
        ):
            return True

    return False

def sync_stock_statistics(spreadsheet_id, range_name):
    rows = read_range(spreadsheet_id,range_name)

    if not rows:
        print("No data found in Google Sheets.")
        return

    data_rows = rows[1:]

    # Get last snapshot 
    latest_statistics = get_latest_statistics_by_ticker()

    data_rows = rows[1:]
    records_to_save = []
    valid_count = 0
    unchanged_count = 0
    new_count = 0
    modified_count = 0
    skipped_count = 0

    for row in data_rows:
        if not row or not row[0].strip():
            skipped_count += 1
            continue

        ticker = row[0].strip()

        if len(row) != 13:
            print(f"Invalid row skipped: {ticker}")
            skipped_count += 1
            continue

        valid_count += 1
        currect_record = transform_statistics_row(row)
        previous_record = latest_statistics.get(ticker)

        if previous_record is None:
            records_to_save.append(currect_record)
            new_count += 1
            continue

        elif statistics_changed(currect_record, previous_record):
            records_to_save.append(currect_record)
            modified_count += 1
        else:
            unchanged_count += 1
    if records_to_save:
        save_statistics(records_to_save)

    print("\nSynchronization report")
    print(f"Rows received: {len(rows) - 1}")
    print(f"Valid stocks: {valid_count}")
    print(f"New stocks: {new_count}")
    print(f"Modified stocks: {modified_count}")
    print(f"Unchanged stocks: {unchanged_count}")
    print(f"Skipped rows: {skipped_count}")