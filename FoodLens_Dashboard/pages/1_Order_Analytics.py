import streamlit as st

from common import (DAYS, bar, heatmap, histogram, kpi_row, line, load_data,
                    setup_page, sidebar_filters)

setup_page("Order Analytics", "📦", "When, where and what customers order")
data = sidebar_filters(load_data())
kpi_row(data, ("Orders", "Revenue", "Avg Order Value"))

kpi = st.segmented_control("Show charts by", ["Orders", "Revenue", "Avg Order Value"],
                           default="Orders") or "Orders"
line(data, "Order_Date", kpi, f"Daily {kpi}")
left, right = st.columns(2)
with left:
    bar(data, "Order_Day", kpi, order=DAYS)
    bar(data, "Discount_%", kpi, order=sorted(data["Discount_%"].unique().tolist()))
    histogram(data, "Order_Value", "Order value distribution", 100)
with right:
    line(data, "Order_Hour", kpi, f"{kpi} by hour")
    bar(data, "Is_Weekend", kpi, f"{kpi}: weekend or not")
    heatmap(data, "City", "Cuisine", kpi)
from common import footer
footer()