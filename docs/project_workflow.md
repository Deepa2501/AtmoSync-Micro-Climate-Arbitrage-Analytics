# AtmoSync Project Workflow

## 1. Project Overview

AtmoSync follows a data engineering and analytics workflow that combines IoT sensor readings, commodity price information, and environmental observations to support micro-climate monitoring, spoilage-risk analysis, and regional arbitrage analysis.

## 2. End-to-End Workflow

### Step 1: Data Collection

The project collects data from multiple sources:

- IoT sensor simulator generates temperature, humidity, and vibration readings.
- Commodity ingestion components collect historical commodity price information.
- Weather ingestion components collect environmental observations.

### Step 2: Data Validation and Preparation

Collected data is checked and prepared before analytical processing.

Activities include:

- Checking required fields.
- Validating numeric values and timestamps.
- Cleaning and organizing datasets.
- Preparing processed CSV files for analysis.

### Step 3: Real-Time Sensor Streaming

Apache Kafka handles the sensor streaming workflow.

1. The IoT simulator generates sensor readings.
2. The Kafka producer publishes readings to `iot.sensor.readings`.
3. The Kafka sink consumer subscribes to the topic.
4. Incoming messages are decoded and validated.
5. Valid messages are written to Snowflake.

### Step 4: Data Storage

Snowflake provides the raw data storage layer.

The project defines three raw tables:

- `RAW_SENSOR_DATA`
- `RAW_COMMODITY_PRICES`
- `RAW_WEATHER_DATA`

Sensor records are written using an idempotent MERGE operation based on Kafka partition and offset.

### Step 5: Data Transformation

The project contains dbt models for staging and intermediate transformations.

These models organize source data and prepare it for downstream analytical use.

Successful execution and testing of the complete dbt workflow are subject to integration validation.

### Step 6: Analytical Processing

Python analytics modules process the available datasets.

Main analytical activities include:

- Exploratory data analysis.
- Commodity price comparison.
- Historical trend analysis.
- Arbitrage opportunity detection.
- Environmental spoilage-risk scoring.
- Anomaly detection.
- Weather analysis.

### Step 7: Visualization

Analytical results are presented through visualization tools.

**Streamlit Dashboard**

The application provides five sections:

1. Sensor Analytics
2. Commodity Analysis
3. Anomaly Detection
4. Spoilage Risk
5. Arbitrage Opportunities

**Apache Superset**

Superset is configured as an additional BI visualization component. Dashboard import, database connection, and chart availability require final verification.

### Step 8: Testing and Validation

Automated tests cover:

- Analytics modules.
- Data ingestion.
- Snowflake sink behavior.
- Kafka streaming components.

The latest recorded automated test result is 33 passing tests.

End-to-end integration checks are also required to verify data movement between services.

### Step 9: Reporting and Project Delivery

The final project delivery includes:

- Technical documentation.
- Analytical findings.
- Dashboard screenshots.
- Project report and presentation.
- End-to-end demonstration.
- Final repository review.

## 3. Workflow Summary

```mermaid id="atmosyncflow"
flowchart TD
    A[Data Sources] --> B[Ingestion and Validation]
    B --> C[Data Preparation]
    C --> D[Kafka Streaming]
    D --> E[Snowflake Storage]
    C --> F[Processed Datasets]
    E --> G[dbt Transformations]
    F --> H[Python Analytics]
    G --> H
    H --> I[Streamlit Dashboard]
    G --> J[Apache Superset]
    I --> K[Reports and Insights]
    J --> K
```

## 4. Validation Status

The project has implemented its core analytics modules, ingestion components, Kafka streaming components, Snowflake sink logic, and Streamlit visualization.

The automated test suite has recorded 33 passing tests.

The following activities require final integration verification:

- Kafka-to-Snowflake live data validation.
- dbt model execution and data quality testing.
- Superset dashboard import and data connectivity.
- Complete end-to-end demonstration.
