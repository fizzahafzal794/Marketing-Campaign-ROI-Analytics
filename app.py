import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Marketing Campaign ROI & Analytics",
    page_icon="📊",
    layout="wide"
)

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("campaign_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df["CTR (%)"] = (df["Clicks"] / df["Impressions"]) * 100
    df["CPC ($)"] = df["Spend_USD"] / df["Clicks"]
    df["CPA ($)"] = df["Spend_USD"] / df["Conversions"]
    df["ROAS"] = df["Revenue_USD"] / df["Spend_USD"]
    df["Conversion_Rate (%)"] = (df["Conversions"] / df["Clicks"]) * 100
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("🎯 Campaign Filters")
selected_platforms = st.sidebar.multiselect(
    "Select Marketing Channels:",
    options=df["Platform"].unique(),
    default=df["Platform"].unique()
)

filtered_df = df[df["Platform"].isin(selected_platforms)]

# Header Section
st.title("📊 Digital Marketing Performance & ROI Intelligence")
st.markdown("Executive dashboard evaluating paid ads, organic social, and email campaign efficiency.")

# Top KPI Cards
col1, col2, col3, col4, col5 = st.columns(5)
total_spend = filtered_df["Spend_USD"].sum()
total_revenue = filtered_df["Revenue_USD"].sum()
overall_roas = total_revenue / total_spend if total_spend > 0 else 0
avg_ctr = filtered_df["CTR (%)"].mean()
total_conversions = filtered_df["Conversions"].sum()

col1.metric("Total Ad Spend", f"${total_spend:,.2f}")
col2.metric("Total Revenue", f"${total_revenue:,.2f}")
col3.metric("Overall ROAS", f"{overall_roas:.2f}x")
col4.metric("Average CTR", f"{avg_ctr:.2f}%")
col5.metric("Total Conversions", f"{total_conversions:,}")

st.divider()

# Visualizations
left_chart, right_chart = st.columns(2)

with left_chart:
    st.subheader("Revenue vs. Ad Spend by Channel")
    platform_summary = filtered_df.groupby("Platform")[["Spend_USD", "Revenue_USD"]].sum().reset_index()
    fig_rev = px.bar(
        platform_summary,
        x="Platform",
        y=["Spend_USD", "Revenue_USD"],
        barmode="group",
        color_discrete_sequence=["#FF6B6B", "#1DD1A1"],
        labels={"value": "Amount (USD)", "variable": "Metric"}
    )
    st.plotly_chart(fig_rev, use_container_width=True)

with right_chart:
    st.subheader("Return on Ad Spend (ROAS) Efficiency")
    roas_summary = filtered_df.groupby("Platform")["ROAS"].mean().reset_index().sort_values(by="ROAS", ascending=False)
    fig_roas = px.bar(
        roas_summary,
        x="ROAS",
        y="Platform",
        orientation="h",
        color="ROAS",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_roas, use_container_width=True)

# Trend Over Time
st.subheader("📈 Conversion & Revenue Growth Over Time")
fig_trend = px.line(
    filtered_df,
    x="Date",
    y="Revenue_USD",
    color="Platform",
    markers=True,
    labels={"Revenue_USD": "Revenue ($)", "Date": "Campaign Date"}
)
st.plotly_chart(fig_trend, use_container_width=True)

# Automated Strategic Recommendations
st.subheader("💡 Automated Executive Insights")
best_roas_channel = roas_summary.iloc[0]["Platform"]
best_roas_val = roas_summary.iloc[0]["ROAS"]
highest_cpa_channel = filtered_df.groupby("Platform")["CPA ($)"].mean().idxmax()

st.success(f"**Top Performing Channel:** **{best_roas_channel}** delivers the highest average ROAS at **{best_roas_val:.2f}x**. Consider scaling budget allocation here.")
st.warning(f"**Optimization Needed:** **{highest_cpa_channel}** currently has the highest Cost Per Acquisition (CPA). Review ad creatives, landing page speed, and audience targeting.")

# Raw Data & CSV Export
with st.expander("View & Download Full Campaign Report"):
    st.dataframe(filtered_df.round(2), use_container_width=True)
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Executive Report (CSV)",
        data=csv,
        file_name="Executive_Marketing_Report.csv",
        mime="text/csv"
    )
