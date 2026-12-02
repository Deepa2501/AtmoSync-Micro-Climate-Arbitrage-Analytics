
import argparse
import json
import time

from confluent_kafka import Producer

from streaming.config.kafka_config import (
    KAFKA_CONFIG,
    SENSOR_TOPIC,
)

from streaming.simulators.iot_simulator import (
    LOCATIONS,
    generate_sensor_reading,
)


def delivery_report(err, message):
    """Report Kafka message delivery status."""

    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(
            f"Delivered: {message.key().decode('utf-8')} "
            f"| Topic: {message.topic()} "
            f"| Partition: {message.partition()}"
        )


def run_producer(total_records=60, interval=0.1):
    """Generate balanced readings and publish them to Kafka."""

    if total_records < 1 or interval < 0:
        raise ValueError("Invalid record count or interval.")

    producer = Producer(KAFKA_CONFIG)

    location_counts = {
        location: 0 for location in LOCATIONS
    }

    delivered = {"count": 0}
    failed = {"count": 0}

    def track_delivery(err, message):
        delivery_report(err, message)

        if err is not None:
            failed["count"] += 1
        else:
            delivered["count"] += 1

    print("Starting AtmoSync Kafka Producer...")
    print(f"Kafka topic: {SENSOR_TOPIC}")
    print(f"Target records: {total_records}")

    try:
        for index in range(total_records):

            location = LOCATIONS[index % len(LOCATIONS)]

            reading = generate_sensor_reading(
                location=location
            )

            producer.produce(
                topic=SENSOR_TOPIC,
                key=reading["sensor_id"],
                value=json.dumps(reading),
                callback=track_delivery,
            )

            producer.poll(0)

            location_counts[location] += 1

            if interval > 0:
                time.sleep(interval)

        remaining = producer.flush(30)

        if remaining:
            print(
                f"Warning: {remaining} messages "
                "were not confirmed before timeout."
            )

    except KeyboardInterrupt:
        print("Producer interrupted.")
        producer.flush(30)

    except Exception as error:
        print(f"Producer error: {error}")
        producer.flush(30)
        raise

    finally:
        print("\nKafka Producer Summary:")
        print(f"Delivered: {delivered['count']}")
        print(f"Failed: {failed['count']}")

        for location, count in location_counts.items():
            print(f"{location}: {count} readings")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="AtmoSync Kafka Sensor Producer"
    )

    parser.add_argument(
        "--records",
        type=int,
        default=60,
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=0.1,
    )

    args = parser.parse_args()

    if args.records < 1 or args.interval < 0:
        parser.error(
            "Records must be positive and interval cannot be negative."
        )

    run_producer(
        total_records=args.records,
        interval=args.interval,
    )
