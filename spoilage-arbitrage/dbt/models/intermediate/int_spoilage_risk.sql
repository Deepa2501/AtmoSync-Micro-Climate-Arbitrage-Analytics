
WITH environmental_metrics AS (

    SELECT
        sensor_id,
        location,
        temperature_celsius,
        humidity_pct,
        vibration_mm_s,
        dew_point_celsius,
        event_timestamp,
        ingestion_lag_seconds,
        temperature_risk,
        humidity_risk,
        vibration_risk,
        environmental_risk

    FROM {{ ref('int_sensor_environmental_metrics') }}

),

risk_scoring AS (

    SELECT
        *,

        (
            CASE temperature_risk
                WHEN 'HIGH' THEN 40
                WHEN 'MEDIUM' THEN 20
                ELSE 0
            END
            +
            CASE humidity_risk
                WHEN 'HIGH' THEN 30
                WHEN 'MEDIUM' THEN 15
                ELSE 0
            END
            +
            CASE vibration_risk
                WHEN 'HIGH' THEN 30
                WHEN 'MEDIUM' THEN 15
                ELSE 0
            END
        ) AS quality_risk_score

    FROM environmental_metrics

),

spoilage_classification AS (

    SELECT
        *,

        CASE
            WHEN quality_risk_score >= 60 THEN 'CRITICAL'
            WHEN quality_risk_score >= 40 THEN 'HIGH'
            WHEN quality_risk_score >= 20 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS spoilage_risk_level

    FROM risk_scoring

)

SELECT
    sensor_id,
    location,
    temperature_celsius,
    humidity_pct,
    vibration_mm_s,
    dew_point_celsius,
    event_timestamp,
    ingestion_lag_seconds,
    temperature_risk,
    humidity_risk,
    vibration_risk,
    environmental_risk,
    quality_risk_score,
    spoilage_risk_level

FROM spoilage_classification
