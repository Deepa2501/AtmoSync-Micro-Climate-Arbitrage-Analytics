
"""
AtmoSync Kafka-to-Snowflake Sink Consumer.

Consumes, validates, and stores Kafka sensor readings
in Snowflake using idempotent MERGE operations.
"""

import json
import math
from datetime import datetime, timezone

from confluent_kafka import Consumer, KafkaException

from streaming.config.kafka_config import KAFKA_CONFIG, SENSOR_TOPIC
from config.snowflake_connection import get_snowflake_connection


SINK_CONSUMER_GROUP_ID = "atmosync-snowflake-sink"



MERGE_SENSOR_SQL = """
    MERGE INTO ATMOSYNC_DB.RAW.RAW_SENSOR_DATA AS target
    USING (
        SELECT
            %s AS SENSOR_ID,
            %s AS LOCATION,
            %s AS TEMPERATURE,
            %s AS HUMIDITY,
            %s AS VIBRATION,
            %s AS EVENT_TIMESTAMP,
            %s AS KAFKA_PARTITION,
            %s AS KAFKA_OFFSET
    ) AS source
    ON target.KAFKA_PARTITION = source.KAFKA_PARTITION
       AND target.KAFKA_OFFSET = source.KAFKA_OFFSET

    WHEN NOT MATCHED THEN
        INSERT (
            SENSOR_ID,
            LOCATION,
            TEMPERATURE,
            HUMIDITY,
            VIBRATION,
            EVENT_TIMESTAMP,
            KAFKA_PARTITION,
            KAFKA_OFFSET
        )
        VALUES (
            source.SENSOR_ID,
            source.LOCATION,
            source.TEMPERATURE,
            source.HUMIDITY,
            source.VIBRATION,
            source.EVENT_TIMESTAMP,
            source.KAFKA_PARTITION,
            source.KAFKA_OFFSET
        )
"""

def validate_sensor_reading(data):
    """Validate and normalize an incoming sensor reading."""

    if not isinstance(data, dict):
        raise ValueError("Sensor message must be a JSON object.")

    required_fields = [
        "sensor_id",
        "location",
        "temperature",
        "humidity",
        "vibration",
        "timestamp"
    ]

    missing = [field for field in required_fields if field not in data]

    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")

    for field in ("sensor_id", "location"):
        if not isinstance(data[field], str) or not data[field].strip():
            raise ValueError(f"Invalid {field}")

    numeric_values = {}

    for field in ("temperature", "humidity", "vibration"):
        value = data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Invalid numeric field: {field}")

        if not math.isfinite(value):
            raise ValueError(f"Non-finite value: {field}")

        numeric_values[field] = float(value)

    timestamp = data["timestamp"]

    if not isinstance(timestamp, str):
        raise ValueError("Timestamp must be a string.")

    try:
        parsed_timestamp = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )
    except ValueError as error:
        raise ValueError("Invalid sensor timestamp.") from error

    if parsed_timestamp.tzinfo is None:
        raise ValueError("Timestamp must include timezone information.")

    return (
        data["sensor_id"].strip(),
        data["location"].strip(),
        numeric_values["temperature"],
        numeric_values["humidity"],
        numeric_values["vibration"],
        parsed_timestamp.astimezone(timezone.utc)
    )


def insert_sensor_reading(cursor, sensor_data, partition, offset):
    """Merge one Kafka message into Snowflake."""

    parameters = (
        *sensor_data,
        partition,
        offset
    )

    cursor.execute(MERGE_SENSOR_SQL, parameters)


def run_sink_consumer(total_records=10):
    """Consume Kafka messages and safely store them in Snowflake."""

    consumer = None
    connection = None
    cursor = None

    received = 0
    processed = 0
    rejected = 0

    try:
        connection = get_snowflake_connection()

        # Explicit transaction control.
        connection.autocommit(False)

        cursor = connection.cursor()

        consumer_config = {
            **KAFKA_CONFIG,
            "group.id": SINK_CONSUMER_GROUP_ID,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "enable.auto.offset.store": False
        }

        consumer = Consumer(consumer_config)
        consumer.subscribe([SENSOR_TOPIC])

        print("Starting AtmoSync Snowflake Sink Consumer...")
        print(f"Listening to topic: {SENSOR_TOPIC}")

        while received < total_records:
            message = consumer.poll(2.0)

            if message is None:
                continue

            if message.error():
                raise KafkaException(message.error())

            partition = message.partition()
            offset = message.offset()

            try:
                raw_data = json.loads(
                    message.value().decode("utf-8")
                )

                sensor_data = validate_sensor_reading(raw_data)

            except (ValueError, UnicodeDecodeError) as error:
                print(f"Rejected invalid message: {error}")

                consumer.commit(
                    message=message,
                    asynchronous=False
                )

                rejected += 1
                received += 1
                continue

            try:
                insert_sensor_reading(
                    cursor,
                    sensor_data,
                    partition,
                    offset
                )

                # Commit Snowflake before committing Kafka offset.
                connection.commit()

            except Exception:
                connection.rollback()
                raise

            # Kafka can replay the message if offset commit fails.
            consumer.commit(
                message=message,
                asynchronous=False
            )

            processed += 1
            received += 1

            print(
                f"Processed sensor: {sensor_data[0]} | "
                f"Partition: {partition} | Offset: {offset}"
            )

    except KeyboardInterrupt:
        print("Sink consumer interrupted.")

    finally:
        if consumer is not None:
            consumer.close()

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

        print("\nSnowflake Sink Consumer completed.")
        print(f"Total messages received: {received}")
        print(f"Valid messages processed: {processed}")
        print(f"Messages rejected: {rejected}")


if __name__ == "__main__":
    run_sink_consumer()
