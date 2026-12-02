import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DATA_DIR = PROJECT_ROOT / "data" / "processed"

from analytics.exploratory_analysis.sensor_data import fetch_sensor_data
from analytics.exploratory_analysis.data_cleaning import clean_sensor_data


"""
AtmoSync - Integrated Micro-Climate Arbitrage Analytics Dashboard.

Combines Snowflake sensor monitoring with local commodity,
weather, spoilage-risk and arbitrage analytics.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.exploratory_analysis.sensor_data import fetch_sensor_data
from analytics.exploratory_analysis.data_cleaning import clean_sensor_data


# --------------------------------------------------
# CONFIGURATION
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
    return clean_sensor_data(raw_df)


@st.cache_data
def load_commodity_data():
    path = DATA_DIR / "avocado_prices_clean.csv"
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["average_price"] = pd.to_numeric(
        df["average_price"], errors="coerce"
    )
    df["total_volume"] = pd.to_numeric(
        df["total_volume"], errors="coerce"
    )
    return df.dropna(
        subset=["date", "average_price", "region", "type"]
    )


@st.cache_data
def load_weather_data():
    path = DATA_DIR / "weather_data.csv"
    df = pd.read_csv(path)

    numeric_columns = [
        "temperature_c",
        "humidity_percent",
        "precipitation_mm",
        "wind_speed_kmh"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data
def load_spoilage_data():
    path = DATA_DIR / "spoilage_risk_results.csv"
    return pd.read_csv(path)


@st.cache_data
def load_arbitrage_data():
    path = DATA_DIR / "arbitrage_opportunities.csv"
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🌍 AtmoSync")
st.subheader("Micro-Climate Arbitrage Analytics")

st.markdown(
    "Integrated IoT Monitoring, Commodity Price Analysis, "
    "Environmental Risk and Regional Arbitrage Analytics."
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Dashboard Controls")

if st.sidebar.button("🔄 Refresh All Data"):
    st.cache_data.clear()
    st.rerun()


# --------------------------------------------------
# LOAD LOCAL DATA
# --------------------------------------------------

commodity_df = None
weather_df = None
spoilage_df = None
arbitrage_df = None

local_errors = []

local_loaders = [
    ("Commodity", load_commodity_data),
    ("Weather", load_weather_data),
    ("Spoilage", load_spoilage_data),
    ("Arbitrage", load_arbitrage_data)
]

for name, loader in local_loaders:
    try:
        result = loader()

        if name == "Commodity":
            commodity_df = result
        elif name == "Weather":
            weather_df = result
        elif name == "Spoilage":
            spoilage_df = result
        elif name == "Arbitrage":
            arbitrage_df = result

    except Exception as error:
        local_errors.append(f"{name}: {error}")


for error in local_errors:
    st.warning(f"Unable to load {error}")


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tabs = st.tabs([
    "Sensor Analytics",
    "Commodity Analysis",
    "Anomaly Detection",
    "Spoilage Risk",
    "Arbitrage Opportunities"
])


# ==================================================
# TAB 1: SENSOR ANALYTICS
# ==================================================

with tabs[0]:

    st.header("IoT Sensor Monitoring")

    try:
        with st.spinner("Fetching sensor data from Snowflake..."):
            sensor_df = load_sensor_data()

        if sensor_df.empty:
            st.warning("No sensor data available.")
        else:

            locations = ["All Locations"] + sorted(
                sensor_df["LOCATION"].dropna().unique().tolist()
            )

            selected_location = st.selectbox(
                "Select Sensor Location",
                locations
            )

            if selected_location != "All Locations":
                filtered_df = sensor_df[
                    sensor_df["LOCATION"] == selected_location
                ].copy()
            else:
                filtered_df = sensor_df.copy()

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Readings", len(filtered_df))
            col2.metric(
                "Unique Sensors",
                filtered_df["SENSOR_ID"].nunique()
            )
            col3.metric(
                "Average Temperature",
                f"{filtered_df['TEMPERATURE'].mean():.2f} °C"
            )
            col4.metric(
                "Average Humidity",
                f"{filtered_df['HUMIDITY'].mean():.2f} %"
            )

            location_avg = (
                filtered_df.groupby("LOCATION")[
                    ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
                ]
                .mean()
                .reset_index()
            )

            col5, col6 = st.columns(2)

            with col5:
                fig = px.bar(
                    location_avg,
                    x="LOCATION",
                    y="TEMPERATURE",
                    color="LOCATION",
                    title="Average Temperature by Location"
                )
                st.plotly_chart(fig, use_container_width=True)

            with col6:
                fig = px.bar(
                    location_avg,
                    x="LOCATION",
                    y="HUMIDITY",
                    color="LOCATION",
                    title="Average Humidity by Location"
                )
                st.plotly_chart(fig, use_container_width=True)

            fig = px.bar(
                location_avg,
                x="LOCATION",
                y="VIBRATION",
                color="LOCATION",
                title="Average Vibration by Location"
            )
            st.plotly_chart(fig, use_container_width=True)

            sensor_avg = (
                filtered_df.groupby("SENSOR_ID")[
                    ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
                ]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                sensor_avg,
                x="SENSOR_ID",
                y="TEMPERATURE",
                color="SENSOR_ID",
                title="Average Temperature by Sensor"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Sensor Correlation")

            correlation = filtered_df[
                ["TEMPERATURE", "HUMIDITY", "VIBRATION"]
            ].corr()

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                color_continuous_scale="RdBu_r",
                zmin=-1,
                zmax=1,
                title="Environmental Variable Correlation"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Latest Sensor Readings")

            latest_df = filtered_df.sort_values(
                "EVENT_TIMESTAMP",
                ascending=False
            )

            st.dataframe(
                latest_df.head(20),
                use_container_width=True,
                hide_index=True
            )

    except Exception as error:
        st.error(f"Snowflake sensor data unavailable: {error}")


# ==================================================
# TAB 2: COMMODITY PRICE ANALYSIS
# ==================================================

with tabs[1]:

    st.header("Commodity Price Analysis")

    if commodity_df is None or commodity_df.empty:
        st.warning("Commodity dataset unavailable.")

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", f"{len(commodity_df):,}")
        col2.metric("Regions", commodity_df["region"].nunique())
        col3.metric(
            "Average Price",
            f"${commodity_df['average_price'].mean():.2f}"
        )

        selected_type = st.selectbox(
            "Select Avocado Type",
            sorted(commodity_df["type"].unique()),
            key="commodity_type"
        )

        price_df = commodity_df[
            commodity_df["type"] == selected_type
        ].copy()

        trend = (
            price_df.groupby("date")["average_price"]
            .mean()
            .reset_index()
        )

        fig = px.line(
            trend,
            x="date",
            y="average_price",
            title=f"{selected_type.title()} Avocado Historical Price Trend",
            labels={
                "date": "Date",
                "average_price": "Average Price ($)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        regional = (
            price_df.groupby("region")["average_price"]
            .mean()
            .sort_values()
            .reset_index()
        )

        fig = px.bar(
            regional.tail(15),
            x="average_price",
            y="region",
            orientation="h",
            title="Top 15 Regions by Average Price",
            labels={
                "average_price": "Average Price ($)",
                "region": "Region"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Commodity Dataset")

        st.dataframe(
            price_df.head(100),
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# TAB 3: ANOMALY DETECTION
# ==================================================

with tabs[2]:

    st.header("Sensor Anomaly Detection")

    try:
        anomaly_df = load_sensor_data().copy()

        if anomaly_df.empty:
            st.warning("No sensor records available.")

        else:

            columns = ["TEMPERATURE", "HUMIDITY", "VIBRATION"]

            anomaly_df[columns] = anomaly_df[columns].apply(
                pd.to_numeric, errors="coerce"
            )

            # Exploratory IQR-based flags.
            flags = pd.DataFrame(index=anomaly_df.index)

            for col in columns:
                q1 = anomaly_df[col].quantile(0.25)
                q3 = anomaly_df[col].quantile(0.75)
                iqr = q3 - q1

                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr

                flags[col] = (
                    (anomaly_df[col] < lower)
                    | (anomaly_df[col] > upper)
                )

            anomaly_df["IS_ANOMALY"] = flags.any(axis=1)

            anomalies = anomaly_df[
                anomaly_df["IS_ANOMALY"]
            ]

            col1, col2 = st.columns(2)

            col1.metric("Total Records", len(anomaly_df))
            col2.metric("Flagged Records", len(anomalies))

            st.caption(
                "Exploratory IQR-based flags. Small sensor samples "
                "can produce unstable anomaly results."
            )

            st.subheader("Flagged Sensor Records")

            if anomalies.empty:
                st.success("No records flagged by this IQR check.")
            else:
                st.dataframe(
                    anomalies,
                    use_container_width=True,
                    hide_index=True
                )

            fig = px.scatter(
                anomaly_df,
                x="TEMPERATURE",
                y="HUMIDITY",
                color="IS_ANOMALY",
                hover_data=["SENSOR_ID", "LOCATION"],
                title="Temperature vs Humidity - Anomaly Flags"
            )

            st.plotly_chart(fig, use_container_width=True)

    except Exception as error:
        st.error(f"Anomaly analysis unavailable: {error}")


# ==================================================
# TAB 4: SPOILAGE RISK
# ==================================================

with tabs[3]:

    st.header("Environmental Spoilage Risk Analysis")

    if spoilage_df is None or spoilage_df.empty:
        st.warning("Spoilage results unavailable.")

    else:

        col1, col2 = st.columns(2)

        col1.metric("Weather Records", len(spoilage_df))

        col2.metric(
            "Average Risk Score",
            f"{spoilage_df['spoilage_risk_score'].mean():.2f}"
        )

        fig = px.bar(
            spoilage_df,
            x="location",
            y="spoilage_risk_score",
            color="risk_level",
            title="Environmental Risk Score by Location",
            range_y=[0, 100]
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Location Risk Details")

        st.dataframe(
            spoilage_df,
            use_container_width=True,
            hide_index=True
        )

    if weather_df is not None and not weather_df.empty:

        st.subheader("Current Weather Conditions")

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                weather_df,
                x="location",
                y="temperature_c",
                title="Temperature by Location"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                weather_df,
                x="location",
                y="humidity_percent",
                title="Humidity by Location"
            )
            st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Risk scores are exploratory environmental indicators, "
        "not validated predictions of actual avocado spoilage. "
        "Weather observations are current snapshots."
    )


# ==================================================
# TAB 5: ARBITRAGE OPPORTUNITIES
# ==================================================

with tabs[4]:

    st.header("Regional Arbitrage Opportunities")

    if arbitrage_df is None or arbitrage_df.empty:
        st.warning("Arbitrage results unavailable.")

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Comparisons",
            len(arbitrage_df)
        )

        col2.metric(
            "Average Gross Spread",
            f"${arbitrage_df['gross_spread'].mean():.2f}"
        )

        col3.metric(
            "Average Estimated Net Margin",
            f"${arbitrage_df['estimated_net_margin'].mean():.2f}"
        )

        selected_type = st.selectbox(
            "Filter Commodity Type",
            ["All Types"] + sorted(arbitrage_df["type"].dropna().unique()),
            key="arbitrage_type"
        )

        filtered_arbitrage = arbitrage_df.copy()

        if selected_type != "All Types":
            filtered_arbitrage = filtered_arbitrage[
                filtered_arbitrage["type"] == selected_type
            ]

        top_opportunities = filtered_arbitrage.nlargest(
            10, "estimated_net_margin"
        )

        fig = px.bar(
            top_opportunities,
            x="estimated_net_margin",
            y="source_region",
            color="type",
            orientation="h",
            hover_data=[
                "destination_region",
                "date",
                "gross_spread",
                "estimated_cost"
            ],
            title="Top 10 Estimated Net Margins"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Arbitrage Opportunity Records")

        st.dataframe(
            filtered_arbitrage.sort_values(
                "estimated_net_margin",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Margins use illustrative fixed cost assumptions. "
            "They do not represent verified trading profits. "
            "Actual logistics, storage, availability and market "
            "costs must be validated."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AtmoSync | Micro-Climate Arbitrage Analytics | "
    "Python | Snowflake | Streamlit | Plotly"
)
