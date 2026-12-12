# Print settings

Printer: Bambu Lab A1, 0.4 mm nozzle, PLA. Profile: Bambu Studio "0.20mm Standard @BBL A1", with the changes below.

| Setting | Box | Lid | Wheel | Coupon |
|---|---|---|---|---|
| File | `stl/box.stl` | `stl/lid.stl` | `stl/wheel.stl` | `stl/coupon.stl` |
| Orientation | Front face (button pockets) on the bed | Flat face on the bed, hook pointing up | Back face on the bed | As exported |
| Layer height | 0.20 mm | 0.20 mm | 0.20 mm | 0.20 mm |
| Wall loops | 3 | 3 | 4 | 3 |
| Top / bottom layers | 5 / 4 | 4 / 4 | 5 / 4 | 5 / 4 |
| Infill | 15 % gyroid | 100 % | 20 % gyroid | 15 % gyroid |
| Supports | Off | Off | Off | Off |
| Brim | Off | Off | 5 mm | Off |
| Plate | Textured PEI | Textured PEI | Textured PEI | Textured PEI |

The STLs are already in printing orientation, so don't rotate them.

The wheel is 248 mm across on a 256 mm bed, so it fills almost the whole plate. Make sure the plate is clean. The brim helps the thin rim stay down at the far corners. The extra wall loop makes the rim and spokes stiffer.

The lid is printed at 100 % infill because it's only 2.4 mm thick, and a solid lid flexes evenly. That gives the lock finger a consistent snap.

## Supports

None of the parts need supports. Every overhang in the box and wheel is 45° or shallower. The only flat overhang is the 1.4 mm wall behind each button pocket, which the printer bridges across 12.5 mm. The A1 handles that without help.

## Print the coupon first

`coupon.stl` contains one button end, a section of rail and a short lid with the lock finger. It takes about 20 minutes and checks every fit that matters before you commit to the full box:

1. A switch should press into a pocket by hand and stay put. Its legs should come through the slots.
2. The short lid should slide along the rail section with light finger pressure, without rattling.
3. The finger should click over the end wall and hold.

If something is off, change one value in `cad/tilt_wheel_enclosure.scad`, re-export, and print the coupon again:

| Problem | Variable | Change |
|---|---|---|
| Lid is tight or won't go in | `fit` | +0.05 mm |
| Lid rattles | `fit` | −0.05 mm |
| Switch won't go into its pocket | `btn_fit` | +0.05 mm |
| Switch falls out of its pocket | `btn_fit` | −0.05 mm |
| Lock finger is too stiff to lift | `fing_len` | +3 mm |
| Lock doesn't hold | `hook_h` | +0.2 mm |
| Box is loose in the wheel | `cr_fit` | −0.05 mm |
| Box won't go into the wheel | `cr_fit` | +0.05 mm |
| Box falls out of the wheel | `snap_p` | +0.2 mm |

The script checks its own limits. If a change makes the finger strain too high or a wall too thin, OpenSCAD stops with a message that names the problem.

## Exporting new STLs

In the OpenSCAD GUI, set `part = "box";` near the top of the file, then press F6 and File → Export → STL. Repeat with `"lid"`, `"wheel"` and `"coupon"`.

From the command line:

```
openscad -o box.stl    -D 'part="box"'    tilt_wheel_enclosure.scad
openscad -o lid.stl    -D 'part="lid"'    tilt_wheel_enclosure.scad
openscad -o wheel.stl  -D 'part="wheel"'  tilt_wheel_enclosure.scad
openscad -o coupon.stl -D 'part="coupon"' tilt_wheel_enclosure.scad
```

Export only from `box`, `lid`, `wheel` and `coupon`. `preview`, `assembly` and `fitcheck` contain more than one object and are only for viewing.
