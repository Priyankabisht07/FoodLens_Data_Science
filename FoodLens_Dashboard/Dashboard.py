import altair as alt
import streamlit as st

from common import (DAYS, ORANGE, heatmap, kpi_row, load_data, setup_page, show,
                    sidebar_filters)

setup_page("Dashboard", "🍔", "Every Order Tells a Story")
data = sidebar_filters(load_data())

# ---------- Key Performance Indicators ----------
st.subheader("📌 Key Performance Indicators")
st.caption("Cards show the total value, monthly trend and change from the previous month.")

top_city = data["City"].value_counts().idxmax()
revenue_city = data.groupby("City")["Order_Value"].sum().idxmax()
on_time = (data["Delivery_Duration_Min"] <= 45).mean()

names = ("Orders", "Revenue", "Avg Order Value", "Avg Delivery Time")
kpi_row(data, names)

information = {
    "Orders": f"{top_city} has the most orders in the selected data.",
    "Revenue": f"{revenue_city} brings in the highest revenue.",
    "Avg Order Value": f"Half of the orders are below ₹{data['Order_Value'].median():,.0f}.",
    "Avg Delivery Time": f"{on_time:.1%} of orders were delivered within 45 minutes.",
}
selected = st.radio("See key information for", names, horizontal=True)
st.info(information[selected])

# ---------- Monthly trends ----------
monthly = data.groupby("Month").agg(
    Orders=("Order_ID", "count"), Revenue=("Order_Value", "sum")).reset_index()
month_axis = alt.X("yearmonth(Month):O", title="Month")

st.divider()
st.subheader("📈 Monthly Order Performance")
st.caption("Number of orders in each month.")
show(alt.Chart(monthly).mark_line(point=True, color=ORANGE, strokeWidth=3).encode(
    month_axis, alt.Y("Orders:Q", scale=alt.Scale(zero=False)),
    tooltip=["yearmonth(Month):O", "Orders:Q"]), "Monthly Order Volume")

st.subheader("💰 Monthly Revenue Performance")
st.caption("How revenue changes over time.")
show(alt.Chart(monthly).mark_area(
    color=ORANGE, opacity=0.25, line={"color": ORANGE}).encode(
    month_axis, alt.Y("Revenue:Q", title="Revenue (₹)"),
    tooltip=["yearmonth(Month):O", alt.Tooltip("Revenue:Q", format=",.0f")]),
    "Monthly Revenue Trend")

# ---------- Top cities ----------
st.divider()
st.subheader("🏙️ Top Performing Cities")
st.caption("Cities ranked by number of orders.")
cities = data.groupby("City").agg(
    Orders=("Order_ID", "count"), Revenue=("Order_Value", "sum"),
    Avg_Order_Value=("Order_Value", "mean"),
).round(2).sort_values("Orders", ascending=False).head(5).reset_index()
cities.index = range(1, len(cities) + 1)
st.dataframe(cities, width="stretch")

heatmap(data, "Order_Day", "Order_Hour", "Orders", "🕒 Busiest days and hours", DAYS)

# ---------- Business insights ----------
st.divider()
st.subheader("💡 Business Insights")
left, right = st.columns(2)
left.info(f"🏙️ **Most active city: {top_city}**\n\nIt has the highest number of orders.")
right.info(f"🍽️ **Most popular cuisine: {data['Cuisine'].value_counts().idxmax()}**\n\n"
           "It is ordered more than any other cuisine.")
st.success(f"💰 **Highest revenue city:** {revenue_city}")
st.metric("Delivered within 45 minutes", f"{on_time:.2%}", border=True)

# ---------- Recent records and export ----------
st.divider()
st.subheader("🕒 Recent Order Records")
recent = data.sort_values(["Order_Date", "Order_Time"], ascending=False)
st.dataframe(recent[["Order_ID", "Order_Date", "Order_Time", "City", "Cuisine",
                     "Order_Value", "Delivery_Duration_Min"]].head(10),
             width="stretch", hide_index=True,
             column_config={"Order_Date": st.column_config.DateColumn("Order_Date")})

st.divider()
st.subheader("⬇️ Export Dashboard Data")
st.download_button("📥 Download Filtered Dataset (CSV)",
                   data.drop(columns=["Month", "Real_Rating"]).to_csv(index=False),
                   "foodlens_dashboard.csv", "text/csv")

st.markdown(
    '<div style="border-top:1px solid #E4E7EB; color:#7B8794; text-align:center; '
    'font-size:.85rem; margin-top:32px; padding-top:16px;">'
    '© 2026 FoodLens | Developed by Priyanka Bisht</div>',
    unsafe_allow_html=True,
)