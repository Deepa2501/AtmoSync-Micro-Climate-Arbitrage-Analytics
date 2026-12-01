
WITH commodity_data AS (

    SELECT
        price_date,
        region,
        product_type,
        average_price,
        total_volume,
        total_bags,
        year

    FROM {{ ref('stg_commodity_prices') }}

),

market_analysis AS (

    SELECT
        region,
        product_type,

        COUNT(*) AS total_records,

        ROUND(AVG(average_price), 2)
            AS average_market_price,

        ROUND(MIN(average_price), 2)
            AS minimum_market_price,

        ROUND(MAX(average_price), 2)
            AS maximum_market_price,

        ROUND(AVG(total_volume), 2)
            AS average_volume,

        SUM(total_volume)
            AS total_market_volume,

        SUM(total_bags)
            AS total_bags_sold,

        MIN(price_date) AS first_price_date,
        MAX(price_date) AS last_price_date

    FROM commodity_data

    GROUP BY
        region,
        product_type

)

SELECT *
FROM market_analysis
