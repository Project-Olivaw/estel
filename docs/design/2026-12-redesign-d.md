# E.S.T.E.L. shell, stage D: the Lantern, concept A's body with concept C's head

The owner chose from stage C (`2026-12-redesign-c.md`): **A LANTERN's body** (the white and orange,
the hex-lattice panes, the pauldrons with their screws) with **C FIELD's face** (the rectangular
visor, which suits the two 0.96 inch OLEDs), and C's stencils and hazard stripe where they fit.
Stage D makes that the production shell in `hardware/cad/` (built when `[shell] fitted = true`;
the Companion of stage B is gone, there is no second variant) and brings it to the budget. Nothing
here has been printed, built or weighed: every number is from the CAD and the simulator.

![The Lantern shell: six views and the numbers](img/d-sheet.png)

Pictures: `img/d-sheet.png` (above), `img/d-face.png` (the visor and the lens hoods), and
`../manual/img/hero-shell-color.png` (the README and the manual's chapter F). Code: the parts are in
`hardware/cad/shell*.py`; `work/shell-d/run.sh` renders the pictures (Blender, reusing
`work/shell-v2/render_blender.py`) and writes nothing in `hardware/`.

## What it is

- **Body (A).** The faceted torso with the hexagonal prow, the crown and the shoulders cut at 45
  degrees, hex-lattice panes (5.6 mm cells) in the chest corners, the sides and the back, a hex
  grille and slots on the hood facet, ice-blue bezels round the side windows (the USB plug's path is
  inside the left one). The orange band runs over the top in four inlays: chest and hood, crown,
  back, and the belly. Orange octagonal pauldrons with six M2 heads, black elbow joint discs with
  ice-blue caps, black ribbed forearm plates, faceted white fenders, orange wheel covers with six
  sector windows, the faceted white backpack with hex panes.
- **Head (C).** A low octagonal helmet with a recessed black visor; two ice-blue rectangular lens
  hoods frame the eye windows, which frame each SSD1306's 21.7 x 10.9 mm active area (left 0x3C,
  right 0x3D). The orange stripe on the crown lines up with the body's band. The lens pod moves to
  the left side, the TPU whip antenna with its red tip to the back left, the slot grille to the right
  side over the voice box.
- **C's marks.** "E-01" on the helmet's left side under the lens pod, "P1" on the backpack's back
  face between its tubes, the yellow-and-black hazard stripe on the belly above the grille. All
  three are layer-swap prints (a 1.2 mm base, 0.6 mm raised in the second colour), like the two
  plates.
- **Unchanged from stage B.** The frame, the shoulder plates, the arms as the forward parking
  stand and the backpack with its skid as the backward one, the battery door and the pack sliding
  out to the front, the neck and the kill switch in its roof, the plates "E.S.T.E.L." and "PROJECT
  OLIVAW · P1".

## Numbers

Method as in stage C: the CAD's solids on the real frame give the mass model (written to a copy
for the simulator; `hardware/cad/mass.toml` stays the bare frame), `work/sim_check.py` runs the
gains, poles, delay margin and pushes on it, `work/shell-v2/sim_trade.py` the same at
`max_accel_m_s2 = 4.5`.

| | Bare frame | Stage C, A as drawn | Stage D, the Lantern |
|---|---|---|---|
| Body (everything that tilts) | 1056 g | 1339 g | 1320 g |
| Centre of mass above the axle | 26.8 mm | 41.6 mm | 41.2 mm |
| Static lean (CoM off the axle) | -0.33 deg | -0.27 deg | -0.36 deg |
| Body inertia about the axle | 2.38 g m2 | 6.09 g m2 | 5.95 g m2 |
| Unstable pole | | 6.19 rad/s | 6.18 rad/s |
| Gains K (tilt, rate, position, speed) | -36.3, -4.34, -23.0, -22.0 | -40.9, -5.18, -23.3, -20.3 | -40.8, -5.17, -23.3, -20.4 |
| Closed-loop poles (rad/s) | | -21.4, -10.5, -1.55 +-1.36j | -21.5, -10.5, -1.54 +-1.36j |
| Delay margin | 7 periods | 9 periods | 9 periods |
| Standard push (0.25 N s at 80 mm): peak tilt, settles in | | 7.4 deg, 1.14 s | 7.6 deg, 1.15 s |
| Standard push: peak torque, step rate | | 0.121 N m, 2616 /s | 0.124 N m, 2674 /s |
| Same push with the bare frame's gains left in | | no fall, 9.6 deg | no fall, 9.8 deg |
| Largest push at 80 mm in the torque budget | 0.33 N s | 0.59 N s | 0.58 N s |
| Largest push at 150 mm | | 0.17 N s | 0.17 N s |
| Torque per motor at 5 m/s2 (of 0.189 N m) | 0.140 (74 %) | 0.175 (93 %) | 0.173 (92 %) |
| At 4.5 m/s2: torque, largest push 80 mm | | 0.157 (83 %), 0.55 N s | 0.155 (82 %), 0.54 N s |
| Parked forward / back (rest angle) | | 56.8 / 53.7 deg | 56.8 / 53.7 deg |
| Next part to touch the floor (fwd / back) | | 84.8 / 84.8 deg | 85.1 / 65.3 deg |
| Printed shell parts | | 297 g, 45 pieces | 270 g, 45 pieces |
| Shell hardware (screws, inserts, OLEDs, switch, wires, loom) | | 55 g | 56 g |
| Optional voice box | | 6 g | 8 g, cavity 17.1 cm3 |

