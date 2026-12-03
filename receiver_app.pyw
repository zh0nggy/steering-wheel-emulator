"""Tilt Wheel receiver -- WINDOWS. Double-click to open (no terminal needed).

Same job as pad_receiver.py, in a window: receives UDP control frames and
drives a virtual Xbox pad via ViGEmBus. It also broadcasts a discovery beacon
so the Mac app finds this PC without anyone typing an IP address.

Works with any game that accepts an Xbox controller. Which Mac key presses
which pad button is set on the Mac (the controller picture in the sender app);
this side just mirrors it. Tuning is saved to receiver_settings.json next to
this file.

Needs ViGEmBus + `pip install vgamepad` for the real pad. Without them, tick
"Dry run" to test the network path only.

The .pyw extension makes Windows open it with pythonw (no console window).
Rename to .py if you want to see tracebacks while debugging.
"""

import json
import os
import select
import socket
import threading
import time
import tkinter as tk
from tkinter import messagebox

import app_common
import android_tuning
import mock_sender
import pad_mapping
import phone_layout
import protocol
from rumble import RumbleRelay
from pad_receiver import Failsafe, shape

try:
    import vgamepad as vg
except ImportError:
    vg = None

SETTINGS_FILE = os.path.join(app_common.app_dir(),
                             "receiver_settings.json")

# Tuning is kept per sending device: a phone held like a wheel and a tilted
# laptop want different deadzone / curve / smoothing. The switch at the top of
# the window picks which set is live; each is saved on its own.
DEVICES = (("mac", "Mac"), ("android", "Android"))
TUNING_DEFAULTS = dict(android_tuning.DEFAULTS)
# The phone sends raw rotation (+-PHONE_FULL_SCALE deg = +-1) and this window's
# Range sets full lock. The Mac applies its own Range slider before sending,
# so Range here is Android only (hidden on Mac) and nothing stacks.
PHONE_FULL_SCALE = 90.0
HINTS = {
    "mac": "Choose which Mac key presses which button in the Mac app's controller picture.",
    "android": "Open the Tilt Wheel app on the phone, tap this PC and Start sending.",
}


def resolve_button(name):
    """protocol button name -> vgamepad button value (or a placeholder in dry run)."""
    attr = pad_mapping.XUSB[name]
    return attr if vg is None else getattr(vg.XUSB_BUTTON, attr)


