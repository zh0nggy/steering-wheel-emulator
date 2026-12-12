"""Checks the number-crunching in tools/latency_test.py (no network needed)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import latency_test  # noqa: E402


class SummariseTests(unittest.TestCase):
    def test_no_replies_gives_nothing(self):
        self.assertIsNone(latency_test.summarise([], sent=10, received=0))

    def test_numbers_for_a_small_run(self):
        # 10 pings sent, 9 came back.
        times = [5, 6, 6, 7, 7, 7, 8, 9, 40]
        r = latency_test.summarise(times, sent=10, received=len(times))
        self.assertAlmostEqual(10.0, r["lost_percent"])
        self.assertAlmostEqual(sum(times) / len(times), r["average"])
        self.assertEqual(7, r["median"])
        self.assertEqual(40, r["worst"])
        # One slow ping shouldn't hide in the average: worst shows it.
        self.assertGreater(r["worst"], r["p95"] - 1)


if __name__ == "__main__":
    unittest.main()
