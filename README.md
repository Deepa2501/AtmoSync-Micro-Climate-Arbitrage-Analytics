# AtmoSync – Micro-Climate Arbitrage Analytics

### Real-Time Climate Intelligence & Commodity Arbitrage Analytics Platform

*Turning Environmental Signals into Data-Driven Commodity Opportunities.*

---

## 1. Project Overview

**AtmoSync** is a data engineering and business intelligence platform designed to analyze micro-climatic conditions, monitor environmental changes, and identify potential commodity arbitrage opportunities.

The platform combines simulated IoT sensor streams, environmental measurements, and commodity pricing data to investigate how localized climate variations may influence commodity quality, spoilage risk, market prices, and potential arbitrage margins.

Using a modern data stack, AtmoSync captures environmental data, stores information in a cloud data warehouse, transforms it into analytical datasets, and presents insights through interactive dashboards.

The ultimate goal is to connect climate intelligence with commodity market analytics to support better inventory, pricing, and distribution decisions.

## 2. Problem Statement

Environmental conditions such as temperature, humidity, precipitation, and wind can influence the storage conditions and quality of temperature-sensitive commodities.

At the same time, commodity prices may vary across geographical markets.

When environmental monitoring and commodity pricing analysis are performed independently, it becomes difficult to study the relationship between climate conditions, commodity quality, and market price differences.

AtmoSync aims to bridge this analytical gap through a unified data pipeline that combines environmental sensor signals with commodity pricing information to analyze environmental exposure, estimate spoilage risk, and identify potential market price arbitrage opportunities.

## 3. Project Objectives

- Simulate IoT sensor data for environmental monitoring.
- Stream temperature, humidity, and vibration measurements using Apache Kafka.
- Integrate environmental observations with commodity pricing datasets.
- Store sensor and commodity data in Snowflake.
- Transform and validate data using dbt.
- Develop analytical models for spoilage risk estimation and arbitrage margin calculation.
- Analyze relationships between environmental conditions and commodity quality.
- Build interactive analytical and business intelligence dashboards.
- Generate insights to support commodity trading and distribution decisions.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Sensor simulation, ingestion, and analytics |
| Apache Kafka | Streaming simulated IoT sensor data |
| Snowflake | Cloud data warehouse |
| dbt | SQL-based data transformation and testing |
| Apache Superset | Business intelligence dashboards |
| Streamlit | Interactive Python analytics dashboard |
| SQL | Data transformation and analytical queries |
| Git & GitHub | Version control and collaboration |

### Core Technology Responsibilities

**Apache Kafka – Streaming Layer**

- Generate simulated IoT sensor measurements.
- Capture temperature, humidity, and vibration signals.
- Organize incoming events using Kafka topics.
- Support streaming environmental telemetry.

**Snowflake – Data Warehouse Layer**

- Store environmental sensor and commodity datasets.
- Maintain structured data for analytical processing.
- Support SQL-based analytical queries.

**dbt – Transformation Layer**

- Clean and standardize datasets.
- Build staging and intermediate analytical models.
- Maintain model dependencies and data tests.
- Support transformation documentation.

**Streamlit – Analytics Dashboard**

- Display sensor analytics.
- Present commodity analysis.
- Visualize anomaly detection results.
- Display spoilage risk indicators.
- Present arbitrage opportunities.

**Apache Superset – Business Intelligence Layer**

- Display environmental monitoring metrics.
- Visualize spoilage risk distributions.
- Analyze location-wise sensor readings.
- Present sensor monitoring KPIs and trends.

## 5. Proposed System Architecture

```text
       MOCK IoT SENSOR GENERATOR
              (Python)
                  |
        TEMPERATURE / HUMIDITY /
             VIBRATION
                  |
                  v
          APACHE KAFKA
          (Streaming Layer)
                  |
                  v
              SNOWFLAKE
           (Raw Data Storage)
                  ^
                  |
       COMMODITY PRICING DATA
         (Historical / Market)
                  |
                  v
              SNOWFLAKE
                  |
                  v
                 dbt
       (Transformation Layer)
                  |
          +-------+--------+
          |                |
          v                v
     SPOILAGE          ARBITRAGE
     ANALYTICS          MODELS
          |                |
          +-------+--------+
                  |
                  v
          ANALYTICAL DATA
               MODELS
                  |
          +-------+--------+
          |                |
          v                v
       STREAMLIT       APACHE SUPERSET
       DASHBOARD       BI DASHBOARD
          |                |
          +-------+--------+
                  |
                  v
         ANALYTICAL INSIGHTS
```

