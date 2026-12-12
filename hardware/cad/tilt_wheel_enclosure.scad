// =====================================================================
//  Tilt Wheel - handheld ESP32 controller enclosure (rev 9)
//  Box with sliding back lid, plus a steering wheel it clicks into.
//  OpenSCAD 2021.01 or newer.
//
//  Printer: Bambu Lab A1, 0.4 mm nozzle, PLA, 0.2 mm layers.
//  No supports needed for any part.
// =====================================================================
//
//  HOW IT IS HELD
//    Clicked into the wheel, hold the rim at 9 and 3 o'clock with your
//    thumbs on the buttons, and turn it like a steering wheel. The box
//    also works on its own, held by both ends. X runs left-right, Y runs
//    top-bottom, and the box's front face (buttons) is at Z = 0.
//
//  LAYOUT (seen from the back with the lid off)
//
//     +-------------------------------------------------------------+
//     | [btn]                                                 [btn] |
//     |  zone   [ ESP32 ]      [IMU]      [ BATTERY ]          zone |
//     | [btn]   pins up         centre      flat                [btn] |
//     +-------------------------------------------------------------+
//
//    Each end has a button zone with two switch pockets. The boards
//    lie in the middle bay, which is one open space. Outlines engraved
//    in the floor show where each board goes. The MPU-6050 goes at the
//    exact centre, which is the axis you roll the controller around.
//
//  BUTTONS
//    The switches go in from the OUTSIDE, into pockets in the front
//    face. Their legs pass through slots into the box. A press pushes
//    the switch into solid plastic, so it can't be pushed into the box.
//    Solder the wires to the leg tips on the inside.
//
//  LID
//    The lid slides in from the +X end along two 45-degree undercut
//    rails. Its front edge stops against the far wall. A flexible
//    finger near the open end clicks a hook behind the end wall to
//    lock it. To open, lift the finger tip with a fingernail using the
//    notch in the end wall, then slide the lid out.
//
//  WHEEL
//    A separate print: 248 mm rim, three spokes, and a cradle the box
//    clicks into from the front, lid side first. Four snap tabs hold it.
//    The box's centre is the wheel's centre, so the MPU-6050 stays on
//    the axis the wheel turns around. To open the lid, push the box out
//    of the wheel from behind first.
//
//  PARTS (set `part` or pass -D 'part="box"' on the command line)
//    "assembly" - wheel with the box and lid seated
//    "preview"  - box with the lid half open
//    "box"      - print, front face down
//    "lid"      - print, outer face down
//    "wheel"    - print, back face down
//    "coupon"   - 20-minute test print: one button end, a rail
//                 section and a short lid, to check fits before
//                 the full print
//    "fitcheck" - box plus coloured stand-ins for every component
//    "none"     - nothing (used by the check scripts)
// =====================================================================

part = "preview";

$fa = 2;
$fs = 0.4;

// ---------------------------------------------------------------- printer
nozzle  = 0.4;
layer_h = 0.2;

// --------------------------------------------------------- fits (tune me)
fit        = 0.30;  // lid-to-rail clearance per side.  Too tight? raise.
btn_fit    = 0.25;  // switch pocket clearance per side.
mouth_cham = 0.4;   // chamfer on pocket mouths (eats elephant's foot)
base_cham  = 0.6;   // chamfer on the box's bottom outer edge

// ------------------------------------------------- components (measure!)
// ESP32 DevKit (30- or 38-pin). It lies UPSIDE DOWN, pins up, with
// female DuPont jumpers pushed straight onto the pins.
esp_l     = 56;     // along Y (38-pin board is 55, 30-pin is 51.5)
esp_w     = 29;     // along X
esp_stack = 3.2 + 1.6 + 2.5 + 14.0;  // module + PCB + header + DuPont

// MPU-6050 (GY-521), pins up with female DuPonts.
imu_l     = 21;     // along Y
imu_w     = 16;     // along X
imu_stack = 1.6 + 2.5 + 14.0;        // PCB + header + DuPont

// 1000 mAh LiPo pouch. A common size is 603450 (6 x 34 x 50 mm).
bat_l     = 52;     // along Y, body only, leads excluded
bat_w     = 36;     // along X
bat_t     = 10;

wire_bend = 4.0;    // room for jumper wires to bend over above a housing
head_gap  = 1.0;    // extra room between the tallest stack and the lid

// 12 x 12 mm tactile switch (12x12x7.3 type).
sw_body   = 12.0;
sw_body_h = 3.5;    // base to top of body, plunger not included
sw_leg_px = 12.5;   // leg row spacing (legs exit on two opposite sides)
sw_leg_py = 5.0;    // leg spacing within a row
sw_leg_l  = 3.5;    // how far the legs stick out below the body

