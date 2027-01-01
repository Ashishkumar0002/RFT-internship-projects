import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description="Analyze sales from a CSV.")
    parser.add_argument("csv_path", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent / "sales_capstone.csv")
    args = parser.parse_args()
    try:
        df = pd.read_csv(args.csv_path)
        required = ["DATE", "PRODUCT", "REGION", "SALES"]
        if not set(required).issubset(df.columns):
            raise ValueError("Missing required columns: DATE, PRODUCT, REGION, SALES.")
        original_count = len(df)
        df = df[required].dropna().copy()
        if df.empty:
            raise ValueError("No complete sales rows.")
        df["DATE"] = pd.to_datetime(df["DATE"], errors="raise").dt.normalize()
        df["SALES"] = pd.to_numeric(df["SALES"], errors="raise")
        if not np.isfinite(df["SALES"]).all():
            raise ValueError("SALES must contain finite numbers.")
    except (OSError, ValueError, TypeError, pd.errors.ParserError) as exc:
        parser.error(f"Cannot analyze sales: {exc}")

    # Use data-driven aggregations; never print raw row-level records.
    product_sales = df.groupby("PRODUCT")["SALES"].sum()
    region_sales = df.groupby("REGION")["SALES"].sum()
    daily_sales = df.groupby("DATE")["SALES"].sum().sort_index()
    top_products = product_sales[product_sales == product_sales.max()].index
    top_regions = region_sales[region_sales == region_sales.max()].index
    low_products = product_sales[product_sales == product_sales.min()].index

    print("Incomplete rows removed:", original_count - len(df))
    print("\n----- BUSINESS INSIGHTS -----")
    print("Total Sales:", df["SALES"].sum())
    print("Average Sales:", round(df["SALES"].mean(), 2))
    print("Top Product:", ", ".join(map(str, top_products)))
    print("Best Region:", ", ".join(map(str, top_regions)))
    print("Lowest-sales Product:", ", ".join(map(str, low_products)))

    print("\n----- SUMMARY -----")
    if len(daily_sales) < 2:
        print("Only one recorded sales date; change over time cannot be compared.")
    else:
        first, last = daily_sales.iloc[0], daily_sales.iloc[-1]
        direction = "increased" if last > first else "decreased" if last < first else "unchanged"
        print(f"Recorded daily sales {direction} from {first:g} ({daily_sales.index[0]:%Y-%m-%d}) "
              f"to {last:g} ({daily_sales.index[-1]:%Y-%m-%d}).")
        print("First-to-last comparison only; not evidence of a sustained trend.")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    product_sales.plot(kind="bar", ax=axes[0])
    axes[0].set_title("Sales Per Product")
    axes[0].set_ylabel("Revenue")
    # Pie charts cannot represent negative totals; use bars for zero/negative data.
    if region_sales.sum() > 0 and (region_sales >= 0).all():
        region_sales.plot(kind="pie", autopct="%1.1f%%", ax=axes[1])
    else:
        region_sales.plot(kind="bar", ax=axes[1])
    axes[1].set_title("Region-wise Sales")
    axes[1].set_ylabel("")
    fig.tight_layout()
    plt.show()

    plt.figure(figsize=(10, 5))
    plt.plot(daily_sales.index, daily_sales.values, marker="o")
    plt.xticks(rotation=45)
    plt.title("Daily Sales Totals (chronological)")
    plt.xlabel("Date")
    plt.ylabel("Sales")
    plt.grid()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
