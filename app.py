python

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="Commodities AI Trader",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Commodities AI Trader")
st.caption("Automated Trading - Demo Account")

if "balance" not in st.session_state:
    st.session_state.balance = 10000.0

if "positions" not in st.session_state:
    st.session_state.positions = []

if "running" not in st.session_state:
    st.session_state.running = False

st.sidebar.header("Controlli BOT")

st.sidebar.metric(
    "Capitale virtuale",
    f"€{st.session_state.balance:,.2f}"
)

if st.sidebar.button("▶ AVVIA BOT"):
    st.session_state.running = True

if st.sidebar.button("⏹ FERMA BOT"):
    st.session_state.running = False

st.sidebar.write(
    "Stato:",
    "🟢 ATTIVO" if st.session_state.running else "🔴 FERMO"
)

assets = {
    "Oro XAU/USD": 2650.0,
    "Argento XAG/USD": 30.0,
    "Petrolio WTI": 70.0,
    "Gas naturale": 3.5
}

asset = st.selectbox("Seleziona materia prima", assets.keys())

base = assets[asset]

rng = np.random.default_rng(42)
prices = base + np.cumsum(
    rng.normal(0, base * 0.002, 150)
)

df = pd.DataFrame({"Prezzo": prices})

df["EMA20"] = df["Prezzo"].ewm(span=20).mean()
df["EMA50"] = df["Prezzo"].ewm(span=50).mean()

delta = df["Prezzo"].diff()
gain = delta.clip(lower=0).rolling(14).mean()
loss = -delta.clip(upper=0).rolling(14).mean()

rs = gain / loss.replace(0, np.nan)
df["RSI"] = 100 - (100 / (1 + rs))

last = df.iloc[-1]

if last["EMA20"] > last["EMA50"] and last["RSI"] < 70:
    signal = "BUY"
elif last["EMA20"] < last["EMA50"] and last["RSI"] > 30:
    signal = "SELL"
else:
    signal = "HOLD"

c1, c2, c3 = st.columns(3)

c1.metric("Prezzo", f"{last['Prezzo']:.4f}")
c2.metric("RSI", f"{last['RSI']:.2f}")
c3.metric("Segnale", signal)

fig = go.Figure()

fig.add_trace(go.Scatter(
    y=df["Prezzo"], name="Prezzo"
))

fig.add_trace(go.Scatter(
    y=df["EMA20"], name="EMA 20"
))

fig.add_trace(go.Scatter(
    y=df["EMA50"], name="EMA 50"
))

st.plotly_chart(fig, use_container_width=True)

st.subheader("Posizioni virtuali")

st.write("Posizioni aperte:", len(st.session_state.positions))

st.dataframe(
    pd.DataFrame(st.session_state.positions),
    use_container_width=True
)

st.warning(
    "Dati sintetici dimostrativi. "
    "Il bot non esegue ancora ordini automatici."
)
