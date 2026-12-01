import pypandoc

readme = r"""# AI/ML-Based Optical Metrology System

**Predictive Mitigation of Atmospheric Refractive Index Drift in Precision Laser Instrumentation**

An IoT- and Python-based optical metrology project that monitors environmental conditions along a measurement path, estimates the atmospheric refractive index, and analyses environmental variations that may contribute to optical measurement drift.

## Overview

Atmospheric temperature, pressure, and humidity affect the refractive index of air. Changes in refractive index can influence the optical path length and introduce errors in precision laser measurements.

This project uses distributed ESP32-based sensor nodes to collect environmental readings at different positions along a measurement path. The readings are synchronised, processed in Python, and used to calculate refractive-index values. An analytical pipeline identifies unusual sensor or environmental behaviour and presents the results through a Streamlit dashboard.

The system is designed as an experimental monitoring and analysis platform. Its outputs should be validated against calibrated reference instruments and established refractive-index calculations before being used for traceable or industrial measurements.

## Key Features

- **Distributed environmental monitoring:** ESP32 sensor nodes collect readings at the Start, Middle, and End positions.
- **Environmental sensing:** Temperature, relative humidity, and atmospheric pressure are monitored using sensors including BMP280 and DHT22.
- **Time alignment:** Readings are grouped into 20-second time bins to reduce mismatches caused by differences in sensor upload times.
- **Refractive-index estimation:** Environmental measurements are used to estimate the refractive index of air for a specified wavelength.
- **Data processing:** Python modules clean, merge, synchronise, and analyse the collected readings.
- **Anomaly analysis:** Statistical and machine-learning components can be used to identify unusual readings and patterns.
- **Reasoning and diagnostics:** Analytical outputs help indicate which environmental parameter or sensor location may be contributing to an unusual result.
- **Live dashboard:** A Streamlit interface displays sensor data, refractive-index trends, and analytical results.
- **Cloud data logging:** Google Sheets is used as a data storage and exchange layer, with Apps Script handling device-wise routing.

## System Architecture

```text
Environmental Sensors
        |
        v
ESP32 Sensor Nodes
(Start / Middle / End)
        |
        v
Google Sheets + Apps Script
        |
        v
Python Data Acquisition
        |
        v
Data Cleaning and Time Synchronisation
        |
        v
Refractive Index Calculation
        |
        v
Statistical / ML Analysis
        |
        v
Reasoning and Diagnostic Output
        |
        v
Streamlit Dashboard
```

## Hardware

The prototype uses the following hardware components:

| Component | Purpose |
|---|---|
| ESP32 development boards | Sensor-node control and data transmission |
| BMP280 | Atmospheric pressure and temperature measurement |
| DHT22 | Temperature and relative-humidity measurement |
| OLED display (I²C) | Local display of selected readings |
| VL53L0X (where configured) | Time-of-flight distance measurement |

The exact sensor combination may vary by node and by the current hardware configuration. Check the firmware and wiring before assembling the system.

## Software and Technologies

- Python
- Pandas
- NumPy
- Streamlit
- Google Sheets
- Google Apps Script
- Arduino IDE / ESP32 programming
- Scikit-learn components, where enabled in the analysis pipeline

## Python Project Modules

The repository has been organised into modules with responsibilities such as:

| File | Responsibility |
|---|---|
| `dashboard.py` | Streamlit dashboard and visualisation |
| `data_engine.py` | Data retrieval and core data handling |
| `data_cleaning.py` | Cleaning and preparation of sensor readings |
| `data_sync.py` | Synchronisation and alignment of readings |
| `ri_updater.py` | Refractive-index calculation and updating |
| `ml_engine.py` | Machine-learning analysis |
| `analysis_engine.py` | Analytical calculations and evaluation |
| `reasoning_engine.py` | Diagnostic interpretation of detected patterns |

Some versions of the project may contain additional or differently named modules. Refer to the files in the repository for the current implementation.

## Data Synchronisation

Sensor nodes may upload readings at slightly different times. For example, readings recorded at 10:00:05, 10:00:23, and 10:00:44 do not necessarily represent the same sampling instant.

To reduce this timing mismatch, the data pipeline groups readings into 20-second time bins (for example, timestamps around `00`, `20`, and `40` seconds). This provides a more consistent basis for comparing environmental conditions across the Start, Middle, and End nodes.

Time-bin synchronisation is a practical alignment method; it does not replace hardware-level clock synchronisation or guarantee that all readings were physically sampled at exactly the same instant.

## Refractive Index Estimation

The system estimates the refractive index of air using measured environmental parameters, including:

- Temperature
- Atmospheric pressure
- Relative humidity
- Wavelength

The refractive index is close to 1 under ordinary atmospheric conditions. Therefore, small variations are important and should be displayed with sufficient decimal precision.

The calculation depends on the selected equation, units, wavelength, and environmental assumptions. Always verify that the implementation uses consistent units and an appropriate formulation for the intended conditions.

## Analytical and Machine-Learning Approach

The analysis pipeline is intended to help distinguish normal environmental variation from unusual readings that may affect optical measurements.

Depending on the enabled modules and configuration, the project can include:

- Statistical checks such as Z-score-based anomaly identification.
- Isolation Forest for unsupervised anomaly detection.
- Neural-network or other predictive components, where configured.
- Parameter-wise and node-wise comparisons.
- Diagnostic reasoning based on detected deviations.

**Important:** The presence of an ML module does not by itself establish model accuracy. Model performance should be reported only after evaluation on suitable held-out data, with documented metrics and validation conditions. Anomaly detection results should also be checked against known normal and abnormal cases.

## Dashboard

The Streamlit dashboard is intended to provide a consolidated view of:

- Start, Middle, and End sensor readings.
- Temperature, humidity, and pressure trends.
- Calculated refractive-index values.
- Time-aligned measurements.
- Detected anomalies and analytical summaries.
- Diagnostic indications from the reasoning component.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/tamboli-yash-lab/AI-Based-Optical-Metrology-system.git
cd AI-Based-Optical-Metrology-system
```

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

If the repository contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

If it does not, install the packages required by the modules you are using. Common project packages include:

```bash
pip install pandas numpy streamlit scikit-learn gspread google-auth
```

Additional packages may be required depending on the current code and Google Sheets integration.

### 4. Configure Google Sheets access

The data pipeline may require Google Sheets API credentials and a configured spreadsheet.

1. Create or select a Google Cloud project.
2. Enable the Google Sheets API.
3. Create the required service-account credentials.
4. Share the spreadsheet with the service-account email address.
5. Configure the application to use the credentials and spreadsheet settings expected by your code.

Do **not** upload private credentials, service-account JSON files, API keys, tokens, or passwords to a public GitHub repository. Keep them outside version control and provide a safe example configuration file if needed.

### 5. Run the dashboard

From the project directory, run:

```bash
streamlit run dashboard.py
```

The dashboard will open in your browser. Confirm that the data source and credentials are configured before expecting live readings.

## Validation and Reliability

For meaningful scientific evaluation, validate the system at each stage:

1. **Sensor validation:** Compare temperature, humidity, and pressure readings with calibrated reference instruments.
2. **Data validation:** Check missing values, duplicate timestamps, sensor dropouts, and unit consistency.
3. **Synchronisation validation:** Inspect aligned timestamps and confirm that the chosen time-bin method is suitable for the sampling rate.
4. **Refractive-index validation:** Compare calculated values with an independently implemented reference equation or trusted reference data under the same environmental conditions.
5. **Model validation:** Use a time-aware training/test split or separate test period to avoid data leakage.
6. **Performance reporting:** For regression, report appropriate metrics such as MAE, RMSE, and R². For anomaly detection, evaluate known cases and report precision, recall, and false-positive behaviour where ground truth is available.
7. **Repeatability:** Repeat measurements under comparable conditions and examine the stability of the results.

Do not describe a model as accurate or validated unless these checks have actually been performed and the results are documented.

## Repository Structure

The main Python modules are expected to include files similar to:

```text
AI-Based-Optical-Metrology-system/
├── dashboard.py
├── data_engine.py
├── data_cleaning.py
├── data_sync.py
├── ri_updater.py
├── ml_engine.py
├── analysis_engine.py
├── reasoning_engine.py
├── README.md
└── ...
```

The exact structure may change as the project develops. Keep credentials and local environment files out of the public repository.

## Security Notes

Before publishing or updating this repository:

- Remove `credentials.json` and any other private credential files from Git tracking.
- Add secrets and local configuration files to `.gitignore`.
- Rotate any credentials that have previously been committed publicly.
- Never include personal access tokens, passwords, or private spreadsheet links in source code.

Example `.gitignore` entries:

```gitignore
.venv/
venv/
__pycache__/
*.py[cod]
.env
credentials.json
.streamlit/secrets.toml
.DS_Store
```

If a credential file has already been committed, adding it to `.gitignore` is not enough: remove it from repository history and revoke or rotate the exposed credential.

## Current Project Scope

This repository documents an experimental AI/ML-assisted optical metrology station that combines distributed environmental sensing, data synchronisation, refractive-index estimation, anomaly analysis, and dashboard visualisation.

It is a research and prototype project. Measurement uncertainty, sensor calibration, model performance, and suitability for precision or industrial deployment require further testing and documented validation.

## Author

**Yash Tamboli**

GitHub: [tamboli-yash-lab](https://github.com/tamboli-yash-lab)

Project repository: [AI-Based-Optical-Metrology-system](https://github.com/tamboli-yash-lab/AI-Based-Optical-Metrology-system)

---

*If you use or build upon this project, please refer to the repository and acknowledge the original work.*
"""

output_path = "/mnt/data/README.md"
pypandoc.convert_text(readme, "md", format="md", outputfile=output_path, extra_args=["--standalone"])
print(f"Created: {output_path}")
