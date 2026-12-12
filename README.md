# Binary Signal Desk

Streamlit dashboard jo 5-minute candles par RSI, MACD, Bollinger, Stochastic aur EMA ka **confluence scan** karta hai, pichle 24 ghante ke top 10 CALL/PUT signals backtest ke saath dikhata hai, aur Auto mode me watchlist ke naye signals par alert (aur Telegram message) deta hai.

> **Zaroori:** Yeh analysis tool hai, profit ki guarantee nahi. 90% win rate koi tool sustain nahi kar sakta; 85% payout par break-even ~54% win rate par hota hai. Yeh Pocket Option/Quotex se connect ya auto-trade nahi karta (unki official API nahi, unofficial bots un ke terms ke khilaf hain). OTC pairs ka public data nahi hota. Signal dekh kar aap khud trade lete hain. Pehle demo account par parkhein.

## Files
| File | Kaam |
|---|---|
| `app.py` | Streamlit dashboard |
| `core.py` | RSI, MACD, Bollinger, Stochastic, EMA + voting |
| `backtest.py` | 24h scan, backtest, top 10 |
| `marketdata.py` | Binance (crypto), Twelve Data (forex), demo, pasted prices |
| `notify.py` | Telegram |
| `scanner.py` | Optional 24/7 worker (PC/VPS/Termux) |
| `test_core.py`, `test_data.py` | tests |
| `requirements.txt` | streamlit, plotly |

## Phone se GitHub par daalna
1. GitHub app/website me **New repository** banayein (naam `binary-signal-desk`, Public).
2. Repo me **Add file → Upload files** dabayein, saari files (upar wali) select karke upload karein, phir **Commit changes**.

## App chalana (free, link milta hai)
1. share.streamlit.io par GitHub se sign in karein.
2. **Create app** → apna repo chunein, Branch `main`, Main file path `app.py` → **Deploy**.
3. Forex ya Telegram chahiye to app ki **Settings → Secrets** me yeh daalein (sirf jo chahiye):
```toml
TWELVE_API_KEY = "aap-ki-key"
TELEGRAM_BOT_TOKEN = "bot-token"
TELEGRAM_CHAT_ID = "chat-id"
```
Crypto pairs (BTC, ETH...) ko kisi key ki zaroorat nahi. Forex ki free key twelvedata.com se milti hai.

Free Streamlit app kuch der koi na khole to so jati hai; link dobara kholne par jaag jati hai.

## Auto mode
Sidebar me **Auto refresh** ON karein: har 30 second me data check hota hai, sirf band (closed) candles use hoti hain. Watchlist me naya signal aaye to screen par alert aata hai aur Telegram message jata hai. **Yeh tab hi chalta hai jab page kisi browser me khula ho.**
Tab band hone par bhi alerts chahiye to `scanner.py` kisi PC/VPS/Termux par chalayein:
```bash
export WATCHLIST="BTC/USDT,ETH/USDT" TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=...
python scanner.py
```

## Telegram setup
1. Telegram me `@BotFather` se `/newbot` karke token lein.
2. Bot ko koi message bhejein, phir `https://api.telegram.org/bot<TOKEN>/getUpdates` kholein aur `chat` ke andar `id` dekhein.

## Computer par chalana
```bash
pip install -r requirements.txt
streamlit run app.py
python -m unittest -v      # tests
```
