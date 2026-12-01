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

)

SELECT
    TRIM(SENSOR_ID) AS sensor_id,
    TRIM(LOCATION) AS location,

    CAST(TEMPERATURE AS FLOAT) AS temperature_celsius,
    CAST(HUMIDITY AS FLOAT) AS humidity_pct,
    CAST(VIBRATION AS FLOAT) AS vibration_mm_s,

    EVENT_TIMESTAMP AS event_timestamp,
    INGESTED_AT AS ingested_at,

    DATEDIFF(
        'second',
        EVENT_TIMESTAMP,
        INGESTED_AT
    ) AS ingestion_lag_seconds

FROM source_data
