
WITH source_data AS (

    SELECT
        DATE,
        AVERAGE_PRICE,
        TOTAL_VOLUME,
        PLU_4046,
        PLU_4225,
        PLU_4770,
        TOTAL_BAGS,
        SMALL_BAGS,
        LARGE_BAGS,
        XLARGE_BAGS,
        TYPE,
        YEAR,
        REGION,
        INGESTED_AT

    FROM {{ source('raw', 'raw_commodity_prices') }}

)

SELECT
    CAST(DATE AS DATE) AS price_date,

    CAST(AVERAGE_PRICE AS FLOAT) AS average_price,
    CAST(TOTAL_VOLUME AS FLOAT) AS total_volume,

    CAST(PLU_4046 AS FLOAT) AS plu_4046,
    CAST(PLU_4225 AS FLOAT) AS plu_4225,
    CAST(PLU_4770 AS FLOAT) AS plu_4770,

    CAST(TOTAL_BAGS AS FLOAT) AS total_bags,
    CAST(SMALL_BAGS AS FLOAT) AS small_bags,
    CAST(LARGE_BAGS AS FLOAT) AS large_bags,
    CAST(XLARGE_BAGS AS FLOAT) AS xlarge_bags,

    TRIM(TYPE) AS product_type,
    CAST(YEAR AS INTEGER) AS year,
    TRIM(REGION) AS region,

    INGESTED_AT AS ingested_at

FROM source_data
