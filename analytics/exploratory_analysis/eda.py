
"""
AtmoSync Exploratory Data Analysis Module.

Analyzes cleaned IoT sensor readings.
"""

from analytics.exploratory_analysis.data_cleaning import (
    fetch_sensor_data,
    clean_sensor_data
)


def perform_eda(dataframe):

    if dataframe.empty:
        print("No data available for exploratory analysis.")
        return

    numeric_columns = [
        "TEMPERATURE",
        "HUMIDITY",
        "VIBRATION"
    ]

    print("\n" + "=" * 55)
    print("       ATMOSYNC EXPLORATORY DATA ANALYSIS")
    print("=" * 55)

    # 1. Dataset overview
    print("\n1. DATASET OVERVIEW")
    print("-" * 40)

    print(f"Total Records: {len(dataframe)}")
    print(f"Unique Sensors: {dataframe['SENSOR_ID'].nunique()}")
    print(f"Unique Locations: {dataframe['LOCATION'].nunique()}")

    print(
        f"Event Date Range: "
        f"{dataframe['EVENT_TIMESTAMP'].min()} "
        f"to {dataframe['EVENT_TIMESTAMP'].max()}"
    )

    # 2. Descriptive statistics
    print("\n2. SENSOR MEASUREMENT STATISTICS")
    print("-" * 40)

    print(dataframe[numeric_columns].describe().round(2))

    # 3. Location-wise analysis
    print("\n3. LOCATION-WISE ANALYSIS")
    print("-" * 40)

    location_analysis = dataframe.groupby("LOCATION").agg(
        RECORD_COUNT=("SENSOR_ID", "count"),
        AVG_TEMPERATURE=("TEMPERATURE", "mean"),
        AVG_HUMIDITY=("HUMIDITY", "mean"),
        AVG_VIBRATION=("VIBRATION", "mean")
    ).round(2)

    print(location_analysis)

    # 4. Sensor-wise analysis
    print("\n4. SENSOR-WISE ANALYSIS")
    print("-" * 40)

    sensor_analysis = dataframe.groupby("SENSOR_ID").agg(
        RECORD_COUNT=("LOCATION", "count"),
        AVG_TEMPERATURE=("TEMPERATURE", "mean"),
        AVG_HUMIDITY=("HUMIDITY", "mean"),
        AVG_VIBRATION=("VIBRATION", "mean")
    ).round(2)

    print(sensor_analysis)

    # 5. Correlation analysis
    print("\n5. SENSOR VARIABLE CORRELATION")
    print("-" * 40)

    correlation = dataframe[numeric_columns].corr().round(3)
    print(correlation)

    # 6. Key observations
    print("\n6. KEY OBSERVATIONS")
    print("-" * 40)

    hottest_record = dataframe.loc[
        dataframe["TEMPERATURE"].idxmax()
    ]

    highest_humidity_record = dataframe.loc[
        dataframe["HUMIDITY"].idxmax()
    ]

    highest_vibration_record = dataframe.loc[
        dataframe["VIBRATION"].idxmax()
    ]

    print(
        f"Highest Temperature: "
        f"{hottest_record['TEMPERATURE']}°C "
        f"at {hottest_record['LOCATION']}"
    )

    print(
        f"Highest Humidity: "
        f"{highest_humidity_record['HUMIDITY']}% "
        f"at {highest_humidity_record['LOCATION']}"
    )

    print(
        f"Highest Vibration: "
        f"{highest_vibration_record['VIBRATION']} "
        f"at {highest_vibration_record['LOCATION']}"
    )

    print("\n" + "=" * 55)
    print("       ATMOSYNC EDA COMPLETED SUCCESSFULLY")
    print("=" * 55)


if __name__ == "__main__":

    raw_df = fetch_sensor_data()
    cleaned_df = clean_sensor_data(raw_df)

    perform_eda(cleaned_df)
