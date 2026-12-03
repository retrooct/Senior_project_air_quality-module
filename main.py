
# main.py

import time

from sensor import (
    SGP41Sensor,
    PMS5003Sensor,
    read_temperature_c
)
from inference import calculate_index
from database import save_reading


# ==========================================
# CONFIGURATION
# ==========================================

READ_INTERVAL = 5


# ==========================================
# FORMATTING HELPER
# ==========================================

def format_value(value, decimals=2):
    if value is None:
        return "Not available"

    if isinstance(value, (int, float)):
        return f"{value:.{decimals}f}"

    return str(value)


# ==========================================
# FALLBACK INFERENCE RESULTS
# ==========================================

def unavailable_result():
    """
    Used when pollution measurements are
    unavailable or inference fails.

    Missing data must not be classified
    as clean or safe air.
    """

    return {
        "pm25_aqi": None,
        "pm25_aqi_category": "Unavailable",

        "voc_state": "Unavailable",
        "nox_state": "Unavailable",

        "smoke_score": None,
        "dust_score": None,
        "urban_pollution_score": None,

        "general_danger_score": None,
        "danger_level": "Unknown",

        "event": "Insufficient Data",

        "results": [
            "Insufficient sensor data for pollution classification."
        ]
    }


# ==========================================
# SENSOR INITIALIZATION
# ==========================================

print("Initializing sensors...", flush=True)

sgp41 = None
pms5003 = None

# Initialize SGP41
try:
    sgp41 = SGP41Sensor()
    sgp41.start()
    print("SGP41 initialized")

except Exception as error:
    print("SGP41 initialization failed:", error)
    sgp41 = None


# Initialize PMS5003
try:
    pms5003 = PMS5003Sensor()
    print("PMS5003 initialized")

except Exception as error:
    print("PMS5003 initialization failed:", error)
    pms5003 = None


print("Sensor initialization complete")
print("Starting monitoring loop...\n")


# ==========================================
# MAIN MONITORING LOOP
# ==========================================

