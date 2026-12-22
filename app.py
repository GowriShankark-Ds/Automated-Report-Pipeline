import streamlit as st
import pandas as pd
from pathlib import Path
from report import load_sales_data

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

# ---------------- LOAD SALES DATA ----------------

@st.cache_data
def get_sales_data():
    return load_sales_data()


try:
    sales = get_sales_data()

except Exception as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()


# ---------------- LOAD WEEKLY REPORT ----------------

try:
    latest_report = pd.read_csv(
        BASE_DIR / "weekly_report.csv"
    )

except Exception as error:
    st.error(f"Unable to load weekly report: {error}")
    st.stop()


# ---------------- CALCULATIONS ----------------

sales["revenue"] = (
    sales["quantity"] * sales["unit_price"]
)

sales["profit"] = (
    sales["revenue"] -
    sales["quantity"] * sales["unit_cost"]
)


# ---------------- HEADER ----------------

st.title("📊 Sales Analytics Dashboard")

st.caption(
    "Monitor business performance, revenue and profitability."
)

st.divider()


# ---------------- LATEST GENERATED REPORT ----------------

st.subheader("📅 Latest Generated Report")

if not latest_report.empty:

    latest = latest_report.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Report Revenue",
        f"₹{latest['total_revenue']:,.2f}"
    )

    col2.metric(
        "Report Profit",
        f"₹{latest['total_profit']:,.2f}"
    )

    col3.metric(
        "Transactions",
        int(latest["total_transactions"])
    )

    col4.metric(
        "Units Sold",
        int(latest["total_units_sold"])
    )

    st.caption(
        f"Last generated: {latest['generated_at']} IST"
    )

st.divider()


# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("Dashboard Filters")

min_date = sales["date"].min().date()
max_date = sales["date"].max().date()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

products = sorted(sales["product"].unique())

selected_products = st.sidebar.multiselect(
    "Select products",
    products,
    default=products
)


# ---------------- DATE FILTER LOGIC ----------------

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:
        start_date, end_date = date_range

    elif len(date_range) == 1:
        start_date = end_date = date_range[0]

    else:
        start_date, end_date = min_date, max_date

else:
    start_date = end_date = date_range


# ---------------- APPLY FILTERS ----------------

filtered_sales = sales[
    (sales["date"].dt.date >= start_date) &
    (sales["date"].dt.date <= end_date) &
    (sales["product"].isin(selected_products))
]

if filtered_sales.empty:
    st.warning("No sales records found for the selected filters.")
    st.stop()


# ---------------- KPI METRICS ----------------

total_revenue = filtered_sales["revenue"].sum()

total_profit = filtered_sales["profit"].sum()

total_units = filtered_sales["quantity"].sum()

total_transactions = len(filtered_sales)

profit_margin = (
    (total_profit / total_revenue) * 100
    if total_revenue != 0 else 0
)

st.subheader("💼 Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"₹{total_revenue:,.2f}"
)

col2.metric(
    "Total Profit",
    f"₹{total_profit:,.2f}"
)

col3.metric(
    "Units Sold",
    total_units
)

col4.metric(
    "Profit Margin",
    f"{profit_margin:.2f}%"
)

st.divider()


# ---------------- SALES TREND ----------------

st.subheader("📈 Sales Trend")

daily_sales = (
    filtered_sales
    .groupby(filtered_sales["date"].dt.date)
    [["revenue", "profit"]]
    .sum()
)

daily_sales.index.name = "Date"

st.line_chart(
    daily_sales,
    x_label="Date",
    y_label="Amount (₹)"
)

st.divider()


# ---------------- PRODUCT PERFORMANCE ----------------

st.subheader("🏆 Product Performance")

product_summary = (
    filtered_sales
    .groupby("product")[["revenue", "profit"]]
    .sum()
    .sort_values("revenue", ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    st.write("Revenue by Product")

    st.bar_chart(
        product_summary["revenue"],
        horizontal=True
    )

with col2:
    st.write("Profit by Product")

    st.bar_chart(
        product_summary["profit"],
        horizontal=True
    )


# ---------------- TOP PRODUCT ----------------

top_product = product_summary["revenue"].idxmax()

st.success(
    f"Top performing product by revenue: {top_product}"
)

st.divider()


# ---------------- SALES RECORDS ----------------

st.subheader("📋 Detailed Sales Records")

display_data = filtered_sales[
    [
        "date",
        "product",
        "quantity",
        "unit_price",
        "unit_cost",
        "revenue",
        "profit"
    ]
].copy()

display_data["date"] = (
    display_data["date"].dt.strftime("%Y-%m-%d")
)

st.dataframe(
    display_data.style.format({
        "unit_price": "₹{:,.2f}",
        "unit_cost": "₹{:,.2f}",
        "revenue": "₹{:,.2f}",
        "profit": "₹{:,.2f}"
    }),
    width="stretch",
    hide_index=True
)


# ---------------- DOWNLOAD REPORTS ----------------

st.subheader("📥 Download Reports")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "Download Sales Data",
        display_data.to_csv(index=False),
        file_name="sales_data_report.csv",
        mime="text/csv"
    )

with col2:

    summary = pd.DataFrame({
        "Total Revenue": [total_revenue],
        "Total Profit": [total_profit],
        "Units Sold": [total_units],
        "Transactions": [total_transactions],
        "Profit Margin": [profit_margin]
    })

    st.download_button(
        "Download Summary",
        summary.to_csv(index=False),
        file_name="sales_summary.csv",
        mime="text/csv"
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Automated Sales Reporting System | "
    "Built with Python, Pandas and Streamlit"
)