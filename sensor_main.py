
# sensor.py

import time
import threading
import glob

import board
from pms5003 import PMS5003

from adafruit_sgp41.sgp41 import SGP41
from sensirion_gas_index_algorithm.voc_algorithm import VocAlgorithm
from sensirion_gas_index_algorithm.nox_algorithm import NoxAlgorithm


# ==========================================
# CONFIGURATION
# ==========================================

SGP41_SAMPLE_INTERVAL = 1.0
SGP41_RETRY_INTERVAL = 2.0
SGP41_MAX_READING_AGE = 3.0

PMS5003_DEVICE = "/dev/serial0"
PMS5003_BAUDRATE = 9600

DS18B20_DEVICE_PATH = "/sys/bus/w1/devices/28-*"


# ==========================================
# SGP41 VOC / NOx SENSOR
# ==========================================

class SGP41Sensor:

    def __init__(self):

        # Initialize I2C and sensor
        self.i2c = board.I2C()
        self.sensor = SGP41(self.i2c)

        # Initialize gas index algorithms
        self.voc_algorithm = VocAlgorithm()
        self.nox_algorithm = NoxAlgorithm()

        # Latest measurement information
        self.latest_reading = None
        self.last_sample_time = None
        self.error = None

        # Thread synchronization
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.thread = None

    # --------------------------------------
    # Start sampling thread
    # --------------------------------------

    def start(self):

        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        with self.lock:
            self.latest_reading = None
            self.last_sample_time = None
            self.error = None

        self.thread = threading.Thread(
            target=self._sampling_loop,
            daemon=True
        )

        self.thread.start()

    # --------------------------------------
    # Record communication errors
    # --------------------------------------

    def _record_error(self, error):

        with self.lock:
            self.error = str(error)
            self.latest_reading = None
            self.last_sample_time = None

        print("SGP41 communication error:", error)

    # --------------------------------------
    # SGP41 conditioning
    # --------------------------------------

    def _condition_sensor(self):

        print("Conditioning SGP41...")

        count = 0

        while count < 10:

            if self.stop_event.is_set():
                return False

            try:

                self.sensor.conditioning()

                count += 1

                print(f"Conditioning {count}/10")

                with self.lock:
                    self.error = None

                if self.stop_event.wait(1.0):
                    return False

            except Exception as error:

                self._record_error(error)

                print(
                    "Retrying SGP41 conditioning..."
                )

                if self.stop_event.wait(
                    SGP41_RETRY_INTERVAL
                ):
                    return False

        print("SGP41 conditioning complete")

        return True

    # --------------------------------------
    # Sampling loop
    # --------------------------------------

    def _sampling_loop(self):

        try:

            # Condition before normal sampling
            if not self._condition_sensor():
                return

            while not self.stop_event.is_set():

                try:

                    # Read raw gas measurements
                    raw_voc, raw_nox = (
                        self.sensor.measure_raw()
                    )

                    # Calculate gas indices
                    voc_index = (
                        self.voc_algorithm.process(raw_voc)
                    )

                    nox_index = (
                        self.nox_algorithm.process(raw_nox)
                    )

                    # Some algorithm outputs may be
                    # zero during initialization.
                    voc_value = (
                        float(voc_index)
                        if voc_index is not None
                        and voc_index > 0
                        else None
                    )

                    nox_value = (
                        float(nox_index)
                        if nox_index is not None
                        and nox_index > 0
                        else None
                    )

                    # Prepare reading
                    reading = {
                        "raw_voc": float(raw_voc),
                        "raw_nox": float(raw_nox),

                        "voc_index": voc_value,
                        "nox_index": nox_value
                    }

                    # Update shared values
                    with self.lock:

                        self.latest_reading = reading
                        self.last_sample_time = (
                            time.monotonic()
                        )
                        self.error = None

                    # Maintain approximately
                    # one sample per second
                    if self.stop_event.wait(
                        SGP41_SAMPLE_INTERVAL
                    ):
                        break

                except Exception as error:

                    # Clear invalid readings
                    self._record_error(error)

                    # Retry instead of terminating
                    # the background thread
                    if self.stop_event.wait(
                        SGP41_RETRY_INTERVAL
                    ):
                        break

        except Exception as error:

            self._record_error(error)

    # --------------------------------------
    # Retrieve latest reading
    # --------------------------------------

    def read(self):

        with self.lock:

            if self.latest_reading is None:
                return None

            if self.last_sample_time is None:
                return None

            # Reject readings that are too old
            age = (
                time.monotonic()
                - self.last_sample_time
            )

            if age > SGP41_MAX_READING_AGE:
                return None

            return self.latest_reading.copy()

    # --------------------------------------
    # Stop sampling thread
    # --------------------------------------

    def stop(self):

        self.stop_event.set()

        if self.thread is not None:

            if self.thread.is_alive():
                self.thread.join(timeout=3)

        print("SGP41 sensor stopped")


# ==========================================
# PMS5003 PARTICULATE SENSOR
# ==========================================

class PMS5003Sensor:

    def __init__(self):

        self.sensor = PMS5003(
            device=PMS5003_DEVICE,
            baudrate=PMS5003_BAUDRATE
        )

    # --------------------------------------
    # Read particulate concentrations
    # --------------------------------------

    def read(self):

        # The PMS5003 library raises an
        # exception if a UART read times out.
        # main.py handles those exceptions.

        data = self.sensor.read()

        return {
            "pm1_0": float(
                data.pm_ug_per_m3(1.0)
            ),

            "pm2_5": float(
                data.pm_ug_per_m3(2.5)
            ),

            "pm10": float(
                data.pm_ug_per_m3(10)
            )
        }


# ==========================================
# DS18B20 TEMPERATURE SENSOR
# ==========================================

def read_temperature_c() -> float | None:
    """
    Read a DS18B20 temperature measurement.

    Returns:
        Temperature in Celsius, or None
        when the reading is unavailable.
    """

    # Locate the DS18B20 sensor
    devices = glob.glob(
        DS18B20_DEVICE_PATH
    )

    if not devices:
        return None

    device_file = (
        devices[0] + "/w1_slave"
    )

    try:

        with open(
            device_file,
            "r",
            encoding="utf-8"
        ) as file:

            lines = file.readlines()

        # Require both expected lines
        if len(lines) < 2:
            return None

        # Validate 1-Wire CRC
        if not lines[0].strip().endswith("YES"):
            return None

        # Locate temperature information
        temp_pos = lines[1].find("t=")

        if temp_pos == -1:
            return None

        raw_temp = (
            lines[1][temp_pos + 2:].strip()
        )

        temperature_c = (
            float(raw_temp) / 1000.0
        )

        return temperature_c

    except (
        OSError,
        ValueError,
        IndexError
    ) as error:

        print(
            "DS18B20 read error:",
            error
        )

        return None


# ==========================================
# FAHRENHEIT CONVERSION
# ==========================================

def read_temperature_f() -> float | None:
    """
    Return the DS18B20 temperature
    in degrees Fahrenheit.
    """

    temp_c = read_temperature_c()

    if temp_c is None:
        return None

    return (temp_c * 9 / 5) + 32
