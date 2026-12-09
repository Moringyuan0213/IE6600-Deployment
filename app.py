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

# State the full-year finding before users explore the filtered views.
st.info(
    "2025 overview: Austin and Seattle received almost identical "
    "precipitation totals, but Seattle had 35 more wet days "
    "(131 versus 96; wet days have precipitation ≥1 mm)."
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

if filtered_df.empty:
    st.info("No records are available for the selected cities and dates.")
    st.stop()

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

# Summarize one selected city for the current date range.
st.subheader("Weather at a glance")

summary_city = st.selectbox(
    "Choose a city for the summary",
    options = sorted(selected_cities)
)

summary_df = filtered_df[
    filtered_df["city"] == summary_city
]

st.caption(
    f"{summary_city} | {start_date:%b %d, %Y} – "
    f"{end_date:%b %d, %Y}. "
    "This selection controls the summary only."
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Mean temperature",
        f"{summary_df['temperature_2m_mean'].mean():.1f} °C"
    )

with col2:
    st.metric(
        "Total precipitation",
        f"{summary_df['precipitation_sum'].sum():,.1f} mm"
    )

with col3:
    st.metric(
        "Wet days (≥1 mm)",
        int((summary_df["precipitation_sum"] >= 1).sum())
    )

with col4:
    st.metric(
        "Largest daily precipitation",
        f"{summary_df['precipitation_sum'].max():.1f} mm"
    )

# Compare wet-day counts within the selected cities and dates.
comparison_cities = [
    city for city in sorted(selected_cities)
    if city != summary_city
]

if comparison_cities:
    comparison_city = st.selectbox(
        "Compare wet-day count with",
        options = comparison_cities
    )

    comparison_df = filtered_df[
        filtered_df["city"] == comparison_city
    ]

    summary_wet_days = int(
        (summary_df["precipitation_sum"] >= 1).sum()
    )
    comparison_wet_days = int(
        (comparison_df["precipitation_sum"] >= 1).sum()
    )
    difference = summary_wet_days - comparison_wet_days

    if difference > 0:
        comparison_text = (
            f"{summary_city} recorded {difference} more wet days "
            f"than {comparison_city}"
        )
    elif difference < 0:
        comparison_text = (
            f"{summary_city} recorded {abs(difference)} fewer wet days "
            f"than {comparison_city}"
        )
    else:
        comparison_text = (
            f"{summary_city} and {comparison_city} recorded "
            f"the same number of wet days ({summary_wet_days})"
        )

    st.write(
        comparison_text
        + " during the selected period. "
        "This comparison does not change the charts."
    )
else:
    st.caption(
        "Select another city in the sidebar to compare wet-day counts."
    )

# Organize the three charts into two related topics.
temperature_tab, precipitation_tab = st.tabs(
    ["Temperature", "Precipitation"]
)

with temperature_tab:
    st.subheader("How did daily temperatures change?")
    st.caption(
        "Daily mean temperature (°C). "
        "Colors and line styles identify each city."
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
        color = [
            city_colors[city]
            for city in wet_day_counts.index
        ]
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
        "Wet days only (≥1 mm). Boxes show the middle 50%; "
        "black lines mark medians. All extreme values are retained."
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
        st.info(
            "There are no wet days in the selected cities and dates."
        )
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
            medianprops = {
                "color": "black",
                "linewidth": 1.5
            },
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
    "almost the same total precipitation, 1,036.6 mm and 1,036.1 mm, while "
    "Austin had 96 wet days compared with Seattle's 131. Austin's largest "
    "daily amount was 126.1 mm, compared with Seattle's 33.7 mm. "
    "Therefore, annual totals alone do not describe precipitation frequency "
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
    "Findings describe 2025 weather, not long-term climate. Data are "
    "historical weather estimates from Open-Meteo, rather than readings from "
    "a single weather station. Dates follow local time. Units are °C for "
    "temperature, mm for precipitation (rain and snow water equivalent), "
    "and km/h for wind speed. Wet days have at least 1 mm of precipitation."
)