*Note: This represents the intended end-to-end architecture. Full pipeline integration validation remains a project activity.*

## 6. Core Analytical Modules

### Module 1 – Environmental Monitoring

Monitor simulated IoT sensor observations across different locations.

Key parameters:

- Temperature
- Relative humidity
- Vibration
- Location identifiers
- Sensor timestamps

### Module 2 – Commodity Price Intelligence

Analyze commodity prices across different markets and geographical locations.

Key analytical dimensions:

- Commodity name and category.
- Market or location.
- Market price.
- Price observation timestamp.
- Historical price variations.
- Price differences across markets.

### Module 3 – Spoilage Analytics

Analyze how environmental conditions can influence the deterioration risk of temperature-sensitive commodities.

Implemented analytical capabilities:

- Temperature, humidity, precipitation, and wind-based risk indicators.
- Heuristic spoilage risk scoring.
- Low, Medium, and High risk classification.
- Streamlit spoilage risk visualization.

Commodity-specific spoilage curves and validated shelf-life predictions remain future enhancements. Actual spoilage estimation requires suitable commodity-specific quality reference data and validated assumptions.

### Module 4 – Arbitrage Margin Analytics

Identify potential price differences across commodity markets while considering configured transaction-related costs.

**Gross Price Spread**

```text
Gross Spread = Highest Market Price - Lowest Market Price
```

**Estimated Net Arbitrage Margin**

The current implementation uses these configured cost assumptions:

```text
Transportation Cost = 0.20
Handling Cost       = 0.05
Transaction Cost    = 0.03

Total Estimated Cost = 0.28

Estimated Net Margin = Gross Spread - 0.28
```

These are exploratory cost assumptions. Actual commercial decisions require verified market prices and logistics-related costs.

Integrating commodity quality and spoilage risk directly into arbitrage decisions remains a potential future enhancement.

### Module 5 – Business Intelligence Dashboards

The project includes two dashboard implementations.

**Streamlit Analytics Dashboard**

The dashboard has five verified sections:

1. Sensor Analytics
2. Commodity Analysis
3. Anomaly Detection
4. Spoilage Risk
5. Arbitrage Opportunities

**Apache Superset Business Intelligence Dashboard**

The dashboard has been implemented and published with:

- Sensor monitoring KPI visualizations.
- Spoilage Risk Distribution.
- Environmental Risk Distribution.
- Location-wise Sensor Analysis.
- Sensor Readings Over Time.

Additional executive-level and commodity-market dashboard capabilities may be developed in future iterations.

## 7. Data Sources

The implementation uses simulated IoT sensor measurements and weather and commodity pricing data ingestion components.

Potential research sources include:

| Source | Intended Usage |
|---|---|
| Simulated IoT Sensors | Temperature, humidity, and vibration telemetry |
| AGMARKNET | Indian agricultural commodity market prices |
| data.gov.in | Public Indian agricultural and market datasets |
| Historical Commodity Datasets | Commodity price trends and market comparisons |

Dataset integration depends on availability, licensing, geographical coverage, and compatible timestamps.

## 8. Database & Data Modelling Strategy

The Snowflake warehouse is designed around logical data layers.

| Layer | Purpose |
|---|---|
| RAW | Original sensor events and commodity price records |
| STAGING | Cleaned, standardized, and validated datasets |
| INTERMEDIATE | Integrated environmental and commodity datasets |
| MARTS | Business-ready arbitrage, spoilage, and monitoring models |

### Proposed Data Entities

- `RAW_SENSOR_EVENTS`
- `RAW_COMMODITY_PRICES`
- `STG_SENSOR_READINGS`
- `STG_COMMODITY_PRICES`
- `INT_ENVIRONMENTAL_EXPOSURE`
- `INT_MARKET_PRICE_COMPARISON`
- `MART_SPOILAGE_ANALYTICS`
- `MART_ARBITRAGE_OPPORTUNITIES`

dbt is used to manage transformations, dependencies, testing, and documentation for the implemented analytical models.

## 9. Repository Structure

