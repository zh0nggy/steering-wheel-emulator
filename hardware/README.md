# Hardware

A handheld version of TiltWheel: an ESP32 and an MPU-6050 in a 3D-printed box that clicks into a 248 mm steering wheel. Hold the rim and turn it. Four thumb buttons sit on the front of the box.

![Wheel](images/wheel.png)

| Folder / file | Contents |
|---|---|
| `cad/tilt_wheel_enclosure.scad` | OpenSCAD source (2021.01 or newer). Every dimension is a named variable at the top. |
| `stl/` | `wheel.stl`, `box.stl`, `lid.stl`, and `coupon.stl` (a 20-minute fit test) |
| `print_settings.md` | Bambu Lab A1 / PLA settings and how to tune the fits |
| `parts_list.md` | Electronics and supplies |
| `wiring/` | Wiring diagram (SVG and PNG) |
| `images/` | Renders of the CAD |
| `photos/` | Photos of the printed prototypes |

## The wheel

The wheel is a separate print: a 248 mm rim, three spokes, and a cradle in the middle that the box clicks into. Put the box in from the front, lid side first, and push until the four snap tabs click over its front edge. The box rests on a lip around the back of the cradle, so button presses push it into solid plastic, not against the tabs.

The box's centre is the wheel's centre. That keeps the MPU-6050 on the axis the wheel turns around, which matters for accurate steering.

To open the lid, take the box out of the wheel first. Push on the lid through the opening in the back of the cradle, and the box pops out the front. The rim is in the way of the lid while the box is seated.

![Wheel, back](images/wheel_back.png)

*Back view. The blue lid shows through the cradle's back opening.*

The box also works without the wheel, held by both ends.

## The box

Outside size is 151 × 70 × 33 mm. Inside is one open bay of 144 × 62 × 26 mm.

![Layout](images/layout.png)

*Back view with the lid off. Blue is the ESP32, orange the MPU-6050, green the battery, yellow the switches. The coloured blocks include the space taken by DuPont connectors and wire bends.*

The design is built around three decisions.

**Buttons and boards have separate space.** Each end of the box has a button block with two switch pockets. The boards sit in the middle bay between the blocks. Wires from the switches run along the walls into the bay, so they don't cross the boards.

**The buttons press into plastic.** Each switch goes into its pocket from outside, through the front face. A press pushes the switch against 1.4 mm of solid plastic behind it, so it can't be pushed into the box. The legs come through two slots in that plastic, and the wires are soldered to the leg tips inside.

**There is room for DuPont connectors.** The ESP32 and MPU-6050 lie pins-up with jumpers pushed straight onto the pins. The bay is 26 mm deep: board stack plus a 14 mm DuPont housing, plus 4 mm for the wire to bend over, plus 1 mm spare.

![Front](images/front.png)

### The lid

The lid slides in from the right-hand end on two rails with a 45° undercut. Its front edge stops against the far wall. A flexible finger near the open end has a hook that clicks behind the end wall when the lid is fully in. To open it, lift the finger tip with a fingernail using the notch in the end wall, then slide the lid out.

![Closed](images/closed.png)

### Checked before release

The CAD was rendered and checked in OpenSCAD 2021.01 before the STLs were exported:

- All four STLs are single, watertight, manifold solids.
- Stand-ins for every component, including the DuPont connectors and switch legs, sit inside the box without touching any wall.
- The lid clears the box along its whole travel. The rails stop it lifting more than 0.6 mm or shifting sideways more than 0.3 mm. Its front edge stops on the far wall, and the hook catches the end wall even with the lid lifted.
- No part needs supports. The only flat overhangs are the 12.5 mm bridges behind the button pockets. The wheel has no overhang steeper than 45°.
- The box seats in the wheel without touching it. The back lip stops it going through, the cradle walls hold it within 0.3 mm sideways, and the snap tabs stop it falling out the front. Flexing the tabs back by 0.9 mm releases it.
- The wheel fits on the A1's 256 mm bed.

These checks were done on the CAD model only. Nothing has been test-printed yet. Print the coupon first (see `print_settings.md`).

## Assembly

1. Print the coupon and confirm the fits (see `print_settings.md`). Then print the box, lid and wheel.
2. Press the four switches into their pockets from the front. Bend each leg tip slightly outward inside the box if a switch feels loose.
3. Solder a GPIO wire to one leg of each switch, and a ground wire to the diagonally opposite leg. Chain the four ground wires together. See `wiring/`.
4. Solder the header pins to the MPU-6050 if they aren't already fitted.
5. Tape the boards and battery to the floor, inside the engraved outlines. The MPU-6050 goes on the cross-hair in the centre outline. That point is the axis the controller rolls around, so placing it anywhere else adds error to the steering.
6. Connect the jumpers following the wiring diagram. Plug the battery in last.
7. Slide the lid in until it clicks.
8. Push the box into the wheel from the front, lid side first, until the snap tabs click.

## Wiring

![Wiring](wiring/wiring_diagram.png)

| From | To | Notes |
|---|---|---|
| MPU-6050 VCC | ESP32 3V3 | |
| MPU-6050 GND | ESP32 GND | |
| MPU-6050 SDA | ESP32 GPIO21 | Default I2C pins |
| MPU-6050 SCL | ESP32 GPIO22 | |
| Button 1 (left, upper) | GPIO32 | Other leg to GND |
| Button 2 (left, lower) | GPIO33 | Other leg to GND |
| Button 3 (right, upper) | GPIO25 | Other leg to GND |
| Button 4 (right, lower) | GPIO26 | Other leg to GND |
| LiPo + (red) | ESP32 VIN | Through the JST pigtail |
| LiPo − (black) | ESP32 GND | |

The buttons need no resistors. Set each pin to `INPUT_PULLUP` in firmware, and a press reads `LOW`. None of these four pins is a boot-strapping pin, so a button held during power-on won't stop the ESP32 from booting.

### Power caveats for this prototype

The battery connects straight to VIN, which feeds the DevKit's 3.3 V regulator. That's fine for bench testing, with four limits:

- **Run time depends on the regulator.** Most DevKit V1 boards use an AMS1117, which needs about 1 V more at its input than it puts out. From a LiPo (4.2 V full, 3.7 V for most of its charge) it supplies only about 3.0–3.2 V. The ESP32 runs on that until Wi-Fi transmit bursts pull it low enough to brown out and reset. Expect reliable running only while the battery is near full. Boards with a low-dropout regulator (ME6211, RT9080, SPX3819) run much longer. If resets get in the way, the next fix is a small 3.3 V buck-boost module between the battery and 3V3.
- **Don't plug in USB while the battery is connected.** On most DevKits, USB 5 V reaches VIN, through a diode on some boards and directly on others. Either way it would push about 5 V into the LiPo. Unplug the battery before connecting USB to flash firmware.
- **Don't wire the battery to 3V3.** A full LiPo is 4.2 V, and the ESP32's maximum is 3.6 V.
- **There is no low-battery cut-off.** Unplug the battery when you're done, and recharge it before it goes flat. A LiPo drained below about 3.0 V can be permanently damaged.

## Changing the design

Measure your parts and edit the variables at the top of the `.scad` file. The layout updates itself. If two features would collide, or a wall gets too thin to print, OpenSCAD stops with a message that names the problem. The `fitcheck` part shows the box with the component stand-ins in place, and `assembly` shows the box seated in the wheel.

## Photos

*Photos of the printed prototypes go in `photos/`.*
