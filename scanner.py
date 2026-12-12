"""Optional 24/7 worker for a PC, VPS or Termux (Streamlit Cloud cannot run background jobs).
Sends a Telegram message for every new signal on the watchlist.
Run:  python scanner.py        (settings come from environment variables, see README)"""
import os
import time

import backtest
import marketdata
import notify

def check(pairs, expiry, strict, key, token, chat, seen):
    for name in pairs:
        try:
            live = backtest.scan(marketdata.get_rows(name, "live", key), expiry, strict)["live"]
        except Exception as e:
            print(f"{name}: {e}")
            continue
        if live["signal"] != "WAIT" and (name, live["t"]) not in seen:
            seen.add((name, live["t"]))
            msg = f"{live['signal']} {name} | strength {abs(live['score'])}/5 | expiry {expiry * 5} min | entry on next candle"
            print(msg)
            notify.telegram(token, chat, msg)

def main():
    pairs = [p.strip() for p in os.getenv("WATCHLIST", "BTC/USDT,ETH/USDT").split(",") if p.strip()]
    expiry = min(3, max(1, int(os.getenv("EXPIRY", "2"))))
    strict = min(5, max(3, int(os.getenv("STRICT", "4"))))
    key, token, chat = os.getenv("TWELVE_API_KEY", ""), os.getenv("TELEGRAM_BOT_TOKEN", ""), os.getenv("TELEGRAM_CHAT_ID", "")
    seen, refreshed = set(), 0
    print("Scanner started:", pairs)
    while True:
        now = int(time.time() * 1000)
        b = now // marketdata.STEP * marketdata.STEP
        if b > refreshed and now - b >= 8000:
            refreshed = b
            check(pairs, expiry, strict, key, token, chat, seen)
        time.sleep(1)

if __name__ == "__main__":
    main()
