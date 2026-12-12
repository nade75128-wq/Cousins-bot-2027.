"""Binary Signal Desk: Streamlit dashboard. Run:  streamlit run app.py"""
import datetime as dt
import os

import plotly.graph_objects as go
import streamlit as st

import backtest
import marketdata as md
import notify

st.set_page_config(page_title="Binary Signal Desk", page_icon="📊", layout="wide")

def secret(name):
    try:
        return str(st.secrets[name])
    except Exception:
        return os.getenv(name, "")

TWELVE, TG_TOKEN, TG_CHAT = secret("TWELVE_API_KEY"), secret("TELEGRAM_BOT_TOKEN"), secret("TELEGRAM_CHAT_ID")

@st.cache_resource
def shared():
    return {"seen": set(), "alerts": []}

@st.cache_data(ttl=20, show_spinner=False)
def load(pair, source, key):
    return md.get_rows(pair, source, key)

def hhmm(t):
    return dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%H:%M")

def digits(p):
    return 2 if p > 500 else 3 if p > 20 else 4 if p > 2 else 5

# ---------------- sidebar ----------------
sb = st.sidebar
sb.title("📊 Binary Signal Desk")
source = sb.radio("Data", ["Live", "Demo"], horizontal=True).lower()
labels = {p["name"]: p["name"] + ("" if p["type"] == "fx" else " (crypto)") for p in md.PAIRS}
pair = sb.selectbox("Pair", list(labels), format_func=labels.get, index=6)
expiry = sb.selectbox("Expiry", [1, 2, 3], index=1, format_func=lambda x: f"{x * 5} min")
strict = sb.selectbox("Strictness", [3, 4, 5], index=1, format_func={3: "normal", 4: "high", 5: "max"}.get)
payout = sb.number_input("Payout %", 50, 100, 85) / 100
auto = sb.toggle("Auto refresh (30s)")
watch = sb.multiselect("Auto watchlist", list(labels), default=["BTC/USDT", "ETH/USDT"], format_func=labels.get)
pasted = sb.text_area("Apna data (close prices, ek line me ek, kam az kam 120)", height=100)
use_custom = sb.checkbox("Paste kiya hua data use karein")
sb.caption("Educational tool, financial advice nahi. Broker se connect ya auto-trade nahi karta.")

# ---------------- dashboard ----------------
def check_watchlist():
    store = shared()
    for name in watch:
        try:
            live = backtest.scan(load(name, source, TWELVE), expiry, strict)["live"]
        except Exception:
            continue
        key = (name, live["t"])
        if live["signal"] != "WAIT" and key not in store["seen"]:
            store["seen"].add(key)
            msg = f"{live['signal']} {name} | strength {abs(live['score'])}/5 | expiry {expiry * 5} min"
            store["alerts"].insert(0, f"{hhmm(live['t'])} UTC candle band hui: {msg} (entry agli candle par)")
            del store["alerts"][30:]
            st.toast(msg, icon="🔔")
            notify.telegram(TG_TOKEN, TG_CHAT, msg + " | entry on next candle")

def dashboard():
    try:
        if use_custom:
            rows, title = md.from_closes(md.parse_closes(pasted)), "Custom data"
        else:
            rows, title = load(pair, source, TWELVE), pair
        res = backtest.scan(rows, expiry, strict, payout)
    except (md.DataError, ValueError) as e:
        st.error(f"Data load nahi hua: {e}")
        return
    if auto and source == "live":
        check_watchlist()
    live, d = res["live"], digits(res["live"]["price"])
    nxt = (int(rows[-1]["t"]) // md.STEP + 2) * md.STEP
    st.caption(("Demo data (simulated). " if source == "demo" and not use_custom else
                "Closed 5-min candles only. " if not use_custom else "Aapka data. ") +
               f"Agli candle band hogi {hhmm(nxt)} UTC par. Backtest future ki guarantee nahi.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Signals (24h)", f"{len(res['top'])} / {res['signals_total']}")
    c2.metric("Backtest win rate", "–" if res["win_rate"] is None else f"{res['win_rate']:.0f}%")
    c3.metric("Break-even rate", f"{res['breakeven']:.1f}%")
    c4.metric("Edge vs break-even", "–" if res["edge"] is None else f"{res['edge']:+.1f}%")

    left, right = st.columns([2, 1])
    S = res["series"]
    x = [dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc) for t in S["t"]]
    fig = go.Figure()
    fig.add_scatter(x=x, y=S["bu"], name="BB upper", line=dict(width=1, color="#8a98b5"))
    fig.add_scatter(x=x, y=S["bl"], name="BB lower", line=dict(width=1, color="#8a98b5"))
    fig.add_scatter(x=x, y=S["e9"], name="EMA 9", line=dict(width=1.2, color="#f4b942"))
    fig.add_scatter(x=x, y=S["e21"], name="EMA 21", line=dict(width=1.2, color="#ff6b6b"))
    fig.add_scatter(x=x, y=S["close"], name="Close", line=dict(width=2, color="#2ec4b6"))
    for direction, color, symbol in (("CALL", "#2ec4b6", "triangle-up"), ("PUT", "#ff6b6b", "triangle-down")):
        pts = [t for t in res["top"] if t["direction"] == direction and t["idx"] is not None]
        fig.add_scatter(x=[x[t["idx"]] for t in pts], y=[S["close"][t["idx"]] for t in pts], mode="markers",
                        name=direction, marker=dict(size=12, color=color, symbol=symbol))
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h"))
    left.plotly_chart(fig)

    icon = {"CALL": "🟢 CALL ▲", "PUT": "🔴 PUT ▼", "WAIT": "⚪ WAIT"}[live["signal"]]
    right.subheader(icon)
    right.write(f"**{title}** @ {live['price']:.{d}f} ({hhmm(live['t'])} UTC)  \nConfluence **{live['score']} / 5**")
    for v in live["votes"]:
        right.write(f"{'🟢' if v['vote'] > 0 else '🔴' if v['vote'] < 0 else '⚪'} {v['label']}")

    st.subheader("Top 10 signals, last 24 hours")
    if res["top"]:
        st.dataframe([{"Time (UTC)": hhmm(t["t"]), "Direction": t["direction"], "Strength": f"{t['strength']}/5",
                       "Entry": round(t["entry"], d), "Exit": round(t["exit"], d), "Result": t["result"]}
                      for t in res["top"]], hide_index=True)
    else:
        st.info("Is strictness par koi signal nahi mila. Strictness kam karein.")

    if auto:
        st.subheader("Live alerts")
        alerts = shared()["alerts"]
        st.write("\n\n".join(alerts) if alerts else "Abhi koi naya signal nahi.")
        st.caption("Alerts tab khula hone par hi aate hain. Tab band hone par bhi chahiye to scanner.py PC/VPS par chalayein.")

if auto:
    st.fragment(run_every=30)(dashboard)()
else:
    dashboard()