class ReceiverEngine:
    """The pad_receiver.py main loop, run in a background thread.

    The GUI never touches the socket or pad. It pushes settings in via
    `settings` and reads `status` back on a timer, so Tk stays on its own
    thread.
    """

    ECHO_INTERVAL = 0.05  # 20 Hz echo probe for Mac RTT display

    def __init__(self, port, pad, settings):
        self.port = port
        # The virtual pad belongs to the app, not the engine: Stop / Start must
        # not unplug it, or games that are already running lose the controller
        # (they only look for controllers at startup). None = dry run.
        self.pad = pad
        self.settings = settings  # dict, replaced wholesale by the GUI
        self.status = {"steer": 0.0, "throttle": 0.0, "brake": 0.0,
                       "frames": 0, "dropped": 0, "presses": 0, "held": (),
                       "linked": False, "sender": None}
        self.error = None
        self.rumble_error = None
        self.rumble_test_until = 0.0
        self.sweep_started = None  # GUI selects a local test override, never a second UDP sender.
        self.ping = app_common.RollingStats(1.0)  # round-trip ms to the Mac
        self._sender_addr = None
        self.phone_layout_snapshot = None
        self.phone_tuning_request = None
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)

    def _run(self):
        pad = self.pad
        sock = beacon = None
        rumble = None
        try:
            sock = app_common.low_latency_socket()
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("0.0.0.0", self.port))
            sock.setblocking(False)
            beacon = app_common.BeaconSender(self.port)
            rumble = RumbleRelay(pad)
            self.rumble_error = rumble.error
            self._loop(pad, sock, beacon, rumble)
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"
        finally:
            if rumble is not None:
                rumble.close()
            if pad is not None:
                pad.reset()   # centred and released, but still plugged in
                pad.update()
            if sock is not None:
                sock.close()
            if beacon is not None:
                beacon.close()

    @staticmethod
    def _wait(sock, delay):
        if isinstance(sock, socket.socket):
            if delay > 0.0:
                try:
                    select.select([sock], [], [], delay)
                except OSError:
                    pass
        else:
            time.sleep(max(0.0, delay))

    def _loop(self, pad, sock, beacon, rumble):
        buttons = pad_mapping.ButtonState(resolve_button)
        failsafe = Failsafe(self.settings["timeout"])

        steer = throttle = brake = 0.0
        mask = 0
        received = dropped = 0
        last_seq = None
        last_pad_state = None
        feedback_frame = None
        next_echo = next_ping = next_layout = next_tuning = 0.0
        cached_layout = cached_layout_bytes = None
        cached_proposal = cached_proposal_bytes = None
        cached_tuning = cached_tuning_bytes = None
        next_sweep = 0.0
        previous_sweep = None
        st = self.status

        while not self._stop.is_set():
            cfg = self.settings
            layout = cfg.get("layout")
            now = time.monotonic()
            sweep_started = self.sweep_started
            beacon.tick()

            # Keep the latest sequence from the active sender, even if UDP
            # delivers an older frame later or in a different drain cycle.
            newest = None
            sender = self._sender_addr
            newest_seq = last_seq
            while True:
                try:
                    data, addr = sock.recvfrom(app_common.LAYOUT_PACKET_LIMIT + 1)
                except (BlockingIOError, ConnectionResetError):
                    break
                except OSError as exc:
                    if getattr(exc, "winerror", None) == 10040:  # oversized UDP datagram
                        continue
                    raise
                tuning_request = android_tuning.unpack_request(data)
                if tuning_request is not None:
                    if layout is not None and addr == self._sender_addr == sender:
                        previous = self.phone_tuning_request
                        if (previous is None or tuning_request.session != previous.session or
                                tuning_request.revision > previous.revision):
                            self.phone_tuning_request = tuning_request
                    continue
                if data.startswith(app_common.PHONE_LAYOUT_MAGIC):
                    if layout is not None and addr == self._sender_addr == sender:
                        snapshot = app_common.unpack_phone_layout(data, phone_layout.TARGET_NAMES)
                        previous = self.phone_layout_snapshot
                        if snapshot is not None and (previous is None or
                                (snapshot[0] == previous[0] and snapshot[1] > previous[1])):
                            self.phone_layout_snapshot = snapshot
                    continue
                sent_at = app_common.unpack_pong(data)
                if sent_at is not None:
                    if 0.0 <= now - sent_at < 2.0:
                        self.ping.add((time.monotonic() - sent_at) * 1000.0)
                    continue
                frame = protocol.unpack(data)
                if frame is not None:
                    seq = frame["seq"]
                    if addr != sender:
                        last_seq = None  # each sender socket has its own sequence
                    elif newest_seq is not None:
                        advance = (seq - newest_seq) & 0xFFFFFFFF
                        if not 0 < advance < 0x80000000:
                            continue  # duplicate or older frame, even across wraparound
                    newest, sender, newest_seq = frame, addr, seq
            if newest is not None:
                if sender != self._sender_addr:
                    self.phone_layout_snapshot = None
                    self.phone_tuning_request = None
                    next_echo = 0.0
                self._sender_addr = sender
                # Echo the newest valid timestamp for Mac's ping display (~20 Hz).
                # Android doesn't display ping, so skipping echoes saves WiFi airtime.
                if layout is None and now >= next_echo:
                    next_echo = now + self.ECHO_INTERVAL
                    try:
                        sock.sendto(app_common.pack_echo(newest["timestamp"]), sender)
                    except OSError:
                        pass
                received += 1
                feedback_frame = newest
                if last_seq is not None:
                    dropped += ((newest_seq - last_seq) & 0xFFFFFFFF) - 1
                last_seq = newest_seq
                failsafe.note_packet(now)
                st["sender"] = sender[0]

            stale = failsafe.is_stale(now)
            tuning_reply = cfg.get("tuning_reply")
            request = self.phone_tuning_request
            tuning_active = (tuning_reply is not None and request is not None
                             and tuning_reply.session == request.session and layout is not None)

            # Our own ping to the Mac, ~10 per second, so this window can show
            # a ping too. Only while linked: there's nobody to ping otherwise.
            if self._sender_addr is not None and not stale and now >= next_ping:
                next_ping = now + 0.1
                try:
                    sock.sendto(app_common.pack_ping(time.monotonic()), self._sender_addr)
                except OSError:
                    pass

            # Current phones publish their own layout; send Windows edits only
            # against the matching revision. Older phones still get TWLAYO.
            if layout is not None and self._sender_addr is not None and not stale and now >= next_layout:
                next_layout = now + 0.5
                snapshot = self.phone_layout_snapshot
                proposal = cfg.get("layout_proposal")
                reply = None
                if snapshot is None:
                    if layout is not cached_layout:
                        if layout != cached_layout:
                            cached_layout_bytes = app_common.pack_layout(layout)
                        cached_layout = layout
                    reply = cached_layout_bytes
                elif proposal is not None and proposal[:2] == snapshot[:2]:
                    if proposal is not cached_proposal:
                        if proposal != cached_proposal:
                            cached_proposal_bytes = app_common.pack_windows_layout(proposal)
                        cached_proposal = proposal
                    reply = cached_proposal_bytes
                try:
                    # A legacy receiver's buffer fits driving frames only.
                    # Advertise support before a new phone sends a snapshot.
                    if snapshot is None:
                        sock.sendto(app_common.LAYOUT_CAPABILITY, self._sender_addr)
                    if reply is not None:
                        sock.sendto(reply, self._sender_addr)
                except OSError:
                    pass

            if tuning_active and self._sender_addr is not None and not stale and now >= next_tuning:
                next_tuning = now + 0.1
                if tuning_reply is not cached_tuning:
                    if tuning_reply != cached_tuning:
                        cached_tuning_bytes = android_tuning.pack_reply(tuning_reply)
                    cached_tuning = tuning_reply
                try:
                    sock.sendto(cached_tuning_bytes, self._sender_addr)
                except OSError:
                    pass

            sweep_changed = sweep_started != previous_sweep
            if sweep_changed:
                # Do not carry held controls or smoothing from the previous source.
                steer = throttle = brake = 0.0
                mask = 0
                next_sweep = 0.0
                previous_sweep = sweep_started

            frame = None
            if sweep_started is not None:
                if now >= next_sweep:
                    frame = {"steer": mock_sender.steering_for("sweep", now - sweep_started, 4.0),
                             "right_trigger": 0.0, "left_trigger": 0.0, "buttons": 0}
                    next_sweep = now + 0.01
            elif newest is not None or (sweep_changed and not stale):
                frame = feedback_frame

            if frame is not None:
                target = -frame["steer"] if cfg["invert"] else frame["steer"]
                if cfg["range"] is not None:
                    target = protocol.clamp(target * PHONE_FULL_SCALE / cfg["range"], -1.0, 1.0)
                target = shape(target, cfg["deadzone"], cfg["gamma"])
                if cfg["smooth"] > 0.0:
                    steer += (target - steer) * (1.0 - cfg["smooth"])
                else:
                    steer = target
                throttle = frame["right_trigger"]
                brake = frame["left_trigger"]
                mask = frame["buttons"]

            if stale:
                if sweep_started is None:
                    # Release everything, so a lost link can't leave a button held.
                    steer = throttle = brake = 0.0
                    mask = 0
                last_seq = None  # allow a sender to restart after a disconnect
            buttons_changed = buttons.update(pad, mask)

            if pad is not None:
                pad_state = (steer, throttle, brake)
                if buttons_changed or pad_state != last_pad_state:
                    pad_mapping.apply(pad, steer, throttle, brake)
                    pad.update()
                    last_pad_state = pad_state

            if not stale and layout is not None:
                if sweep_started is not None or not cfg.get("game_rumble", True):
                    self.rumble_test_until = 0.0
                rumble.tick(sock, self._sender_addr, feedback_frame, now,
                            enabled=cfg.get("game_rumble", True) and sweep_started is None,
                            boost=cfg.get("rumble_boost"), test_until=self.rumble_test_until)
            else:
                self.rumble_test_until = 0.0

            st.update(steer=steer, throttle=throttle, brake=brake, frames=received,
                      dropped=dropped, presses=buttons.presses,
                      held=buttons.held_names, linked=not stale or sweep_started is not None)

            deadline = now + 0.02
            if sweep_started is not None and next_sweep < deadline:
                deadline = next_sweep
            if not stale:
                fs_deadline = failsafe.deadline()
                if fs_deadline is not None and fs_deadline + 0.001 < deadline:
                    deadline = fs_deadline + 0.001
                if self._sender_addr is not None:
                    if next_ping < deadline:
                        deadline = next_ping
                    if layout is not None and next_layout < deadline:
                        deadline = next_layout
                    if tuning_active and next_tuning < deadline:
                        deadline = next_tuning
            self._wait(sock, deadline - time.monotonic())