// ------------------------------------------------------------- box shape
cav_w     = 144;    // inner length, X
cav_h     = 62;     // inner height, Y
floor_t   = 2.0;    // front face
wall_end  = 3.6;    // the two short end walls
wall_side = 4.0;    // the two long walls (they carry the rail grooves)
out_r     = 3.0;    // outer vertical corner radius
cav_r     = 2.0;    // inner corner radius (only exists below the lid)

// -------------------------------------------------------- board layout
esp_x = -33;        // centre of the ESP32 outline
bat_x =  30;        // centre of the battery outline
imu_x =   0;        // IMU at the roll axis - keep this at 0

// ------------------------------------------------------------- buttons
btn_x    = 61;      // button centre, distance from the middle in X
btn_y    = 15;      // button centre, distance from the middle in Y
pocket_d = 3.4;     // pocket depth from the outside face
ceil_t   = 1.4;     // plastic behind the switch (7 layers)
boss_w   = 21;      // button zone block, X (runs into the end wall)
boss_h   = 19;      // button zone block, Y, per button
slot_w   = 1.6;     // leg slot width
slot_ext = 1.0;     // leg slot length beyond the outer legs, each end
leg_relief = 1.0;   // slot cut this far up into the pocket for the leg bend

// ---------------------------------------------------------------- rails
lid_t     = 2.4;    // lid plate thickness
rail_d    = 2.4;    // groove depth into the long walls
lead_cham = 0.8;    // lead-in on the lid's front edge

// --------------------------------------------------- lock finger + hook
fing_w    = 12;     // finger width
fing_len  = 26;     // finger length, from the lid end
fing_slot = 1.0;    // slot width either side of the finger
hook_h    = 1.6;    // how far the hook hangs below the lid
hook_b    = 1.6;    // hook flat length along X
hook_clr  = 0.3;    // hook to end-wall gap when the lid is fully in
notch_x   = 2.0;    // fingernail notch, depth into the end wall (X)
notch_d   = 1.6;    // fingernail notch depth below the lid
notch_w   = 16;     // fingernail notch width (Y)

// -------------------------------------------------------------- markers
scribe_w = 0.8;     // two extrusion lines
scribe_d = 0.4;     // two layers
labels   = true;

// ---------------------------------------------------------------- wheel
// The wheel is a separate print: rim + 3 spokes + a centre frame (the
// "cradle") that the box clicks into from the front. The box is not
// modified. The wheel's centre is the box's centre, so the MPU-6050 stays
// on the axis the wheel turns around.
// The wheel prints BACK FACE DOWN. Wheel Z = 0 is the back plane, and
// +Z points toward you. The box goes in from the front, lid first, and
// rests on a lip around the cradle's back opening. Button presses push
// the box into that lip, so the snap tabs only have to stop it falling
// out the front.
//
// The lid can't slide out while the box is in the wheel, because the rim
// is in the way. To open the box, pop it out of the wheel first.
bed       = 256;    // Bambu A1 bed, X and Y
rim_od    = 248;    // rim outside diameter
rim_w     = 15;     // rim width, inside edge to outside edge
rim_h     = 18;     // rim depth, back to front
rim_cham  = 0.6;    // chamfer on the rim's bed edge (elephant's foot)
rim_round = 6;      // rounding on the rim's front edges, for grip
spoke_w   = 22;     // spoke width
spoke_t   = 10;     // spoke thickness
spoke_ch  = 1.5;    // chamfer on the spokes' front edges
spoke_ang = [0, 180, 270];  // right, left, bottom

cr_fit    = 0.30;   // box-to-cradle clearance per side
cr_wall   = 3.0;    // cradle wall thickness
cr_lip_t  = 2.0;    // back lip thickness (10 layers)
lip_ov    = 3.5;    // how far the lip reaches in behind the box's back rim
lip_gap   = 0.1;    // box back rim to lip, as modelled

// Four snap tabs, two in each long wall. Each has a 45-degree bump on
// both sides, so the box clicks in and pulls out with the same force.
// The bump's lower slope sits parallel to the box's 45-degree front edge
// chamfer, bump_gap in front of it.
tab_x     = 40;     // tab centre, distance from the middle in X
tab_w     = 20;     // tab width
tab_t     = 1.6;    // tab thickness (the wall is thinned here so it flexes)
tab_slot  = 1.0;    // slot either side of each tab
tab_root  = 14;     // tab hinge height above the back plane
snap_p    = 1.2;    // how far the bump stands in from the cradle wall
bump_gap  = 0.3;    // box chamfer to bump slope, measured along Z
corner_gap = 20;    // minimum finger room between the cradle corner and rim

