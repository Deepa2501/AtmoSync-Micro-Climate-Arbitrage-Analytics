
WITH sensor_readings AS (

    SELECT
        sensor_id,
        location,
        temperature_celsius,
        humidity_pct,
        vibration_mm_s,
        event_timestamp,
        ingested_at,
        ingestion_lag_seconds

    FROM {{ ref('stg_sensor_data') }}

),

dew_point_calculation AS (

    SELECT
        *,

        (
            17.625 * temperature_celsius
            / (243.04 + temperature_celsius)
        )
        +
        LN(humidity_pct / 100.0) AS gamma

    FROM sensor_readings

),

environmental_metrics AS (

    SELECT
        *,

        (
            243.04 * gamma
            / (17.625 - gamma)
        ) AS dew_point_celsius,

        CASE
            WHEN temperature_celsius >= 35 THEN 'HIGH'
            WHEN temperature_celsius >= 30 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS temperature_risk,

        CASE
            WHEN humidity_pct >= 80 THEN 'HIGH'
            WHEN humidity_pct >= 70 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS humidity_risk,

        CASE
            WHEN vibration_mm_s >= 8 THEN 'HIGH'
            WHEN vibration_mm_s >= 5 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS vibration_risk

    FROM dew_point_calculation

)

SELECT
    *,

    CASE
        WHEN temperature_risk = 'HIGH'
          OR humidity_risk = 'HIGH'
          OR vibration_risk = 'HIGH'
            THEN 'HIGH'

        WHEN temperature_risk = 'MEDIUM'
          OR humidity_risk = 'MEDIUM'
          OR vibration_risk = 'MEDIUM'
            THEN 'MEDIUM'

        ELSE 'LOW'
    END AS environmental_risk

FROM environmental_metrics
