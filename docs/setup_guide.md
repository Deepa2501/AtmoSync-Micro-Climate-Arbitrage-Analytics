# AtmoSync Setup Guide

## 1. Prerequisites

Install the following software before running the project:

- Python 3.10 or compatible version
- Git
- Docker Desktop with Docker Compose
- Apache Kafka (for sensor streaming)
- Snowflake account and access credentials (for warehouse integration)

## 2. Clone the Repository

```powershell
git clone https://github.com/Deepa2501/AtmoSync-Micro-Climate-Arbitrage-Analytics.git

cd AtmoSync-Micro-Climate-Arbitrage-Analytics
```

## 3. Create a Python Virtual Environment

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use an appropriate execution policy for the current user or activate the environment through another supported terminal.

## 4. Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

The requirements file includes:

- pandas and NumPy for data processing
- SciPy for scientific computing
- Matplotlib and Seaborn for visualization
- Plotly for interactive charts
- Streamlit for the analytics dashboard
- Snowflake Connector for warehouse connectivity
- confluent-kafka for Kafka streaming
- python-dotenv for environment configuration

## 5. Environment Configuration

Create a `.env` file in the project root.

Add the required configuration using your own credentials:

```dotenv
APP_NAME=AtmoSync
APP_ENV=development
LOG_LEVEL=INFO

KAFKA_BOOTSTRAP_SERVERS=localhost:9092
KAFKA_SENSOR_TOPIC=iot.sensor.readings

SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=ATMOSYNC_DB
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_ROLE=your_role
```

Replace placeholder values with valid configuration.

Never commit `.env` files, passwords, private keys, or other credentials to GitHub.

The current Snowflake connection utility uses password authentication.

## 6. Start the Streamlit Dashboard

From the project root, activate the virtual environment and run:

```powershell
streamlit run .\dashboards\streamlit_app.py
```

Streamlit normally opens the application in a browser at:

`http://localhost:8501`

The dashboard uses processed datasets and also includes Snowflake sensor-data access. Configure the required Snowflake connection before using features that depend on the warehouse.

## 7. Start Kafka Streaming

Ensure that a Kafka broker is running and accessible at the configured bootstrap server.

The default broker address is:

`localhost:9092`

The sensor topic is:

`iot.sensor.readings`

### Generate Sensor Readings

Run the producer:

```powershell
python -m streaming.producers.sensor_producer --records 60 --interval 0.1
```

This generates simulated sensor readings and publishes them to Kafka.

### Consume and Store Sensor Readings

After configuring Snowflake and creating the required raw sensor table, run:

```powershell
python -m streaming.consumers.snowflake_sink_consumer
```

The consumer validates incoming messages and writes valid readings into Snowflake.

The default sink consumer processes up to 10 messages per execution.

## 8. Docker and Superset

The project includes Docker Compose configurations under:

`spoilage-arbitrage/docker/`

The Superset service can be started with:

```powershell
docker compose -p atmosync-superset -f .\spoilage-arbitrage\docker\superset-compose.yml up -d --build
```

Access the local Superset application at:

`http://localhost:8088`

Use the locally configured administrator credentials. Do not reuse development credentials in production.

Dashboard import and Snowflake connectivity require separate configuration and verification.

## 9. Run Automated Tests

From the project root:

```powershell
python -m pytest tests/ -v
```

The latest recorded test result during project development was 33 passing tests.

Test results may vary after code or environment changes.

## 10. Project Directories

| Directory | Purpose |
|---|---|
| analytics/ | Analytical processing modules |
| config/ | Application and connection configuration |
| dashboards/ | Streamlit application and dashboard exports |
| data/ | Raw and processed datasets |
| dbt_atmosync/ | dbt project |
| docs/ | Project documentation |
| ingestion/ | Commodity and weather ingestion |
| reports/ | Analytical figures and outputs |
| scripts/ | Project utility scripts |
| snowflake/ | Snowflake table definitions and loaders |
| streaming/ | Kafka producers, consumers, and simulators |
| tests/ | Automated tests |
| spoilage-arbitrage/ | Additional spoilage and arbitrage pipeline components |

## 11. Troubleshooting

### Kafka Connection Failure

- Confirm Docker or Kafka broker is running.
- Verify the bootstrap server address.
- Confirm that the sensor topic exists.
- Check broker logs if necessary.

### Snowflake Connection Failure

- Verify account and username.
- Check password and warehouse configuration.
- Confirm database and schema access.
- Ensure the required Snowflake tables exist.

### Missing Python Dependencies

Run:

```powershell
pip install -r requirements.txt
```

### Streamlit Startup Issues

Confirm the virtual environment is activated and run:

```powershell
python -m streamlit run .\dashboards\streamlit_app.py
```

## 12. Important Notes

- Do not expose credentials in source code or documentation.
- The Kafka sink requires a reachable Kafka broker and a valid Snowflake connection.
- Snowflake SQL table definitions are maintained in `snowflake/tables/`.
- The dbt projects require their own profile and warehouse configuration.
- Full integration should be verified before treating the complete pipeline as production-ready.