// =====================================================================
//  DERIVED - edit the values above, not these
// =====================================================================
A   = cav_w / 2;                    // inner face of the end walls, X
B   = cav_h / 2;                    // inner face of the long walls, Y
Xo  = A + wall_end;                 // outer end face
Yo  = B + wall_side;                // outer long face

cav_d    = max(esp_stack, imu_stack) + wire_bend + head_gap;
z0       = floor_t + cav_d;         // lid underside / groove floor
rail_str = lid_t + fit;             // straight section of the groove
H        = z0 + rail_str + rail_d;  // overall box height

pocket   = sw_body + 2 * btn_fit;   // 12.5 mm square
boss_top = pocket_d + ceil_t;       // top of the button zone blocks
slot_l   = sw_leg_py + 2 * slot_ext;
leg_poke = sw_leg_l - ceil_t;       // leg length left to solder to

pw2      = B + rail_d - fit;        // lid half width (Y)
lid_x0   = -A;                      // lid front edge sits on the far wall
lid_x1   = Xo;                      // lid back end is flush with the box
hook_xc  = A - hook_clr;            // hook catch face (X)

// Bending strain at the finger root when the hook rides over the end
// wall: eps = 1.5 * t * deflection / a^2. Here a is the distance from
// the root to the hook. Worst case: the lid is pressed down on the
// groove floor, so the finger alone bends the full hook_h.
// PLA starts to yield at about 2.5 percent.
fing_a   = (hook_xc - hook_b / 2) - (Xo - fing_len);
fing_eps = 1.5 * lid_t * hook_h / (fing_a * fing_a);

// Footprints of the parts in the bay, as [x_min, x_max] each.
esp_span = [esp_x - esp_w / 2, esp_x + esp_w / 2];
imu_span = [imu_x - imu_w / 2, imu_x + imu_w / 2];
bat_span = [bat_x - bat_w / 2, bat_x + bat_w / 2];
boss_in  = btn_x - boss_w / 2;      // inner edge of each button zone

// =====================================================================
//  GUARDS - each states the physical failure, then tests for it
// =====================================================================

// Parts must not overlap each other or the button zones, and need room
// for fingers and wires. The 3 mm minimum gap is a working allowance.
assert(esp_span[0] - (-boss_in) >= 2, str(
  "ESP32 outline runs into the left button zone. Move esp_x right or ",
  "shrink boss_w. Gap is ", esp_span[0] + boss_in, " mm."));
assert(imu_span[0] - esp_span[1] >= 3, str(
  "ESP32 and IMU outlines are only ", imu_span[0] - esp_span[1],
  " mm apart. There is no room for the DuPont housings between them."));
assert(bat_span[0] - imu_span[1] >= 3, str(
  "IMU and battery outlines are only ", bat_span[0] - imu_span[1],
  " mm apart."));
assert(boss_in - bat_span[1] >= 2, str(
  "Battery outline runs into the right button zone. Gap is ",
  boss_in - bat_span[1], " mm. Is your battery wider than bat_w?"));
assert(cav_h - max(esp_l, bat_l, imu_l) >= 4, str(
  "Longest board (", max(esp_l, bat_l, imu_l), " mm) leaves under 2 mm ",
  "each end in a ", cav_h, " mm cavity."));
assert(bat_t + wire_bend <= cav_d, "Battery is too thick for the cavity.");

// Rails
assert(wall_side - rail_d >= 3 * nozzle, str(
  "Only ", wall_side - rail_d, " mm of wall is left outside the rail ",
  "groove. With fewer than 3 perimeters the lid can split it."));
assert(rail_d - fit >= 3 * nozzle, str(
  "The lid edge sits only ", rail_d - fit, " mm deep in the groove. ",
  "That's too little to keep it captured when the box flexes."));

// Buttons
assert(ceil_t >= 6 * layer_h, str(
  "Plastic behind the switch is ", ceil_t, " mm. Under 6 layers, a ",
  "hard thumb press can crack the bridge."));
assert(leg_poke >= 1.5, str(
  "Switch legs poke only ", leg_poke, " mm into the box. That's too ",
  "short to solder. Reduce ceil_t or use longer-legged switches."));
assert(pocket_d <= sw_body_h + 0.3, str(
  "Pocket depth ", pocket_d, " is deeper than the switch body (",
  sw_body_h, "), so the plunger may sit below the face."));
assert(boss_w / 2 - (sw_leg_px / 2 + slot_w / 2) >= 2.0, str(
  "Leg slots come within ", boss_w / 2 - (sw_leg_px / 2 + slot_w / 2),
  " mm of the edge of the button block. That wall is too thin."));
