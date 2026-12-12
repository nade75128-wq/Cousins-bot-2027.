import random
import unittest

import backtest
import core
import marketdata as md

def walk(n=400, seed=1):
    r, p, out = random.Random(seed), 100.0, []
    for _ in range(n):
        p += r.uniform(-1, 1)
        out.append(p)
    return out

class Core(unittest.TestCase):
    def test_ema_constant(self):
        self.assertTrue(all(abs(x - 5) < 1e-12 for x in core.ema([5.0] * 50, 9)))
    def test_rsi_bounds_and_uptrend(self):
        self.assertTrue(all(0 <= x <= 100 for x in core.calc(walk())["rsi"]))
        self.assertEqual(core.calc([float(i) for i in range(1, 100)])["rsi"][-1], 100.0)
    def test_vote_range(self):
        c = walk(); I = core.calc(c)
        for i in range(30, len(c)):
            self.assertTrue(-5 <= core.vote(I, c, i)[1] <= 5)
    def test_no_lookahead(self):
        c = walk(); full = core.calc(c)
        for i in (40, 120, 250):
            part = core.calc(c[:i + 1])
            self.assertEqual(core.vote(full, c, i)[1], core.vote(part, c[:i + 1], i)[1])
    def test_scan_shape(self):
        res = backtest.scan(md.demo(0, now_ms=1_700_000_000_000), 2, 3)
        self.assertLessEqual(len(res["top"]), 10)
        if res["top"]:
            w = sum(t["result"] == "WIN" for t in res["top"]) / len(res["top"]) * 100
            self.assertAlmostEqual(res["win_rate"], w)
        self.assertAlmostEqual(res["breakeven"], 100 / 1.85)
        self.assertEqual(len(res["series"]["close"]), 144)
        self.assertEqual(len(res["series"]["t"]), 144)
    def test_scan_too_short(self):
        with self.assertRaises(ValueError):
            backtest.scan(md.demo(0)[:40])

if __name__ == "__main__":
    unittest.main()
