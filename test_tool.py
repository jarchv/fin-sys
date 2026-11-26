from src.tools.quantitative_tools import get_stock_statistics

result = get_stock_statistics.invoke({
    "tickers": ["ADBE", "AMD"]
})

print(result)