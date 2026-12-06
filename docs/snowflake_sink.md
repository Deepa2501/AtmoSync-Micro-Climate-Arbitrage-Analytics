# AtmoSync Kafka-to-Snowflake Sink Consumer

## Overview

The Snowflake Sink Consumer is responsible for transferring IoT sensor readings from Apache Kafka into Snowflake.

### Data Flow

IoT Simulator → Kafka Producer → Kafka Topic → Snowflake Sink Consumer → Snowflake RAW_SENSOR_DATA

## Components

- `streaming/simulators/iot_simulator.py`: Generates simulated sensor readings.
- `streaming/producers/sensor_producer.py`: Publishes readings to Kafka.
- `streaming/consumers/snowflake_sink_consumer.py`: Consumes, validates, and inserts readings into Snowflake.
- `snowflake/tables/create_sensor_table.sql`: Defines the raw sensor data table.
- `tests/test_snowflake_sink.py`: Tests validation and database insertion logic.

## Database Setup

Execute the following SQL file in Snowflake:

`snowflake/tables/create_sensor_table.sql`

It creates:

`ATMOSYNC_DB.RAW.RAW_SENSOR_DATA`

The table stores:
- Sensor ID
- Location
- Temperature
- Humidity
- Vibration
- Sensor timestamp
- Ingestion timestamp

## Configuration

Configure the required Kafka and Snowflake credentials in your local `.env` file.

Never commit `.env` or private keys to Git.

Kafka broker configuration:
- `KAFKA_BOOTSTRAP_SERVERS`
- `KAFKA_SENSOR_TOPIC`

Snowflake configuration:
- Account
- User
- Password
- Warehouse
- Database
- Schema

## Running the Consumer

Start the Kafka broker and ensure the sensor topic is available.

Run the producer:

```bash
python -m streaming.producers.sensor_producer
```

Run the Snowflake sink consumer:

```bash
python -m streaming.consumers.snowflake_sink_consumer
```

## Validation and Error Handling

The consumer validates:
- Required message fields
- Sensor ID and location
- Numeric sensor values
- Finite numeric values
- Valid timezone-aware timestamps

Invalid messages are rejected instead of being inserted.

Valid records are inserted using parameterized SQL queries.

Kafka offsets are committed after successful Snowflake insertion and database commit.

## Testing

Run the sink consumer tests:

```bash
python -m pytest tests/test_snowflake_sink.py -v
```

Run the configured project test suite:

```bash
python -m pytest -v
```

## Integration Testing

Live end-to-end testing requires:
- A running Kafka broker
- A configured Kafka topic
- Valid Snowflake credentials
- The RAW_SENSOR_DATA table created in Snowflake

Unit tests can run independently using mocked database operations.

## Live End-to-End Integration Test (December 6, 2026)

A live Kafka-to-Snowflake integration test was successfully executed using the configured Kafka broker and Snowflake database.

### Test Environment

- Kafka topic: `iot.sensor.readings`
- Kafka broker: `localhost:9092`
- Snowflake database: `ATMOSYNC_DB`
- Snowflake schema: `RAW`
- Target table: `RAW_SENSOR_DATA`
- Dedicated consumer group: `atmosync-e2e-test-20261206`

### Test Execution

1. Generated a simulated IoT sensor reading for New York.
2. Published the JSON message to Kafka.
3. Confirmed delivery to partition 0, offset 6.
4. Consumed the exact message using a dedicated consumer group.
5. Validated sensor fields and timestamp.
6. Executed the Snowflake MERGE operation.
7. Successfully committed the Snowflake transaction.
8. Successfully committed the Kafka offset.
9. Independently verified the inserted record in Snowflake.

### Verified Sensor Record

| Field | Value |
|---|---|
| SENSOR_ID | SENSOR-NEW-001 |
| LOCATION | New York |
| TEMPERATURE | 25.84 |
| HUMIDITY | 56.97 |
| VIBRATION | 3.22 |
| KAFKA_PARTITION | 0 |
| KAFKA_OFFSET | 6 |

### Integration Test Results

- Kafka message delivery: Successful
- Sensor validation: Successful
- Snowflake MERGE: Successful
- Snowflake transaction commit: Successful
- Kafka offset commit: Successful
- Snowflake record verification: Successful
- Records before test: 22
- Records after test: 23

The original Snowflake sink consumer group was not used for this isolated integration test.

### Automated Test Results

Executed:

```bash
python -m pytest -v
```

**Result: 17 tests passed, 0 failed.**

The live integration test was performed separately from automated unit tests and verified actual Kafka message delivery and Snowflake database insertion.

### Conclusion

The live end-to-end integration test confirmed that simulated IoT sensor readings can be published to Apache Kafka, consumed, validated, and successfully persisted in Snowflake using the MERGE-based sink implementation.