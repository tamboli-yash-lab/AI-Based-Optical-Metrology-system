import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from data_engine import DataEngine
from ml_engine import MLEngine
from reasoning_engine import ReasoningEngine

# =========================
# CONFIG
# =========================
st.set_page_config(layout="wide")

# 🔥 DARK THEME STYLE
st.markdown("""
    <style>
    body {background-color: #0e1117;}
    .stApp {background-color: #0e1117;}
    .card {
        background-color: #161b22;
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 10px;
    }
    .metric-title {
        font-size: 14px;
        color: #9ca3af;
    }
    .metric-value {
        font-size: 22px;
        font-weight: bold;
        color: #e5e7eb;
    }
    </style>
""", unsafe_allow_html=True)

st.title("AI-Based Optical Metrology System")

# =========================
# LOAD SYSTEM
# =========================
data_engine = DataEngine()
ml = MLEngine()
reason = ReasoningEngine()

df = data_engine.process()
df = ml.predict(df)
df = reason.apply_reasoning(df)

# CLEAN
df['time'] = pd.to_datetime(df['time'])
df = df.dropna(subset=['time'])

# =========================
# GET LATEST DATA
# =========================
def get_latest(node):
    sub = df[df['node'] == node]
    return sub.iloc[-1] if not sub.empty else None

start = get_latest("Start")
middle = get_latest("Middle")
end = get_latest("End")

def safe(n, col):
    return f"{n[col]:.6f}" if n is not None else "-"

latest = df.iloc[-1]

# =========================
# LAYOUT
# =========================
left, right = st.columns([1, 2])

# =========================
# LEFT PANEL (CARDS)
# =========================
with left:

    st.subheader("Live Readings & Interpretation")

    cols = st.columns(3)

    def card(col, title, data):
        with col:
            st.markdown(f"### {title}")
            st.markdown(f"Temp: **{safe(data,'temp')}**")
            st.markdown(f"Humidity: **{safe(data,'humidity')}**")
            st.markdown(f"Pressure: **{safe(data,'pressure')}**")
            st.markdown(f"RI: **{safe(data,'ri')}**")

    card(cols[0], "Start", start)
    card(cols[1], "Middle", middle)
    card(cols[2], "End", end)

    st.markdown("---")

    # STATUS
    if latest['anomaly']:
        st.error("⚠️ System Unstable")
    else:
        st.success("✔ System Stable")

    # LASER ANALYSIS
    deviation = abs(df['ri'].max() - df['ri'].min()) * 1000
    st.metric("Expected Path Deviation (mm)", f"{deviation:.4f}")

    confidence = max(0, 1 - abs(latest['score']))
    st.metric("ML Confidence", f"{confidence*100:.1f}%")

    st.markdown("### Analytical Reasoning")
    st.info(latest.get("reason", "No reasoning available"))

# =========================
# RIGHT PANEL (GRAPHS)
# =========================
with right:

    st.subheader("Live Data Visualization")

    def plot(column, title):
        fig, ax = plt.subplots()

        colors = {
            "Start": "green",
            "Middle": "orange",
            "End": "blue"
        }

        for node in ["Start", "Middle", "End"]:
            node_df = df[df['node'] == node]

            node_df = node_df.groupby('time')[column].mean().reset_index()

            if not node_df.empty:
                ax.plot(node_df['time'], node_df[column], label=node, color=colors[node])

        ax.set_title(title)
        ax.legend()
        ax.grid(True)

        if column == "ri":
            ax.ticklabel_format(style='plain', axis='y')

        st.pyplot(fig)

    c1, c2 = st.columns(2)

    with c1:
        plot("temp", "Temperature (°C)")
    with c2:
        plot("humidity", "Humidity (%)")

    c3, c4 = st.columns(2)

    with c3:
        plot("pressure", "Pressure (hPa)")
    with c4:
        plot("ri", "Refractive Index")