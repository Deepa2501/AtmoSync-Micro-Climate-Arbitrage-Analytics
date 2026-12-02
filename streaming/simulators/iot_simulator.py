
import argparse
import json
import random
import time
from datetime import datetime, timezone


# Six simulated agricultural storage locations
LOCATIONS = [
    "New York",
    "Los Angeles",
    "Chicago",
    "Houston",
    "Miami",
    "Seattle",
]

# Three sensors per location = 18 sensors
SENSORS = {
    location: [
        f"SENSOR-{location[:3].upper()}-{i:03d}"
        for i in range(1, 4)
    ]
    for location in LOCATIONS
}


def generate_sensor_reading(location=None, sensor_id=None):
    """Generate one simulated IoT sensor reading."""

    if location is None:
        location = random.choice(LOCATIONS)

    if sensor_id is None:
        sensor_id = random.choice(SENSORS[location])

    temperature = random.uniform(18, 32)
    humidity = random.uniform(40, 75)
    vibration = random.uniform(0.1, 4.0)

    # Simulate occasional environmental anomalies
    anomaly = "NORMAL"

    if random.random() < 0.10:
        anomaly = random.choice([
            "HVAC_DRIFT",
            "HUMIDITY_SPIKE",
            "VIBRATION_SURGE",
        ])

        if anomaly == "HVAC_DRIFT":
            temperature += random.uniform(5, 10)

        elif anomaly == "HUMIDITY_SPIKE":
            humidity = random.uniform(80, 95)

        elif anomaly == "VIBRATION_SURGE":
            vibration = random.uniform(6, 10)

    return {
        "sensor_id": sensor_id,
        "location": location,
        "temperature": round(temperature, 2),
        "humidity": round(humidity, 2),
        "vibration": round(vibration, 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "anomaly_type": anomaly,
    }


def run_simulator(interval=2, total_records=600, dry_run=True):
    """Generate readings across all six locations."""

    print("Starting AtmoSync IoT Sensor Simulator...")
    print(f"Locations: {len(LOCATIONS)}")
    print(f"Sensors: {sum(len(v) for v in SENSORS.values())}")
    print(f"Target records: {total_records}")

    records_per_location = {location: 0 for location in LOCATIONS}

    try:
        for index in range(total_records):

            location = LOCATIONS[index % len(LOCATIONS)]
            sensor_id = random.choice(SENSORS[location])

            reading = generate_sensor_reading(
                location=location,
                sensor_id=sensor_id,
            )

            print(json.dumps(reading))

            records_per_location[location] += 1

            if index < total_records - 1:
                time.sleep(interval)

    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")

    print("\nSimulation Summary:")

    for location, count in records_per_location.items():
        print(f"{location}: {count} readings")

    print("AtmoSync IoT Sensor Simulation Completed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--records",
        type=int,
        default=600,
        help="Number of sensor readings",
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=0.1,
        help="Delay between readings in seconds",
    )

    args = parser.parse_args()

    if args.records < 1 or args.interval < 0:
        parser.error("Records must be positive and interval cannot be negative.")

    run_simulator(
        interval=args.interval,
        total_records=args.records,
    )
