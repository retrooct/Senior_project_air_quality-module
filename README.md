# Air Quality Monitoring Station

A senior engineering project that combines environmental sensors, data collection, and a dashboard to monitor local air conditions. The project investigates how particulate measurements and gas-sensor indices can support estimates of possible smoke, dust, and urban pollution events.

**Status:** In development. A Raspberry Pi prototype is being developed alongside an ESP32-C6 sensor-node and custom carrier-PCB design. The ESP32 PCB has not yet been documented as fabricated or tested.

## 1. Project Overview

### 1.1 Project Goals

- Collect particulate matter, temperature, humidity, and gas-sensor measurements.
- Display current readings and measurement history in Grafana.
- Generate understandable explanations for elevated readings.
- Develop a compact sensor assembly with organized power and signal connections.
- Improve startup behavior and reliability when network connectivity changes.

### 1.2 System Overview

The Raspberry Pi prototype provides the starting point for sensor acquisition, analysis, and visualization. The planned ESP32-C6 node moves sensor connections onto a dedicated carrier PCB.

The proposed node uses a shared I²C bus for compatible environmental sensors and a separate UART connection for the particulate sensor. Integration between the ESP32 node and the Raspberry Pi remains part of the development work.

## 2. System Design and Architecture

### 2.1 Hardware Components

| Component | Role | Status |
|---|---|---|
| Raspberry Pi | Existing prototype platform | In use |
| ESP32-C6-DevKitC-1 | Planned sensor-node controller | Selected |
| PMS5003 | PM1.0, PM2.5, and PM10 measurements | Part of project sensor plan |
| Adafruit SGP41 breakout | VOC and NOx sensing | Part of project sensor plan |
| DS18B20 | Temperature measurement | Used in the Pi prototype |
| DHT11 | Humidity and temperature measurement | Used in the Pi prototype |
| I²C temperature/humidity breakout | Environmental sensing for the revised node | Exact model to be documented |
| I²C pressure breakout | Atmospheric pressure measurement | Exact model to be documented |
| Battery pack | Portable power | Model and power budget to be documented |
| Custom KiCad carrier PCB | ESP sockets, sensor headers, and power distribution | In design |

This table includes prototype components and planned revisions; it is not a finalized bill of materials.

### 2.2 Software Architecture and Environmental Analysis

- Python for the Raspberry Pi prototype.
- Grafana for displaying measurements.
- Rule-based analysis under development for smoke, dust, urban pollution, and general environmental conditions.
- ESP32 firmware planned for sensor acquisition and communication.

The analysis uses combinations of measurements to suggest possible events. It does not establish the source of pollution from an individual reading.

## 3. Alternative Hardware Design: ESP32-C6 and Custom PCB

### 3.1 PCB Architecture

The carrier PCB is designed around the complete ESP32-C6 development board plugged into female sockets. Planned connections include three shared I²C headers and a separate PM-sensor UART header.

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

## 6. Team and Individual Contributions

### 6.1 Team Contributions

This section distinguishes individual work from the overall project. Replace the placeholders with verified responsibilities before publishing.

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
