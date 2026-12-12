import unittest

import marketdata as md
import notify

class Data(unittest.TestCase):
    def test_demo_deterministic_and_spaced(self):
        a, b = md.demo(1, now_ms=1_700_000_000_000), md.demo(1, now_ms=1_700_000_000_000)
        self.assertEqual(a, b)
        self.assertTrue(all(a[i + 1]["t"] - a[i]["t"] == md.STEP for i in range(len(a) - 1)))
    def test_parse_and_from_closes(self):
        self.assertEqual(md.parse_closes("1.1\n1.2, abc 1.3"), [1.1, 1.2, 1.3])
        with self.assertRaises(md.DataError):
            md.from_closes([1.0] * 10)
        self.assertEqual(len(md.from_closes([1.0] * 130)), 130)
    def test_unknown_pair_and_missing_key(self):
        with self.assertRaises(md.DataError):
            md.find_pair("NOPE")
        with self.assertRaises(md.DataError):
            md.twelve("EUR/USD", "")
    def test_telegram_not_configured(self):
        self.assertFalse(notify.telegram("", "", "hi"))

if __name__ == "__main__":
    unittest.main()
