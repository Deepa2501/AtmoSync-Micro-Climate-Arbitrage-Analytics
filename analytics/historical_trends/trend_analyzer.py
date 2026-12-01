
"""
AtmoSync Historical Trend Analysis Module.
Analyzes sensor readings over time.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from analytics.exploratory_analysis.data_cleaning import (
    fetch_sensor_data,
    clean_sensor_data
)

SENSOR_COLUMNS = ["TEMPERATURE", "HUMIDITY", "VIBRATION"]

OUTPUT_DIR = Path("reports/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def prepare_time_data(dataframe):
    df = dataframe.copy()

    df["EVENT_TIMESTAMP"] = pd.to_datetime(
        df["EVENT_TIMESTAMP"], utc=True, errors="coerce"
    )

    df = df.dropna(subset=["EVENT_TIMESTAMP"])
    df = df.sort_values("EVENT_TIMESTAMP")

    return df


def generate_trend_summary(dataframe):
    if dataframe.empty:
        print("No timestamped sensor records available.")
        return pd.DataFrame()

    summary = dataframe.groupby("LOCATION")[SENSOR_COLUMNS].agg(
        ["mean", "min", "max"]
    )

    return summary


def plot_sensor_trends(dataframe):
    if dataframe.empty:
        print("No data available for plotting.")
        return

    for column in SENSOR_COLUMNS:
        plt.figure(figsize=(10, 5))

        for location, group in dataframe.groupby("LOCATION"):
            plt.plot(
                group["EVENT_TIMESTAMP"],
                group[column],
                marker="o",
                label=location
            )

        plt.title(f"{column.title()} Historical Trend")
        plt.xlabel("Event Timestamp (UTC)")
        plt.ylabel(column.title())
        plt.legend()
        plt.xticks(rotation=30)
        plt.tight_layout()

        filename = OUTPUT_DIR / f"{column.lower()}_historical_trend.png"
        plt.savefig(filename, dpi=150)
        plt.close()

        print(f"Saved: {filename}")


def analyze_timestamp_distribution(dataframe):
    if dataframe.empty:
        return

    duration = (
        dataframe["EVENT_TIMESTAMP"].max()
        - dataframe["EVENT_TIMESTAMP"].min()
    )

    print("\nTIMESTAMP ANALYSIS")
    print("First Reading:", dataframe["EVENT_TIMESTAMP"].min())
    print("Last Reading:", dataframe["EVENT_TIMESTAMP"].max())
    print("Time Span:", duration)
    print("Unique Locations:", dataframe["LOCATION"].nunique())


if __name__ == "__main__":

    raw_df = fetch_sensor_data()
    cleaned_df = clean_sensor_data(raw_df)

    trend_df = prepare_time_data(cleaned_df)

    print("\nATMOSYNC HISTORICAL TREND ANALYSIS")

    analyze_timestamp_distribution(trend_df)

    print("\nLOCATION-WISE SENSOR SUMMARY")
    print(generate_trend_summary(trend_df))

    plot_sensor_trends(trend_df)

    print("\nHistorical Trend Analysis Completed!")
