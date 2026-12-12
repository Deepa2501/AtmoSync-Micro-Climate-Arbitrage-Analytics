# AtmoSync System Architecture

## 1. Overview

AtmoSync is a micro-climate and commodity analytics project. It combines IoT sensor readings, environmental information, and commodity price data to support spoilage-risk analysis and regional arbitrage opportunity identification.

The project contains data ingestion, streaming, storage, transformation, analytics, and visualization components.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[IoT Sensor Simulator] --> B[Kafka Producer]
    B --> C[Kafka Topic: iot.sensor.readings]
    C --> D[Kafka-to-Snowflake Sink Consumer]
    D --> E[Snowflake RAW_SENSOR_DATA]

    F[Commodity Price API / Price Data] --> G[Ingestion and Validation]
    H[Weather API / Weather Data] --> G
    G --> I[Raw and Processed Data]

    E --> J[dbt Transformation Models]
    I --> K[Analytics Modules]
    J --> K

    K --> L[Streamlit Dashboard]
    J --> M[Apache Superset]
```

*Note: The diagram represents the project's component architecture. Full end-to-end integration and dashboard availability must be verified separately.*

## 3. Data Ingestion Layer

The ingestion layer collects the information required for analysis.

- **IoT sensor data:** Generated through the sensor simulator.
- **Commodity prices:** Collected through the commodity price ingestion components.
- **Weather data:** Collected through the weather ingestion components.

Data validation and cleaning help prepare the information for downstream processing.

Relevant project directories:

- `ingestion/`
- `streaming/simulators/`
- `data/raw/`
- `data/processed/`

## 4. Real-Time Streaming Layer

The streaming pipeline uses Apache Kafka to transfer sensor readings.

1. The IoT simulator generates sensor readings.
2. The Kafka producer publishes readings to `iot.sensor.readings`.
3. The Kafka sink consumer subscribes to the topic.
4. Incoming JSON messages are validated.
5. Valid messages are written to Snowflake.
6. Kafka partition and offset values are stored to support idempotent processing.

Relevant files:

- `streaming/simulators/iot_simulator.py`
- `streaming/producers/sensor_producer.py`
- `streaming/consumers/snowflake_sink_consumer.py`
- `streaming/config/kafka_config.py`

## 5. Storage Layer

Snowflake is used as the cloud data warehouse for sensor data.

The Kafka sink writes validated readings into:

`ATMOSYNC_DB.RAW.RAW_SENSOR_DATA`

The table stores:

- Sensor ID
- Location
- Temperature
- Humidity
- Vibration
- Event timestamp
- Kafka partition
- Kafka offset
- Ingestion timestamp

SQL table definitions are maintained under `snowflake/tables/`.

## 6. Transformation Layer

The project contains dbt models for organizing and transforming analytical data.

The dbt project directories include:

- `dbt_atmosync/`
- `spoilage-arbitrage/dbt/`

The available model structure includes staging and intermediate transformations, with additional marts and tests in the main dbt project.

Execution and successful integration of these models should be verified as part of final pipeline validation.

## 7. Analytics Layer

The analytics layer contains Python modules for:

- Exploratory data analysis and data cleaning
- Commodity price analysis
- Regional price comparison
- Arbitrage opportunity detection
- Spoilage-risk scoring
- Historical trend analysis
- Anomaly detection
- Weather analysis

Relevant directory:

`analytics/`

The arbitrage calculation uses estimated transport, handling, and transaction costs. Spoilage-risk scoring uses heuristic environmental thresholds. These are exploratory analytical assumptions, not validated commercial or scientific prediction models.

## 8. Visualization Layer

### Streamlit

The Streamlit application is available at:

`dashboards/streamlit_app.py`

It provides five analytical sections:

- Sensor Analytics
- Commodity Analysis
- Anomaly Detection
- Spoilage Risk
- Arbitrage Opportunities

### Apache Superset

Superset configuration and documentation are maintained under:

- `spoilage-arbitrage/docker/`
- `spoilage-arbitrage/docs/superset_dashboard_documentation.md`

The local Superset service has been started and its health and login have been verified. Dashboard availability and data connectivity require separate verification.

## 9. Testing and Validation

Automated tests are maintained in `tests/` and cover analytics, ingestion, Snowflake sink behavior, and streaming components.

The latest recorded test result is:

`33 passed`

Final end-to-end validation must additionally confirm that Kafka messages reach Snowflake and that the transformation and visualization layers consume the expected data.

## 10. Architecture Limitations and Pending Validation

- Complete Kafka-to-Snowflake integration must be validated against the configured Snowflake account.
- dbt model execution and data quality tests must be verified.
- Superset dashboard import, database connectivity, and chart availability must be confirmed.
- Full integration between all data sources, analytics modules, and dashboards remains subject to final validation.
