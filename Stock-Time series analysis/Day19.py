import argparse
import csv
from math import isfinite
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description="Analyze stock prices from a CSV.")
    parser.add_argument("csv_path", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent / "stock_data.csv")
    args = parser.parse_args()

    dates, prices = [], []
    try:
        with args.csv_path.open(encoding="utf-8-sig", newline="") as source:
            rows = csv.reader(source)
            next(rows, None)
            for row in rows:
                if len(row) != 2 or not row[0].strip():
                    raise ValueError(f"Malformed row on line {rows.line_num}.")
                date, price = row
                value = float(price)
                if not isfinite(value):
                    raise ValueError(f"Non-finite price on line {rows.line_num}.")
                dates.append(date)
                prices.append(value)
        if not prices:
            raise ValueError("No stock price rows.")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(f"Cannot read prices: {exc}")

    # Three-observation moving average, using the input order.
    window = 3
    moving_avg = [None if i < window - 1 else mean(prices[i-window+1:i+1])
                  for i in range(len(prices))]
    highest, lowest = max(prices), min(prices)
    high_day, low_day = dates[prices.index(highest)], dates[prices.index(lowest)]
    price_range = highest - lowest

    print("\n----- STOCK INSIGHTS -----")
    print("Highest Price:", highest, "on", high_day)
    print("Lowest Price:", lowest, "on", low_day)
    print("Price Range (highest - lowest):", price_range)
    print("Average Price:", round(mean(prices), 2))
    print("Price range is not return volatility.")

    plt.figure(figsize=(10, 5))
    plt.plot(dates, prices, marker="o", label="Stock Price")
    plt.plot(dates, moving_avg, linestyle="--", label="Moving Average")
    plt.xticks(rotation=45)
    plt.title("Stock Price Analysis")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
