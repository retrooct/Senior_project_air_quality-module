
# database.py

import os
import math

import influxdb_client

from influxdb_client import Point
from influxdb_client.client.write_api import SYNCHRONOUS


# ==========================================
# INFLUXDB CONFIGURATION
# ==========================================

org = "Senior_project"
url = "http://localhost:8086"
bucket = "weather_data"

MEASUREMENT = "air_quality"
DEVICE_NAME = "raspberry_pi"


# ==========================================
# FIELD CONFIGURATION
# ==========================================

SENSOR_FIELDS = [
    "temperature_c",
    "humidity",
    "pm1_0",
    "pm2_5",
    "pm10",
    "raw_voc",
    "raw_nox",
    "voc_index",
    "nox_index"
]

INFERENCE_FIELDS = [
    "smoke_score",
    "dust_score",
    "urban_pollution_score",
    "general_danger_score",
    "particle_pollution_score",
    "coarse_particle_score",
    "voc_event_score",
    "nox_event_score"
]

TEXT_FIELDS = [
    "pm25_aqi_category",
    "voc_state",
    "nox_state",
    "event",
    "danger_level"
]


# ==========================================
# NUMERIC VALIDATION
# ==========================================

def valid_number(value):
    """
    Check whether a value is a finite number.

    Reject:
        None
        Invalid strings
        NaN
        Infinity
        Boolean values
    """

    if value is None:
        return False

    if isinstance(value, bool):
        return False

    try:
        number = float(value)

        return math.isfinite(number)

    except (TypeError, ValueError, OverflowError):
        return False


# ==========================================
# SAVE SENSOR AND INFERENCE DATA
# ==========================================

def save_reading(sensor_data, result):
    """
    Save available measurements to InfluxDB.

    Missing sensors do not prevent valid
    measurements from being uploaded.

    Returns:
        True if the write succeeds.
        False if the write fails or no
        valid sensor data is available.
    """

    # --------------------------------------
    # Check authentication token
    # --------------------------------------

    token = os.environ.get("INFLUXDB_TOKEN")

    if not token:
        print("InfluxDB error: INFLUXDB_TOKEN is not set")
        return False

    # Protect against unexpected inputs
    if not isinstance(sensor_data, dict):
        print("InfluxDB error: Invalid sensor data")
        return False

    if not isinstance(result, dict):
        result = {}

    # --------------------------------------
    # Create measurement
    # --------------------------------------

    point = (
        Point(MEASUREMENT)
        .tag("device", DEVICE_NAME)
    )

    sensor_count = 0

    # --------------------------------------
    # Sensor measurements
    # --------------------------------------

    for name in SENSOR_FIELDS:

        value = sensor_data.get(name)

        if valid_number(value):

            point = point.field(
                name,
                float(value)
            )

            sensor_count += 1

    # Do not create a misleading reading
    # if all sensors are unavailable.
    if sensor_count == 0:
        print(
            "InfluxDB: No valid sensor measurements "
            "available; skipping upload"
        )
        return False

    # --------------------------------------
    # Inference scores
    # --------------------------------------

    for name in INFERENCE_FIELDS:

        value = result.get(name)

        if valid_number(value):

            point = point.field(
                name,
                int(float(value))
            )

    # --------------------------------------
    # PM10 / PM2.5 ratio
    # --------------------------------------

    ratio = result.get("pm10_pm25_ratio")

    if valid_number(ratio):

        point = point.field(
            "pm10_pm25_ratio",
            float(ratio)
        )

    # --------------------------------------
    # PM2.5 AQI-like estimate
    # --------------------------------------

    pm25_aqi = result.get("pm25_aqi")

    if valid_number(pm25_aqi):

        point = point.field(
            "pm25_aqi",
            int(float(pm25_aqi))
        )

    # --------------------------------------
    # Text classifications
    # --------------------------------------

    for name in TEXT_FIELDS:

        value = result.get(name)

        if value is not None:

            point = point.field(
                name,
                str(value)
            )

    # --------------------------------------
    # Inference explanations
    # --------------------------------------

    explanations = result.get("results")

    if isinstance(explanations, (list, tuple)):

        if explanations:

            point = point.field(
                "results",
                "\n".join(
                    str(item)
                    for item in explanations
                )
            )

    elif isinstance(explanations, str):

        if explanations.strip():

            point = point.field(
                "results",
                explanations
            )

    # --------------------------------------
    # Write to InfluxDB
    # --------------------------------------

    try:

        with influxdb_client.InfluxDBClient(
            url=url,
            token=token,
            org=org,
            timeout=10000
        ) as client:

            with client.write_api(
                write_options=SYNCHRONOUS
            ) as write_api:

                write_api.write(
                    bucket=bucket,
                    org=org,
                    record=point
                )

        print(
            "InfluxDB: Data saved successfully "
            f"({sensor_count} sensor fields)"
        )

        return True

    except Exception as error:

        print(
            "InfluxDB write failed:",
            error
        )

        return False
