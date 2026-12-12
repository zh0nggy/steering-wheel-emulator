# Parts list

## Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 DevKit V1 (30-pin or 38-pin) | Board outline in the box is 29 × 56 mm. Both common versions fit. |
| 1 | MPU-6050 breakout (GY-521) | 6-axis accelerometer and gyro, I2C. Comes with loose header pins. |
| 4 | 12 × 12 mm tactile switch, through-hole, 4-leg (12×12×7.3 type) | Caps are optional. The plunger stands out from the front face without them. |
| 1 | 1S LiPo, 3.7 V, 1000 mAh, with JST-PH 2.0 plug | 603450 size (6 × 34 × 50 mm) or anything up to 10 × 36 × 52 mm. |
| 1 | JST-PH 2.0 pigtail (female, to match the battery) | Lets you unplug the battery without cutting wires. |
| ~10 | Female–female DuPont jumper wires, 10 cm | For ESP32 ↔ MPU-6050 and the button signal wires. |
| ~30 cm | Thin hook-up wire (26–28 AWG) | For the button ground chain. |

## Tools and supplies

| Qty | Item | Use |
|---|---|---|
| — | PLA filament, under 450 g | The parts total about 370 cm³ if printed solid, roughly 450 g. With the infill settings in `print_settings.md` they use much less. One 1 kg spool is plenty. |
| — | Double-sided foam tape | Holds the boards and battery to the floor of the box. |
| — | Soldering iron and solder | Wires to the switch legs, and pigtail to VIN/GND. |
| — | Heat-shrink tubing or electrical tape | Insulates the battery joints. |
| — | Flush cutters | Trim the switch legs after soldering. |

## Not included in this prototype

The prototype has no battery charger, power switch or low-voltage cut-off. Power it by plugging the LiPo in, and unplug it to switch off. Charge the battery outside the controller with a separate 1S LiPo charger.

A later version could add a TP4056 USB-C charger board with protection (about 28 × 17 mm) and a small slide switch. The cavity has room for both.
