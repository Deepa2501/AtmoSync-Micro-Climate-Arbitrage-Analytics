
"""
AtmoSync Commodity Price Analysis Module.

Analyzes historical avocado prices across regions
and identifies regional price differences.
"""

import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from ingestion.commodity.price_api import (
    load_commodity_data,
    clean_commodity_data
)

SENSOR_OUTPUT_DIR = Path("reports/figures")
SENSOR_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def analyze_regional_prices(df):
    """Calculate average price statistics by region and type."""

    summary = (
        df.groupby(["region", "type"])["average_price"]
        .agg(["mean", "median", "min", "max", "count"])
        .round(2)
        .reset_index()
    )

    return summary.sort_values(
        ["type", "mean"],
        ascending=[True, True]
    )


def calculate_price_spread(df):
    """Calculate price differences across regions on the same date."""

    spread = (
        df.groupby(["date", "type"])
        .agg(
            lowest_price=("average_price", "min"),
            highest_price=("average_price", "max"),
            regions_available=("region", "nunique")
        )
        .reset_index()
    )

    spread["price_spread"] = (
        spread["highest_price"] - spread["lowest_price"]
    ).round(2)

    return spread


def identify_price_opportunities(df):
    """Identify highest and lowest priced regions per date and type."""

    grouped = df.groupby(["date", "type"])

    results = []

    for (date, avocado_type), group in grouped:
        if group["region"].nunique() < 2:
            continue

        lowest = group.loc[group["average_price"].idxmin()]
        highest = group.loc[group["average_price"].idxmax()]

        results.append({
            "date": date,
            "type": avocado_type,
            "lowest_region": lowest["region"],
            "lowest_price": lowest["average_price"],
            "highest_region": highest["region"],
            "highest_price": highest["average_price"],
            "price_difference": round(
                highest["average_price"] - lowest["average_price"], 2
            )
        })

    return pd.DataFrame(results)


def plot_price_trends(df):
    """Generate historical average price trend chart."""

    trend = (
        df.groupby(["date", "type"])["average_price"]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(12, 6))

    for avocado_type, group in trend.groupby("type"):
        plt.plot(
            group["date"],
            group["average_price"],
            label=avocado_type.title()
        )

    plt.title("Historical Avocado Price Trends")
    plt.xlabel("Date")
    plt.ylabel("Average Price ($)")
    plt.legend()
    plt.xticks(rotation=30)
    plt.tight_layout()

    path = SENSOR_OUTPUT_DIR / "avocado_price_trends.png"
    plt.savefig(path, dpi=150)
    plt.close()

    print("Saved:", path)


def plot_regional_prices(df):
    """Compare average prices across regions."""

    conventional = df[df["type"] == "conventional"]

    regional = (
        conventional.groupby("region")["average_price"]
        .mean()
        .sort_values()
        .tail(10)
    )

    plt.figure(figsize=(11, 6))
    regional.plot(kind="barh")

    plt.title("Top 10 Regions by Average Conventional Avocado Price")
    plt.xlabel("Average Price ($)")
    plt.ylabel("Region")
    plt.tight_layout()

    path = SENSOR_OUTPUT_DIR / "regional_price_comparison.png"
    plt.savefig(path, dpi=150)
    plt.close()

    print("Saved:", path)


if __name__ == "__main__":

    print("\nATMOSYNC COMMODITY PRICE ANALYSIS")

    raw_df = load_commodity_data()
    df = clean_commodity_data(raw_df)

    print("\nDATASET SUMMARY")
    print("Total Records:", len(df))
    print("Regions:", df["region"].nunique())
    print("Date Range:", df["date"].min(), "to", df["date"].max())

    print("\nREGIONAL PRICE SUMMARY")
    regional_summary = analyze_regional_prices(df)
    print(regional_summary.head(15).to_string(index=False))

    print("\nPRICE SPREAD ANALYSIS")
    spread = calculate_price_spread(df)
    print("Total date/type comparisons:", len(spread))
    print("Average price spread:", round(spread["price_spread"].mean(), 2))
    print("Maximum price spread:", round(spread["price_spread"].max(), 2))

    print("\nPOTENTIAL PRICE DIFFERENCES")
    opportunities = identify_price_opportunities(df)

    print(
        opportunities.sort_values(
            "price_difference", ascending=False
        ).head(10).to_string(index=False)
    )

    plot_price_trends(df)
    plot_regional_prices(df)

    print("\nCommodity Price Analysis Completed!")
