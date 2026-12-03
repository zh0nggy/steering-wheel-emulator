import socket
import unittest
from unittest.mock import Mock, patch

import pad_mapping
import protocol
from test_rumble import load_receiver


class ReceiverLoopOptimizationTests(unittest.TestCase):
    def test_button_state_preresolves_and_diffs_by_bitmask(self):
        resolved = []

        def resolve(name):
            resolved.append(name)
            return f"BTN_{name}"

        pad = Mock()
        state = pad_mapping.ButtonState(resolve)
        self.assertEqual(len(protocol.BUTTONS), len(resolved))
        resolved.clear()

        # No-op when unchanged (including unused bit 15).
        self.assertFalse(state.update(pad, 0))
        self.assertFalse(state.update(pad, 0x8000))
        pad.press_button.assert_not_called()
        pad.release_button.assert_not_called()
        self.assertEqual((), state.held_names)

        # Press Y and A -> sorted held_names, no further resolve() calls.
        mask_ay = protocol.BUTTON_BIT["Y"] | protocol.BUTTON_BIT["A"]
        self.assertTrue(state.update(pad, mask_ay))
        self.assertEqual([], resolved)
        self.assertEqual(2, state.presses)
        self.assertEqual({"A", "Y"}, state.held)
        self.assertEqual(("A", "Y"), state.held_names)
        self.assertEqual(2, pad.press_button.call_count)
        pad.release_button.assert_not_called()

        # Holding the same mask is a no-op.
        held_ref = state.held_names
        self.assertFalse(state.update(pad, mask_ay))
        self.assertIs(held_ref, state.held_names)

        # Release A, press X -> 1 press, 1 release.
        mask_xy = protocol.BUTTON_BIT["Y"] | protocol.BUTTON_BIT["X"]
        self.assertTrue(state.update(pad, mask_xy))
        self.assertEqual(3, state.presses)
        self.assertEqual({"X", "Y"}, state.held)
        self.assertEqual(("X", "Y"), state.held_names)
        pad.press_button.assert_called_with(button="BTN_X")
        pad.release_button.assert_called_with(button="BTN_A")

    def test_failsafe_deadline_and_explicit_clock(self):
        fs = load_receiver().Failsafe(0.25)
        self.assertTrue(fs.is_stale(1.0))
        self.assertIsNone(fs.deadline())

        fs.note_packet(10.0)
        self.assertFalse(fs.is_stale(10.25))
        self.assertAlmostEqual(10.25, fs.deadline())

        self.assertTrue(fs.is_stale(10.26))
        self.assertIsNone(fs.deadline())

    def test_receiver_skips_redundant_pad_updates_when_unchanged(self):
        module = load_receiver()
        settings = dict(module.TUNING_DEFAULTS, range=None, deadzone=0.0, gamma=1.0,
                        smooth=0.0, layout=None, timeout=0.25)
        pad = Mock()
        engine = module.ReceiverEngine(0, pad, settings)
        sock = Mock()
        peer = ("192.168.1.42", 12000)
        now = 10.0
        phase = 0
        packets = []

        def receive(_size):
            if not packets:
                raise BlockingIOError
            return packets.pop(0)

        def advance(_delay):
            nonlocal phase, now
            phase += 1
            if phase == 1:
                now += 0.01  # still idle, no packets
            elif phase == 2:
                now += 0.01
                packets.append((protocol.pack(0.5, 0.25, 0.0, seq=1, buttons=0, timestamp=now), peer))
            elif phase == 3:
                now += 0.01  # identical keepalive frame
                packets.append((protocol.pack(0.5, 0.25, 0.0, seq=2, buttons=0, timestamp=now), peer))
            elif phase == 4:
                now += 0.01  # button-only change
                packets.append((protocol.pack(0.5, 0.25, 0.0, seq=3,
                                              buttons=protocol.BUTTON_BIT["A"], timestamp=now), peer))
            elif phase == 5:
                now += 0.30  # failsafe trips
            elif phase == 6:
                now += 0.01  # remains stale
            else:
                engine._stop.set()

        sock.recvfrom.side_effect = receive
        with patch.object(module.time, "monotonic", side_effect=lambda: now), \
                patch.object(module.time, "sleep", side_effect=advance):
            engine._loop(pad, sock, Mock(), Mock())

        # Expected pad.update() calls:
        # 1) phase 0: initial neutral sync
        #    phase 1: idle -> skipped
        # 2) phase 2: steering/trigger change
        #    phase 3: identical frame -> skipped
        # 3) phase 4: button A pressed
        # 4) phase 5: failsafe centres and releases A
        #    phase 6: still stale -> skipped
        self.assertEqual(4, pad.update.call_count)
        self.assertEqual(0.0, engine.status["steer"])
        self.assertEqual((), engine.status["held"])

    def test_wait_uses_select_for_real_socket_and_sleep_for_mock(self):
        module = load_receiver()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as real_sock:
            with patch.object(module.select, "select") as mock_select, \
                    patch.object(module.time, "sleep") as mock_sleep:
                module.ReceiverEngine._wait(real_sock, 0.015)
                mock_select.assert_called_once_with([real_sock], [], [], 0.015)
                mock_sleep.assert_not_called()

                mock_select.reset_mock()
                module.ReceiverEngine._wait(real_sock, 0.0)
                mock_select.assert_not_called()

        mock_sock = Mock()
        with patch.object(module.select, "select") as mock_select, \
                patch.object(module.time, "sleep") as mock_sleep:
            module.ReceiverEngine._wait(mock_sock, 0.01)
            mock_select.assert_not_called()
            mock_sleep.assert_called_once_with(0.01)


if __name__ == "__main__":
    unittest.main()
