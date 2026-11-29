import streamlit as st

from common import (bar, donut, heatmap, histogram, kpi_row, load_data,
                    setup_page, sidebar_filters)

setup_page("Delivery Performance", "🛵", "How quickly orders are delivered")
data = sidebar_filters(load_data())
kpi_row(data, ("Orders", "Avg Delivery Time", "Avg Rating"))

limit = st.slider("On-time target (minutes)", 20, 70, 45)
c1, c2, c3 = st.columns(3)
c1.metric("Delivered within target", f"{(data['Delivery_Duration_Min'] <= limit).mean():.1%}",
          border=True)
c2.metric("Orders over target", f"{(data['Delivery_Duration_Min'] > limit).sum():,}", border=True)
c3.metric("Average distance", f"{data['Delivery_Distance_km'].mean():.1f} km", border=True)

left, right = st.columns(2)
with left:
    donut(data, "Delivery_Performance")
    bar(data, "Traffic_Level", "Avg Delivery Time", order=["Low", "Medium", "High"])
    bar(data, "Vehicle_Type", "Avg Delivery Time")
    heatmap(data, "City", "Traffic_Level", "Avg Delivery Time")
with right:
    histogram(data, "Delivery_Duration_Min", "Delivery time distribution", 5)
    bar(data, "Weather", "Avg Delivery Time")
    bar(data, "Distance_Category", "Avg Delivery Time", order=["Near", "Medium", "Far"])
    heatmap(data, "Weather", "Vehicle_Type", "Avg Delivery Time")

st.subheader("Delivery partners")
partners = data[data["Delivery_Partner"] != "Unknown"].groupby("Delivery_Partner").agg(
    Orders=("Order_ID", "count"), Avg_Time_Min=("Delivery_Duration_Min", "mean"),
    Avg_Rating=("Real_Rating", "mean")).round(2)
st.dataframe(partners.sort_values("Avg_Time_Min"), width="stretch")
from common import footer
footer()