assert(boss_h / 2 - (pocket / 2) >= 2.0,
  "Button block wall beside the pocket is under 2 mm.");
assert(2 * btn_y - boss_h >= 6, str(
  "Only ", 2 * btn_y - boss_h, " mm between the upper and lower button ",
  "blocks. Wires from the upper switch can't route down past the lower one."));
assert(B - (btn_y + boss_h / 2) >= 3,
  "Button block is closer than 3 mm to the long wall, with no wire room.");
assert(2 * btn_y - pocket >= 10,
  "Buttons closer than 10 mm edge to edge are hard to press one at a time.");
assert(boss_top - floor_t >= 2 * layer_h,
  "Button block is barely taller than the floor. Check pocket_d/ceil_t.");

// Lock finger
// The lid can lift 2 * fit off the groove floor before the 45-degree
// ramp stops it: fit at the plate face plus fit at the ramp. This was
// measured in the collision check, not assumed. The hook must still
// catch the end wall at full lift.
lid_lift = 2 * fit;
assert(hook_h - lid_lift >= 0.8, str(
  "Once the lid lifts its full ", lid_lift, " mm, the hook catches the ",
  "end wall by only ", hook_h - lid_lift, " mm. It will pop out when ",
  "the controller is shaken. Raise hook_h."));
assert(fing_eps <= 0.015, str(
  "Lock finger strains ", fing_eps * 100, " %. PLA cracks around 2.5 %.",
  " Keep it under 1.5 %: lengthen fing_len or lower hook_h."));
assert(wall_end - notch_x >= 3 * nozzle, str(
  "Fingernail notch leaves ", wall_end - notch_x, " mm of end wall ",
  "for the hook to catch on."));
assert(notch_w > fing_w,
  "Notch is narrower than the finger, so you can't get a nail under it.");
assert(fing_w / 2 + fing_slot < pw2 - rail_d - 2,
  "Finger slots run into the rail edge of the lid.");

// Markers
assert(floor_t - scribe_d >= 6 * layer_h,
  "Engraved outlines cut the front face too thin.");
assert(scribe_d >= layer_h && scribe_w >= 2 * nozzle,
  "Engraving is smaller than one layer or two lines. The slicer drops it.");

// =====================================================================
//  2D HELPERS
// =====================================================================
module rrect(w, l, r) {
  offset(r = r) square([w - 2 * r, l - 2 * r], center = true);
}

module outline2d() { rrect(2 * Xo, 2 * Yo, out_r); }

module frame2d(w, l, t) {
  difference() {
    square([w, l], center = true);
    square([w - 2 * t, l - 2 * t], center = true);
  }
}

// =====================================================================
//  BOX
// =====================================================================

// Outer solid with a 45-degree chamfer around the bed edge.
module shell_solid() {
  hull() {
    linear_extrude(0.01)
      rrect(2 * Xo - 2 * base_cham, 2 * Yo - 2 * base_cham,
            max(0.4, out_r - base_cham));
    translate([0, 0, base_cham])
      linear_extrude(H - base_cham) outline2d();
  }
}

// The open bay, from the front face up to the lid.
module cavity_lower() {
  translate([0, 0, floor_t])
    linear_extrude(cav_d + 0.01) rrect(cav_w, cav_h, cav_r);
}

// Square slot the lid travels in. It also lowers the +X end wall to
// lid level so the lid can slide in over it.
module plate_channel() {
  translate([-A, -B, z0])
    cube([2 * A + wall_end + 1, 2 * B, H - z0 + 1]);
}

// One rail groove in the +Y long wall: full depth for the lid plus its
// clearance, then a 45-degree ramp back to zero. The ramp is what holds
// the lid in, and at 45 degrees it prints without bridging.
module groove_py() {
  e  = 0.01;
  x0 = -A;
  L  = 2 * A + wall_end + 1;
  hull() {
    translate([x0, B, z0]) cube([L, rail_d, rail_str]);
    translate([x0, B, z0 + rail_str + rail_d - e]) cube([L, e, e]);
  }
  translate([x0, B - 0.6, z0]) cube([L, 0.6 + e, rail_str]);
}

module grooves() {
  groove_py();
  mirror([0, 1, 0]) groove_py();
}

// Button zone blocks, each running into its end wall.
module bosses() {
  for (sx = [-1, 1], sy = [-1, 1])
    mirror([sx < 0 ? 1 : 0, 0, 0])
      translate([boss_in, sy * btn_y - boss_h / 2, 0])
        cube([A - boss_in + 0.5, boss_h, boss_top]);
}

