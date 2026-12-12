"""Tests for the parts of pad_mapping.py not already covered in
test_receiver_loop.py (which tests ButtonState and the failsafe)."""

import unittest
from unittest.mock import Mock

import pad_mapping
import protocol


class HeldButtonsTests(unittest.TestCase):
    def test_no_bits_means_no_buttons(self):
        self.assertEqual(set(), pad_mapping.held_buttons(0))

    def test_each_bit_maps_to_its_own_button(self):
        # Every button in the protocol should come back on its own.
        for name, bit in protocol.BUTTON_BIT.items():
            self.assertEqual({name}, pad_mapping.held_buttons(bit), name)

    def test_several_bits_at_once(self):
        mask = protocol.BUTTON_BIT["A"] | protocol.BUTTON_BIT["LB"] | protocol.BUTTON_BIT["DPAD_UP"]
        self.assertEqual({"A", "LB", "DPAD_UP"}, pad_mapping.held_buttons(mask))

    def test_unused_bit_15_is_ignored(self):
        # The field is 16 bits but only 15 buttons exist.
        self.assertEqual({"B"}, pad_mapping.held_buttons(0x8000 | protocol.BUTTON_BIT["B"]))

    def test_every_button_has_an_xbox_name(self):
        for name in protocol.BUTTONS:
            self.assertTrue(pad_mapping.XUSB[name].startswith("XUSB_GAMEPAD_"), name)


class ApplyTests(unittest.TestCase):
    def test_steer_goes_to_left_stick_x_and_triggers_to_triggers(self):
        pad = Mock()
        pad_mapping.apply(pad, steer=-0.5, right_trigger=0.8, left_trigger=0.1)
        pad.left_joystick_float.assert_called_once_with(x_value_float=-0.5, y_value_float=0.0)
        pad.right_trigger_float.assert_called_once_with(value_float=0.8)
        pad.left_trigger_float.assert_called_once_with(value_float=0.1)

    def test_stick_y_is_always_centred(self):
        # Tilt only steers left/right, so the stick never moves up or down.
        pad = Mock()
        pad_mapping.apply(pad, 1.0, 0.0, 0.0)
        self.assertEqual(0.0, pad.left_joystick_float.call_args.kwargs["y_value_float"])


if __name__ == "__main__":
    unittest.main()
