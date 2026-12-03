

from streaming.simulators.iot_simulator import (
    generate_sensor_reading,
    LOCATIONS,
    SENSORS,
)


def test_sensor_reading_structure():
    reading = generate_sensor_reading()

    required_fields = [
        "sensor_id",
        "location",
        "temperature",
        "humidity",
        "vibration",
        "timestamp",
        "anomaly_type",
    ]

    for field in required_fields:
        assert field in reading


def test_sensor_reading_values():
    reading = generate_sensor_reading()

    assert reading["sensor_id"].startswith("SENSOR-")
    assert reading["location"] in LOCATIONS

    assert 18 <= reading["temperature"] <= 42
    assert 40 <= reading["humidity"] <= 95
    assert 0.1 <= reading["vibration"] <= 10

    assert reading["anomaly_type"] in [
        "NORMAL",
        "HVAC_DRIFT",
        "HUMIDITY_SPIKE",
        "VIBRATION_SURGE",
    ]


def test_sensor_reading_timestamp():
    reading = generate_sensor_reading()

    assert isinstance(reading["timestamp"], str)
    assert "T" in reading["timestamp"]


def test_six_storage_locations():
    assert len(LOCATIONS) == 6


def test_three_sensors_per_location():
    assert len(SENSORS) == 6

    for location in LOCATIONS:
        assert len(SENSORS[location]) == 3