// One switch pocket, open to the outside (Z = 0):
//   chamfered mouth -> square pocket -> 1.4 mm wall -> two leg slots.
// The slots run along Y and sit at +/- X, so the wall behind the switch
// prints as clean bridges across Y.
module pocket_cut() {
  e = 0.01;
  translate([0, 0, -1]) linear_extrude(1 + e)
    square(pocket + 2 * mouth_cham, center = true);
  hull() {
    linear_extrude(e) square(pocket + 2 * mouth_cham, center = true);
    translate([0, 0, mouth_cham]) linear_extrude(e)
      square(pocket, center = true);
  }
  translate([0, 0, mouth_cham])
    linear_extrude(pocket_d - mouth_cham) square(pocket, center = true);
  for (sx = [-1, 1])
    translate([sx * sw_leg_px / 2 - slot_w / 2, -slot_l / 2,
               pocket_d - leg_relief])
      cube([slot_w, slot_l, leg_relief + ceil_t + 1]);
}

module pockets() {
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * btn_x, sy * btn_y, 0]) pocket_cut();
}

// Placement outlines engraved into the floor.
module scribes() {
  translate([0, 0, floor_t - scribe_d])
    linear_extrude(scribe_d + 1) {
      translate([esp_x, 0]) frame2d(esp_w, esp_l, scribe_w);
      translate([imu_x, 0]) frame2d(imu_w, imu_l, scribe_w);
      translate([bat_x, 0]) frame2d(bat_w, bat_l, scribe_w);
      // cross-hair marking the roll axis inside the IMU outline
      square([6, scribe_w], center = true);
      square([scribe_w, 6], center = true);
      if (labels) {
        // Not mirrored: seen from the open back (looking down -Z), X runs
        // left to right, so the text reads normally from inside the box.
        for (t = [[esp_x, "ESP32"], [bat_x, "LIPO"]])
          translate([t[0], 0])
            text(t[1], size = 5, font = "Liberation Sans:style=Bold",
                 halign = "center", valign = "center");
      }
    }
}

// Fingernail notch in the outer top edge of the +X end wall.
module nail_notch() {
  translate([Xo - notch_x, -notch_w / 2, z0 - notch_d])
    cube([notch_x + 1, notch_w, notch_d + 1]);
}

module box() {
  difference() {
    union() {
      difference() {
        shell_solid();
        cavity_lower();
        plate_channel();
        grooves();
      }
      bosses();
    }
    pockets();
    scribes();
    nail_notch();
  }
}

// =====================================================================
//  LID - modelled where it sits when fitted (underside at Z = 0)
// =====================================================================

module lid_plate() {
  intersection() {
    translate([lid_x0, -pw2, 0]) cube([lid_x1 - lid_x0, 2 * pw2, lid_t]);
    // round the back-end corners to match the box outline
    translate([0, 0, -1]) linear_extrude(lid_t + 2) outline2d();
  }
}

// Hook under the free end of the lock finger. Seen from the side
// (X right, Z up):
//
//     ____________ lid underside ___________
//          \                  |
//    ramp ->\________________|<- catch face, 0.3 mm short of the wall
//
// The ramp faces -X, the direction the lid travels when it goes in, so
// the end wall lifts the finger as the hook rides over it.
module hook() {
  e = 0.5;  // overlap into the plate
  // rotate([90,0,0]) turns the 2D profile's y axis into world +Z, so the
  // polygon below is drawn in (X, Z). Centered extrude keeps it symmetric
  // in Y, so the sign of the rotation doesn't matter here.
  rotate([90, 0, 0])
    linear_extrude(fing_w - 1, center = true)
      polygon([
        [hook_xc,                   e],
        [hook_xc,                  -hook_h],
        [hook_xc - hook_b,         -hook_h],
        [hook_xc - hook_b - hook_h - e, e]
      ]);
}

module finger_slots() {
  for (s = [-1, 1])
    translate([Xo - fing_len, s * (fing_w / 2 + fing_slot / 2) - fing_slot / 2,
               -hook_h - 1])
      cube([fing_len + 1, fing_slot, lid_t + hook_h + 2]);
}

// 45-degree lead-in on the bottom of the front edge.
module lead_chamfer() {
  w = 2 * pw2 + 2;
  hull() {
    translate([lid_x0 - 0.01, -w / 2, -0.01]) cube([lead_cham + 0.01, w, 0.01]);
    translate([lid_x0 - 0.01, -w / 2, -0.01]) cube([0.01, w, lead_cham + 0.01]);
  }
}

module lid(with_hook = true) {
  difference() {
    union() {
      lid_plate();
      if (with_hook) hook();
    }
    finger_slots();
    lead_chamfer();
  }
}

