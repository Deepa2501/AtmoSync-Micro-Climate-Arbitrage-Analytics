
WITH source_data AS (

    SELECT
        SENSOR_ID,
        LOCATION,
        TEMPERATURE,
        HUMIDITY,
        VIBRATION,
        EVENT_TIMESTAMP,
        INGESTED_AT

    FROM {{ source('raw', 'raw_sensor_data') }}

),

normalized_timestamps AS (

    SELECT
        *,
        CONVERT_TIMEZONE(
            'America/Los_Angeles',
            'UTC',
            INGESTED_AT
        ) AS ingested_at_utc

    FROM source_data

)

SELECT
    TRIM(SENSOR_ID) AS sensor_id,
    TRIM(LOCATION) AS location,

    CAST(TEMPERATURE AS FLOAT) AS temperature_celsius,
    CAST(HUMIDITY AS FLOAT) AS humidity_pct,
    CAST(VIBRATION AS FLOAT) AS vibration_mm_s,

    EVENT_TIMESTAMP AS event_timestamp,
    INGESTED_AT AS ingested_at,
    ingested_at_utc,

    DATEDIFF(
        'second',
        EVENT_TIMESTAMP::TIMESTAMP_NTZ,
        ingested_at_utc
    ) AS ingestion_lag_seconds

FROM normalized_timestamps
