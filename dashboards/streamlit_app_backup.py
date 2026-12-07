
"""
AtmoSync Interactive Analytics Dashboard.

Displays real-time-accessible sensor data from Snowflake
using Streamlit and Plotly.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from analytics.exploratory_analysis.sensor_data import fetch_sensor_data
from analytics.exploratory_analysis.data_cleaning import clean_sensor_data


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AtmoSync Analytics Dashboard",
    page_icon="🌍",
    layout="wide"
)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_sensor_data():

    raw_df = fetch_sensor_data()
    cleaned_df = clean_sensor_data(raw_df)

    return cleaned_df


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("🌍 AtmoSync")
st.subheader("Micro-Climate Arbitrage Analytics")

st.markdown(
    "Interactive IoT Sensor Monitoring and Environmental Analytics"
)

st.divider()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:

    with st.spinner("Fetching sensor data from Snowflake..."):
        df = load_sensor_data()

except Exception as error:

    st.error(f"Unable to load sensor data: {error}")
    st.stop()


if df.empty:

    st.warning("No sensor data available in Snowflake.")
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Dashboard Controls")

if st.sidebar.button("🔄 Refresh Data"):

    st.cache_data.clear()
    st.rerun()


locations = ["All Locations"] + sorted(
    df["LOCATION"].dropna().unique().tolist()
)

selected_location = st.sidebar.selectbox(
    "Select Location",
    locations
)

if selected_location != "All Locations":

    filtered_df = df[
        df["LOCATION"] == selected_location
    ].copy()

else:

    filtered_df = df.copy()


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.header("📊 Sensor Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Readings",
    len(filtered_df)
)

col2.metric(
    "Unique Sensors",
    filtered_df["SENSOR_ID"].nunique()
)

col3.metric(
    "Average Temperature",
    f'{filtered_df["TEMPERATURE"].mean():.2f} °C'
)

col4.metric(
    "Average Humidity",
    f'{filtered_df["HUMIDITY"].mean():.2f} %'
)


col5, col6 = st.columns(2)

col5.metric(
    "Average Vibration",
    f'{filtered_df["VIBRATION"].mean():.2f}'
)

col6.metric(
    "Locations Monitored",
    filtered_df["LOCATION"].nunique()
)


st.divider()


# --------------------------------------------------
# LOCATION-WISE ANALYTICS
# --------------------------------------------------

st.header("📍 Location-wise Environmental Analysis")

location_avg = (
    filtered_df
    .groupby("LOCATION")[
        ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
    ]
    .mean()
    .reset_index()
)


chart1, chart2 = st.columns(2)

with chart1:

    fig_temp = px.bar(
        location_avg,
        x="LOCATION",
        y="TEMPERATURE",
        color="LOCATION",
        title="Average Temperature by Location",
        labels={
            "TEMPERATURE": "Temperature (°C)",
            "LOCATION": "Location"
        },
        text_auto=".2f"
    )

    st.plotly_chart(fig_temp, use_container_width=True)


with chart2:

    fig_humidity = px.bar(
        location_avg,
        x="LOCATION",
        y="HUMIDITY",
        color="LOCATION",
        title="Average Humidity by Location",
        labels={
            "HUMIDITY": "Humidity (%)",
            "LOCATION": "Location"
        },
        text_auto=".2f"
    )

    st.plotly_chart(fig_humidity, use_container_width=True)


fig_vibration = px.bar(
    location_avg,
    x="LOCATION",
    y="VIBRATION",
    color="LOCATION",
    title="Average Vibration by Location",
    labels={
        "VIBRATION": "Vibration",
        "LOCATION": "Location"
    },
    text_auto=".2f"
)

st.plotly_chart(fig_vibration, use_container_width=True)


st.divider()


# --------------------------------------------------
# SENSOR ANALYTICS
# --------------------------------------------------

st.header("📡 Sensor-Level Analysis")

sensor_avg = (
    filtered_df
    .groupby("SENSOR_ID")[
        ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
    ]
    .mean()
    .reset_index()
)

fig_sensor = px.bar(
    sensor_avg,
    x="SENSOR_ID",
    y="TEMPERATURE",
    color="SENSOR_ID",
    title="Average Temperature by Sensor",
    text_auto=".2f"
)

st.plotly_chart(fig_sensor, use_container_width=True)


# --------------------------------------------------
# CORRELATION HEATMAP
# --------------------------------------------------

st.header("🔗 Sensor Variable Correlation")

correlation = filtered_df[
    ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
].corr()

fig_corr = px.imshow(
    correlation,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    title="Environmental Variable Correlation Heatmap"
)

st.plotly_chart(fig_corr, use_container_width=True)


st.divider()


# --------------------------------------------------
# LATEST SENSOR READINGS
# --------------------------------------------------

st.header("🕒 Latest Sensor Readings")

latest_df = filtered_df.sort_values(
    by="EVENT_TIMESTAMP",
    ascending=False
)

st.dataframe(
    latest_df.head(20),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# DATASET SUMMARY
# --------------------------------------------------

st.header("📋 Dataset Summary")

st.write("Statistical Summary")

st.dataframe(
    filtered_df[
        ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
    ].describe(),
    use_container_width=True
)


st.caption(
    "AtmoSync | IoT Sensor Analytics | "
    "Powered by Python, Snowflake, Streamlit and Plotly"
)
