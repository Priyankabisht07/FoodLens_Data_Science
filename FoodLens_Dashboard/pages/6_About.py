import streamlit as st

from common import DEVELOPER, html, load_data, setup_page

# Fill in your details here. Empty lines are not shown.
PROGRAMME = "B.Tech – Computer Science and Engineering"
INSTITUTION = "Guru Nanak Dev Engineering College"


def cards(items):
    for start in range(0, len(items), 3):
        for box, (title, text) in zip(st.columns(3), items[start:start + 3]):
            with box:
                html(f'<div class="card"><h4>{title}</h4><p>{text}</p></div>')


setup_page("About", "ℹ️", "Food Delivery Analytics Dashboard")
df = load_data()

st.subheader("📌 Project Overview")
st.write(
    f"FoodLens analyses {len(df):,} food delivery orders from {df['City'].nunique()} cities "
    f"({df['Order_Date'].min():%d %b %Y} to {df['Order_Date'].max():%d %b %Y}) to understand "
    "order demand, customer spending, ratings and delivery performance. The project follows a "
    "data science workflow and presents the results through an interactive Streamlit dashboard.")

st.subheader("✨ What FoodLens Offers")
cards([
    ("📊 Data Analytics", "Explore orders, revenue, cities, cuisines and delivery patterns."),
    ("📈 Interactive Dashboard", "Use filters, KPI cards and charts to discover insights."),
    ("🤖 Delivery Time Prediction", "Compare models for estimating delivery time. Accuracy is "
     "currently very low with the available features."),
])

st.subheader("⚙️ Project Workflow")
for step, text in [
    ("01 Data Exploration", "understand the dataset structure and distributions."),
    ("02 Data Quality Analysis", "identify missing values, duplicates and invalid values."),
    ("03 Data Cleaning", "fix dates, remove duplicates and handle missing values."),
    ("04 Feature Engineering", "create date, distance, discount and performance features."),
    ("05 Data Visualization", "explore trends through charts."),
    ("06 Machine Learning &amp; Dashboard", "compare models and present results in Streamlit."),
]:
    html(f'<div class="step"><b>{step}</b> — {text}</div>')

st.subheader("💻 Technologies & Tools")
cards([
    ("🐍 Python", "Core language for data processing, analysis and machine learning."),
    ("🐼 Pandas &amp; NumPy", "Data cleaning, calculations and feature engineering."),
    ("📊 Altair, Matplotlib &amp; Seaborn", "Dashboard charts and notebook visualisations."),
    ("🌐 Streamlit", "Interactive web-based analytics dashboard."),
    ("🤖 Scikit-learn", "Machine learning model training and evaluation."),
    ("💡 VS Code &amp; Jupyter", "Coding, experiments and notebook-based analysis."),
])

st.subheader("👩‍💻 Developer Information")
details = [("Developed By", DEVELOPER), ("Programme", PROGRAMME),
           ("Institution", INSTITUTION), ("Project Domain", "Data Science and Analytics"),
           ("Project Title", "FoodLens – Food Delivery Analytics Dashboard")]
html('<div class="info">' + "".join(
    f"<p><b>{label}:</b> {value}</p>" for label, value in details if value) + "</div>")

from common import footer
footer()