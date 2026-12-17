# Air Quality Monitoring Station

A senior engineering project that combines environmental sensors, data collection, and a dashboard to monitor local air conditions. The project investigates how particulate measurements and gas-sensor indices can support estimates of possible smoke, dust, and urban pollution events with the help of software inference. Furthermore, provide a proper enclosure that ensure effective and accurate air-quality sensing.


## 1. Project Overview

### 1.1 Project Goals

- Collect particulate matter, temperature, humidity, and gas-sensor measurements.
- Display current readings and measurement history in Grafana.
- Generate understandable explanations for elevated readings.
- Develop a compact sensor assembly with organized power and signal connections.
- Improve startup behavior, reliability, and first-time configurations to be close to a serviceable product.
- Design an CAD enclosure that houses the hardware to ensure proper and effective airflow for environmental sensing.

### 1.2 System Overview

The Raspberry Pi prototype provides the starting point for sensor acquisition, analysis, and visualization. The planned ESP32-C6 node moves sensor connections onto a dedicated carrier PCB.

The proposed node uses a shared I²C bus for compatible environmental sensors and a separate UART connection for the particulate sensor. Integration between the ESP32 node and the Raspberry Pi remains part of the development work.

## 2. System Design and Architecture

### 2.1 Hardware Components


The project explores two hardware architectures for environmental monitoring. The initial proof of concept uses a Raspberry Pi 4 to collect environmental measurements and process them through Python. An alternative design uses an ESP32-C6 microcontroller with a custom PCB to provide a more compact and dedicated sensor acquisition platform.

#### 2.1.1 Raspberry Pi 4 — Proof of Concept

The Raspberry Pi 4 serves as the primary processing platform for the environmental monitoring prototype. It integrates environmental sensors through multiple communication interfaces and supports local data processing, database storage, and visualization.

| Component | Function | Communication |
|---|---|---|
| Raspberry Pi 4 | Central processing, sensor acquisition, and environmental inference | GPIO |
| PMS5003 | Measures PM1.0, PM2.5, and PM10 particulate matter concentrations | UART |
| SGP41 | Measures raw VOC and NOx signals for relative gas-index calculations | I²C |
| DS18B20 | Measures ambient temperature | 1-Wire |
| PiPower 5 HAT | Provides battery backup and power management | Raspberry Pi GPIO / power interface |

The Raspberry Pi implementation demonstrates the feasibility of integrating multiple sensors into a unified monitoring system. Measurements are processed using Python and stored in InfluxDB for visualization through Grafana.

#### 2.1.2 ESP32-C6 — Custom PCB Alternative

An alternative hardware design was developed around the ESP32-C6 microcontroller and a custom carrier PCB using KiCad. This approach aims to consolidate sensor connections, reduce external wiring, and provide better power management and usage.

| Component | Function | Communication | Status |
|---|---|---|---|
| ESP32-C6-DevKitC-1 | Microcontroller responsible for sensor acquisition and communication | GPIO / Wi-Fi | Selected |
| PMS5003 | Measures PM1.0, PM2.5, and PM10 particulate matter concentrations | UART | Planned integration |
| SGP41 | Measures raw VOC and NOx signals | I²C | Planned integration |
| SHT41 | Measures ambient temperature and relative humidity to support environmental assessment and gas-sensor compensation | I²C | Planned integration |
|NO2 | Sensor	Measures nitrogen dioxide to support combustion-pollution and smog assessments |	Analog/ADC or digital module|	Proposed addition |
| CO | Sensor	Measures carbon monoxide to identify combustion-related pollution |	Analog/ADC or digital module |	Proposed addition |
| Barometric Pressure Sensor (Optional) | Measures atmospheric pressure to provide additional environmental context | I²C | Proposed enhancement |
| Custom Carrier PCB | Provides sensor connectors, electrical connections, and power distribution | PCB traces | In design |
| Battery and Power Regulation | Supplies power for the microcontroller and sensors | Power circuitry | To be finalized |

The ESP32-C6 architecture uses a shared I²C bus for compatible environmental sensors and a separate UART interface for the PMS5003. The custom PCB provides dedicated connectors for each sensor to simplify hardware assembly and improve connection organization.

Unlike the Raspberry Pi implementation, the ESP32-C6 design focuses primarily on sensor acquisition and communication. Environmental inference, database storage, and visualization could remain on a separate processing system.

The ESP32-C6 PCB represents an alternative hardware development effort. Its implementation and verification status should be distinguished from the working Raspberry Pi prototype.

### 2.2 Software Architecture and Environmental Analysis

- Python for the Raspberry Pi prototype.
- Grafana for displaying measurements.
- Rule-based analysis under development for smoke, dust, urban pollution, and general environmental conditions.
- ESP32 firmware planned for sensor acquisition and communication.

The analysis uses combinations of measurements to suggest possible events. It does not establish the source of pollution from an individual reading.

