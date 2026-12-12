"""Scan the last 24h for confluence signals and backtest them (expiry measured in 5-minute candles)."""
from core import calc, vote

def scan(rows, expiry=2, strict=4, payout=0.85):
    n = len(rows)
    if n < 60:
        raise ValueError("Kam az kam 60 candles chahiye.")
    c = [r["c"] for r in rows]
    I = calc(c)
    sigs, last = [], -99
    for i in range(max(30, n - 288 - expiry), n - expiry):
        _, score = vote(I, c, i)
        if abs(score) >= strict and i - last >= 3:
            last = i
            d = 1 if score > 0 else -1
            sigs.append({"i": i, "dir": d, "s": abs(score), "t": rows[i]["t"], "entry": c[i],
                         "exit": c[i + expiry], "win": (c[i + expiry] - c[i]) * d > 0})
    best = sorted(sigs, key=lambda s: (-s["s"], -s["i"]))[:10]
    top = sorted(best, key=lambda s: -s["i"])
    wins = sum(1 for s in top if s["win"])
    win_rate = wins / len(top) * 100 if top else None
    be = 100 / (1 + payout)
    votes, score = vote(I, c, n - 1)
    start = max(0, n - 144)
    return {
        "signals_total": len(sigs),
        "top": [{"t": s["t"], "direction": "CALL" if s["dir"] > 0 else "PUT", "strength": s["s"],
                 "entry": s["entry"], "exit": s["exit"], "result": "WIN" if s["win"] else "LOSS",
                 "idx": s["i"] - start if s["i"] >= start else None} for s in top],
        "win_rate": win_rate, "breakeven": be, "edge": None if win_rate is None else win_rate - be,
        "live": {"signal": "WAIT" if abs(score) < strict else ("CALL" if score > 0 else "PUT"),
                 "score": score, "price": c[-1], "t": rows[-1]["t"],
                 "votes": [{"label": a, "vote": b} for a, b in votes]},
        "series": {"t": [r["t"] for r in rows[start:]], "close": c[start:], "bu": I["bu"][start:],
                   "bl": I["bl"][start:], "e9": I["e9"][start:], "e21": I["e21"][start:]},
        "candles": n,
    }