// Lid in its printing pose: outer face on the bed, hook pointing up.
module lid_print() {
  translate([0, 0, lid_t]) rotate([180, 0, 0]) lid();
}

// =====================================================================
//  COMPONENT STAND-INS (for the fit check and the preview)
// =====================================================================
module env_esp() {
  translate([esp_x - esp_w / 2, -esp_l / 2, floor_t])
    cube([esp_w, esp_l, esp_stack + wire_bend]);
}
module env_imu() {
  translate([imu_x - imu_w / 2, -imu_l / 2, floor_t])
    cube([imu_w, imu_l, imu_stack + wire_bend]);
}
module env_bat() {
  translate([bat_x - bat_w / 2, -bat_l / 2, floor_t])
    cube([bat_w, bat_l, bat_t]);
}
// Switch body seated on the wall behind it, plus its four legs: a short
// sideways run at the base, then straight back into the box. The body
// is shrunk by 0.05 mm on each side so that resting contact on the
// pocket floor doesn't register as a collision in the CGAL check.
module env_switch() {
  c = 0.05;
  translate([-sw_body / 2, -sw_body / 2, pocket_d - sw_body_h])
    cube([sw_body, sw_body, sw_body_h - c]);
  for (sx = [-1, 1], sy = [-1, 1]) {
    // leg exits the side of the body ...
    translate([sx > 0 ? sw_body / 2 - 0.2 : -sw_body / 2 - 0.4,
               sy * sw_leg_py / 2 - 0.35, pocket_d - 0.4])
      cube([0.6, 0.7, 0.4 - c]);
    // ... then runs straight back through the slot
    translate([sx * sw_leg_px / 2 - 0.2, sy * sw_leg_py / 2 - 0.35,
               pocket_d - 0.4])
      cube([0.4, 0.7, sw_leg_l + 0.4]);
  }
}
module env_switches() {
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * btn_x, sy * btn_y, 0]) env_switch();
}
module envelopes() {
  env_esp(); env_imu(); env_bat(); env_switches();
}

// =====================================================================
//  WHEEL - rim, spokes and the cradle the box sits in
//  Modelled in printing pose: back plane on the bed at Z = 0, front up.
//  Seated, the box is upside down relative to its own print pose: its
//  back (lid side) faces the wheel's back lip, and its button face is
//  toward you at the top.
// =====================================================================

cXi  = Xo + cr_fit;                 // cradle inner face, X
cYi  = Yo + cr_fit;                 // cradle inner face, Y
cXo  = cXi + cr_wall;               // cradle outer face, X
cYo  = cYi + cr_wall;               // cradle outer face, Y
cr_r = out_r + cr_fit;              // cradle inner corner radius
bz0  = cr_lip_t + lip_gap;          // box back rim, wheel Z
bz1  = bz0 + H;                     // box button face, wheel Z
cr_h = bz1;                         // cradle walls are flush with the face
rim_ri = rim_od / 2 - rim_w;        // rim inner radius
rim_rc = rim_od / 2 - rim_w / 2;    // rim centre-line radius

// Snap bump geometry, in wheel Z. The box's button face is at bz1, and
// its outer edge there is chamfered at 45 degrees, from full width at
// bz1 - base_cham to inset by base_cham at bz1. The bump is a triangle on
// the tab's inner face. Its lower slope runs parallel to that chamfer,
// bump_gap above it, so the box can lift only bump_gap before it bears
// on the bump. Lifting further pushes the tab back by snap_p - cr_fit.
bump_zl  = bz1 - base_cham + bump_gap - cr_fit; // lower slope meets the wall
bump_z   = bump_zl + snap_p;        // bump peak
tab_top  = bump_z + snap_p;         // upper slope meets the wall here
tab_len  = tab_top - tab_root;
// Strain at the tab root when the box pushes the bump back by snap_p:
// eps = 1.5 * t * d / L^2 for a cantilever with a tip load.
tab_eps  = 1.5 * tab_t * snap_p / (tab_len * tab_len);
// Box corner (plan view) to rim inner edge
corner_r = sqrt(cXo * cXo + cYo * cYo);

