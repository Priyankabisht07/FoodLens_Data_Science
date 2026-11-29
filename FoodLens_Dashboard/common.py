"""Shared code used by every page."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "data" / "FoodLens_Feature_Engineered_Dataset.csv"
DEVELOPER = "Priyanka Bisht"
ORANGE = "#E8590C"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# KPI name -> (column, calculation, display format)
KPIS = {
    "Orders": ("Order_ID", "count", "{:,.0f}"),
    "Revenue": ("Order_Value", "sum", "₹{:,.0f}"),
    "Avg Order Value": ("Order_Value", "mean", "₹{:,.0f}"),
    "Avg Delivery Time": ("Delivery_Duration_Min", "mean", "{:.1f} min"),
    "Avg Rating": ("Real_Rating", "mean", "{:.2f} ★"),
}

# Header description shown on each page
DESCRIPTIONS = {
    "Dashboard": "Turning food delivery data into meaningful business insights. Explore orders, "
                 "revenue, ratings and delivery performance through interactive KPIs and charts.",
    "Order Analytics": "Study order volume, revenue and order value across dates, hours, days, "
                       "cities and cuisines.",
    "Customer Insights": "Understand repeat customers, spending, payment preferences and "
                         "satisfaction levels.",
    "Delivery Performance": "Track delivery time against a target and compare it across traffic, "
                            "weather, vehicles and delivery partners.",
    "Data Explorer": "Filter, search and download the cleaned and feature engineered order data.",
    "ML Predictions": "Compare machine learning models with a simple baseline and try a delivery "
                      "time estimate.",
    "About": "FoodLens is an interactive analytics project for exploring food delivery orders, "
             "from raw data to dashboard and machine learning.",
}

STYLE = """
<style>
.hero {background: linear-gradient(110deg, #FFF1E6, #FFFAF3); border: 1px solid #FFE0C7;
       border-radius: 18px; padding: 28px 32px; margin-bottom: 24px;}
.hero .eyebrow {color: #E8590C; font-size: .8rem; font-weight: 700; letter-spacing: 2px;
                text-transform: uppercase;}
.hero .name {color: #7C2D12; font-size: 2.8rem; font-weight: 800; line-height: 1.2;
             margin: 8px 0;}
.hero .tagline {color: #C2410C; font-size: 1.2rem; font-weight: 700; margin-bottom: 10px;}
.hero .about {color: #52606D; max-width: 800px;}
.card {border: 1px solid #E4E7EB; border-radius: 14px; padding: 20px; margin-bottom: 16px;
       min-height: 150px; background: #FFFFFF;}
.card h4 {color: #C2410C; margin: 0 0 8px 0; padding: 0;}
.card p {color: #52606D; margin: 0;}
.step {background: #FFF8F2; border-left: 4px solid #E8590C; border-radius: 8px;
       padding: 12px 16px; margin-bottom: 10px;}
.info {background: #FFF8F2; border: 1px solid #FFE0C7; border-radius: 14px; padding: 22px;}
.footer {border-top: 1px solid #E4E7EB; color: #7B8794; text-align: center;
         font-size: .85rem; margin-top: 32px; padding-top: 16px;}
</style>
"""


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE, parse_dates=["Order_Date"])
    df["Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    # Filled-in ratings are ignored when ratings are analysed
    df["Real_Rating"] = df["Customer_Rating"].where(~df["Rating_Was_Missing"])
    return df


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def page_header(eyebrow, heading, tagline, description):
    html(STYLE)
    html(f'<div class="hero"><div class="eyebrow">{eyebrow}</div>'
         f'<div class="name">{heading}</div><div class="tagline">{tagline}</div>'
         f'<div class="about">{description}</div></div>')

def setup_page(title, icon, subtitle):
    st.set_page_config(page_title=f"FoodLens | {title}", page_icon=icon, layout="wide")
    if title == "Dashboard":
        page_header("Food Delivery Analytics Dashboard", f"{icon} FoodLens", subtitle,
                    DESCRIPTIONS[title])
    elif title == "About":
        page_header("About the project", f"{icon} FoodLens", subtitle, DESCRIPTIONS[title])
    else:
        page_header("FoodLens", f"{icon} {title}", subtitle, DESCRIPTIONS[title])


def sidebar_filters(df):
    st.sidebar.header("Filters")
    first, last = df["Order_Date"].min().date(), df["Order_Date"].max().date()
    dates = st.sidebar.date_input("Order date", (first, last), min_value=first, max_value=last)
    data = df
    if len(dates) == 2:
        data = data[data["Order_Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
    for column, label in [("City", "City"), ("Cuisine", "Cuisine"),
                          ("Vehicle_Type", "Vehicle"), ("Payment_Mode", "Payment mode")]:
        chosen = st.sidebar.multiselect(label, sorted(df[column].unique()), placeholder="All")
        if chosen:
            data = data[data[column].isin(chosen)]
    st.sidebar.caption(f"{len(data):,} of {len(df):,} orders selected")
    if data.empty:
        st.warning("No orders match these filters. Please change them.")
        st.stop()
    return data


def kpi_row(data, names=tuple(KPIS)):
    """KPI cards with a monthly trend line and change from the previous month."""
    monthly = data.groupby("Month")
    for box, name in zip(st.columns(len(names)), names):
        column, how, fmt = KPIS[name]
        value = data[column].agg(how)
        trend = monthly[column].agg(how).dropna()
        delta = None
        if len(trend) > 1 and trend.iloc[-2] != 0:
            change = (trend.iloc[-1] - trend.iloc[-2]) / trend.iloc[-2] * 100
            delta = f"{change:+.1f}% vs prev month"
        box.metric(name, "N/A" if pd.isna(value) else fmt.format(value), delta,
                   delta_color="inverse" if name == "Avg Delivery Time" else "normal",
                   border=True, chart_data=trend.tolist() or None)


def summary(data, group, kpi="Orders"):
    column, how, _ = KPIS[kpi]
    return data.groupby(group)[column].agg(how).reset_index(name="Value").rename(
        columns={group: "Group"})


def bar(data, group, kpi="Orders", title=None, order=None, horizontal=False):
    table = summary(data, group, kpi)
    sort = order or "-y"
    category = alt.X("Group:N", sort=sort, title=None, axis=alt.Axis(labelAngle=-35))
    value = alt.Y("Value:Q", title=kpi)
    if horizontal:
        category = alt.Y("Group:N", sort=order or "-x", title=None)
        value = alt.X("Value:Q", title=kpi)
    chart = alt.Chart(table).mark_bar(color=ORANGE, cornerRadius=4).encode(
        category, value, tooltip=["Group:N", alt.Tooltip("Value:Q", format=",.2f")])
    show(chart, title or f"{kpi} by {group.replace('_', ' ')}")


def line(data, group, kpi="Orders", title=None):
    table = summary(data, group, kpi)
    kind = "T" if group in ("Month", "Order_Date") else "O"
    chart = alt.Chart(table).mark_line(point=True, color=ORANGE).encode(
        alt.X(f"Group:{kind}", title=None), alt.Y("Value:Q", title=kpi),
        tooltip=[f"Group:{kind}", alt.Tooltip("Value:Q", format=",.2f")])
    show(chart, title or f"{kpi} trend")


def donut(data, group, title=None):
    table = summary(data, group)
    chart = alt.Chart(table).mark_arc(innerRadius=60).encode(
        theta="Value:Q",
        color=alt.Color("Group:N", title=None, scale=alt.Scale(scheme="tableau10")),
        tooltip=["Group:N", "Value:Q"])
    show(chart, title or f"{group.replace('_', ' ')} share")


def histogram(data, column, title, step):
    start = (data[column] // step) * step
    table = start.value_counts().sort_index().rename_axis("Start").reset_index(name="Orders")
    table["End"] = table["Start"] + step
    chart = alt.Chart(table).mark_bar(color=ORANGE).encode(
        alt.X("Start:Q", title=column.replace("_", " ")), x2="End:Q",
        y="Orders:Q", tooltip=["Start", "End", "Orders"])
    show(chart, title)


def heatmap(data, rows, columns, kpi="Orders", title=None, row_order=None):
    column, how, _ = KPIS[kpi]
    table = data.groupby([rows, columns])[column].agg(how).reset_index(name="Value")
    table = table.rename(columns={rows: "Row", columns: "Col"})
    chart = alt.Chart(table).mark_rect().encode(
        alt.X("Col:O", title=columns.replace("_", " ")),
        alt.Y("Row:N", title=None, sort=row_order or "ascending"),
        color=alt.Color("Value:Q", title=kpi, scale=alt.Scale(scheme="oranges", zero=False)),
        tooltip=["Row", "Col", alt.Tooltip("Value:Q", format=",.2f")])
    show(chart, title or f"{kpi}: {rows} vs {columns}")


def show(chart, title):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.altair_chart(chart.properties(height=300), width="stretch")


def footer():
    html(f'<div class="footer">© 2026 FoodLens | Developed by {DEVELOPER}</div>')