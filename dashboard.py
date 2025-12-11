import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# -----------------------------
# Load revenue dataset
# -----------------------------
data = {
    "Year": [2023]*9 + [2024]*12 + [2025]*12,
    "Month": [
        "April","May","June","July","August","September","October","November","December",
        "January","February","March","April","May","June","July","August","September","October","November","December",
        "January","February","March","April","May","June","July","August","September","October","November","December"
    ],
    "Revenue": [
        10000,21002,0,35000,15000,10000,9000,3000,10000,
        20000,27630,6000,20000,9000,5000,28000,5000,5000,0,11000,30000,
        8000,15000,0,0,60000,4000,30000,5000,0,20000,5000,10000
    ]
}

df = pd.DataFrame(data)

# Month ordering
month_order = ["January","February","March","April","May","June","July","August","September","October","November","December"]
df["Month"] = pd.Categorical(df["Month"], categories=month_order, ordered=True)

# MoM & YoY
df["MoM"] = df["Revenue"].diff().fillna(0)
df["YoY"] = df["Revenue"] - df["Revenue"].shift(12)
df["YoY"] = df["YoY"].fillna(0)

# -----------------------------
# Streamlit UI Setup
# -----------------------------
st.set_page_config(page_title="Revenue Dashboard", layout="wide")
st.title("📊 Interactive Revenue Dashboard (2023–2025)")

tabs = st.tabs(["Overview", "Drill-down: 2023", "Drill-down: 2024", "Drill-down: 2025"])

# -----------------------------
# TAB 1: Overview Dashboard
# -----------------------------
with tabs[0]:

    st.header("📌 Overview Dashboard")

    # Filters
    st.sidebar.header("Filters")
    year_filter = st.sidebar.multiselect("Select Year", df["Year"].unique(), default=df["Year"].unique())
    month_filter = st.sidebar.multiselect("Select Month", month_order, default=month_order)

    filtered = df[(df["Year"].isin(year_filter)) & (df["Month"].isin(month_filter))]

    # KPI ROW
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Revenue", f"${filtered['Revenue'].sum():,.0f}")
    col2.metric("Best Month", filtered.loc[filtered["Revenue"].idxmax()]["Month"])
    col3.metric("Max Revenue", f"${filtered['Revenue'].max():,.0f}")
    col4.metric("Min Revenue", f"${filtered['Revenue'].min():,.0f}")

    # Revenue Trend
    st.subheader("📈 Revenue Trend")
    fig_trend = px.line(filtered, x="Month", y="Revenue", color="Year", markers=True)
    st.plotly_chart(fig_trend, use_container_width=True)

    # MoM + YoY
    cA, cB = st.columns(2)
    cA.subheader("📊 MoM Change")
    cA.plotly_chart(px.bar(filtered, x="Month", y="MoM", color="Year"), use_container_width=True)

    cB.subheader("📊 YoY Change")
    cB.plotly_chart(px.bar(filtered, x="Month", y="YoY", color="Year"), use_container_width=True)


# -----------------------------
# TAB 2–4: DRILL-DOWN TABS
# -----------------------------
def drilldown(year):
    st.subheader(f"📅 Detailed View — {year}")

    df_y = df[df["Year"] == year]

    # KPIs
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Revenue", f"${df_y['Revenue'].sum():,.0f}")
    c2.metric("Highest Month", df_y.loc[df_y["Revenue"].idxmax()]["Month"])
    c3.metric("Lowest Month", df_y.loc[df_y["Revenue"].idxmin()]["Month"])

    # Revenue chart
    fig = px.line(df_y, x="Month", y="Revenue", markers=True, title=f"Revenue Trend — {year}")
    st.plotly_chart(fig, use_container_width=True)

    # Bar chart
    st.plotly_chart(px.bar(df_y, x="Month", y="Revenue", title=f"Monthly Revenue — {year}"), use_container_width=True)

    # Table
    st.dataframe(df_y, use_container_width=True)

with tabs[1]:
    drilldown(2023)

with tabs[2]:
    drilldown(2024)

with tabs[3]:
    drilldown(2025)


# -----------------------------
# Download Buttons
# -----------------------------
st.sidebar.subheader("📥 Download Data")

st.sidebar.download_button("Download Full Dataset", df.to_csv(index=False), "full_data.csv")
st.sidebar.download_button("Download Filtered Dataset", filtered.to_csv(index=False), "filtered_data.csv")
