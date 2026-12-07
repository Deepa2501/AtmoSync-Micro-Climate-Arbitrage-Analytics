
"""
AtmoSync Sensor Data Visualization Module.

Creates static Matplotlib charts and interactive Plotly
visualizations from cleaned Snowflake sensor readings.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

from analytics.exploratory_analysis.data_cleaning import (
    fetch_sensor_data,
    clean_sensor_data
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
EXPORTS_DIR = PROJECT_ROOT / "dashboards" / "exports"


def perform_visualizations(dataframe):
    """Generate and save sensor data visualizations."""

    if dataframe.empty:
        print("No data available for visualization.")
        return

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Calculate location-wise averages
    location_summary = (
        dataframe.groupby("LOCATION")[
            ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
        ]
        .mean()
        .reset_index()
    )

    # 1. Static location-wise charts
    chart_columns = {
        "TEMPERATURE": "Average Temperature (°C)",
        "HUMIDITY": "Average Humidity (%)",
        "VIBRATION": "Average Vibration"
    }

    for column, title in chart_columns.items():

        plt.figure(figsize=(9, 5))

        plt.bar(
            location_summary["LOCATION"],
            location_summary[column]
        )

        plt.title(f"AtmoSync - {title} by Location")
        plt.xlabel("Location")
        plt.ylabel(title)
        plt.tight_layout()

        filename = f"{column.lower()}_by_location.png"

        plt.savefig(
            FIGURES_DIR / filename,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()

        print(f"Saved: {filename}")

    # 2. Correlation heatmap
    numeric_columns = [
        "TEMPERATURE",
        "HUMIDITY",
        "VIBRATION"
    ]

    correlation = dataframe[numeric_columns].corr()

    plt.figure(figsize=(8, 6))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5
    )

    plt.title("AtmoSync - Sensor Variable Correlation")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "sensor_correlation_heatmap.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Saved: sensor_correlation_heatmap.png")

    # 3. Interactive Plotly charts
    for column, title in chart_columns.items():

        fig = px.bar(
            location_summary,
            x="LOCATION",
            y=column,
            color="LOCATION",
            title=f"AtmoSync - {title} by Location",
            labels={
                "LOCATION": "Location",
                column: title
            },
            text_auto=".2f"
        )

        fig.update_layout(
            template="plotly_white",
            title_x=0.5
        )

        filename = f"{column.lower()}_interactive.html"

        fig.write_html(
            str(EXPORTS_DIR / filename)
        )

        print(f"Saved interactive chart: {filename}")

    print("\n" + "=" * 55)
    print("ATMOSYNC VISUALIZATION COMPLETED SUCCESSFULLY")
    print("=" * 55)

    print(f"\nStatic Charts Directory: {FIGURES_DIR}")
    print(f"Interactive Charts Directory: {EXPORTS_DIR}")


if __name__ == "__main__":

    raw_df = fetch_sensor_data()

    cleaned_df = clean_sensor_data(raw_df)

    perform_visualizations(cleaned_df)
