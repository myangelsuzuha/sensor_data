"""
This is our Sales Dashboard from our last session.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Sensor Dashboard", page_icon=":material/bar_chart:", layout="wide")

# A path relative to THIS file works in Colab, on your laptop and on Streamlit Cloud.
# (A hard-coded path such as /content/sales_data.csv only works in Colab.)
DATA_PATH = Path(__file__).parent / "data" / "sales_data.csv"


# ---------------------------------------------------------------------------
# 1. Load and prepare data
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("sensor_data.csv")
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df["Sensor_ID"] = df["Sensor_ID"].astype(str)
    df = df.sort_values("Timestamp")
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("Filter Data")
sensors = sorted(df["Sensor_ID"].unique())
selected_sensors = st.sidebar.multiselect(
    "Select Sensor(s)", options=sensors, default=sensors
)

filtered_df = df[df["Sensor_ID"].isin(selected_sensors)]

# KPI Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Readings", f"{len(filtered_df):,}")
col2.metric("Average Temp (°C)", f"{filtered_df['Temperature'].mean():.2f}")
col3.metric("Max Temp (°C)", f"{filtered_df['Temperature'].max():.2f}")
col4.metric("Min Temp (°C)", f"{filtered_df['Temperature'].min():.2f}")

st.divider()

# Chart 1: Time-Series Line Chart
st.subheader("Temperature Readings Over 24 Hours")
fig_line = px.line(
    filtered_df,
    x="Timestamp",
    y="Temperature",
    color="Sensor_ID",
    markers=True,
    labels={"Temperature": "Temperature (°C)", "Timestamp": "Time", "Sensor_ID": "Sensor"},
)
st.plotly_chart(fig_line, use_container_width=True)

# Side-by-side comparison charts
left_col, right_col = st.columns(2)

with left_col:
    # Chart 2: Box Plot (great for exposing the 5°C–48°C outliers)
    st.subheader("Temperature Distribution & Outliers")
    fig_box = px.box(
        filtered_df,
        x="Sensor_ID",
        y="Temperature",
        color="Sensor_ID",
        labels={"Temperature": "Temperature (°C)", "Sensor_ID": "Sensor"},
    )
    st.plotly_chart(fig_box, use_container_width=True)

with right_col:
    # Chart 3: Bar Chart of Average Temperature per Sensor
    st.subheader("Average Temperature by Sensor")
    avg_df = filtered_df.groupby("Sensor_ID", as_index=False)["Temperature"].mean()
    fig_bar = px.bar(
        avg_df,
        x="Sensor_ID",
        y="Temperature",
        color="Sensor_ID",
        text_auto=".2f",
        labels={"Temperature": "Avg Temperature (°C)", "Sensor_ID": "Sensor"},
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# Descriptive paragraph tailored to your actual dataset
st.subheader("Data Description & Key Findings")
st.write(
    """
    This dataset contains 1,000 temperature readings recorded across 5 sensors (Sensors 1–5) over a 24-hour 
    period on January 1, 2024. Across all sensors, baseline temperatures remain stable around an overall mean 
    of 24.94 °C (median 25.00 °C), with Sensor 4 showing the highest average (25.17 °C) and Sensor 2 the lowest 
    (24.58 °C). While the interquartile range sits tightly between 23.51 °C and 26.28 °C, the time-series and 
    box plots reveal sharp, isolated anomalies—including sudden drops near 5.75 °C across multiple sensors and 
    extreme spikes reaching 47.00 °C on Sensor 1 and 48.71 °C on Sensor 4—indicating potential sensor faults 
    or transient environmental events.
