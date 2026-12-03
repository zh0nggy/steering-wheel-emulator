"""Turns a v3 control frame into virtual Xbox 360 pad state on Windows.

Which key does what is decided on the Mac now (the controller picture in the
sender app). The receiver just mirrors it: tilt -> left stick X, the two
trigger values -> the triggers, and every held button bit -> that pad button
held down. Pure data + small functions, so it can be tested without vgamepad.
"""

import protocol

# protocol.BUTTONS name -> vgamepad XUSB_BUTTON attribute.
XUSB = {
    "A": "XUSB_GAMEPAD_A",
    "B": "XUSB_GAMEPAD_B",
    "X": "XUSB_GAMEPAD_X",
    "Y": "XUSB_GAMEPAD_Y",
    "LB": "XUSB_GAMEPAD_LEFT_SHOULDER",
    "RB": "XUSB_GAMEPAD_RIGHT_SHOULDER",
    "VIEW": "XUSB_GAMEPAD_BACK",
    "MENU": "XUSB_GAMEPAD_START",
    "GUIDE": "XUSB_GAMEPAD_GUIDE",
    "LS": "XUSB_GAMEPAD_LEFT_THUMB",
    "RS": "XUSB_GAMEPAD_RIGHT_THUMB",
    "DPAD_UP": "XUSB_GAMEPAD_DPAD_UP",
    "DPAD_DOWN": "XUSB_GAMEPAD_DPAD_DOWN",
    "DPAD_LEFT": "XUSB_GAMEPAD_DPAD_LEFT",
    "DPAD_RIGHT": "XUSB_GAMEPAD_DPAD_RIGHT",
}
assert set(XUSB) == set(protocol.BUTTONS)


_VALID_MASK = sum(protocol.BUTTON_BIT.values())


def held_buttons(mask):
    """Bitmask -> set of button names currently held."""
    return {name for name, bit in protocol.BUTTON_BIT.items() if mask & bit}


class ButtonState:
    """Keeps the pad's buttons in step with the bitmask.

    Only CHANGES are sent to the pad (press on 0->1, release on 1->0), so a
    button held for a second is one press to the game, like a real pad.
    """

    def __init__(self, resolve):
        self.resolve = resolve  # button name -> vgamepad button value
        self._buttons = tuple(
            (protocol.BUTTON_BIT[name], name, resolve(name))
            for name in sorted(protocol.BUTTONS)
        )
        self._mask = 0
        self.held = set()
        self.held_names = ()
        self.presses = 0        # total presses, for the status line

    def update(self, pad, mask):
        """Sync pad buttons to `mask`. Returns True if any button state changed."""
        mask &= _VALID_MASK
        if mask == self._mask:
            return False
        changed = mask ^ self._mask
        pressed = changed & mask
        released = changed & self._mask
        for bit, name, button in self._buttons:
            if pressed & bit:
                self.presses += 1
                self.held.add(name)
                if pad is not None:
                    pad.press_button(button=button)
            elif released & bit:
                self.held.discard(name)
                if pad is not None:
                    pad.release_button(button=button)
        self._mask = mask
        self.held_names = tuple(name for bit, name, _ in self._buttons if mask & bit)
        return True


def apply(pad, steer, right_trigger, left_trigger):
    pad.left_joystick_float(x_value_float=steer, y_value_float=0.0)
    pad.right_trigger_float(value_float=right_trigger)
    pad.left_trigger_float(value_float=left_trigger)