module wheel_guards() {
  assert(rim_od + 4 <= bed, str(
    "Rim is ", rim_od, " mm across. The A1 bed is ", bed, " mm, and the ",
    "slicer needs a few mm margin. Lower rim_od."));
  assert(rim_ri - corner_r >= corner_gap, str(
    "Only ", rim_ri - corner_r, " mm between the cradle corner and the ",
    "rim. Fingers wrapped around the rim will hit the box."));
  assert(rim_ri - cXo >= 30, str(
    "Spokes are only ", rim_ri - cXo, " mm long: no room to hold the rim ",
    "next to the box."));
  assert(lip_ov >= 3 * nozzle,
    "Back lip is too narrow to print.");
  assert(lip_ov <= wall_side + cr_fit - 0.5, str(
    "Back lip reaches ", lip_ov, " mm in, past the box's long walls, and ",
    "would press on the lid instead of the box rim."));
  assert(cr_lip_t >= 6 * layer_h,
    "Back lip is under 6 layers. Button presses push the box into it.");
  assert(tab_eps <= 0.02, str(
    "Snap tab strains ", tab_eps * 100, " %. PLA cracks around 2.5 %. ",
    "Lower snap_p, thin tab_t, or lower tab_root."));
  assert(snap_p - cr_fit >= 0.6, str(
    "Snap bump overlaps the box by only ", snap_p - cr_fit, " mm after ",
    "clearance. The box can fall out the front."));
  assert(cr_wall - tab_t >= 2 * nozzle,
    "Tab is as thick as the wall: there is nothing to flex.");
  assert(tab_x + tab_w / 2 + tab_slot <= cXi - cr_r - 1,
    "Snap tab slots run into the cradle's rounded corner.");
  assert(tab_root >= cr_lip_t + 4,
    "Tab hinge is too close to the lip: the tab has no root to bend from.");
  assert(tab_len >= 12, str(
    "Snap tab free length is ", tab_len, " mm. Too short to flex."));
  assert(spoke_w <= 2 * cYo - 2 * (cr_r + cr_wall),
    "Spokes are wider than the flat part of the cradle side.");
  assert(rim_round <= rim_w / 2 && rim_round <= rim_h - rim_cham - 1,
    "Rim rounding is bigger than the rim.");
}

// Rim cross-section in (radius, Z), revolved. Flat chamfered bed edge,
// rounded front edges.
module rim_section() {
  r = rim_round;
  c = rim_cham;
  hull() {
    translate([rim_ri + c, 0]) square([rim_w - 2 * c, 0.01]);
    translate([rim_ri, c]) square([rim_w, 0.01]);
    translate([rim_ri + r, rim_h - r]) circle(r = r);
    translate([rim_ri + rim_w - r, rim_h - r]) circle(r = r);
  }
}

module rim() {
  rotate_extrude($fn = 180) rim_section();
}

// One spoke along +X, from inside the cradle wall to the rim centre line.
// Its front edges are chamfered at 45 degrees, so it prints flat with no
// overhang.
module spoke_px(x_from) {
  L = rim_rc - x_from;
  c = spoke_ch;
  translate([x_from, 0, 0])
    hull() {
      translate([0, -spoke_w / 2, 0]) cube([L, spoke_w, spoke_t - c]);
      translate([0, -spoke_w / 2 + c, 0]) cube([L, spoke_w - 2 * c, spoke_t]);
    }
}

module spokes() {
  for (a = spoke_ang)
    rotate([0, 0, a])
      spoke_px((a % 180 == 0 ? cXo : cYo) - cr_wall / 2);
}

module cradle_solid() {
  linear_extrude(cr_h) rrect(2 * cXo, 2 * cYo, cr_r + cr_wall);
}

// Tab cut for the +Y wall at X = 0: two side slots and a thinning cut
// on the wall's outside face, both from the hinge up.
module tab_cut_py() {
  e = 0.01;
  for (s = [-1, 1])
    translate([s * (tab_w / 2 + tab_slot / 2) - tab_slot / 2,
               cYi - 1, tab_root])
      cube([tab_slot, cr_wall + 2, cr_h]);
  translate([-tab_w / 2 - e, cYi + tab_t, tab_root])
    cube([tab_w + 2 * e, cr_wall, cr_h]);
}

module cradle_cuts() {
  // box pocket
  translate([0, 0, cr_lip_t]) linear_extrude(cr_h)
    rrect(2 * cXi, 2 * cYi, cr_r);
  // back opening, inside the lip. You can see the lid through it, and
  // push the box out of the wheel from behind.
  translate([0, 0, -1]) linear_extrude(cr_lip_t + 2)
    rrect(2 * (cXi - lip_ov), 2 * (cYi - lip_ov), max(0.5, cr_r - lip_ov));
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * tab_x, 0, 0])
      mirror([0, sy < 0 ? 1 : 0, 0]) tab_cut_py();
}

