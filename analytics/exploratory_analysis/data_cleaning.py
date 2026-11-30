
"""
AtmoSync Sensor Data Cleaning Module.

Cleans and validates sensor readings fetched from Snowflake.
"""

import pandas as pd

from analytics.exploratory_analysis.sensor_data import fetch_sensor_data


def clean_sensor_data(dataframe):
    """
    Clean and validate sensor data.

    Returns:
        pandas.DataFrame: Cleaned sensor records.
    """

    if dataframe.empty:
        print("No sensor records available for cleaning.")
        return dataframe.copy()

    cleaned_df = dataframe.copy()

    initial_count = len(cleaned_df)

    # Normalize text columns
    for column in ["SENSOR_ID", "LOCATION"]:
        cleaned_df[column] = cleaned_df[column].astype("string").str.strip()
        cleaned_df[column] = cleaned_df[column].replace("", pd.NA)

    # Convert numeric columns safely
    numeric_columns = [
        "TEMPERATURE",
        "HUMIDITY",
        "VIBRATION"
    ]

    for column in numeric_columns:
        cleaned_df[column] = pd.to_numeric(
            cleaned_df[column],
            errors="coerce"
        )

    # Standardize timestamps
    cleaned_df["EVENT_TIMESTAMP"] = pd.to_datetime(
        cleaned_df["EVENT_TIMESTAMP"],
        errors="coerce",
        utc=True
    )

    # Remove records with missing essential fields
    cleaned_df = cleaned_df.dropna(
        subset=[
            "SENSOR_ID",
            "LOCATION",
            "TEMPERATURE",
            "HUMIDITY",
            "VIBRATION",
            "EVENT_TIMESTAMP"
        ]
    )

    # Validate physically plausible measurement ranges
    valid_records = (
        cleaned_df["TEMPERATURE"].between(-50, 60)
        & cleaned_df["HUMIDITY"].between(0, 100)
        & (cleaned_df["VIBRATION"] >= 0)
    )

    cleaned_df = cleaned_df[valid_records]

    # Remove exact duplicate records
    cleaned_df = cleaned_df.drop_duplicates()

    cleaned_df = cleaned_df.reset_index(drop=True)

    removed_count = initial_count - len(cleaned_df)

    print("\nAtmoSync Data Cleaning Completed!")
    print(f"Original Records: {initial_count}")
    print(f"Clean Records: {len(cleaned_df)}")
    print(f"Removed Records: {removed_count}")

    return cleaned_df


if __name__ == "__main__":

    raw_df = fetch_sensor_data()

    cleaned_df = clean_sensor_data(raw_df)

    print("\nCleaned Data Preview:")
    print(cleaned_df.head())

    print("\nCleaned Dataset Information:")
    cleaned_df.info()
