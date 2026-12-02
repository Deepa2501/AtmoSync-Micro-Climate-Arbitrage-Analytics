
WITH market_data AS (

    SELECT
        REGION,
        PRODUCT_TYPE,
        AVERAGE_MARKET_PRICE,
        TOTAL_RECORDS
    FROM {{ ref('int_commodity_market_analysis') }}

),

price_comparison AS (

    SELECT
        REGION,

        MAX(
            CASE
                WHEN PRODUCT_TYPE = 'organic'
                THEN AVERAGE_MARKET_PRICE
            END
        ) AS organic_average_price,

        MAX(
            CASE
                WHEN PRODUCT_TYPE = 'conventional'
                THEN AVERAGE_MARKET_PRICE
            END
        ) AS conventional_average_price,

        MAX(
            CASE
                WHEN PRODUCT_TYPE = 'organic'
                THEN TOTAL_RECORDS
            END
        ) AS organic_records,

        MAX(
            CASE
                WHEN PRODUCT_TYPE = 'conventional'
                THEN TOTAL_RECORDS
            END
        ) AS conventional_records

    FROM market_data
    GROUP BY REGION

)

SELECT
    REGION,
    organic_average_price,
    conventional_average_price,

    ROUND(
        organic_average_price - conventional_average_price,
        2
    ) AS price_difference,

    ROUND(
        (
            (organic_average_price - conventional_average_price)
            / NULLIF(conventional_average_price, 0)
        ) * 100,
        2
    ) AS organic_price_premium_pct,

    organic_records,
    conventional_records

FROM price_comparison

WHERE organic_average_price IS NOT NULL
  AND conventional_average_price IS NOT NULL
