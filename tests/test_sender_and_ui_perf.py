import threading
import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import app_common
import protocol
import sender_app


class SenderAndUiPerfTests(unittest.TestCase):
    def test_rolling_stats_uses_deque_trims_and_is_thread_safe(self):
        stats = app_common.RollingStats(1.0)
        self.assertIsNone(stats.summary(10.0))
        self.assertEqual(0, stats.count(10.0))
        stats.add(5.0, 10.0)
        stats.add(15.0, 10.5)
        self.assertEqual(2, stats.count(10.8))
        self.assertEqual((10.0, 15.0), stats.summary(10.8))
        # First sample expires at t=11.1
        self.assertEqual(1, stats.count(11.1))
        self.assertEqual((15.0, 15.0), stats.summary(11.1))
        self.assertIsNone(stats.summary(12.0))

        # Concurrent writer + reader must not raise.
        errors = []

        def writer():
            try:
                for i in range(500):
                    stats.add(float(i), 20.0 + i * 0.005)
            except Exception as exc:
                errors.append(exc)

        def reader():
            try:
                for i in range(500):
                    stats.summary(20.0 + i * 0.005)
                    stats.count(20.0 + i * 0.005)
            except Exception as exc:
                errors.append(exc)

        t1 = threading.Thread(target=writer)
        t2 = threading.Thread(target=reader)
        t1.start()
        t2.start()
        t1.join(5)
        t2.join(5)
        self.assertEqual([], errors)

    def test_bar_skips_redundant_canvas_coords_updates(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        root.withdraw()
        self.addCleanup(root.destroy)

        bar = app_common.Bar(root, centered=True, width=200)
        with patch.object(bar, "coords", wraps=bar.coords) as coords:
            bar.set(0.25)
            bar.set(0.25)
            bar.set(0.25001)  # rounds to same 0.1 px coordinate
            self.assertEqual(1, coords.call_count)
            bar.set(0.5)
            self.assertEqual(2, coords.call_count)

    def test_window_keys_caches_state_and_updates_on_key_and_binding_changes(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        root.withdraw()
        self.addCleanup(root.destroy)

        keys = sender_app.WindowKeys(root)
        keys.bindings = {"RT": "Shift_L", "LT": "Shift_R", "A": "Tab"}
        self.assertEqual((False, False, 0), keys.state())
        self.assertEqual(frozenset(), keys.held_targets())

        def event(sym):
            return Mock(widget=root, keysym=sym)

        keys._press(event("Shift_L"))
        keys._press(event("Tab"))
        st = keys.state()
        self.assertEqual((True, False, protocol.BUTTON_BIT["A"]), st)
        # Repeat press and repeat reads return cached state tuple.
        keys._press(event("Tab"))
        self.assertIs(st, keys.state())
        self.assertEqual(frozenset({"RT", "A"}), keys.held_targets())

        # Rebinding updates cached state immediately even while key is held.
        keys.bindings = {"RT": "Shift_L", "B": "Tab"}
        self.assertEqual((True, False, protocol.BUTTON_BIT["B"]), keys.state())

        keys._release(event("Shift_L"))
        self.assertEqual((False, False, protocol.BUTTON_BIT["B"]), keys.state())

        keys._clear()
        self.assertEqual((False, False, 0), keys.state())


if __name__ == "__main__":
    unittest.main()
