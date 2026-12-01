
"""
AtmoSync Anomaly Detection Module.

Detects unusual IoT sensor readings using
Z-score and IQR statistical methods.
"""

import pandas as pd
import numpy as np

from analytics.exploratory_analysis.data_cleaning import (
    fetch_sensor_data,
    clean_sensor_data
)


SENSOR_COLUMNS = [
    "TEMPERATURE",
    "HUMIDITY",
    "VIBRATION"
]


def detect_zscore_anomalies(dataframe, threshold=3.0):

    result = dataframe.copy()

    for column in SENSOR_COLUMNS:

        mean = result[column].mean()
        std = result[column].std(ddof=0)

        if pd.isna(std) or std == 0:
            result[f"{column}_ZSCORE"] = 0.0
            result[f"{column}_Z_ANOMALY"] = False
            continue

        z_scores = (result[column] - mean) / std

        result[f"{column}_ZSCORE"] = z_scores

        result[f"{column}_Z_ANOMALY"] = (
            z_scores.abs() > threshold
        )

    return result


def detect_iqr_anomalies(dataframe):

    result = dataframe.copy()

    for column in SENSOR_COLUMNS:

        q1 = result[column].quantile(0.25)
        q3 = result[column].quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        result[f"{column}_IQR_ANOMALY"] = (
            (result[column] < lower_bound)
            | (result[column] > upper_bound)
        )

    return result


def generate_anomaly_report(dataframe):

    if dataframe.empty:
        print("No sensor records available.")
        return dataframe.copy()

    result = detect_zscore_anomalies(dataframe)

    result = detect_iqr_anomalies(result)

    anomaly_columns = []

    for column in SENSOR_COLUMNS:

        anomaly_columns.extend([
            f"{column}_Z_ANOMALY",
            f"{column}_IQR_ANOMALY"
        ])

    result["ANOMALY_COUNT"] = (
        result[anomaly_columns].sum(axis=1)
    )

    result["IS_ANOMALY"] = (
        result["ANOMALY_COUNT"] > 0
    )

    result["ANOMALY_STATUS"] = np.where(
        result["IS_ANOMALY"],
        "ANOMALY",
        "NORMAL"
    )

    return result


if __name__ == "__main__":

    raw_df = fetch_sensor_data()

    cleaned_df = clean_sensor_data(raw_df)

    anomaly_df = generate_anomaly_report(cleaned_df)

    print("\nATMoSYNC ANOMALY DETECTION REPORT")

    print("\nTotal Records:", len(anomaly_df))

    print(
        "Anomalies Detected:",
        int(anomaly_df["IS_ANOMALY"].sum())
    )

    print(
        "Normal Records:",
        int((~anomaly_df["IS_ANOMALY"]).sum())
    )

    print("\nAnomaly Details:")

    print(
        anomaly_df.loc[
            anomaly_df["IS_ANOMALY"],
            [
                "SENSOR_ID",
                "LOCATION",
                "TEMPERATURE",
                "HUMIDITY",
                "VIBRATION",
                "ANOMALY_COUNT",
                "ANOMALY_STATUS"
            ]
        ].to_string(index=False)
    )

    print("\nAnomaly Detection Completed!")
