# Steering Wheel Emulator

Use an Android phone or a supported Apple Silicon MacBook to steer in Windows racing games over WiFi. TiltWheel sends steering, pedals, and buttons to a Windows receiver, which presents them to the game as a virtual Xbox 360 controller.

```text
Android phone or MacBook  --WiFi-->  Windows receiver  -->  virtual Xbox controller  -->  game
```

For PC games that support Xbox controllers.

Building the physical wheel? See [hardware/](hardware/README.md) for the CAD, STLs, wiring and parts list. It's a prototype and hasn't been test-printed yet.

## Download

**[Download the latest release](https://github.com/zh0nggy/steering-wheel-emulator/releases/latest)** and expand **Assets** if the downloads are hidden.

Download the **Windows receiver** and **one sender** for your phone or Mac:

| Device | Release file | What you need |
|---|---|---|
| Windows gaming PC | `TiltWheel-Receiver-<version>.exe` | Windows 10/11, 64-bit, and the ViGEmBus driver. Python is bundled. |
| Android phone | `TiltWheel-<version>.apk` | Android 8.0 or newer with an accelerometer. Install the APK directly; Android Studio is not required. |
| MacBook | `TiltWheel-Mac-Sender-<version>.zip` | A supported Apple Silicon MacBook with a motion sensor, Python with Tkinter, and `macimu`. |

For example, the first release contains `TiltWheel-Receiver-0.1.0.exe`, `TiltWheel-0.1.0.apk`, and `TiltWheel-Mac-Sender-0.1.0.zip`.

Use packages from the same release on both devices. The automatic **Source code** archives are for development; the files above are the release downloads.

Both devices must be on the same local network. Use one sender at a time: the receiver follows whichever device sent last.

## 1. Set up the Windows receiver

1. Install **ViGEmBus**, the virtual controller driver, from its [official releases page](https://github.com/nefarius/ViGEmBus/releases). Run the x64 installer and reboot if requested.
2. Download `TiltWheel-Receiver-<version>.exe` from the TiltWheel release.
3. Put the EXE in a folder you can write to, such as `Documents\TiltWheel`. The receiver saves its settings and phone layout beside the EXE.
4. Double-click the EXE and choose **Android** or **Mac** next to **This PC**.
5. Press **Start**. If Windows Firewall asks, allow the receiver on **Private networks**.
6. Start the receiver before launching your game.

The Windows release does not require Python, Java, or a separate `vgamepad` installation.

To check the virtual controller, press **Test: fake sweep**, then press Win+R and enter `joy.cpl`. An Xbox 360 controller should appear and its stick should move left and right. The sweep temporarily takes over the controller while a connected phone or Mac stays connected. **Stop fake sweep** returns control to that sender, or centres the controller if no sender is connected. Leave **Dry run (no virtual pad)** unchecked when playing.

## 2. Set up your sender

Choose Android or Mac.

### Android phone

1. On your phone, open the [latest release](https://github.com/zh0nggy/steering-wheel-emulator/releases/latest) and download `TiltWheel-<version>.apk`.
2. Open the APK. If Android asks, allow your browser or file manager to **install unknown apps**, then complete the installation.
3. Connect the phone to the same WiFi network as your PC and open **Tilt Wheel**.
4. On first launch, the **Tuning** screen shows steering and rumble settings. Tap **Next** to choose the buttons you want on the controller diagram, then **Next** again to arrange them. Drag controls to move them or select one and drag its corner to resize it. Tap **Save & continue** to save the layout on your phone. You can leave it empty for tilt steering alone.
5. With the Windows receiver started and **Android** selected, tap your PC in the phone's list. If it does not appear, enter the IP address shown beside **This PC** in the receiver.
6. Tap **Start sending**. Hold the phone in landscape in your neutral driving position and tap **Calibrate centre**.
7. Turn the phone like a steering wheel. The receiver's status should turn green and its steering meter should move.

Tap **Stop**, or use the back button, to return to the PC selection page.

**Edit controls:** tap **Edit controls** from the connection or driving screen. It opens **Tuning** first, with the same Range, Deadzone, Gamma, Smoothing, Rumble boost, Invert steering, and Game rumble controls as Windows. Use **Next** to choose buttons and arrange touch controls; **Back** returns to the preceding screen. Tuning changes save automatically. **Test rumble** previews one second of vibration using the current rumble boost, even offline. While editing during a session, the phone stays connected and sends neutral controls. **Apply & return** saves the layout and resumes driving; **Cancel** leaves the editor and discards layout changes. Hold a control while driving to press it. **LT** and **RT** act as brake and throttle.

On Windows, selecting **Android** opens the Phone layout window. While connected it shows the phone's layout, and you can still add, move, resize, or right-click to remove buttons there. Windows edits sync to the phone. If both devices edit the same layout at once, saving on the phone takes priority. Use matching app versions for editing on both devices.

### MacBook

The Mac release is a ZIP of the sender scripts and launcher. It still needs Python and the sensor library; it is not a standalone macOS app.

1. Install **Python 3** from [python.org](https://www.python.org/downloads/macos/), which includes Tkinter.
2. Open Terminal and install the sensor library and smooth artwork renderer:

   ```bash
   python3 -m pip install macimu Pillow
   ```

3. Download `TiltWheel-Mac-Sender-<version>.zip` from the release and unzip it.
4. In Terminal, type `cd ` (including the space), drag the extracted sender folder into the Terminal window, and press Enter. This selects the correct folder regardless of the release version or where you extracted it.
5. Make the launcher executable:

   ```bash
   chmod +x "Start Sender.command"
   ```

6. Double-click **Start Sender.command** in Finder and enter your Mac password when requested. Reading the motion sensor requires admin rights. The launcher keeps the same Python interpreter and checks that Pillow is available for smooth controller artwork. If it is missing from the elevated Python environment, follow the install command printed in Terminal.

   You can also start it from Terminal in the sender folder:

   ```bash
   sudo python3 sender_app.py
   ```

7. With the Windows receiver started and **Mac** selected, choose your PC in the sender's **Windows PC** list. If it does not appear, enter the IP shown in the receiver.
8. Hold the MacBook by its base in your normal driving position and click **Calibrate centre**.
9. Click **Start sending**, configure your keys below, then launch the game on the PC.

To steer, roll the laptop left and right like tilting a tray. Spinning it flat on a table does not produce the same motion. Motion sensor support depends on the MacBook model.

The Mac sender window uses the same steering acceleration as Android: faster turns add virtual rotation, while slow turns keep their normal response. The boost fades near centre and resets when you calibrate, change Range, or reconnect.

If macOS blocks the launcher, allow it through **System Settings → Privacy & Security → Open Anyway**, where available. Alternatively, from inside the extracted sender folder, remove its download quarantine:

```bash
xattr -dr com.apple.quarantine .
```

## Controls

### Mac keyboard bindings

The Mac sender uses the same controller body as the Windows editor, with raised LT/RT triggers above the bumpers like Android. Click a button on the controller picture, then press the key you want to assign. Bound controls show the assigned keyboard key and have a blue outline. Short labels such as **Ret** (Return), **LShf** (Left Shift), and **RShf** (Right Shift) fit inside the controls. Instructions stay visible in the bottom information area, with a prompt when assigning a key. Held controls light up. Press **Esc** to cancel or **Backspace** to clear the binding. Assigning a key to another button moves it from the previous button.

| Default key | Controller input | Typical use |
|---|---|---|
| Right Shift | Left trigger | Brake |
| Left Shift | Right trigger | Throttle |
| Tab | A | Gear up |
| Return | X | Gear down |

Every controller button can be bound: A/B/X/Y, bumpers, triggers, View, Menu, Xbox, D-pad directions, and stick clicks. Tilt drives the left stick. Trigger keys ramp up smoothly while held.

Keep the sender window in front: it reads keys only while focused. Pressed buttons light up blue. Hold the key assigned to **RT** to accelerate and release it to ease off the throttle.

**Invert** is enabled by default in the Mac sender. Change it if steering goes the wrong way. Saved bindings take priority over defaults; use **Reset to defaults** to restore the table above.

Bindings and sender settings are saved beside the Mac scripts in `sender_settings.json`. Configure the corresponding controls in your game's controller settings.

### Connection loss

If the sender stops or the connection is lost, the receiver centres steering and releases pedals and buttons after about a quarter of a second.

### Android game rumble

The phone can vibrate in response to the game's Xbox controller rumble. Update both the Windows receiver and Android app together, select **Android** on the receiver, and leave **Dry run** unchecked for game feedback. Enable vibration in the game's controller settings and leave **Game rumble** checked in the phone's **Edit controls → Tuning** screen or Windows' **Tuning for Android** panel. **Rumble boost (%)** lifts quieter game feedback; start at the default 150% and adjust for your phone. Both interfaces edit the same Android tuning profile and sync while connected.

To preview vibration on the phone, open **Edit controls → Tuning** and tap **Test rumble** beside **Cancel** and **Next**. It uses the current rumble boost and works without a PC connection. Leaving the screen or unchecking **Game rumble** stops the preview.

To test the Windows connection, start the Windows receiver, tap **Start sending** on the phone, and click **Test rumble** in Windows. It plays one second of steady vibration on the connected phone, then resumes any game feedback. The test also works in **Dry run**, without a game or virtual controller. Unchecking **Game rumble** stops both test and game vibration.

The receiver sends both game motor strengths back over the existing WiFi connection. On phones with amplitude control, the app combines both motor strengths into a continuous vibration level and boosts quieter feedback. Steady rumble stays running through small fluctuations and keepalive packets; significant strength changes update it, and game stop commands cancel it immediately. This approximates Xbox rumble on a single phone actuator; it cannot reproduce two separate motors or frequencies the phone does not expose. Phones without amplitude control use their default vibration strength. Rumble stops when you stop sending, edit controls, or switch away from the app. A separate timeout also cancels it after about a quarter of a second without fresh feedback, even if the sender loop stalls. Games must produce Xbox controller rumble; wheel-only force feedback is not converted.

## Tuning

The receiver saves separate tuning profiles for Mac and Android. Choose the device beside **This PC** to adjust its profile. Android also has these settings in **Edit controls → Tuning**, the first editor screen. Changes from either device sync live while connected. Phone edits made offline are saved and applied to Windows on the next connection. With no pending phone edits, connecting loads the current Windows profile onto the phone. Use matching app versions for tuning on both devices.

| Setting | Where | What it does |
|---|---|---|
| Range | Mac sender / Android Tuning / receiver for Android | Degrees of tilt for full lock; 45° by default. Lower values need less movement. Adjust this first. |
| Steadiness | Mac sender | Lower values smooth more jitter while holding still. |
| Turn response | Mac sender | Higher values respond faster during turns, with less smoothing. |
| Deadzone | Receiver / Android Tuning | Ignores small movements around centre. |
| Gamma | Receiver / Android Tuning | Values above 1 give finer control near centre. |
| Smoothing | Receiver / Android Tuning | Adds smoothing. Leave at 0 unless steering is jittery. |
| Invert | Sender or receiver | Reverses steering direction. |
| Game rumble | Receiver for Android / Android Tuning | Enables phone vibration from game feedback. |
| Rumble boost (%) | Receiver for Android / Android Tuning | Lifts quieter vibration; 100–250%, with 150% as the default. |

The **Ping** display shows average round-trip time, with the maximum in brackets. Under 10 ms is a good target. If latency or packet loss is high, try a less busy WiFi network or connect your sender to the PC's Mobile Hotspot.

Some games add controller smoothing or steering assist. Reducing those settings may improve steering response.

## Updating

1. Download the Windows receiver and your sender from the same new release.
2. Close the running apps.
3. Replace the Windows EXE in its existing folder to keep `receiver_settings.json` and `phone_layout.json`.
4. On Android, install the new APK over the existing app. Release updates must be signed with the same key. A previously installed Android Studio debug build may need to be uninstalled first.
5. On Mac, extract the new ZIP into a new folder. Copy `sender_settings.json` from your previous sender folder if you want to keep your settings, then launch the new sender.

## Measuring latency

`tools/latency_test.py` measures the WiFi round trip between the PC and the phone or Mac. It sends the same PING packets the receiver uses, and the sender bounces each one back as a PONG.

1. Close the receiver. The script needs UDP port 5005.
2. On the PC, run `python tools/latency_test.py`. Add `--seconds 120` for a longer run.
3. On the phone, enter the IP the script prints and tap **Start sending**.

After 60 seconds it prints the average, median, 95th percentile and worst round trip, plus lost pings. One-way delay is about half the round trip.

Results:

| Date | Sender | Network | Median | 95% under | Worst | Lost |
|---|---|---|---|---|---|---|
| _not measured yet_ | | | | | | |

## Troubleshooting

| Problem | What to check |
|---|---|
| No controller in `joy.cpl` | Install ViGEmBus and reboot if requested. Make sure **Dry run** is unchecked. |
| Receiver stays on “Waiting…” | Start sending on the phone or Mac. Check both devices are on the same network and the receiver is allowed through Windows Firewall. |
| PC does not appear in the sender list | Enter the receiver's **This PC** IP manually. Guest, school, and office networks may block communication between devices; try a hotspot. |
| APK will not install | Check the phone runs Android 8.0 or newer, permit installation from your browser/file manager, and use a signed release APK. If replacing a debug build, uninstall that build first. |
| Mac cannot load `macimu` | Install it for the Python used by the launcher. If it is missing when launched with `sudo`, use `sudo python3 -m pip install macimu`. |
| Mac reports a permission/root error | Launch with **Start Sender.command** or `sudo python3 sender_app.py`. |
| macOS blocks the launcher | Follow the Mac setup instructions above for **Open Anyway** or removing the extracted folder's quarantine. |
| Game does not react | Start the receiver before launching the game, turn off **Dry run**, and check the game's controller bindings. |
| Steering goes the wrong way | Toggle **Invert**. |
| Steering drifts off centre | Hold the sender neutral and use **Calibrate centre** again. |
| Settings are not retained on Windows | Keep the EXE in a writable folder and preserve the JSON files beside it. |
| Mac Debug shows many rejected sensor samples | Tilt the laptop in place instead of sliding it sideways. |
| High packet loss or ping | Try a less busy network or the PC's Mobile Hotspot. |
| Connection worked before but fails now | Check whether the PC's IP address changed. |

Written by Dimitar Martin Iliev
