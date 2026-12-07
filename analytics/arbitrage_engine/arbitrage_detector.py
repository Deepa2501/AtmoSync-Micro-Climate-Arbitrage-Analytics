
"""
AtmoSync Arbitrage Detection Engine.

Identifies historical regional commodity price differences
and estimates potential net arbitrage margins.
"""

import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from ingestion.commodity.price_api import (
    load_commodity_data,
    clean_commodity_data
)

OUTPUT_DIR = Path("reports/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Illustrative assumptions in dollars per unit.
TRANSPORT_COST_PER_UNIT = 0.20
HANDLING_COST_PER_UNIT = 0.05
TRANSACTION_COST_PER_UNIT = 0.03


def detect_arbitrage_opportunities(df):
    """Find lowest and highest priced regions for each date and type."""

    required_columns = {
        "date",
        "region",
        "type",
        "average_price",
    }

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df.empty:
        return pd.DataFrame()

    if df[list(required_columns)].isnull().any().any():
        raise ValueError(
            "Input contains missing values in required columns."
        )

    if not pd.api.types.is_numeric_dtype(df["average_price"]):
        raise TypeError("average_price must contain numeric values.")

    if not pd.Series(df["average_price"]).map(
        lambda value: pd.notna(value) and abs(value) != float("inf")
    ).all():
        raise ValueError("average_price must contain finite values.")

    if (df["average_price"] < 0).any():
        raise ValueError("average_price cannot contain negative values.")

    results = []

    grouped = df.groupby(["date", "type"])

    for (date, avocado_type), group in grouped:

        if group["region"].nunique() < 2:
            continue

        lowest = group.loc[group["average_price"].idxmin()]
        highest = group.loc[group["average_price"].idxmax()]

        gross_spread = (
            highest["average_price"] - lowest["average_price"]
        )

        total_cost = (
            TRANSPORT_COST_PER_UNIT
            + HANDLING_COST_PER_UNIT
            + TRANSACTION_COST_PER_UNIT
        )

        net_margin = gross_spread - total_cost

        results.append({
            "date": date,
            "type": avocado_type,
            "source_region": lowest["region"],
            "source_price": lowest["average_price"],
            "destination_region": highest["region"],
            "destination_price": highest["average_price"],
            "gross_spread": round(gross_spread, 2),
            "estimated_cost": round(total_cost, 2),
            "estimated_net_margin": round(net_margin, 2),
            "opportunity": (
                "Potential Opportunity"
                if net_margin > 0
                else "Not Profitable Under Assumptions"
            )
        })

    return pd.DataFrame(results)


def analyze_opportunities(opportunities):
    """Display summary statistics."""

    if opportunities.empty:
        print("No opportunities found.")
        return

    print("\nARBITRAGE SUMMARY")
    print("Total Comparisons:", len(opportunities))

    print(
        "Positive Estimated Margins:",
        (opportunities["estimated_net_margin"] > 0).sum()
    )

    print(
        "Average Gross Spread:",
        round(opportunities["gross_spread"].mean(), 2)
    )

    print(
        "Average Estimated Net Margin:",
        round(opportunities["estimated_net_margin"].mean(), 2)
    )

    print("\nTOP 10 POTENTIAL OPPORTUNITIES")

    print(
        opportunities.sort_values(
            "estimated_net_margin",
            ascending=False
        ).head(10).to_string(index=False)
    )


def plot_arbitrage_opportunities(opportunities):
    """Plot the top estimated net margins."""

    if opportunities.empty:
        return

    top = (
        opportunities.nlargest(10, "estimated_net_margin")
        .copy()
    )

    labels = (
        top["source_region"]
        + " → "
        + top["destination_region"]
    )

    plt.figure(figsize=(12, 6))

    plt.barh(
        labels,
        top["estimated_net_margin"]
    )

    plt.title("Top 10 Estimated Arbitrage Margins")
    plt.xlabel("Estimated Net Margin ($ per unit)")
    plt.ylabel("Regional Route")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    path = OUTPUT_DIR / "arbitrage_opportunities.png"

    plt.savefig(path, dpi=150)
    plt.close()

    print("\nSaved:", path)


if __name__ == "__main__":

    print("\nATMOSYNC ARBITRAGE DETECTION ENGINE")

    raw_df = load_commodity_data()
    df = clean_commodity_data(raw_df)

    print("\nDATASET SUMMARY")
    print("Total Records:", len(df))
    print("Regions:", df["region"].nunique())

    opportunities = detect_arbitrage_opportunities(df)

    analyze_opportunities(opportunities)

    if not opportunities.empty:

        opportunities.to_csv(
            "data/processed/arbitrage_opportunities.csv",
            index=False
        )

        print(
            "\nSaved: data/processed/arbitrage_opportunities.csv"
        )

        plot_arbitrage_opportunities(opportunities)

    print("\nArbitrage Analysis Completed!")