try:

    while True:

        # ==================================
        # TEMPERATURE AND HUMIDITY
        # ==================================

        temperature_c = None
        humidity = None

        try:
            temperature_c = read_temperature_c()

        except Exception as error:
            print("DS18B20 reading failed:", error)


        # ==================================
        # PMS5003 PARTICULATE MEASUREMENTS
        # ==================================

        pm1_0 = None
        pm2_5 = None
        pm10 = None

        if pms5003 is not None:

            try:
                pm_data = pms5003.read()

                pm1_0 = pm_data["pm1_0"]
                pm2_5 = pm_data["pm2_5"]
                pm10 = pm_data["pm10"]

            except Exception as error:
                print("PMS5003 reading failed:", error)

        else:
            print("PMS5003 unavailable")


        # ==================================
        # SGP41 VOC / NOx MEASUREMENTS
        # ==================================

        raw_voc = None
        raw_nox = None

        voc_index = None
        nox_index = None

        if sgp41 is not None:

            try:
                gas_data = sgp41.read()

                if gas_data is None:

                    if sgp41.error is not None:
                        print(
                            "SGP41 error:",
                            sgp41.error
                        )

                    else:
                        print("SGP41 conditioning...")

                else:

                    raw_voc = gas_data["raw_voc"]
                    raw_nox = gas_data["raw_nox"]

                    voc_index = gas_data["voc_index"]
                    nox_index = gas_data["nox_index"]

            except Exception as error:
                print("SGP41 reading failed:", error)

        else:
            print("SGP41 unavailable")


        # ==================================
        # ENVIRONMENTAL INFERENCE
        # ==================================

        pm_available = all(
            value is not None
            for value in (
                pm1_0,
                pm2_5,
                pm10
            )
        )

        result = unavailable_result()

        if pm_available:

            try:
                result = calculate_index(
                    temperature_c=temperature_c,
                    humidity=humidity,

                    pm1_0=pm1_0,
                    pm2_5=pm2_5,
                    pm10=pm10,

                    voc_index=voc_index,
                    nox_index=nox_index
                )

            except Exception as error:
                print(
                    "Inference calculation failed:",
                    error
                )

                result = unavailable_result()

        else:
            print(
                "Inference unavailable: "
                "missing particulate measurements"
            )


        # ==================================
        # DISPLAY SENSOR MEASUREMENTS
        # ==================================

        print("======================================")
        print("LOCAL ENVIRONMENTAL ASSESSMENT")
        print("======================================")

        print(
            "Temperature:",
            format_value(temperature_c),
            "C"
        )

        print(
            "Humidity:",
            format_value(humidity),
            "%"
        )

        print(
            "PM1.0:",
            format_value(pm1_0),
            "ug/m3"
        )

        print(
            "PM2.5:",
            format_value(pm2_5),
            "ug/m3"
        )

        print(
            "PM10:",
            format_value(pm10),
            "ug/m3"
        )

        print()


        # ==================================
        # PM2.5 AQI-LIKE ASSESSMENT
        # ==================================

        print("PM2.5 AQI-LIKE ASSESSMENT")

        print(
            "AQI-like value:",
            format_value(result["pm25_aqi"], 0)
        )

        print(
            "AQI category:",
            result["pm25_aqi_category"]
        )

        print()


        # ==================================
        # VOC / NOx ASSESSMENT
        # ==================================

        print("GAS SENSOR ASSESSMENT")

        print(
            "Raw VOC:",
            format_value(raw_voc, 0)
        )

        print(
            "VOC Index:",
            format_value(voc_index, 0)
        )

        print(
            "VOC State:",
            result["voc_state"]
        )

        print()

        print(
            "Raw NOx:",
            format_value(raw_nox, 0)
        )

        print(
            "NOx Index:",
            format_value(nox_index, 0)
        )

        print(
            "NOx State:",
            result["nox_state"]
        )

        print()


        # ==================================
        # ENVIRONMENTAL INFERENCE RESULTS
        # ==================================

        print("ENVIRONMENTAL INFERENCE")

        print(
            "Smoke score:",
            format_value(result["smoke_score"], 0)
        )

        print(
            "Dust score:",
            format_value(result["dust_score"], 0)
        )

        print(
            "Urban pollution score:",
            format_value(
                result["urban_pollution_score"], 0
            )
        )

        print(
            "General danger score:",
            format_value(
                result["general_danger_score"], 0
            )
        )

        print(
            "Danger level:",
            result["danger_level"]
        )

        print(
            "Event:",
            result["event"]
        )

        print()


        # ==================================
        # EXPLANATION MESSAGES
        # ==================================

        print("REASONING RESULTS")

        for explanation in result["results"]:
            print("-", explanation)

        print("======================================")
        print()


        # ==================================
        # PREPARE SENSOR DATA
        # ==================================

        sensor_data = {
            "temperature_c": temperature_c,
            "humidity": humidity,

            "pm1_0": pm1_0,
            "pm2_5": pm2_5,
            "pm10": pm10,

            "raw_voc": raw_voc,
            "raw_nox": raw_nox,

            "voc_index": voc_index,
            "nox_index": nox_index
        }


        # ==================================
        # DATABASE UPLOAD
        # ==================================

        try:

            saved = save_reading(
                sensor_data,
                result
            )

            if saved:
                print("Database update successful")

            else:
                print("Database update failed")

        except Exception as error:
            print(
                "Database upload error:",
                error
            )

        print()


        # ==================================
        # WAIT FOR NEXT READING
        # ==================================

        time.sleep(READ_INTERVAL)


# ==========================================
# SHUTDOWN
# ==========================================

except KeyboardInterrupt:

    print("\nMonitoring stopped by user")


finally:

    if sgp41 is not None:

        try:
            sgp41.stop()
            print("SGP41 sampling stopped")

        except Exception as error:
            print("SGP41 shutdown error:", error)

    print("Monitoring program stopped")