**The budget is met, by 0.2 g.** 1320 g and 42 mm: the body is 1319.8 g and the centre of mass
41.2 mm, so `max_accel_m_s2` stays 5.0 and the torque the simulator asks for is 92 % of the
derated 0.189 N m (the same as stage B; that 0.189 is itself a `[measure]` guess). There is no
margin left: anything added (a heavier OLED, glue, the voice box) goes over. If the real shell
weighs more than 1320 g, the fallback is the stage C trade: `max_accel_m_s2 = 4.5`, torque 82 %,
delay margin still 9 periods, largest push at 80 mm 0.54 N s (still well over the bare frame's
0.33), about 10 % less top acceleration.

**The next part to touch backwards** is the P1 stencil at 65.3 degrees, 11.6 degrees past the rest
angle on the skid; it sits on the backpack, which is the stand itself. Forward the next is the
forearm plate at 85.1 degrees.

## How it got to the budget (changes from the concepts)

Concept A as drawn was 1339 g and 41.6 mm; with C's taller helmet on it, 1344 g and 42.1 mm. The
trim, all in `params.toml` `[shell]` and the shell modules:

- Skins 1.0 mm (two 0.5 mm lines) instead of 1.2, with a rib ring behind each panel line inside the
  torso so the big side and back panels keep a stiff edge. The load paths keep their walls: the arm,
  the backpack's chamfer and tubes, the neck, the shoulder plates (`load_wall_mm` 2.4).
- The visor's chin is a honeycomb (7 mm cells, 1.6 mm webs) away from the screw bosses.
- Fender arch 1.4 mm, the lens pod hollow, the plates 1.2 + 0.6 mm (was 1.6 + 0.6), the recesses
  0.4 mm deep, the pedestal 2 mm lower (the head stays 14.6 mm above the rocker).
- A window in the battery door behind the belly's grille, the backpack's top and sides in hex panes,
  thinner pauldrons (2.0 mm with a pocket behind).
- C's helmet is lower than C drew it (34 mm), sitting where stage B's head sat, so the neck and the
  kill switch keep their geometry.

## Checks (`hardware/cad/CAD_REPORT.md`, shell section)

All pass, nothing found: no part overlaps another or the frame (130 shell components, 224 close
pairs); nothing within 3 mm of the wheels' swept volume; the pack slides out to the front once the
door is off; a straight micro-USB plug reaches the ESP32 through the left window; every part fits
the 200 x 200 bed in its print orientation with no support; the arms carry a forward fall with a
safety factor of 2.2 in white PETG (2.0 with floor friction); the robot parks on the hands at 56.8
degrees and on the skid at 53.7 and stays there (ratios 0.69 and 0.63 of 1.1). New in stage D:

- **The kill switch:** 14.6 mm free over the rocker (a fingertip needs 12), and a 14 mm finger
  reaches it from the front, the left and the right.
- **Lettering:** every stroke and full stop of the two plates and the two stencils is 0.8 mm or more.
- **The print plates:** `hardware/print/make.py` lays every STL on 200 x 200 plates by spool; the
  OrcaSlicer 2.5.4 command line sliced all 18 plates with a generic profile, no supports, about
  61 h and 485 g for the frame and the shell together.

## The droid voice (optional)

The owner has the `olivaw-voice` kit's parts: a KY-006 passive buzzer module, a PAM8403 board and a
1 W 8 ohm speaker. The helmet reserves room for them and nothing depends on them: `voice_box` (8 g,
black PLA+) glues inside the helmet behind the right-side slot grille, with a rimmed seat for the
KY-006 (18.9 x 15.4 mm for a module of about 18.5 x 15 mm `[measure]`), a through-pocket for the
speaker (20.5 x 10.5 mm, the speaker's size `[measure]`) and a sealed back cavity of 17.1 cm3 with a
5.5 mm port. The PAM8403 has no seat; foam tape inside the torso. The voice box is outside the mass
model: weigh it with the parts before fitting it, and expect the budget to be exceeded by about 8 g
plus the parts (the 4.5 m/s2 trade then applies).

## Open points

- Every bought-part size is a `[measure]`: the OLED module and its hole pitch (24 mm assumed), the
  KY-006 and the speaker, the split loom (8 mm, 250 mm), the rocker switch, the infill and fill
  factors behind every gram above. Measure before printing the visor and the voice box.
- The budget margin is 0.2 g. Weigh every printed part; if the body is over 1320 g, set
  `max_accel_m_s2 = 4.5` (numbers above) before the first run with the shell.
- The slice check used a generic profile, not the Ender-3 V3 KE's tuned one.
- The eyes need firmware that is not written yet.
- From stage C, still true: a Fusion 360 pass would soften the facets; the CAD here is exact for fit,
  mass and print, not for looks.
