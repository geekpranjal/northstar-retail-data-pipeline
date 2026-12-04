
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Northstar Retail Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# CUSTOM TITLE
# --------------------------------

st.title("📊 Northstar Retail Analytics Dashboard")
st.caption("Retail Sales Performance Overview")
st.divider()

# --------------------------------
# LOAD ACTUAL PIPELINE DATA
# --------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("output/branch_summary.csv")

    required_columns = [
        "Branch",
        "OrderCount",
        "UnitsSold",
        "TotalRevenue"
    ]

    if not all(col in df.columns for col in required_columns):
        raise ValueError("CSV is missing required columns.")

    df["OrderCount"] = pd.to_numeric(
        df["OrderCount"], errors="raise"
    )
    df["UnitsSold"] = pd.to_numeric(
        df["UnitsSold"], errors="raise"
    )
    df["TotalRevenue"] = pd.to_numeric(
        df["TotalRevenue"], errors="raise"
    )

    return df


try:
    df = load_data()

    # Separate branch records from total record
    branch_df = df[df["Branch"] != "TOTAL"].copy()

    if branch_df.empty:
        st.warning("No branch records found in the CSV.")
        st.stop()

    # --------------------------------
    # KPI CALCULATIONS
    # --------------------------------

    total_revenue = branch_df["TotalRevenue"].sum()
    total_orders = branch_df["OrderCount"].sum()
    total_units = branch_df["UnitsSold"].sum()
    total_branches = branch_df["Branch"].nunique()

    # --------------------------------
    # KPI CARDS
    # --------------------------------

    st.subheader("Business Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"₹{total_revenue:,.0f}"
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,.0f}"
    )

    col3.metric(
        "Units Sold",
        f"{total_units:,.0f}"
    )

    col4.metric(
        "Total Branches",
        f"{total_branches}"
    )

    st.divider()

    # --------------------------------
    # BRANCH FILTER
    # --------------------------------

    st.subheader("Branch Analysis")

    selected_branches = st.multiselect(
        "Select Branches",
        options=branch_df["Branch"].tolist(),
        default=branch_df["Branch"].tolist()
    )

    filtered_df = branch_df[
        branch_df["Branch"].isin(selected_branches)
    ]

    if filtered_df.empty:
        st.info("Select at least one branch to view analysis.")
        st.stop()

    # --------------------------------
    # BRANCH REVENUE BAR CHART
    # --------------------------------

    st.subheader("Branch-wise Revenue")

    bar_chart = px.bar(
        filtered_df,
        x="Branch",
        y="TotalRevenue",
        color="Branch",
        text="TotalRevenue",
        title="Revenue by Branch",
        labels={
            "Branch": "Branch",
            "TotalRevenue": "Revenue (INR)"
        }
    )

    bar_chart.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside"
    )

    st.plotly_chart(
        bar_chart,
        width="stretch"
    )

    # --------------------------------
    # REVENUE CONTRIBUTION PIE CHART
    # --------------------------------

    st.subheader("Revenue Contribution")

    pie_chart = px.pie(
        filtered_df,
        names="Branch",
        values="TotalRevenue",
        hole=0.45,
        title="Branch Revenue Contribution"
    )

    pie_chart.update_traces(
        textinfo="label+percent"
    )

    st.plotly_chart(
        pie_chart,
        width="stretch"
    )

    # --------------------------------
    # ORDER AND UNIT ANALYSIS
    # --------------------------------

    st.subheader("Orders and Units Sold")

    comparison_df = filtered_df.melt(
        id_vars="Branch",
        value_vars=["OrderCount", "UnitsSold"],
        var_name="Metric",
        value_name="Count"
    )

    comparison_chart = px.bar(
        comparison_df,
        x="Branch",
        y="Count",
        color="Metric",
        barmode="group",
        title="Orders vs Units Sold"
    )

    st.plotly_chart(
        comparison_chart,
        width="stretch"
    )

    # --------------------------------
    # REVENUE CONTRIBUTION TABLE
    # --------------------------------

    st.subheader("Revenue Contribution Details")

    contribution_df = filtered_df.copy()

    contribution_df["RevenueContributionPercent"] = (
        contribution_df["TotalRevenue"]
        / total_revenue * 100
    ).round(2)

    st.dataframe(
        contribution_df,
        width="stretch",
        hide_index=True
    )

    # --------------------------------
    # RAW DATA
    # --------------------------------

    with st.expander("View Complete Pipeline Data"):
        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    st.success("Dashboard loaded successfully!")

    st.caption(
        "Data Source: Northstar Retail CSV Processing Pipeline"
    )

except FileNotFoundError:
    st.error(
        "branch_summary.csv not found. "
        "Please run the data pipeline first."
    )

except Exception as e:
    st.error(f"Dashboard error: {e}")

