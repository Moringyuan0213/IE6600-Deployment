import streamlit as st
import pandas as pd
import boto3
import matplotlib.pyplot as plt

st.set_page_config(
    page_title = "Similar Totals, Different Weather",
    layout = "wide"
)

st.title("Similar Totals, Different Weather")
st.write(
    "Explore how temperature and precipitation patterns differed "
    "across Austin, Boston, and Seattle in 2025. Similar annual precipitation "
    "totals can hide differences in how often wet days occur and how much "
    "precipitation falls on individual days. Use the sidebar to compare cities "
    "and explore shorter periods."
)

# Read the project data from S3 and cache it across interactions.
@st.cache_data
def load_data():
    s3 = boto3.client("s3", region_name = "ca-west-1")
    response = s3.get_object(
        Bucket = "ie6600-moring0213-2026",
        Key = "weather_daily_2025.csv"
    )
    return pd.read_csv(response["Body"], parse_dates = ["time"])


weather_df = load_data()

# Let users filter all views by city and date.
st.sidebar.header("Explore the data")

selected_cities = st.sidebar.multiselect(
    "Choose cities",
    options = sorted(weather_df["city"].unique()),
    default = sorted(weather_df["city"].unique())
)

date_range = st.sidebar.date_input(
    "Choose a date range",
    value = (
        weather_df["time"].min().date(),
        weather_df["time"].max().date()
    ),
    min_value = weather_df["time"].min().date(),
    max_value = weather_df["time"].max().date()
)

# Pause until the user has made a valid selection.
if not selected_cities:
    st.info("Select at least one city to explore the data.")
    st.stop()

if len(date_range) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

filtered_df = weather_df[
    weather_df["city"].isin(selected_cities)
    & weather_df["time"].between(
        pd.Timestamp(start_date),
        pd.Timestamp(end_date)
    )
].copy()

st.caption(
    f"Selected period: {start_date:%b %d, %Y} – "
    f"{end_date:%b %d, %Y} | "
    f"{len(selected_cities)} cities | "
    f"{len(filtered_df):,} daily records"
)

# Use the same qualitative colors for cities across all charts.
city_colors = {
    "Austin": "#D55E00",
    "Boston": "#0072B2",
    "Seattle": "#009E73"
}

city_linestyles = {
    "Austin": "-",
    "Boston": "--",
    "Seattle": ":"
}

# Organize the three charts into two related topics.
temperature_tab, precipitation_tab = st.tabs(["Temperature", "Precipitation"])

