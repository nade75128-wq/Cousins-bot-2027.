"""RSI, MACD, Bollinger, Stochastic and EMA in plain Python (no dependencies).
Every value at index i uses only closes[0..i], so there is no look-ahead."""

def ema(a, n):
    k = 2 / (n + 1)
    out = [a[0]]
    for x in a[1:]:
        out.append(x * k + out[-1] * (1 - k))
    return out

def calc(c):
    n = len(c)
    e9, e21, e12, e26 = ema(c, 9), ema(c, 21), ema(c, 12), ema(c, 26)
    macd = [e12[i] - e26[i] for i in range(n)]
    sig = ema(macd, 9)
    hist = [macd[i] - sig[i] for i in range(n)]
    rsi, bu, bl, st = [], [], [], []
    ag = al = 0.0
    for i in range(n):
        if i == 0:
            rsi.append(50.0)
        else:
            d = c[i] - c[i - 1]
            g, l = max(d, 0.0), max(-d, 0.0)
            if i <= 14:
                ag += g / 14
                al += l / 14
            else:
                ag = (ag * 13 + g) / 14
                al = (al * 13 + l) / 14
            rsi.append(100.0 if al == 0 else 100 - 100 / (1 + ag / al))
        if i >= 19:
            w = c[i - 19:i + 1]
            mu = sum(w) / 20
            sd = (sum((x - mu) ** 2 for x in w) / 20) ** 0.5
            bu.append(mu + 2 * sd)
            bl.append(mu - 2 * sd)
        else:
            bu.append(None)
            bl.append(None)
        if i >= 13:
            w = c[i - 13:i + 1]
            hi, lo = max(w), min(w)
            st.append(50.0 if hi == lo else (c[i] - lo) / (hi - lo) * 100)
        else:
            st.append(50.0)
    return {"rsi": rsi, "bu": bu, "bl": bl, "st": st, "e9": e9, "e21": e21, "hist": hist}

def vote(I, c, i):
    """Each indicator votes +1 (CALL), -1 (PUT) or 0. Returns ([(label, vote)], score) with score in -5..5."""
    v = []
    r = I["rsi"][i]
    v.append((f"RSI {r:.0f}", 1 if r < 30 else -1 if r > 70 else 0))
    v.append(("Bollinger", 1 if c[i] < I["bl"][i] else -1 if c[i] > I["bu"][i] else 0))
    s = I["st"][i]
    v.append((f"Stochastic {s:.0f}", 1 if s < 20 else -1 if s > 80 else 0))
    v.append(("MACD momentum", 1 if I["hist"][i] > I["hist"][i - 1] else -1))
    v.append(("EMA 9/21 trend", 1 if I["e9"][i] > I["e21"][i] else -1))
    return v, sum(x[1] for x in v)
