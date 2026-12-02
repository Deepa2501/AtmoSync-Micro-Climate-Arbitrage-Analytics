WITH daily_market_prices AS (

    SELECT
        price_date,
        region,
        product_type,

        ROUND(AVG(average_price), 2) AS daily_average_price,

        SUM(total_volume) AS daily_total_volume

    FROM {{ ref('stg_commodity_prices') }}

    GROUP BY
        price_date,
        region,
        product_type

),

price_trends AS (

    SELECT
        price_date,
        region,
        product_type,
        daily_average_price,
        daily_total_volume,

        LAG(daily_average_price) OVER (
            PARTITION BY region, product_type
            ORDER BY price_date
        ) AS previous_day_price,

        ROUND(
            daily_average_price -
            LAG(daily_average_price) OVER (
                PARTITION BY region, product_type
                ORDER BY price_date
            ),
            2
        ) AS price_change

    FROM daily_market_prices

)

SELECT
    *,
    ROUND(
        (price_change / NULLIF(previous_day_price, 0)) * 100,
        2
    ) AS price_change_pct

FROM price_trends