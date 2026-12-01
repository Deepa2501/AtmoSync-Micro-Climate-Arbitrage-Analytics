
"""
AtmoSync Spoilage Risk Analysis Module.

Analyzes weather conditions to identify
potential environmental spoilage risks.
"""

import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

WEATHER_FILE = Path("data/processed/weather_data.csv")
OUTPUT_DIR = Path("reports/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_weather_data():
    """Load and clean weather data."""

    df = pd.read_csv(WEATHER_FILE)

    df["recorded_at"] = pd.to_datetime(
        df["recorded_at"], errors="coerce"
    )

    numeric_columns = [
        "temperature_c",
        "humidity_percent",
        "precipitation_mm",
        "wind_speed_kmh"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df = df.dropna(
        subset=["location", "temperature_c", "humidity_percent"]
    )

    df = df[
        df["humidity_percent"].between(0, 100)
    ]

    return df


def calculate_spoilage_risk(df):
    """
    Calculate an illustrative environmental risk score.

    These thresholds are exploratory assumptions,
    not validated avocado spoilage thresholds.
    """

    df = df.copy()

    df["temperature_risk"] = (
        (df["temperature_c"] >= 25).astype(int) * 40
    )

    df["humidity_risk"] = (
        (df["humidity_percent"] >= 80).astype(int) * 40
    )

    df["precipitation_risk"] = (
        (df["precipitation_mm"] >= 5).astype(int) * 10
    )

    df["wind_risk"] = (
        (df["wind_speed_kmh"] >= 30).astype(int) * 10
    )

    df["spoilage_risk_score"] = (
        df["temperature_risk"]
        + df["humidity_risk"]
        + df["precipitation_risk"]
        + df["wind_risk"]
    )

    df["risk_level"] = pd.cut(
        df["spoilage_risk_score"],
        bins=[-1, 20, 50, 100],
        labels=["Low", "Medium", "High"]
    )

    return df


def plot_risk_by_location(df):
    """Plot environmental risk scores by location."""

    plt.figure(figsize=(9, 5))

    plt.bar(
        df["location"],
        df["spoilage_risk_score"]
    )

    plt.title("Potential Environmental Spoilage Risk")
    plt.xlabel("Location")
    plt.ylabel("Risk Score")
    plt.ylim(0, 100)
    plt.tight_layout()

    path = OUTPUT_DIR / "spoilage_risk_by_location.png"

    plt.savefig(path, dpi=150)
    plt.close()

    print("Saved:", path)


def plot_weather_conditions(df):
    """Visualize temperature and humidity."""

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].bar(
        df["location"],
        df["temperature_c"]
    )
    axes[0].set_title("Temperature by Location")
    axes[0].set_ylabel("Temperature (°C)")

    axes[1].bar(
        df["location"],
        df["humidity_percent"]
    )
    axes[1].set_title("Humidity by Location")
    axes[1].set_ylabel("Humidity (%)")

    plt.tight_layout()

    path = OUTPUT_DIR / "spoilage_weather_conditions.png"

    plt.savefig(path, dpi=150)
    plt.close()

    print("Saved:", path)


if __name__ == "__main__":

    print("\nATMOSYNC SPOILAGE RISK ANALYSIS")

    df = load_weather_data()

    if df.empty:
        print("No valid weather records found.")
        raise SystemExit(1)

    df = calculate_spoilage_risk(df)

    print("\nDATASET SUMMARY")
    print("Total Records:", len(df))
    print("Locations:", df["location"].nunique())

    print("\nSPOILAGE RISK ANALYSIS")

    print(
        df[
            [
                "location",
                "temperature_c",
                "humidity_percent",
                "spoilage_risk_score",
                "risk_level"
            ]
        ].to_string(index=False)
    )

    print("\nAVERAGE RISK SCORE")
    print(round(df["spoilage_risk_score"].mean(), 2))

    plot_risk_by_location(df)
    plot_weather_conditions(df)

    df.to_csv(
        "data/processed/spoilage_risk_results.csv",
        index=False
    )

    print("\nSpoilage Risk Analysis Completed!")
