
"""
AtmoSync Sensor Data Extraction Module.

Fetches IoT sensor readings from Snowflake
and loads them into a Pandas DataFrame.
"""

import pandas as pd

from config.snowflake_connection import get_snowflake_connection


def fetch_sensor_data():
    """
    Fetch all sensor records from Snowflake.

    Returns:
        pandas.DataFrame: Sensor readings.
    """

    connection = None
    cursor = None

    query = """
        SELECT
            SENSOR_ID,
            LOCATION,
            TEMPERATURE,
            HUMIDITY,
            VIBRATION,
            EVENT_TIMESTAMP,
            INGESTED_AT
        FROM ATMOSYNC_DB.RAW.RAW_SENSOR_DATA
        ORDER BY EVENT_TIMESTAMP
    """

    try:
        connection = get_snowflake_connection()
        cursor = connection.cursor()

        cursor.execute(query)

        columns = [column[0] for column in cursor.description]
        records = cursor.fetchall()

        dataframe = pd.DataFrame(records, columns=columns)

        print("\nAtmoSync Sensor Data Extraction Successful!")
        print(f"Total Records: {len(dataframe)}")

        return dataframe

    except Exception as error:
        print(f"Sensor data extraction failed: {error}")
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    sensor_df = fetch_sensor_data()

    print("\nSensor Data Preview:")
    print(sensor_df.head())

    print("\nDataset Information:")
    print(sensor_df.info())

    print("\nStatistical Summary:")
    print(sensor_df.describe())
