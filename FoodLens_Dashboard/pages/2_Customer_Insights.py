import streamlit as st

from common import bar, donut, kpi_row, load_data, setup_page, sidebar_filters

setup_page("Customer Insights", "👥", "Spending, ratings and loyalty")
data = sidebar_filters(load_data())

customers = data.groupby("Customer_ID").agg(
    Orders=("Order_ID", "count"), Spend=("Order_Value", "sum"))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{len(customers):,}", border=True)
c2.metric("Repeat customers", f"{(customers['Orders'] > 1).mean():.1%}", border=True)
c3.metric("Orders per customer", f"{customers['Orders'].mean():.2f}", border=True)
c4.metric("Spend per customer", f"₹{customers['Spend'].mean():,.0f}", border=True)
kpi_row(data, ("Avg Order Value", "Avg Rating"))

left, right = st.columns(2)
with left:
    donut(data[~data["Rating_Was_Missing"]], "Customer_Satisfaction")
    bar(data.dropna(subset=["Real_Rating"]), "Real_Rating", title="Ratings given",
        order=[1.0, 2.0, 3.0, 4.0, 5.0])
    bar(data, "City", "Avg Rating")
with right:
    donut(data, "Payment_Mode")
    bar(data, "Cuisine", "Avg Rating")
    bar(data, "Payment_Mode", "Avg Order Value")

st.subheader("Top customers")
top_n = st.slider("Number of customers", 5, 50, 10)
st.dataframe(customers.sort_values("Spend", ascending=False).head(top_n), width="stretch")
from common import footer
footer()