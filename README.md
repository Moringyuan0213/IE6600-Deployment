# Similar Totals, Different Weather
### Temperature and precipitation in Austin, Boston, and Seattle, 2025

[Open the app](https://ie6600-deployment.onrender.com)

## Overview

This project examines how similar annual precipitation totals can reflect different daily weather patterns. It compares three cities using daily temperature trends, wet-day counts, and the distribution of precipitation on wet days.

In 2025, Austin and Seattle received nearly identical precipitation totals—1,036.6 mm and 1,036.1 mm—but Seattle recorded 131 wet days compared with Austin's 96. Austin's largest daily amount was 126.1 mm, compared with Seattle's 33.7 mm. Annual totals therefore conceal differences in frequency and extreme daily amounts.

## Features

The sidebar provides city selection and date-range filtering. Both controls update the three charts and precipitation summary table.

| View | Purpose |
|---|---|
| Temperature line chart | Compare daily mean temperatures over time |
| Wet-day bar chart | Compare the frequency of days with precipitation ≥1 mm |
| Precipitation boxplot | Compare daily amounts on wet days, including extreme values |

City colors remain consistent across views. Line styles and direct labels provide additional ways to distinguish categories.

The closing takeaway describes the full year and remains fixed when filters change.

## Data and methods

**Source:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)

The dataset contains 1,095 city-day records covering January 1–December 31, 2025. Checks found no missing values or duplicate city-date records.

- Temperature is measured in °C, precipitation in mm, and wind speed in km/h.
- Precipitation includes rain and the water equivalent of snow.
- Daily records use each city's local time.
- Wet days are defined as days with precipitation ≥1 mm.
- Boxplots retain extreme values; whiskers follow the 1.5 × IQR rule.

Historical values are gridded reanalysis estimates rather than measurements from a single weather station. Findings are limited to 2025 and do not establish long-term climate patterns.

## Application structure

Data follows this workflow:

**Open-Meteo API → Python → AWS S3 → Streamlit → Render**

The app reads the CSV from S3 at runtime using boto3. The loading function uses `@st.cache_data` to avoid repeated downloads during filtering. AWS credentials are configured outside the source code.

## Local setup

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Configure AWS credentials with permission to read the project data, then start the app:

```bash
python3 -m streamlit run app.py
```

## Deployment

The app is hosted on Render. AWS credentials are supplied through environment variables.

**Build command**
```bash
pip install -r requirements.txt
```

**Start command**
```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

The free hosting instance may take 50 seconds or longer to respond after inactivity.