with temperature_tab:
    st.subheader("How did daily temperatures change?")
    st.caption(
        "Daily mean temperature (°C). Colors and line styles identify each city."
    )

    fig, ax = plt.subplots(figsize = (10, 4))

    for city in selected_cities:
        city_df = filtered_df[
            filtered_df["city"] == city
        ].sort_values("time")

        ax.plot(
            city_df["time"],
            city_df["temperature_2m_mean"],
            label = city,
            color = city_colors[city],
            linestyle = city_linestyles[city],
            linewidth = 1.8,
            marker = "o" if len(city_df) == 1 else None
        )

    ax.set_xlabel("Date")
    ax.set_ylabel("Daily mean temperature (°C)")
    ax.legend(title = "City")
    ax.grid(axis = "y", alpha = 0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.autofmt_xdate()
    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


with precipitation_tab:
    st.write(
        "Compare totals with frequency and daily amounts. "
        "All values below use the cities and dates selected in the sidebar."
    )
    precipitation_summary = filtered_df.assign(
        wet_day = filtered_df["precipitation_sum"] >= 1
    ).groupby("city").agg(
        total_precipitation_mm = ("precipitation_sum", "sum"),
        wet_days = ("wet_day", "sum"),
        largest_daily_precipitation_mm = ("precipitation_sum", "max")
    )
    st.dataframe(
        precipitation_summary.rename(columns = {
            "total_precipitation_mm": "Total precipitation (mm)",
            "wet_days": "Wet days (≥1 mm)",
            "largest_daily_precipitation_mm": "Largest daily amount (mm)"
        }).round(1)
    )

    st.subheader("How often did precipitation occur?")
    st.caption(
        "A wet day has at least 1 mm of precipitation. "
        "Counts reflect the selected date range."
    )

    # Count wet days for each selected city.
    wet_day_counts = (
        filtered_df.assign(
            wet_day = filtered_df["precipitation_sum"] >= 1
        )
        .groupby("city")["wet_day"]
        .sum()
        .sort_values(ascending = False)
    )

    fig, ax = plt.subplots(figsize = (8, 4))

    bars = ax.bar(
        wet_day_counts.index,
        wet_day_counts.values,
        color = [city_colors[city] for city in wet_day_counts.index]
    )

    # Label values so readers do not need to rely on color.
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.5,
            f"{int(height)}",
            ha = "center",
            va = "bottom"
        )

    ax.set_xlabel("City")
    ax.set_ylabel("Wet days (precipitation ≥1 mm)")
    ax.set_ylim(0, max(1, wet_day_counts.max()) * 1.15)
    ax.grid(axis = "y", alpha = 0.25)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("How much precipitation fell on wet days?")
    st.caption(
        "Only days with at least 1 mm of precipitation are included. "
        "Boxes show the middle 50%, the line marks the median, and "
        "points beyond the whiskers are potential outliers."
    )

    # Compare precipitation amounts on wet days.
    wet_df = filtered_df[
        filtered_df["precipitation_sum"] >= 1
    ]

    box_cities = [
        city for city in sorted(selected_cities)
        if not wet_df[wet_df["city"] == city].empty
    ]

    if not box_cities:
        st.info("There are no wet days in the selected cities and dates.")
    else:
        box_data = [
            wet_df.loc[
                wet_df["city"] == city,
                "precipitation_sum"
            ]
            for city in box_cities
        ]

        fig, ax = plt.subplots(figsize = (8, 4))

        boxes = ax.boxplot(
            box_data,
            patch_artist = True,
            medianprops = {"color": "black", "linewidth": 1.5},
            flierprops = {
                "marker": "o",
                "markersize": 4,
                "markerfacecolor": "none",
                "markeredgecolor": "#333333"
            }
        )

        for box, city in zip(boxes["boxes"], box_cities):
            box.set_facecolor(city_colors[city])

        ax.set_xticks(range(1, len(box_cities) + 1))
        ax.set_xticklabels(box_cities)
        ax.set_xlabel("City")
        ax.set_ylabel("Daily precipitation on wet days (mm)")
        ax.set_ylim(bottom = 0)
        ax.grid(axis = "y", alpha = 0.25)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

st.subheader("What do annual totals leave out?")
st.write(
    "Full-year 2025 finding (all three cities): Austin and Seattle received "
    "almost the same total precipitation—1,036.6 mm and 1,036.1 mm—but "
    "Austin had 96 wet days compared with Seattle's 131. Austin's largest "
    "daily amount was 126.1 mm, compared with Seattle's 33.7 mm. "
    "Annual totals alone therefore do not describe precipitation frequency "
    "or the size of the most extreme daily amounts."
)
st.caption(
    "This full-year finding stays fixed when filters change. "
    "The charts and summary table reflect your selected cities and dates."
)

# Show the filtered records only when users request details.
with st.expander("View data for the selected cities and dates"):
    st.dataframe(filtered_df, hide_index = True)


st.subheader("Data source and scope")
st.markdown(
    "Source: [Open-Meteo Historical Weather API]"
    "(https://open-meteo.com/en/docs/historical-weather-api). "
    "Daily data for January 1–December 31, 2025, retrieved using the "
    "Session 8 API → Python → S3 workflow."
)
st.caption(
    "Historical values are gridded weather reanalysis estimates, not direct "
    "measurements from a single city weather station. Dates use each city's "
    "local time. Temperature is in °C, precipitation in mm (including rain "
    "and the water equivalent of snow), and wind speed in km/h. "
    "Wet days are defined here as daily precipitation ≥1 mm. "
    "Boxplot whiskers extend to the most distant values within 1.5 times "
    "the interquartile range; points beyond them are retained. "
    "One year describes weather in 2025, not long-term climate."
)
