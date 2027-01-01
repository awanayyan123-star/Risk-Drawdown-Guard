import streamlit as st

st.set_page_config(page_title="Risk & Drawdown Guard", page_icon="🛡️", layout="centered")
st.title("🛡️ Risk & Drawdown Guard")

# --- Core Balance & Drawdown Inputs ---
balance = st.number_input("Account Balance ($)", min_value=100.0, value=10000.0, step=100.0)
daily_limit_pct = st.number_input("Daily Loss Limit (%)", min_value=0.5, max_value=20.0, value=3.0, step=0.5)
loss_today = st.number_input("Loss / Drawdown Today ($)", min_value=0.0, value=0.0, step=10.0)
risk_pct = st.slider("Planned Trade Risk (%)", min_value=0.1, max_value=5.0, value=0.5, step=0.1)

# --- Trade Count Guard ---
st.divider()
st.subheader("Daily Trade Limit")
col_t1, col_t2 = st.columns(2)
with col_t1:
    max_trades = st.number_input("Max Trades Per Day", min_value=1, max_value=50, value=3, step=1)
with col_t2:
    trades_taken = st.number_input("Trades Taken Today", min_value=0, max_value=50, value=0, step=1)

remaining_trades = max_trades - trades_taken

# --- Core Calculations ---
max_daily_loss = balance * (daily_limit_pct / 100)
remaining_loss = max_daily_loss - loss_today
planned_risk = balance * (risk_pct / 100)

st.divider()
st.write(f"*Max Daily Loss Allowed:* ${max_daily_loss:.2f}")
st.write(f"*Remaining Buffer Today:* ${remaining_loss:.2f}")
st.write(f"*Planned Trade Risk:* ${planned_risk:.2f}")
st.write(f"*Remaining Trades Today:* {max(remaining_trades, 0)} / {max_trades}")

# --- Execution Guard Banner ---
if remaining_loss <= 0:
    st.error("STOP TRADING — Daily drawdown limit hit.")
elif remaining_trades <= 0:
    st.error("STOP TRADING — Daily max trade limit reached.")
elif planned_risk > remaining_loss:
    st.warning("SIZE DOWN — Planned trade exceeds remaining daily buffer.")
else:
    st.success("OK TO EXECUTE — Within daily risk & trade limits.")

# --- Stop-Loss Lot-Size Calculator ---
st.divider()
st.subheader("Stop-Loss Lot-Size Calculator")

market = st.selectbox("Market / Pair", ["XAU/USD (Gold)", "Forex / General ($/pip)"])
risk_basis = st.radio(
    "Risk Amount Basis",
    ["Planned Trade Risk ($)", "Remaining Daily Buffer ($)"],
    horizontal=True,
)
risk_dollars = planned_risk if risk_basis == "Planned Trade Risk ($)" else max(remaining_loss, 0.0)

if market == "XAU/USD (Gold)":
    sl_points = st.number_input("Stop Loss Distance ($ / points, e.g. 5.00)", min_value=0.05, value=5.00, step=0.25)
    contract_size = st.number_input("Contract Size (Standard Lot oz)", min_value=1, value=100, step=10)
    # 1.00 standard lot XAU/USD = $100 per $1.00 move
    lot_size = risk_dollars / (sl_points * contract_size) if sl_points > 0 else 0.0
    st.write(f"*Risk Used:* ${risk_dollars:.2f}")
    st.write(f"*Suggested Lot Size:* {lot_size:.2f} lots")
else:
    sl_pips = st.number_input("Stop Loss (pips)", min_value=1.0, value=20.0, step=1.0)
    pip_value_per_lot = st.number_input("Pip Value per 1.00 Lot ($)", min_value=0.1, value=10.0, step=0.5)
    lot_size = risk_dollars / (sl_pips * pip_value_per_lot) if sl_pips > 0 else 0.0
    st.write(f"*Risk Used:* ${risk_dollars:.2f}")
    st.write(f"*Suggested Lot Size:* {lot_size:.2f} lots")