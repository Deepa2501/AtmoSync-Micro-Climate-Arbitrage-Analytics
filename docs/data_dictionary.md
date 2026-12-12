# AtmoSync Data Dictionary

## 1. Overview

This document describes the processed datasets and Snowflake raw tables used in the AtmoSync Micro-Climate Arbitrage Analytics project.

The project works with three main data categories:

- IoT sensor readings
- Commodity price records
- Weather and environmental observations

Analytical outputs include arbitrage opportunities and spoilage-risk scores.

## 2. Processed Datasets

### 2.1 avocado_prices_clean.csv

**Purpose:** Stores cleaned historical avocado commodity price and volume data.

| Column | Description |
|---|---|
| date | Date of the commodity price record |
| average_price | Average avocado price |
| total_volume | Total avocado volume |
| 4046 | PLU 4046 avocado volume |
| 4225 | PLU 4225 avocado volume |
| 4770 | PLU 4770 avocado volume |
| total_bags | Total number of avocado bags |
| small_bags | Small bag volume |
| large_bags | Large bag volume |
| xlarge_bags | Extra-large bag volume |
| type | Avocado type, such as conventional or organic |
| year | Record year |
| region | Geographic market region |

### 2.2 weather_data.csv

**Purpose:** Stores environmental observations for different locations.

| Column | Description |
|---|---|
| location | Geographic location |
| latitude | Geographic latitude |
| longitude | Geographic longitude |
| recorded_at | Date and time of weather observation |
| temperature_c | Temperature in Celsius |
| humidity_percent | Relative humidity percentage |
| precipitation_mm | Precipitation in millimeters |
| wind_speed_kmh | Wind speed in kilometers per hour |

### 2.3 arbitrage_opportunities.csv

**Purpose:** Stores identified regional commodity price differences and estimated arbitrage margins.

| Column | Description |
|---|---|
| date | Date of price comparison |
| type | Commodity type |
| source_region | Region offering the lower price |
| source_price | Lower regional price |
| destination_region | Region offering the higher price |
| destination_price | Higher regional price |
| gross_spread | Difference between destination and source prices |
| estimated_cost | Estimated combined transaction and logistics cost |
| estimated_net_margin | Gross spread minus estimated cost |
| opportunity | Analytical opportunity classification |

### 2.4 spoilage_risk_results.csv

**Purpose:** Stores environmental observations and calculated spoilage-risk scores.

| Column | Description |
|---|---|
| location | Observation location |
| latitude | Geographic latitude |
| longitude | Geographic longitude |
| recorded_at | Observation timestamp |
| temperature_c | Temperature in Celsius |
| humidity_percent | Relative humidity percentage |
| precipitation_mm | Precipitation in millimeters |
| wind_speed_kmh | Wind speed in kilometers per hour |
| temperature_risk | Risk points contributed by temperature |
| humidity_risk | Risk points contributed by humidity |
| precipitation_risk | Risk points contributed by precipitation |
| wind_risk | Risk points contributed by wind speed |
| spoilage_risk_score | Combined heuristic risk score |
| risk_level | Low, Medium, or High risk category |

## 3. Snowflake Raw Tables

Database: `ATMOSYNC_DB`

Schema: `RAW`

### 3.1 RAW_COMMODITY_PRICES

**Purpose:** Stores raw commodity price records.

| Column | Snowflake Type | Description |
|---|---|---|
| DATE | DATE | Commodity record date |
| AVERAGE_PRICE | FLOAT | Average commodity price |
| TOTAL_VOLUME | FLOAT | Total commodity volume |
| PLU_4046 | FLOAT | PLU 4046 volume |
| PLU_4225 | FLOAT | PLU 4225 volume |
| PLU_4770 | FLOAT | PLU 4770 volume |
| TOTAL_BAGS | FLOAT | Total bag volume |
| SMALL_BAGS | FLOAT | Small bag volume |
| LARGE_BAGS | FLOAT | Large bag volume |
| XLARGE_BAGS | FLOAT | Extra-large bag volume |
| TYPE | VARCHAR(50) | Commodity type |
| YEAR | NUMBER(4,0) | Record year |
| REGION | VARCHAR(100) | Geographic region |
| INGESTED_AT | TIMESTAMP_NTZ | Warehouse ingestion timestamp |

### 3.2 RAW_SENSOR_DATA

**Purpose:** Stores validated IoT sensor readings received through Kafka.

| Column | Snowflake Type | Description |
|---|---|---|
| SENSOR_ID | VARCHAR(50) | Unique sensor identifier |
| LOCATION | VARCHAR(100) | Sensor location |
| TEMPERATURE | FLOAT | Temperature reading |
| HUMIDITY | FLOAT | Humidity reading |
| VIBRATION | FLOAT | Vibration reading |
| EVENT_TIMESTAMP | TIMESTAMP_TZ | Sensor event timestamp with timezone |
| KAFKA_PARTITION | NUMBER(38,0) | Kafka partition number |
| KAFKA_OFFSET | NUMBER(38,0) | Kafka message offset |
| INGESTED_AT | TIMESTAMP_NTZ | Warehouse ingestion timestamp |

Kafka partition and offset are used together to identify a message during idempotent Snowflake MERGE processing.

### 3.3 RAW_WEATHER_DATA

**Purpose:** Stores raw weather observations.

| Column | Snowflake Type | Description |
|---|---|---|
| LOCATION | VARCHAR(100) | Geographic location |
| LATITUDE | FLOAT | Geographic latitude |
| LONGITUDE | FLOAT | Geographic longitude |
| RECORDED_AT | TIMESTAMP_NTZ | Observation timestamp |
| TEMPERATURE_C | FLOAT | Temperature in Celsius |
| HUMIDITY_PERCENT | FLOAT | Relative humidity percentage |
| PRECIPITATION_MM | FLOAT | Precipitation in millimeters |
| WIND_SPEED_KMH | FLOAT | Wind speed in kilometers per hour |
| INGESTED_AT | TIMESTAMP_NTZ | Warehouse ingestion timestamp |

## 4. Data Quality and Validation

The project applies validation and cleaning across its data processing components.

- Sensor messages must contain required fields.
- Sensor identifiers and locations must be non-empty strings.
- Temperature, humidity, and vibration values must be finite numeric values.
- Sensor timestamps must contain timezone information.
- Commodity and weather datasets are prepared for downstream analytical processing.
- Kafka partition and offset values support duplicate-safe message ingestion.

## 5. Analytical Assumptions

### Arbitrage Analysis

Estimated costs currently include:

- Transport: 0.20
- Handling: 0.05
- Transaction: 0.03
- Total estimated cost: 0.28

Estimated net margin:

`Gross Spread - Estimated Cost`

These values are exploratory assumptions and do not represent verified real-world operating costs.

### Spoilage Risk Analysis

The heuristic scoring model considers:

- Temperature threshold: 25°C
- Humidity threshold: 80%
- Precipitation threshold: 5 mm
- Wind speed threshold: 30 km/h

Risk categories:

- Low: 0–20
- Medium: 21–50
- High: 51–100

The score is an exploratory environmental risk indicator, not a validated food spoilage or shelf-life prediction model.

## 6. Schema Maintenance

Snowflake table definitions are maintained in:

`snowflake/tables/`

Processed analytical datasets are maintained in:

`data/processed/`

Changes to source columns, data types, or analytical calculations should be reflected in this document.
