import pandas as pd
import streamlit as st

from common import load_data, setup_page

setup_page("ML Predictions", "🤖", "Estimate delivery duration with machine learning")

try:
    from sklearn.compose import ColumnTransformer
    from sklearn.dummy import DummyRegressor
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, r2_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder
except ImportError as error:
    st.error("scikit-learn could not be loaded on this computer, so predictions are unavailable.")
    st.code(str(error))
    st.stop()

NUMERIC = ["Delivery_Distance_km", "Order_Hour"]
CATEGORICAL = ["Traffic_Level", "Weather", "Vehicle_Type", "City", "Cuisine"]
TARGET = "Delivery_Duration_Min"


@st.cache_resource(show_spinner="Training models...")
def train(df):
    X_train, X_test, y_train, y_test = train_test_split(
        df[NUMERIC + CATEGORICAL], df[TARGET], test_size=0.2, random_state=42)
    rows, models = [], {}
    for name, regressor in {
        "Baseline (average)": DummyRegressor(),
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, min_samples_leaf=20, random_state=42),
    }.items():
        prep = ColumnTransformer([
            ("num", "passthrough", NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
        model = Pipeline([("prep", prep), ("model", regressor)]).fit(X_train, y_train)
        predicted = model.predict(X_test)
        rows.append({"Model": name, "MAE (min)": mean_absolute_error(y_test, predicted),
                     "R²": r2_score(y_test, predicted)})
        models[name] = model
    return pd.DataFrame(rows), models


df = load_data()
results, models = train(df)
name = st.selectbox("Choose a model", ["Linear Regression", "Random Forest"])
score = results.set_index("Model").loc[name]
base = results.set_index("Model").loc["Baseline (average)"]

c1, c2, c3 = st.columns(3)
c1.metric("Average error (MAE)", f"{score['MAE (min)']:.2f} min", border=True)
c2.metric("R² score", f"{score['R²']:.3f}", border=True)
c3.metric("Baseline error", f"{base['MAE (min)']:.2f} min", border=True)
if score["R²"] < 0.1:
    st.warning("This model has very weak predictive power. The order details in this dataset "
               "do not explain delivery time, so treat predictions as unreliable.")

with st.form("order"):
    left, right = st.columns(2)
    order = {
        "Delivery_Distance_km": left.slider("Distance (km)", 1.0, 15.0, 5.0, 0.1),
        "Order_Hour": right.slider("Order hour", int(df["Order_Hour"].min()),
                                   int(df["Order_Hour"].max()), 13),
    }
    for i, column in enumerate(CATEGORICAL):
        box = left if i % 2 == 0 else right
        order[column] = box.selectbox(column.replace("_", " "), sorted(df[column].unique()))
    submitted = st.form_submit_button("Predict delivery time", type="primary")

if submitted:
    minutes = models[name].predict(pd.DataFrame([order]))[0]
    st.metric("Estimated delivery time", f"{minutes:.1f} min", border=True)

st.subheader("Model comparison")
st.dataframe(results.round(3), hide_index=True, width="stretch")
from common import footer
footer()