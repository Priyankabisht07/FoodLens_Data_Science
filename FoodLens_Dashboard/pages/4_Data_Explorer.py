import pandas as pd
import streamlit as st

from common import load_data, setup_page

setup_page("Data Explorer", "🔍", "Search, inspect and understand your food delivery dataset")

# Month and Real_Rating are helper columns, so they are hidden here
df = load_data().drop(columns=["Month", "Real_Rating"], errors="ignore")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Records", f"{len(df):,}", border=True)
c2.metric("Total Columns", df.shape[1], border=True)
c3.metric("Unique Cities", df["City"].nunique(), border=True)
c4.metric("Missing Values", f"{int(df.isna().sum().sum()):,}", border=True)

st.divider()
st.subheader("🔎 Search and Filter")
search = st.text_input("Search by Order ID", placeholder="Enter order ID").strip()

data = df
if search:
    data = data[data["Order_ID"].str.contains(search, case=False, regex=False)]

filters = [("City", "City", "All Cities"),
           ("Vehicle Type", "Vehicle_Type", "All Vehicles"),
           ("Cuisine", "Cuisine", "All Cuisines")]
for box, (label, column, everything) in zip(st.columns(3), filters):
    choice = box.selectbox(label, [everything] + sorted(df[column].unique().tolist()))
    if choice != everything:
        data = data[data[column] == choice]

st.divider()
st.subheader("Filtered Dataset")
c1, c2 = st.columns(2)
c1.metric("Matching Records", f"{len(data):,}", border=True)
c2.metric("Columns", data.shape[1], border=True)

if data.empty:
    st.warning("No records match your search or filters.")
else:
    st.dataframe(data, width="stretch", height=420,
                 column_config={"Order_Date": st.column_config.DateColumn("Order_Date")})
    st.download_button("⬇️ Download Filtered CSV", data.to_csv(index=False),
                       "foodlens_filtered.csv", "text/csv")

st.divider()
st.subheader("📚 Column Information")
info = pd.DataFrame({
    "Column": df.columns,
    "Data Type": df.dtypes.astype(str).values,
    "Missing Values": df.isna().sum().values,
    "Unique Values": df.nunique().values,
})
st.dataframe(info, width="stretch", hide_index=True)

with st.expander("View descriptive statistics"):
    st.dataframe(df.describe(include="number").T.round(2), width="stretch")

st.markdown(
    '<div style="border-top:1px solid #E4E7EB; color:#7B8794; text-align:center; '
    'font-size:.85rem; margin-top:32px; padding-top:16px;">'
    '© 2026 FoodLens | Developed by Priyanka Bisht</div>',
    unsafe_allow_html=True,
)