<div align="center">

# Weather Intelligence

**A desktop weather application for forecasts, weather insights, and practical daily guidance.**

[Features](#features) · [Screenshots](#screenshots) · [Installation](#installation) · [Project Structure](#project-structure)

</div>

---

## Overview

Weather Intelligence is a Python desktop application that brings weather forecasts and everyday planning tools into one interface. Search for a city or estimate your current city from your public IP address, then view current conditions, hourly trends, a seven-day forecast, and recommendations based on the forecast.

The interface supports **English and Chinese**. Saved places, recent searches, and user preferences are stored locally on the computer.

## Features

- **City search:** Find locations using the Open-Meteo geocoding service.
- **Current conditions:** View temperature, feels-like temperature, humidity, wind, precipitation, and other available weather metrics.
- **Hourly forecast:** Explore the upcoming hourly forecast and temperature trend.
- **Seven-day forecast:** Review daily conditions, temperature ranges, and precipitation information.
- **Weather insights:** Receive clothing, rain-gear, outing, and weather-risk suggestions based on forecast data.
- **Location estimation:** Estimate the current city using the public IP address. This is not GPS positioning.
- **Personal features:** Save favorite places and review recent searches.
- **Bilingual interface:** Switch between English and Chinese.
- **Local caching:** Reuse recently cached weather data when a fresh request is unavailable.

## Screenshots

### Weather overview

The overview page summarizes current conditions, the temperature trend, weather analysis, and outing advice.

![Weather overview](assets/screenshots/overview.png)

### Hourly forecast

![Hourly forecast](assets/screenshots/hourly-forecast.png)

### Seven-day forecast

![Seven-day forecast](assets/screenshots/seven-day-forecast.png)

### Weather insights

![Weather insights](assets/screenshots/weather-insights.png)

### Saved places

![Saved places](assets/screenshots/saved-places.png)

### Search history

![Search history](assets/screenshots/search-history.png)

### Settings

![Settings](assets/screenshots/settings.png)

## Technology Stack

- **Language:** Python
- **Desktop UI:** Tkinter and ttk
- **HTTP requests:** Requests
- **Weather and geocoding data:** Open-Meteo APIs
- **IP-based location estimation:** ipwho.is
- **Automated tests:** Python `unittest`

## Installation

### Requirements

- Python 3.10 or newer
- Tkinter (usually included with standard Python installations; on some Linux distributions it must be installed separately)
- Internet connection for live weather, geocoding, and IP-based location estimation

### Setup

1. Clone this repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/Weather-Intelligence.git
   cd Weather-Intelligence
   ```

2. (Recommended) Create and activate a virtual environment:

   **Windows PowerShell**

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Launch the application:

   ```bash
   python main.py
   ```

## Running Tests

Run the automated test suite from the repository root:

```bash
python -m unittest discover -v
```

## Project Structure

```text
Weather-Intelligence/
├── analysis/       # Forecast interpretation and daily recommendations
├── assets/         # Application icons and screenshots
│   └── screenshots/
├── config/         # Application settings and weather-code mappings
├── services/       # Weather API, geocoding, and cache services
├── storage/        # Local preferences and search history
├── tests/          # Automated tests
├── ui/             # Main window, pages, charts, and translations
├── utils/          # Input validation helpers
├── main.py         # Application entry point
├── requirements.txt
└── README.md
```

## Data Sources and Privacy Notes

- Weather forecasts and city geocoding are provided by [Open-Meteo](https://open-meteo.com/).
- Approximate current-city detection uses [ipwho.is](https://ipwho.is/) and the computer's public IP address. It does not access GPS hardware.
- Favorite places, settings, and search history are stored locally in the user's application data directory.
- A network connection is required for fresh weather and location lookups.

Please review the relevant providers' terms and privacy policies when using their services.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

<div align="center">

**Weather Intelligence** · Built with Python

</div>
