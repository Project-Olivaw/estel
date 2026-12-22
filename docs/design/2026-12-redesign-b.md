# Péndulo redesign, stage B: the Companion, detailed

> **Superseded (2026-12-21)** by the Lantern shell, [2026-12-redesign-d.md](2026-12-redesign-d.md): its
> frame-side parts (shoulder plates, arms, neck, battery door, backpack) carry on; the outside is new.

> **Name.** The robot is now E.S.T.E.L. (ESTEL; see the [README](../../README.md#name)). This page
> was written when it was called Péndulo and is kept as written: the `pendulo-*` crates, `pendulo_sim`,
> `uv run pendulo` and `pendulo-*.step` below are today `estel-*`, `estel_sim`, `uv run estel` and
> `estel-*.step`.

December 2026. **Designed and simulated, not built.** Every mass is a CAD estimate, every behaviour a
simulator prediction, every strength figure a simple beam estimate with assumed material numbers.
Nothing was printed or weighed. Stage A, the three concepts and the choice: [2026-12-redesign.md](2026-12-redesign.md).

![The Companion shell on the frame, from the CAD](img/detail-front.png)

## What it is in the repository

- The shell is a **variant**: `[shell]` in `hardware/params.toml`, switched by `fitted`. With
  `fitted = false` (the default) the CAD, `mass.toml`, the gains, the fixtures and `numbers.md` describe
  the bare frame; with `fitted = true` they describe the frame with the shell. `hardware/cad/cad.sh`
  always builds and checks both and writes the shell's parts.
- Parts: `hardware/cad/shell.py` (the part list, hardware and placement), `shell_body.py` (torso,
  battery door, backpack, skid), `shell_limbs.py` (shoulder plates, arms, pads, caps, wheel covers),
  `shell_head.py` (neck, head, face, eye frames, ears), `shell_marks.py` and `glyphs.py` (the two
  lettered plates), `shell_checks.py` and `shell_build.py` (the checks and the report).
- Files: `hardware/cad/step/shell/`, `hardware/cad/stl/shell/` (each STL in its print orientation),
  `hardware/cad/pendulo-shell-assembly.step` (frame and shell together). Report: the "Companion shell"
  section of [`CAD_REPORT.md`](../../hardware/cad/CAD_REPORT.md). Print list and hardware:
  [`hardware/bom.md`](../../hardware/bom.md). Build steps: manual chapter F.
- Pictures on this page: [`work/render_b.py`](work/render_b.py), from the shell assembly STEP with
  the manual's renderer.

The build order is the owner's: the bare frame is built, brought up, balanced and measured first
(roadmap rule 7). Then the shell goes on, `fitted = true`, `cad.sh`, `uv run pendulo codegen` and
`uv run pendulo report --write`, flash, and the model is measured again: `[identified]` values belong
to the robot they were measured on ([06 Tune](../06-tune.md)).

| Front | Back | Side |
| --- | --- | --- |
| ![](img/detail-front.png) | ![](img/detail-back.png) | ![](img/detail-side.png) |

| Top | Tilted 15 degrees | Parked forward | Parked backward |
| --- | --- | --- | --- |
| ![](img/detail-top.png) | ![](img/detail-tilt15.png) | ![](img/detail-parked.png) | ![](img/detail-parked-back.png) |

## Mass budget and the simulator

The budget agreed after stage A: body at most 1.32 kg, centre of mass at most 42 mm above the axle,
`max_accel_m_s2` stays 5.0. **Met: 1319 g and 41.8 mm.** The first detailed version was 1343 g and
42.5 mm; the weight came out of the torso (82 mm deep instead of 88, smaller corner radii, 71 g),
the hip panels (the back one is gone: the backpack is the back panel), the neck (1.6 mm walls), the
backpack and a head 2 mm lower.

| | Bare frame | With the shell | Stage A, concept A |
| --- | --- | --- | --- |
| Body (everything that tilts) | 1056 g | 1319 g | 1309 g |
| Wheels with covers | 111 g | 133 g | 131 g |
| Centre of mass above the axle | 26.8 mm | 41.8 mm | 40.1 mm |
| Standing lean | -0.33 deg | 0.15 deg | 0.75 deg |
| Body inertia about the axle | 2.38e-3 kg m2 | 6.10e-3 kg m2 | 5.89e-3 kg m2 |
| Unstable pole | 6.10 rad/s | 6.18 rad/s | 6.13 rad/s |
| LQR gains k_theta, k_thetadot, k_x, k_xdot | -36.3, -4.34, -23.0, -22.0 | -40.9, -5.20, -23.3, -20.3 | -40.6, -5.17, -23.3, -20.5 |
| Closed-loop poles (rad/s) | -27.8, -10.3, -1.33 +-1.21j | -21.3, -10.5, -1.55 +-1.36j | -21.5, -10.5, -1.53 +-1.35j |
| Delay margin | 7 periods (28 ms) | 9 periods (36 ms) | 9 (36 ms) |
| Standard push (0.25 N s at 80 mm): peak tilt, settles in | 15.2 deg, 3.0 s | 7.5 deg, 1.1 s | 7.9 deg, 1.2 s |
| Standard push: peak torque both motors, step rate | 0.303 of 0.377 N m, 4315 /s | 0.119 N m, 2648 /s | 0.126 N m, 2737 /s |
| Largest push at 80 mm inside the torque budget | 0.33 N s | 0.59 N s | 0.57 N s |
| Largest push at 150 mm | 0.11 N s | 0.18 N s | 0.17 N s |
| Torque per motor at 5 m/s2 (of 0.189 N m) | 0.140 (74 %) | 0.173 (92 %) | 0.172 (91 %) |

From `uv run pendulo report` with each `mass.toml` and `docs/design/work/sim_check.py`. With the bare
frame's gains left in by mistake, the simulator still recovers from the standard push (peak 9.8 deg),
so a forgotten regeneration is not a fall, but it is not the designed robot. The torque at the
acceleration limit is 92 %, a point above stage A's 91 %, because the wheel covers grew 1 g each; the
derating behind the 0.189 N m is itself a `[measure]` guess. If the bench shows less torque, lower
`control.max_accel_m_s2` to 4.5 (83 %).

## The checks, on the real parts

`hardware/cad/build.py` runs them on every build; all pass.

- **Interference:** 84 shell components against the 88 of the frame, 185 close pairs, nothing over
  0.5 mm3 except the allowed overlaps (inserts melted into their bosses, screws in their threads,
  the arm's flange pressed 0.1 mm onto the torso, the caps' press fits).
- **Wheels:** no body part within 3 mm of the wheels' swept volume.
- **Battery:** the pack slides out to the front once the battery door is off.
- **USB:** a straight micro-USB plug from the ESP32 clears the side plate, the shoulder plate, the
  torso's window and the arm (the bare frame's pre-existing rub is fixed, see below).
- **Bed:** every part fits 200 x 200 mm in its print orientation and is at most 220 mm tall; no part
  needs supports (the torso's side windows bridge 46 mm).
- **Falls and stands:**

| | Forward (hand pads) | Backward (backpack skid) |
| --- | --- | --- |
| Rest angle, motors cut at 45 deg | 56.8 deg | 53.7 deg |
| The stand's own part would touch at | 58.6 deg (arm) | 57.6 deg (backpack) |
| Next other part | 91.4 deg | 91.4 deg |
| Stand above the floor at 15 deg of tilt | 41.7 mm | 39.7 mm |
| Stays parked (ratio, under 1.10) | 0.70 | 0.64 |
| Energy of the fall | 0.245 J | 0.221 J |

- **Arm root, forward fall:** the hand is about 100 mm from the shoulder, but at the rest angle the
  floor's push points nearly at the shoulder, so the bending lever at the root is 29 mm. The fall's
  energy into two curved cantilevers with the TPU pad as a spring: 259 N per hand, 16 MPa at the root
  in white PETG (assumed 35 MPa for a print in its layer plane, factor 2.1); orange PLA+ 2.3. With the
  pad rigid too, 25 MPa (factor 1.4). With floor friction 0.6 turning the push the worse way, the
  lever grows to 72 mm but the arm is softer that way: 18 MPa, factor 2.0. The tenon presses its
  pocket at 13 MPa. **Arms in white PETG**, printed flat so the fall bends them in the layer plane.
- **Heat:** the side windows stay open, four vent slots per side in the torso's crown over the
  drivers, six slots in the battery door.
- **IMU:** untouched, under the battery tray.

## What changed from the concept

- **ESP32 8 mm forward** (`electronics.esp32_x0_mm` -33.5 to -25.5), not the 6 mm stage A guessed:
  the plug clears the window's rounded end only from -26.3. One value, no reprint of the side plate.
- **Battery tray:** four door bosses with horizontal inserts under its front and back edges (+4 g). The
  battery door and the backpack screw into them, so a fall's load goes into the frame, not a panel.
- **Wheel hubs:** three M2 pilots in the outer end for the covers (countersunk M2 x 10).
- **Torso:** 82 x 158 x 68 mm instead of 92 x 156 x 76, 45 degree crown chamfer, held by nothing
  but the two arm flanges and the neck's collar. No visor: the face is a black part of its own.
- **Arms:** a channel section with a hub through the torso, a 12 x 22 mm tenon into the shoulder
  boss for the torque and two M3 x 10 for the pull; 28 g each instead of 16. The shoulder plates are
  strap frames on the deck and top-plate joints, with M3 x 16 in place of the frame's M3 x 10.
- **Hand pads:** TPU C-rings open towards the elbow, so the bar can join the hand.
- **Hip panels:** only the front one, the battery door, up to the torso. The backpack closes the back.
- **Neck:** an H foot on the four bumper inserts (the bumpers come off), a hollow pedestal whose 2 mm
  roof the switch clips into, a column and a flange for the face's chin.
- **Head:** a chamfered shell printed crown down, screwed from under the chin; the eyes 16 mm either
  side of the centre, 223 mm up.
- **Lettering:** raised, not debossed. Two black PLA+ plates with 0.6 mm letters in Saira Expanded
  ExtraBold, orange from the 1.6 mm pause (layer 9 with 0.2 mm layers), glued into 0.6 mm recesses:
  "PÉNDULO" on the chest (caps 8.4 mm, 62 mm long), "PROJECT OLIVAW · P1" on the back (caps 6.1 mm).
- **Eyes:** GPIO 18 and 19 (`face_sda_gpio`, `face_scl_gpio` in `[pins]`), the ESP32's second I2C
  controller; the left eye at 0x3C, the right one at 0x3D after moving its address resistor.

## Open points

- **Face firmware:** not written. The pins exist in `params.toml` and `generated.rs` only.
- **The kill switch** sits under the chin: 15 mm free above the rocker, reachable with a finger from
  the front or the side, not slapped. The neck column is right behind it, so it cannot go back; if it
  is too awkward on the bench, the change is a pedestal that reaches forward of the head (the neck
  part only).
- **Measure on the bench:** the real masses of the shell parts (fill factors are guesses), the TPU
  pads' stretch, the OLED modules' hole pattern and address resistor, the M2 lengths in the Taiss kit,
  and the switch body.
- **Not verified:** nothing printed, weighed or dropped. The fall analysis uses the side-view
  outlines and a rigid floor; the beam estimate ignores the impact's dynamics and the frame's own
  compliance; the material strengths are typical values.
