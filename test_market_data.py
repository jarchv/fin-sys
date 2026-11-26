from src.market_data.sync import sync_market_data

if __name__ == "__main__":
    report = sync_market_data()

    print("\nDetailed report:")

    for item in report:
        print(item)