// Snap bump for the +Y wall at X = 0, built in (Y, Z) and extruded along
// X. Lower slope at 45 degrees parallel to the box chamfer, upper slope
// at 45 degrees back to the wall, so it prints without support.
module bump_py() {
  zl = bump_zl;                     // where the lower slope meets the wall
  zh = tab_top;                     // where the upper slope meets the wall
  e  = 0.4;                         // overlap into the tab
  rotate([90, 0, 90])               // 2D (x, y) -> world (Y, Z), extrude X
    linear_extrude(tab_w, center = true)
      // The overlap leg runs straight up the wall (not on a slope), so
      // the sliver hidden inside the tab adds no overhang of its own.
      polygon([
        [cYi + e, zl - e],
        [cYi, zl],
        [cYi - snap_p, bump_z],
        [cYi, zh],
        [cYi + e, zh]
      ]);
}

// The tab stands above the cradle wall to carry the bump.
module tab_ext_py() {
  translate([-tab_w / 2, cYi, cr_h - 0.01])
    cube([tab_w, tab_t, tab_top - cr_h + 0.01]);
}

module tabs() {
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * tab_x, 0, 0])
      mirror([0, sy < 0 ? 1 : 0, 0]) {
        bump_py();
        if (tab_top > cr_h) tab_ext_py();
      }
}

module wheel() {
  wheel_guards();
  difference() {
    union() {
      rim();
      spokes();
      cradle_solid();
    }
    cradle_cuts();
  }
  tabs();
}

// The box seated in the wheel: flipped so its lid faces the back lip.
// box() has its button face at Z = 0 and its back at Z = H. mirror() in
// Z puts the back at -H; translating by bz1 puts the back rim at bz0 and
// the button face at bz1.
module box_in_wheel() {
  translate([0, 0, bz1]) mirror([0, 0, 1]) box();
}
module lid_in_wheel() {
  translate([0, 0, bz1]) mirror([0, 0, 1]) translate([0, 0, z0]) lid();
}
module envelopes_in_wheel() {
  translate([0, 0, bz1]) mirror([0, 0, 1]) envelopes();
}

// =====================================================================
//  COUPON - quick test print of the parts that have to fit
// =====================================================================
cpn_len = 34;   // how much of the +X end to keep

module keep_end(z_lo, z_hi) {
  translate([Xo - cpn_len, -Yo - 1, z_lo])
    cube([cpn_len + 1, 2 * Yo + 2, z_hi - z_lo]);
}

module coupon() {
  // 1. button end: front face plus both switch pockets
  intersection() { box(); keep_end(-1, boss_top + 0.01); }
  // 2. rail section: top of the box walls, set down on the bed
  translate([0, 2 * Yo + 6, -(z0 - 3)])
    intersection() { box(); keep_end(z0 - 3, H + 1); }
  // 3. short lid with the lock finger, outer face down
  translate([0, 4 * Yo + 12, 0])
    translate([0, 0, lid_t]) rotate([180, 0, 0])
      intersection() { lid(); keep_end(-hook_h - 1, lid_t + 1); }
}

// =====================================================================
//  OUTPUT
// =====================================================================
if (part == "box") {
  box();
} else if (part == "lid") {
  lid_print();
} else if (part == "coupon") {
  coupon();
} else if (part == "fitcheck") {
  box();
  color([0.2, 0.6, 1.0, 0.8]) env_esp();
  color([1.0, 0.4, 0.2, 0.8]) env_imu();
  color([0.3, 0.8, 0.3, 0.8]) env_bat();
  color([0.9, 0.9, 0.2, 0.9]) env_switches();
} else if (part == "wheel") {
  wheel();
} else if (part == "preview") {
  box();
  color([0.25, 0.55, 0.95, 0.85]) translate([60, 0, z0]) lid();
} else if (part == "assembly") {
  color([0.35, 0.35, 0.38]) wheel();
  color([0.82, 0.82, 0.85]) box_in_wheel();
  color([0.25, 0.55, 0.95]) lid_in_wheel();
}
// part == "none": nothing

if (part != "none") {
  echo(str("box outside  : ", 2 * Xo, " x ", 2 * Yo, " x ", H, " mm"));
  echo(str("cavity       : ", cav_w, " x ", cav_h, " x ", cav_d, " mm"));
  echo(str("lid          : ", lid_x1 - lid_x0, " x ", 2 * pw2, " x ", lid_t, " mm"));
  echo(str("finger strain: ", fing_eps * 100, " %"));
  echo(str("leg to solder: ", leg_poke, " mm"));
  echo(str("wheel        : ", rim_od, " mm rim, cradle ", 2 * cXo, " x ", 2 * cYo, " x ", cr_h, " mm"));
  echo(str("snap tab     : ", tab_eps * 100, " % strain, ", tab_len, " mm free length"));
  echo(str("corner room  : ", rim_ri - corner_r, " mm cradle corner to rim"));
}
