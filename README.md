# Similar Totals, Different Weather
### Temperature and precipitation in Austin, Boston, and Seattle, 2025

[Open the app](https://ie6600-deployment.onrender.com)

## Overview

This project examines how similar annual precipitation totals can reflect different daily weather patterns. It compares three cities through temperature trends, wet-day counts, and precipitation amounts on wet days.

In 2025, Austin and Seattle received nearly identical precipitation totals, 1,036.6 mm and 1,036.1 mm, but Seattle recorded 131 wet days compared with Austin's 96. Austin's largest daily amount was 126.1 mm, compared with Seattle's 33.7 mm.

## Using the app

The sidebar controls which cities and dates appear in the charts and tables.

The **Weather at a glance** section summarizes one selected city using four metrics:
- Mean temperature
- Total precipitation
- Wet-day count
- Largest daily precipitation amount

A second city selector compares wet-day counts over the same period. These summary controls do not change the charts.

The charts are organized into two tabs:

| View | Purpose |
|---|---|
| Temperature line chart | Compare daily mean temperatures over time |
| Wet-day bar chart | Compare precipitation frequency |
| Precipitation boxplot | Compare daily amounts on wet days |

The opening overview and closing takeaway describe the full year and remain fixed when filters change.

## Data and methods

**Source:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)

The dataset contains 1,095 city-day records covering January 1–December 31, 2025. Checks found no missing values or duplicate city-date records.

- Temperature is measured in °C, precipitation in mm, and wind speed in km/h.
- Precipitation includes rain and the water equivalent of snow.
- Dates follow each city's local time.
- Wet days are defined as days with precipitation ≥1 mm.
- Boxplot whiskers follow the 1.5 × IQR rule. All extreme values are retained.

Historical values are gridded reanalysis estimates rather than measurements from a single weather station. Findings describe 2025 weather, not long-term climate.

## Design

The app opens with a full-year overview before users apply filters. Tabs group related charts, and an expandable table provides access to individual records.

Each city keeps the same color across all charts: orange for Austin, blue for Boston, and blue-green for Seattle. Different line styles, city labels, and bar-value labels provide additional ways to read the charts without relying only on color.

## Application structure

**Open-Meteo API → Python → AWS S3 → Streamlit → Render**

The data preparation notebook collects and checks the data before uploading it to S3. The app reads the CSV from S3 at runtime using boto3. The loading function uses `@st.cache_data` to avoid repeated downloads during filtering.

### Files

- `app.py`: Streamlit application
- `requirements.txt`: Application dependencies
- `IE6600_Project2_Weather_Data.ipynb`: Data collection, validation, and S3 upload

## Local setup

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Configure AWS credentials with permission to read the project data, then start the app:

```bash
python3 -m streamlit run app.py
```

Credentials are kept outside the source code.

## Deployment

The app is hosted on Render, with AWS credentials supplied through environment variables.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

Required environment variables:
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_DEFAULT_REGION=ca-west-1`

The free hosting instance may take 50 seconds or longer to respond after inactivity.


## AI assistance

OpenAI Codex(GPT-6.1 Sol Light) assisted with coding, English grammar revisions, and troubleshooting including answering how-to questions and resolving issues during Render setup. The layout ideas are developed by myself but asked AI how to implement them in Streamlit when I was unsure. 