class ReceiverApp:
    def __init__(self, root):
        self.root = root
        self.engine = None
        self.pad = None  # virtual Xbox pad, see _get_pad
        self.phone_layout = phone_layout.PhoneLayoutWindow(root)
        self.phone_tuning = android_tuning.TuningSync()
        self.tuning_reply = None
        self._muted = app_common.muted(root)
        self._last_ui = {}
        root.title("Tilt Wheel - Receiver (Windows)")
        root.resizable(False, False)

        self.range = tk.DoubleVar(value=TUNING_DEFAULTS["range"])
        self.deadzone = tk.DoubleVar(value=TUNING_DEFAULTS["deadzone"])
        self.gamma = tk.DoubleVar(value=TUNING_DEFAULTS["gamma"])
        self.smooth = tk.DoubleVar(value=TUNING_DEFAULTS["smooth"])
        self.invert = tk.BooleanVar(value=TUNING_DEFAULTS["invert"])
        self.game_rumble = tk.BooleanVar(value=TUNING_DEFAULTS["game_rumble"])
        self.rumble_boost = tk.IntVar(value=TUNING_DEFAULTS["rumble_boost"])
        self.device = tk.StringVar(value="mac")
        self.profiles = {key: dict(TUNING_DEFAULTS) for key, _ in DEVICES}
        self.dry_run = tk.BooleanVar(value=vg is None)
        self.port = tk.IntVar(value=protocol.DEFAULT_PORT)
        self.load_settings()
        self._live_device = self.device.get()
        self._apply_profile(self._live_device)

        pad = {"padx": 12, "pady": 6}

        top = tk.Frame(root)
        top.pack(fill="x", **pad)
        tk.Label(top, text=f"This PC: {app_common.local_ip()}",
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        tk.Label(top, text="  port").pack(side="left")
        tk.Entry(top, textvariable=self.port, width=6).pack(side="left")
        # Which device is sending: switches the tuning below.
        switch = tk.Frame(top)
        switch.pack(side="right")
        for key, label in DEVICES:
            tk.Radiobutton(switch, text=label, value=key, variable=self.device,
                           indicatoron=False, width=10, command=self.switch_device).pack(side="left")

        controls = tk.Frame(root)
        controls.pack(fill="x", **pad)
        self.start_btn = tk.Button(controls, text="Start", width=10, command=self.toggle)
        self.start_btn.pack(side="left")
        tk.Checkbutton(controls, text="Dry run (no virtual pad)",
                       variable=self.dry_run).pack(side="left", padx=8)
        self.fake_btn = tk.Button(controls, text="Test: fake sweep", command=self.toggle_fake)
        self.fake_btn.pack(side="right")

        self.status = tk.Label(root, text="Stopped", anchor="w", fg=app_common.muted(self.root))
        self.status.pack(fill="x", **pad)

        meters = tk.Frame(root)
        meters.pack(fill="x", **pad)
        self.bars = {}
        for row, (key, label, color, centered) in enumerate([
            ("steer", "Steering", "#2b7de9", True),
            ("throttle", "Right trigger", "#2fa84f", False),
            ("brake", "Left trigger", "#d64545", False),
        ]):
            tk.Label(meters, text=label, width=12, anchor="w").grid(row=row, column=0, sticky="w")
            bar = app_common.Bar(meters, color=color, centered=centered, width=300)
            bar.grid(row=row, column=1, pady=2)
            self.bars[key] = bar
        ping_row = tk.Frame(root)
        ping_row.pack(fill="x", padx=12, pady=6)
        self.ping_label = tk.Label(ping_row, text="Ping: -- ms", anchor="w", fg=app_common.muted(self.root),
                                   font=("Segoe UI", 11, "bold"))
        self.ping_label.pack(side="left")
        self.debug = app_common.DebugWindow(root, "Tilt Wheel - Receiver debug", self._debug_rows)
        tk.Button(ping_row, text="Debug", command=self.debug.open).pack(side="right")
        self.rumble_test_btn = tk.Button(ping_row, text="Test rumble", command=self.test_rumble)

        self.tuning = tuning = tk.LabelFrame(root, text=self._tuning_title())
        tuning.pack(fill="x", **pad)
        app_common.labeled_scale(tuning, 0, "Range (deg)", self.range, 10, PHONE_FULL_SCALE, 1)
        # Remember the Range row's widgets so it can be hidden on Mac.
        self.range_row = [w for w in tuning.grid_slaves(row=0)]
        app_common.labeled_scale(tuning, 1, "Deadzone", self.deadzone, 0.0, 0.3, 0.01)
        app_common.labeled_scale(tuning, 2, "Gamma", self.gamma, 1.0, 3.0, 0.05)
        app_common.labeled_scale(tuning, 3, "Smoothing", self.smooth, 0.0, 0.9, 0.05)
        app_common.labeled_scale(tuning, 4, "Rumble boost (%)", self.rumble_boost,
                                 protocol.RUMBLE_MIN_BOOST, protocol.RUMBLE_MAX_BOOST, 1)
        toggles = tk.Frame(tuning)
        toggles.grid(row=5, column=0, columnspan=3, sticky="we")
        tk.Checkbutton(toggles, text="Invert steering", variable=self.invert).pack(side="left")
        self.game_rumble_toggle = tk.Checkbutton(toggles, text="Game rumble", variable=self.game_rumble)
        self.rumble_widgets = list(tuning.grid_slaves(row=4))
        self.rumble_boost_scale = next(w for w in self.rumble_widgets if isinstance(w, tk.Scale))
        self._show_android_tuning()

        self.hint = tk.Label(root, anchor="w", justify="left", fg=app_common.muted(root),
                             wraplength=380, text=self._hint_text())
        self.hint.pack(fill="x", **pad)

        if vg is None:
            self.status.config(text="vgamepad not installed: dry run only "
                                    "(pip install vgamepad + ViGEmBus)", fg="#b06000")

        root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()
        # Reopened on Android (the last device used): show the Phone layout
        # window too, same as clicking Android. After the main window is up,
        # so the editor opens beside it rather than behind.
        if self._live_device == "android":
            root.after_idle(self.phone_layout.open)

    def settings(self, layout_proposal=None):
        return {"deadzone": self.deadzone.get(), "gamma": self.gamma.get(),
                "smooth": self.smooth.get(), "invert": self.invert.get(),
                "game_rumble": self.game_rumble.get(), "rumble_boost": self.rumble_boost.get(),
                "timeout": 0.25,
                "range": max(10.0, self.range.get()) if self._live_device == "android" else None,
                # Only the phone draws buttons; the Mac never gets layouts.
                "layout": self.phone_layout.layout if self._live_device == "android" else None,
                "layout_proposal": layout_proposal,
                "tuning_reply": self.tuning_reply if self._live_device == "android" else None}

    def sync_phone_tuning(self):
        if self.engine is None or self._live_device != "android":
            return
        request = self.engine.phone_tuning_request
        if request is None:
            self.tuning_reply = None
            return
        settings = self.settings()
        current = {key: settings[key] for key in TUNING_DEFAULTS}
        self.tuning_reply = self.phone_tuning.sync(request, current)
        if self.tuning_reply is not None and self.tuning_reply.settings != current:
            self.profiles["android"] = self.tuning_reply.settings
            self._apply_profile("android")
            self.save_settings()

    def _debug_rows(self):
        """Rows for the Debug window: (name, value, what it means)."""
        eng = self.engine
        if eng is None:
            return [("status", "stopped", "press Start to receive")]
        st = eng.status
        frames, dropped = st["frames"], st["dropped"]
        total = frames + dropped
        loss = f"{100 * dropped / total:.1f}%" if total else "--"
        rtt = eng.ping.summary()
        return [
            ("linked", "yes" if st["linked"] else "no", "receiving packets or running fake sweep"),
            ("rumble", eng.rumble_error or ("available" if eng.pad is not None else "dry run"),
             "enable Game rumble in Android tuning and vibration in the game"),
            ("from", st["sender"] or "--", "the sending device's address"),
            ("steer", f"{st['steer']:+.3f}", "after deadzone / gamma, sent to the pad"),
            ("held", " ".join(st["held"]) or "-", "pad buttons held right now"),
            ("frames", f"{frames}", f"updates received from the {self._device_label()}"),
            ("dropped", f"{dropped}", "packets lost or skipped as stale"),
            ("loss", loss, "dropped / total. Fine under ~10%"),
            ("ping avg", f"{rtt[0]:.1f} ms" if rtt else "--", f"round trip to the {self._device_label()}"),
            ("ping max", f"{rtt[1]:.1f} ms" if rtt else "--", "worst round trip, last second"),
        ]

    def load_settings(self):
        try:
            with open(SETTINGS_FILE, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return  # first run, or a broken file: keep defaults
        if data.get("device") in self.profiles:
            self.device.set(data["device"])
        if "port" in data:
            try:
                self.port.set(data["port"])
            except tk.TclError:
                pass
        # Files from before the device switch hold one flat set: that's the Mac's.
        saved = data.get("profiles") or {"mac": data}
        for device, profile in self.profiles.items():
            stored = saved.get(device)
            if not isinstance(stored, dict):
                continue
            for key, default in TUNING_DEFAULTS.items():
                value = stored.get(key)
                if isinstance(value, (int, float)) and not isinstance(default, bool):
                    profile[key] = float(value)
                elif isinstance(value, bool) and isinstance(default, bool):
                    profile[key] = value

    def save_settings(self):
        try:
            self._store_profile(self._live_device)
            data = {"device": self._live_device, "port": int(self.port.get()),
                    "profiles": self.profiles}
            with open(SETTINGS_FILE, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2)
        except (OSError, ValueError, tk.TclError):
            pass  # saving is a convenience; never block closing the app

    def _store_profile(self, device):
        """Copy the sliders into `device`'s saved set."""
        try:
            self.profiles[device] = {"range": self.range.get(),
                                     "deadzone": self.deadzone.get(), "gamma": self.gamma.get(),
                                     "smooth": self.smooth.get(), "invert": self.invert.get(),
                                     "game_rumble": self.game_rumble.get(),
                                     "rumble_boost": self.rumble_boost.get()}
        except tk.TclError:
            pass

    def _apply_profile(self, device):
        """Move the sliders to `device`'s saved set."""
        profile = self.profiles[device]
        self.range.set(profile["range"])
        self.deadzone.set(profile["deadzone"])
        self.gamma.set(profile["gamma"])
        self.smooth.set(profile["smooth"])
        self.invert.set(profile["invert"])
        self.game_rumble.set(profile["game_rumble"])
        self.rumble_boost.set(int(protocol.clamp(profile["rumble_boost"],
                                               protocol.RUMBLE_MIN_BOOST, protocol.RUMBLE_MAX_BOOST)))

    def _show_android_tuning(self):
        """Range and phone rumble belong to the Android tuning profile."""
        for widget in [*self.range_row, *self.rumble_widgets]:
            if self._live_device == "android":
                widget.grid()
            else:
                widget.grid_remove()
        if self._live_device == "android":
            self.rumble_test_btn.pack(side="right", padx=(0, 6))
            self.game_rumble_toggle.pack(side="left", padx=(12, 0))
        else:
            self.rumble_test_btn.pack_forget()
            self.game_rumble_toggle.pack_forget()

    def _device_label(self):
        return dict(DEVICES)[self._live_device]

    def _tuning_title(self):
        return f"Tuning for {self._device_label()} (applies live)"

    def _hint_text(self):
        return ("Works with any game that supports an Xbox controller. Start this "
                "before launching the game (most only look for controllers at "
                f"startup). {HINTS[self._live_device]} Check the pad in Win+R > joy.cpl.")

    def switch_device(self):
        """Device switch moved: keep the old device's tuning, load the new one's.
        The engine picks the new values up on the next refresh."""
        new = self.device.get()
        if new == self._live_device:
            return
        self._store_profile(self._live_device)
        self._live_device = new
        self._apply_profile(new)
        self.tuning.config(text=self._tuning_title())
        self._show_android_tuning()
        self.hint.config(text=self._hint_text())
        self.save_settings()
        # Android: open the editor for where the phone's on-screen controls go.
        if new == "android":
            self.phone_layout.open()
        else:
            self.phone_layout.close()

    def test_rumble(self):
        """Preview on the connected phone, through the receiver thread's socket."""
        if (self._live_device == "android" and self.game_rumble.get()
                and self.engine is not None and self.engine.status["linked"] and not self.sweeping):
            self.engine.rumble_test_until = time.monotonic() + 1.0

    def toggle(self):
        if self.engine is not None:
            self.stop_engine()
            return
        if vg is None and not self.dry_run.get():
            messagebox.showerror("Tilt Wheel", "vgamepad isn't installed, so only dry run "
                                 "works.\n\nInstall ViGEmBus, then: pip install vgamepad")
            self.dry_run.set(True)
            return
        try:
            port = int(self.port.get())
        except (tk.TclError, ValueError):
            messagebox.showerror("Tilt Wheel", "Port must be a number.")
            return
        pad = None
        if not self.dry_run.get():
            try:
                pad = self._get_pad()
            except Exception as exc:
                hint = ("\n\nViGEmBus doesn't look installed. Reboot after installing it."
                        if "VIGEM" in str(exc).upper() or "bus" in str(exc).lower() else "")
                messagebox.showerror("Tilt Wheel", f"{type(exc).__name__}: {exc}{hint}")
                return
        self.engine = ReceiverEngine(port, pad, self.settings())
        self.engine.start()
        self.start_btn.config(text="Stop")

    def _get_pad(self):
        """The one virtual Xbox pad, created on first Start and kept until the
        window closes, so the game sees the same controller across Stop/Start."""
        if self.pad is None:
            self.pad = vg.VX360Gamepad()
        return self.pad

    def _unplug_pad(self):
        """Remove the virtual pad from Windows now. vgamepad only does this in
        __del__, which can run late (or never, if anything still holds the
        object), leaving a dead controller showing in games and joy.cpl."""
        pad, self.pad = self.pad, None
        if pad is None:
            return
        try:
            from vgamepad.win import vigem_client as vcli
            vcli.vigem_target_remove(pad._busp, pad._devicep)
        except Exception:
            return  # fall back to vgamepad's __del__ / process exit
        # Removed already: when vgamepad's __del__ runs later it calls remove
        # again (a harmless no-op on a removed target) and frees the memory.

    def stop_engine(self):
        self.engine.stop()
        self.engine = None
        self._last_ui.pop("engine_settings", None)
        self.fake_btn.config(text="Test: fake sweep")
        self.start_btn.config(text="Start")
        ping = ("Ping: -- ms", self._muted)
        self.ping_label.config(text=ping[0], fg=ping[1])
        self._last_ui["ping"] = ping
        for bar in self.bars.values():
            bar.set(0.0)

    @property
    def sweeping(self):
        return self.engine is not None and self.engine.sweep_started is not None

    def toggle_fake(self):
        if self.sweeping:
            self.engine.sweep_started = None
            self.fake_btn.config(text="Test: fake sweep")
            return
        if self.engine is None:
            self.toggle()
            if self.engine is None:
                return
        self.engine.sweep_started = time.monotonic()
        self.fake_btn.config(text="Stop fake sweep")

    def refresh(self):
        eng = self.engine
        self.sync_phone_tuning()
        rumble_enabled = self.game_rumble.get()
        boost_state = "normal" if rumble_enabled else "disabled"
        if self._last_ui.get("boost_state") != boost_state:
            self.rumble_boost_scale.config(state=boost_state)
            self._last_ui["boost_state"] = boost_state
        can_test = (rumble_enabled and self._live_device == "android" and eng is not None
                    and eng.status["linked"] and not self.sweeping)
        test_state = "normal" if can_test else "disabled"
        if self._last_ui.get("test_state") != test_state:
            self.rumble_test_btn.config(state=test_state)
            self._last_ui["test_state"] = test_state
        proposal = self.phone_layout.sync(
            eng.phone_layout_snapshot if eng is not None and self._live_device == "android" else None
        )
        if eng is not None:
            if eng.error:
                error = eng.error
                self.stop_engine()
                hint = ""
                if "10048" in error or "in use" in error.lower():
                    hint = "\n\nAnother receiver (or pad_receiver.py) is already using this port."
                elif "VIGEM" in error.upper() or "bus" in error.lower():
                    hint = "\n\nViGEmBus doesn't look installed. Reboot after installing it."
                messagebox.showerror("Tilt Wheel", error + hint)
            else:
                new_settings = self.settings(proposal)
                if new_settings != self._last_ui.get("engine_settings"):
                    eng.settings = new_settings
                    self._last_ui["engine_settings"] = new_settings
                st = eng.status
                for key, bar in self.bars.items():
                    bar.set(st[key])
                if st["linked"]:
                    source = "fake sweep" if self.sweeping else st["sender"]
                    status = (f"Receiving from {source}", "#1d7a35")
                else:
                    status = (f"Waiting for the {self._device_label()}... (controls centred)", "#b06000")
                if self._last_ui.get("status") != status:
                    self.status.config(text=status[0], fg=status[1])
                    self._last_ui["status"] = status
                ping = app_common.ping_display(eng.ping)
                if self._last_ui.get("ping") != ping:
                    self.ping_label.config(text=ping[0], fg=ping[1])
                    self._last_ui["ping"] = ping
        elif vg is not None:
            status = ("Stopped", self._muted)
            if self._last_ui.get("status") != status:
                self.status.config(text=status[0], fg=status[1])
                self._last_ui["status"] = status
        self._timer = self.root.after(50, self.refresh)

    def close(self):
        if self.engine is not None:
            self.stop_engine()
        self._unplug_pad()
        self.save_settings()
        self.root.after_cancel(self._timer)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    ReceiverApp(root)
    root.mainloop()
