from __future__ import annotations

from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from src.retail_dashboard.analytics import summarize, summarize_change
from src.retail_dashboard.data import load_sales_data


st.set_page_config(
    page_title="Retail Performance | Executive Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Retail Performance")
st.caption("Executive view of verified online retail transactions · Values shown in GBP")

sales = load_sales_data()
min_date = sales["InvoiceDate"].min().date()
max_date = sales["InvoiceDate"].max().date()
countries = sorted(sales["Country"].dropna().astype(str).unique().tolist())
missing_customer_ids = int(sales["CustomerID"].isna().sum())

with st.sidebar:
    st.header("Filter the analysis")
    date_range = st.date_input(
        "Invoice date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Choose the inclusive period to analyze.",
    )
    selected_countries = st.multiselect(
        "Countries",
        options=countries,
        default=countries,
        help="Select one or more markets.",
    )
    product_query = st.text_input(
        "Product description contains",
        placeholder="For example: candle",
        help="Optional, case-insensitive text match.",
    ).strip()
    st.divider()
    st.caption(
        "Source: UCI Machine Learning Repository, Online Retail II. "
        "Scope: one UK-based retailer, "
        f"{min_date:%d %b %Y}–{max_date:%d %b %Y}, across {len(countries)} markets."
    )
    st.caption(
        "Cancelled invoices and non-positive quantity or unit-price rows are excluded. "
        f"Customer IDs are missing on {missing_customer_ids:,} retained lines; "
        "customer counts exclude those lines. Results are not representative of "
        "the wider retail market."
    )

if len(date_range) != 2:
    st.warning("Choose both a start and end date to continue.")
    st.stop()

start_date, end_date = date_range
if start_date > end_date:
    st.warning("The start date must be on or before the end date.")
    st.stop()
if not selected_countries:
    st.warning("Select at least one country in the sidebar.")
    st.stop()

invoice_dates = sales["InvoiceDate"]
common_mask = sales["Country"].astype(str).isin(selected_countries)
if product_query:
    common_mask &= sales["Description"].astype("string").str.contains(
        product_query, case=False, na=False, regex=False
    )

filtered_df = sales.loc[
    common_mask
    & (invoice_dates >= pd.Timestamp(start_date))
    & (invoice_dates < pd.Timestamp(end_date + timedelta(days=1))
    )
].copy()

if filtered_df.empty:
    st.warning(
        "No transactions match these filters. Expand the date range, choose "
        "additional countries, or clear the product search in the sidebar."
    )
    st.stop()

period_days = (end_date - start_date).days + 1
previous_start = pd.Timestamp(start_date - timedelta(days=period_days))
previous_end = pd.Timestamp(start_date)
previous_df = sales.loc[
    common_mask
    & (invoice_dates >= previous_start)
    & (invoice_dates < previous_end)
]

current_metrics = summarize(filtered_df)
previous_metrics = summarize(previous_df) if not previous_df.empty else None
st.subheader("Performance at a glance")

metric_columns = st.columns(4)
metric_specs = [
    ("Revenue", current_metrics["revenue"], "revenue", "£{:,.0f}", True),
    ("Orders", current_metrics["orders"], "orders", "{:,.0f}", True),
    (
        "Average order value",
        current_metrics["average_order_value"],
        "average_order_value",
        "£{:,.2f}",
        True,
    ),
    ("Units sold", current_metrics["units"], "units", "{:,.0f}", True),
]

for column, (label, value, key, value_format, higher_is_better) in zip(
    metric_columns, metric_specs
):
    previous_value = previous_metrics[key] if previous_metrics is not None else None
    delta, delta_color = summarize_change(
        value, previous_value, higher_is_better=higher_is_better
    )
    column.metric(
        label=label,
        value=value_format.format(value),
        delta=delta,
        delta_color=delta_color,
        border=True,
    )