### 2.3 Files I designed
- Inference_model.py
- Start_at_boot.sh
- database.py
- main.py
- temp_sense.py
- dummy_main.py

Are other files with different names are either derivatives or compilations of other team member files.

## 3. Alternative Hardware Design: ESP32-C6 and Custom PCB

### 3.1 PCB Architecture

The carrier PCB is designed around the complete ESP32-C6 development board plugged into female sockets. Planned connections include three shared I²C headers and a separate PM-sensor UART header. Also, a connector a battery pack.

### 3.2 Design Verification Requirements

Before fabrication, the design requires verification of connector orientation, sensor voltages, I²C pull-ups, battery output, current requirements, and antenna clearance.

## 4. Setup and Usage

### 4.1 Installation and Configuration

Reproducible installation instructions are being prepared. Before publishing a release, document:

1. Exact hardware models and wiring.
2. Operating system, development tools, and dependency versions.
3. Configuration of the data destination and Grafana data source.
4. Commands for starting acquisition, analysis, and visualization.
5. Expected output and troubleshooting steps.

### 4.2 Configuration Security

Do not commit Wi-Fi passwords, API keys, certificates, or other credentials. Provide example configuration files with placeholder values.

## 5. Testing and Verification

### 5.1 Testing Procedures

Testing documentation will cover individual sensor checks, combined operation, restart behavior, network interruptions, and battery runtime. Record measured results and test conditions as they become available.

### 5.2 Known Technical Issues

Issues observed during development include dashboard configuration depending on changing IP addresses and interrupted data display during network problems. Automatic startup and recovery behavior remain development tasks.

### 5.3 System Limitations

Gas-sensor indices should be distinguished from calibrated gas concentrations. This academic prototype is not a certified safety alarm, and its event estimates require validation.

## 6. Individual Contributions

6.1 My Role and Responsibilities

Role: Team Lead — Sensor Integration, Environmental Inference, and Software Development

As team lead, I coordinated development activities and contributed to the implementation and integration of multiple environmental monitoring subsystems. My primary responsibilities included sensor integration, environmental inference, database configuration, visualization, and system verification.

### Sensor Integration and Software Development

*I designed the connection for the Ds18B20 sensor.

* Integrated PMS5003, SGP41, and DS18B20 sensors into a Raspberry Pi 4 using UART, I²C, and 1-Wire communication by compiling all the programming files into a few main system files.

* Developed Python software for acquiring, validating, and processing environmental measurements.

* Implemented sensor error handling and automatic monitoring startup using Linux systemd.

### Environmental Inference Algorithm

* Developed a rule-based inference model to evaluate possible smoke, dust, and urban pollution conditions.

* Implemented conditional scoring, particulate matter ratios, and environmental danger classifications.

* Generated explanatory assessments based on accumulated pollution scores.

### Cloud Database and Visualization

* Configured InfluxDB for storing environmental measurements and inference results.

* Integrated Grafana to display real-time sensor readings, historical measurements, and environmental assessments.

* Configured environmental alert rules and email notifications.

### Testing and Verification

Conducted UART loopback, I²C detection, and 1-Wire sensor tests to verify hardware communication.

Developed simulated environmental scenarios using dummy_main.py to evaluate inference behavior and data visualization.

Troubleshot sensor communication, software dependencies, and database integration issues.

6.2 Alternative Hardware Development

Designed an alternative ESP32-C6 carrier PCB architecture using KiCad.

Developed a hardware design incorporating shared I²C sensor connections and a dedicated UART particulate matter interface.

Explored a compact sensor-node architecture as an alternative to the Raspberry Pi implementation.

### 6.1 Team Contributions

* Particulate Matter Sensor: Initial hardware configuration and setup of the PMS5003 sensor.

* VOC/NOx Sensor: Initial hardware configuration and setup of the SGP41 sensor.

 * Enclosure: Design and development of the physical enclosure used to house and protect the monitoring hardware.

My contributions focused primarily on integrating these components into the monitoring software, developing environmental assessments, and implementing the data storage and visualization systems.

| Contributor | Specific contributions |
|---|---|
| Humza Rana | [List the hardware, software, analysis, testing, and documentation work you personally completed.] |
| [Team member] | [List that person's contributions.] |

### 6.2 Repository Scope

**Repository scope:** [State whether this repository contains the full team project or only your own subsystem and supporting documentation.]

## 7. Future Development

### 7.1 Next Steps

- Finalize the sensor selection and power budget.
- Complete PCB layout and design checks.
- Assemble and test the carrier PCB.
- Implement and validate ESP32 firmware and system integration.
- Improve network recovery and automatic startup.
- Add photographs, dashboard screenshots, and measured results.

## 8. References and Credits

Add the sensor datasheets, Espressif board documentation, libraries, tutorials, and environmental references actually used in the project. Credit third-party code and preserve its license notices.

## 9. License

License selection is pending. Confirm team ownership and course requirements before selecting a license for the repository.