```text
AtmoSync-Micro-Climate-Arbitrage-Analytics/
│
├── analytics/
│   ├── anomaly_detection/
│   ├── arbitrage_engine/
│   ├── exploratory_analysis/
│   ├── historical_trends/
│   ├── price_analysis/
│   └── spoilage_analysis/
│
├── ingestion/
│   ├── commodity/
│   ├── pipeline/
│   ├── weather/
│   └── data_validator.py
│
├── streaming/
│   ├── config/
│   ├── consumers/
│   ├── producers/
│   └── simulators/
│
├── dashboards/
│   ├── exports/
│   ├── streamlit_app.py
│   └── streamlit_app_backup.py
│
├── snowflake/
│   ├── loaders/
│   └── tables/
│
├── spoilage-arbitrage/
│   ├── analytics/
│   ├── dbt/
│   │   └── models/
│   │       ├── staging/
│   │       └── intermediate/
│   ├── docker/
│   ├── docs/
│   ├── simulator/
│   └── tests/
│
├── tests/
├── docs/
├── reports/
│   └── figures/
├── config/
├── data/
├── scripts/
├── .env.example
├── .gitignore
├── requirements.txt
├── pytest.ini
└── README.md
```

## 10. Project Development Roadmap

| Phase | Activities |
|---|---|
| Phase 1 | Research, requirement analysis, and dataset identification |
| Phase 2 | IoT sensor simulation and Kafka configuration |
| Phase 3 | Kafka streaming and Snowflake integration |
| Phase 4 | Commodity pricing data ingestion |
| Phase 5 | dbt staging and transformation models |
| Phase 6 | Spoilage and arbitrage analytical modelling |
| Phase 7 | Streamlit and Apache Superset dashboard development |
| Phase 8 | Pipeline testing and data validation |
| Phase 9 | Documentation and deployment |
| Phase 10 | Final project demonstration and presentation |

## 11. Expected Outcomes

AtmoSync aims to deliver:

- A simulated IoT streaming pipeline.
- Kafka-based environmental data ingestion.
- Snowflake data warehouse components.
- dbt-managed analytical data models.
- Commodity price comparison and arbitrage margin analysis.
- Environmental exposure and spoilage risk analytics.
- Interactive Streamlit and Apache Superset dashboards.
- Technical documentation and analytical reports.

## 12. Project Information

| Attribute | Details |
|---|---|
| Project Name | AtmoSync: Micro-Climate Arbitrage Analytics |
| Organization | Infotact Solutions |
| Internship Role | Data Associate L1 Intern |
| Domain | Data Analytics |
| Project Duration | 1 Month |
| Internship Duration | 3 Months |
| Project Type | Internship Major Project |

## 13. Development Status

**Current Stage:** Core Development and Integration Validation

AtmoSync has progressed beyond the initial repository setup and research phase. Core analytical modules, data ingestion components, simulated sensor streaming, dashboards, and automated tests are present in the repository.

### Implemented Components

- Python-based exploratory data analysis and data cleaning.
- Regional commodity price analysis and price-spread calculation.
- Arbitrage opportunity detection and estimated net margin calculation.
- Environmental spoilage risk scoring using configurable heuristic thresholds.
- Historical trend and anomaly detection modules.
- Weather and commodity data ingestion components.
- Simulated IoT sensor data generation and Kafka producer/consumer components.
- Snowflake loaders and SQL table definitions.
- dbt staging and intermediate models in `spoilage-arbitrage/dbt/`.
- Streamlit analytics dashboard with five sections.
- Apache Superset dashboard implemented and published with sensor KPI and analytical visualizations.

### Testing and Validation

The root automated test suite has passed **33 tests**.

Run the tests using:

```bash
python -m pytest tests/ -v
```

The Streamlit dashboard has also been launched and its five sections have been checked.

### Analytical Assumptions and Limitations

The current spoilage risk calculation uses exploratory temperature, humidity, precipitation, and wind thresholds. These are heuristic assumptions and should not be interpreted as scientifically validated, commodity-specific spoilage predictions.

Arbitrage margins are estimates based on configured transportation, handling, and transaction cost assumptions. Actual commercial decisions require verified market prices and logistics-related expenses.

The presence of individual pipeline components does not by itself establish complete end-to-end integration. Full integration validation remains pending.

### Remaining Project Activities

- Complete end-to-end integration validation across the data pipeline.
- Review and consolidate technical documentation.
- Capture final execution evidence and dashboard screenshots.
- Prepare the final project report and presentation.
- Conduct the final integrated project demonstration.

## 14. Author

**Deepa Saxena**

Data Associate L1 Intern
Data Analytics | Infotact Solutions

---

**AtmoSync – Where Climate Signals Meet Commodity Intelligence.**