country_revenue = (
    filtered_df.groupby("Country", observed=True)["Revenue"]
    .sum()
    .sort_values(ascending=False)
)
product_revenue = (
    filtered_df.groupby("Description", observed=True)["Revenue"]
    .sum()
    .sort_values(ascending=False)
)
top_country = country_revenue.index[0]
top_product = product_revenue.index[0]
top_country_share = country_revenue.iloc[0] / current_metrics["revenue"]
st.info(
    f"In this filtered period, **{top_country}** contributes "
    f"**{top_country_share:.1%}** of revenue. "
    f"**{top_product}** is the highest-revenue product at "
    f"**£{product_revenue.iloc[0]:,.2f}**."
)

st.subheader("Sales patterns")
trend_column, comparison_column = st.columns(2)

monthly_revenue = (
    filtered_df.assign(Month=filtered_df["InvoiceDate"].dt.to_period("M").dt.to_timestamp())
    .groupby("Month", as_index=False, observed=True)["Revenue"]
    .sum()
)
trend_figure = px.line(
    monthly_revenue,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly revenue trend",
    labels={"Month": "Invoice month", "Revenue": "Revenue (£)"},
)
trend_figure.update_layout(margin=dict(l=12, r=12, t=55, b=12))
trend_column.plotly_chart(
    trend_figure, width="stretch", config={"displayModeBar": False}
)

top_markets = country_revenue.head(10).sort_values()
comparison_figure = px.bar(
    x=top_markets.values,
    y=top_markets.index,
    orientation="h",
    title="Revenue by country · top 10",
    labels={"x": "Revenue (£)", "y": "Country"},
    color=top_markets.values,
    color_continuous_scale=["#8EA7C4", "#1C5D85"],
)
comparison_figure.update_layout(
    showlegend=False, coloraxis_showscale=False, margin=dict(l=12, r=12, t=55, b=12)
)
comparison_column.plotly_chart(
    comparison_figure, width="stretch", config={"displayModeBar": False}
)

st.subheader("Price and volume relationship")
st.caption(
    "A deterministic sample of up to 1,200 filtered line items keeps the chart "
    "responsive. Select points or use box/lasso selection to inspect transactions."
)
scatter_data = filtered_df.sample(
    n=min(len(filtered_df), 1200), random_state=17
).reset_index(drop=True)
scatter_figure = px.scatter(
    scatter_data,
    x="UnitPrice",
    y="Quantity",
    hover_data=["Description", "Country", "InvoiceDate", "Revenue"],
    labels={"UnitPrice": "Unit price (£)", "Quantity": "Units per line"},
    title="Unit price vs. quantity",
    opacity=0.65,
)
scatter_figure.update_layout(margin=dict(l=12, r=12, t=55, b=12))
selection = st.plotly_chart(
    scatter_figure,
    width="stretch",
    on_select="rerun",
    selection_mode=("points", "box", "lasso"),
)
selected_indices = sorted(
    {
        point["point_index"]
        for point in selection.selection.points
        if isinstance(point.get("point_index"), int)
        and 0 <= point["point_index"] < len(scatter_data)
    }
)
if selected_indices:
    st.markdown("**Selected transaction lines**")
    st.dataframe(
        scatter_data.iloc[selected_indices][
            ["InvoiceNo", "InvoiceDate", "Country", "Description", "Quantity", "UnitPrice", "Revenue"]
        ].head(100),
        width="stretch",
        hide_index=True,
    )

st.divider()
st.download_button(
    label="Download filtered transactions",
    data=filtered_df.to_csv(index=False, date_format="%Y-%m-%d %H:%M:%S").encode(
        "utf-8"
    ),
    file_name="filtered_retail_transactions.csv",
    mime="text/csv",
)
st.caption(
    f"Showing {len(filtered_df):,} transaction lines from "
    f"{start_date:%d %b %Y} to {end_date:%d %b %Y}. "
    "Revenue is Quantity × UnitPrice; values represent gross line revenue, "
    "not profit or net revenue after operating costs."
)
