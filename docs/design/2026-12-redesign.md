# Péndulo redesign, stage A: three bodies on the same robot

> **Name.** The robot is now E.S.T.E.L. (ESTEL; see the [README](../../README.md#name)). This page
> was written when it was called Péndulo and is kept as written: the `pendulo-*` crates, `pendulo_sim`,
> `uv run pendulo` and `pendulo-*.step` below are today `estel-*`, `estel_sim`, `uv run estel` and
> `estel-*.step`.

December 2026. **Designed and simulated, not built.** Every mass below is a CAD estimate and every
behaviour a simulator prediction; nothing was printed or weighed.

**Decision (stage B): A, Companion**, detailed as printable parts in `hardware/cad/shell*.py`, a
variant switched by `[shell] fitted` in `hardware/params.toml`. Body 1319 g, centre of mass 41.8 mm:
inside the budget agreed below. What was built and what changed from the concept:
[2026-12-redesign-b.md](2026-12-redesign-b.md). Stages C and D redrew the outside on the same budget; the
production shell is now the Lantern ([2026-12-redesign-d.md](2026-12-redesign-d.md)). The rest of this
page is stage A as it was written.

The owner's brief: the current Péndulo looks like every self-balancing tutorial robot, a brick on two
wheels. Make it more interesting: two wheels and a somewhat taller robot. Two references:

- **Image 14** (artist unknown, likely AI-generated, not committed here): a small white character on
  two wheels. A rounded body block, a head on a short neck with two big round eyes, arms hanging
  beside the wheels, ice-blue rings and caps, dark grey joints and wheel brackets.
- **Image 15**, Doug Chiang's armoured monowheel (roadmap sketch `sk-pendulo-monowheel`, from
  *Mechanika*): the wheel is the dominant mass, an asymmetric C-shaped spine wraps it, struts and hub
  caps are exposed, armour is layered with panel seams.

Stage A is three massing models (volumes, silhouette, seams, the name mark) around the real
mechanism, checked and simulated, so the owner can choose one before anything is detailed.

![The three concepts, same view, same scale](img/concepts.png)

## What did not move

All three concepts are built around the repository's CAD as it is (`hardware/cad`, imported, not
edited): side plates, battery tray, deck, top plate, the two NEMA 17 on the 31 mm pattern, the
90 mm wheels on a 170 mm track, the TMC2209s and ESP32 on the deck, the GY-6500 under the battery
tray 26 mm above the axle, the 3S pack in its straps. Every new part bolts on, so the bare frame
stays a working robot: it is the v0 that roadmap rule 7 asks to balance and be measured first, and a
broken panel never means reprinting the structure.

Replaced or moved, per concept: the two TPU top bumpers (the new parking stands take the first hit
instead), and in A and C the kill switch, which moves from the top plate to the top of a pedestal
that also carries the neck (the top plate is buried under the torso there). B keeps the switch where
it is, under a cut-out.

## The concepts

### A. Companion

The friendly character. A rounded white torso sits over the wheels like the reference's body block;
the head rides on a black neck with **two OLED eyes**, the owner's two spare 0.96 inch SSD1306
modules, behind orange eye frames, with ice-blue ear caps. The arms hang outside the wheels from
black shoulder joints and bend forward: they are the **forward parking stand** (TPU pads on the
hands). A small white backpack with a TPU skid is the **backward stand**. Black panels front and
back between the wheels; the front one is the battery door. Orange wheel covers.

Answers image 14 (body block, head and eyes, arms beside the wheels, ice-blue caps, dark joints),
without its proportions: our torso is wide because the frame is.

| Front three-quarter | Side | Top |
| --- | --- | --- |
| ![](img/a-front.png) | ![](img/a-side.png) | ![](img/a-top.png) |

| Back | Tilted 15 degrees | Parked on its hands after a forward fall |
| --- | --- | --- |
| ![](img/a-back.png) | ![](img/a-tilt15.png) | ![](img/a-parked.png) |

| Part | g | Spool | Print orientation |
| --- | --- | --- | --- |
| torso (one hood, 92 x 156 x 76 mm) | 79 | white PLA+ | crown down, walls straight up, no support |
| head | 30 | white PLA+ | open bottom down; 16 mm crown radius bridges |
| neck pedestal with switch | 26 | black PETG | foot down; on the rear bumper inserts |
| shoulder plate x2 (arm root) | 16 each | black PETG | plate face down; on the deck and top cross-member screws |
| arm x2 | 16 each | white PETG | flat on its side, so a fall loads it in the layer plane |
| hand pad x2, backpack skid | 1, 5 | black TPU 95A | flat / on its side |
| backpack (rear stand) | 22 | white PETG | open face down, 2.4 mm walls |
| hip panels x2 (front one is the battery door) | 20 each | black PLA+ | flat |
| visor | 3 | black PLA+ | flat |
| eye frames x2, wheel covers x2 | 1, 10 each | orange PLA+ | flat / outer face up |
| ear caps x2, joint caps x2 | 1 each | ice blue PLA | flat |
| OLED x2, leads | 3 each, 4 | bought (owned spares) | - |

### B. Monowheel

The Chiang language, no face. A tapered white C-spine rises behind the frame from a TPU tail skid
(the **backward stand**), arches over the top and ends in a sensor pod whose single OLED is a
horizontal scanner slot in an orange frame. Two black struts from the saddle to the pod close the C
into a frame, so the pod does not sit on a 200 mm cantilever. Layered white armour on the sides,
fenders over the back and top of each wheel, big orange hub caps, and two short TPU push bars at the
front corners (the **forward stand**), outside the path the pack slides out along. The front stays open: motors, drivers
and the pack are on show, framed by the armour (the sketch's "honest mechanics").

Answers image 15 (wheel and hub cap first, asymmetric C spine instead of a tower, exposed struts,
layered armour whose seams are the print splits), as a two-wheeled robot with no rider.

| Front three-quarter | Side | Top |
| --- | --- | --- |
| ![](img/b-front.png) | ![](img/b-side.png) | ![](img/b-top.png) |

| Back | Tilted 15 degrees | Parked on its push bars |
| --- | --- | --- |
| ![](img/b-back.png) | ![](img/b-tilt15.png) | ![](img/b-parked.png) |

| Part | g | Spool | Print orientation |
| --- | --- | --- | --- |
| spine, lower and upper (each split in two halves at y = 0) | 36, 27 | white PETG | on its side; the lower one carries backward falls |
| saddle (on the four old bumper inserts) | 25 | black PETG | flat |
| cowl | 26 | white PLA+ | crown down, 1.6 mm walls |
| pod | 16 | white PLA+ | nose up |
| side armour with fender x2 | 42 each | white PLA+ | outer face down; the fender prints as a wall |
| struts x2, push-bar brackets | 3 each, 7 | black PETG | flat |
| tail cap, push-bar sleeves | 7, 2 | black TPU 95A | on its side / upright on 6 mm rods |
| hub caps x2, scanner frame | 12 each, 1 | orange PLA+ | outer face up / flat |
| OLED, leads | 3, 4 | bought (owned spare) | - |

### C. Sentinel

The blend: the character's parts (a torso and a head with a face) in the armour language. A
chamfered white torso split at a panel seam, a helmet with a black visor and brow holding one OLED
(it can draw two eyes on its 128 x 64), ice-blue side lights and a small antenna with a yellow tip.
Over each wheel, outside the tyre, a **red PETG guard** arches from a front foot to a back foot: a
fender to look at, a crash bar, and the parking stand in both directions in one part. Red hub caps;
red is this robot's one accent colour.

Answers image 14 (torso, head and face, something beside the wheels) and image 15 (exposed guards,
chamfered layered plates, the wheel framed by armour).

| Front three-quarter | Side | Top |
| --- | --- | --- |
| ![](img/c-front.png) | ![](img/c-side.png) | ![](img/c-top.png) |

| Back | Tilted 15 degrees | Parked on its guards |
| --- | --- | --- |
| ![](img/c-back.png) | ![](img/c-tilt15.png) | ![](img/c-parked.png) |

| Part | g | Spool | Print orientation |
| --- | --- | --- | --- |
| torso, lower and upper (split at the seam) | 32, 59 | white PLA+ | seam face down / crown down; chamfers print without support |
| helmet | 26 | white PLA+ | open bottom down; 45 degree chamfers |
| neck pedestal with switch | 26 | black PETG | foot down |
| shoulder plate with bridge x2 | 19 each | black PETG | plate face down |
| guard x2 | 22 each | red PETG | flat on its side, falls load it in the layer plane |
| feet x2 pairs | 1 each | black TPU 95A | flat |
| hip panels x2, visor, antenna | 19 each, 6, 0.2 | black PLA+ / black PETG | flat / upright |
| hub caps x2 | 11 each | red PETG | outer face up |
| side lights x2, antenna tip | 0.2 each | ice blue / matte yellow PLA | flat / upright |
| OLED, leads | 3, 4 | bought (owned spare) | - |

Every part's bounding box in the tables fits the 200 x 200 mm bed with its height under 220 mm (the
largest is A's torso, 92 x 156 x 76 mm). Mass is the solid volume times the filament density times a
fill factor: 1.0 for walls of 2 mm or less (they print as solid perimeters), 0.45 to 0.8 for thick
PETG parts, as named in `work/concept_*.py`.

## Mass, centre of mass and the simulator

`work/make_concept.py` computes each concept's mass properties with the repository's own
`checks.mass_properties` (the bare frame reproduces `hardware/cad/mass.toml` exactly), writes a
`mass.toml` beside a copy of `params.toml` in a scratch folder, and `work/sim_check.py` points
`pendulo_sim` at those copies (the real files are only read), designs the LQR and runs the report's
scenarios. The standard push is the one of `docs/images/sim-push.png`: 0.25 N s for 20 ms, 80 mm
above the axle.

| | Now | A Companion | B Monowheel | C Sentinel |
| --- | --- | --- | --- | --- |
| Height x width x depth (mm) | 157 x 194 x 90 | 256 x 225 x 132 | 255 x 206 x 147 | 265 x 224 x 128 |
| Body (everything that tilts) | 1052 g | 1309 g (+257) | 1263 g (+211) | 1298 g (+246) |
| Wheels with covers or caps | 111 g | 131 g | 136 g | 132 g |
| Centre of mass above the axle | 26.8 mm | 40.1 mm (+13.3) | 38.3 mm (+11.5) | 38.8 mm (+12.0) |
| Standing lean (CoM off the axle line) | -0.17 deg | 0.75 deg | 1.34 deg | 0.00 deg |
| Body inertia about the axle (kg m2) | 2.38e-3 | 5.89e-3 | 5.40e-3 | 5.43e-3 |
| Unstable pole | 6.10 rad/s | 6.13 rad/s | 6.10 rad/s | 6.16 rad/s |
| LQR gains k_theta, k_thetadot, k_x, k_xdot | -36.3, -4.35, -23.0, -22.0 | -40.6, -5.17, -23.3, -20.5 | -40.1, -5.10, -23.3, -20.7 | -40.1, -5.06, -23.3, -20.6 |
| Closed-loop poles (rad/s) | -27.8, -10.3, -1.33 +-1.21j | -21.5, -10.5, -1.53 +-1.35j | -21.9, -10.5, -1.50 +-1.33j | -22.2, -10.5, -1.51 +-1.34j |
| Delay margin | 7 periods (28 ms) | 9 (36 ms) | 8 (32 ms) | 8 (32 ms) |
| Recovers from 0.1 rad | 0.08 s | 0.08 s | 0.08 s | 0.08 s |
| Standard push: peak tilt, settles in | 15.3 deg, 3.0 s | 7.9 deg, 1.2 s | 8.6 deg, 2.1 s | 8.2 deg, 1.2 s |
| Standard push: peak torque, both motors | 0.303 of 0.377 N m | 0.126 | 0.142 | 0.144 |
| Standard push: peak step rate | 4332 /s | 2737 /s | 2917 /s | 2807 /s |
| Largest push at 80 mm, inside the torque budget | 0.33 N s | 0.57 N s | 0.55 N s | 0.56 N s |
| Largest push at 150 mm (torso height) | 0.11 N s | 0.17 N s | 0.16 N s | 0.16 N s |
| Torque per motor at the 5 m/s2 acceleration limit | 0.140 of 0.189 N m (74 %) | 0.172 (91 %) | 0.167 (88 %) | 0.171 (90 %) |

What it says:

- **All three still balance, with more margin against a push than the current frame**, not less. The
  heavier, taller body has a lot more inertia, so the same impulse tips it half as far; the
  unstable pole barely moves (l and J grew together), the step rate stays under half the 6791 /s
  limit (1.2 m/s), and the delay margin grows.
- **The cost is torque at the acceleration limit.** The CAD's torque check (`r M a / 2` against
  holding torque x 0.5 derating) goes from 74 % to about 90 % of what the motors are assumed to
  give. That derating is itself a `[measure]` guess. If the bench shows less, lowering
  `control.max_accel_m_s2` from 5.0 to 4.5 brings A back to 82 %.
- **A taller robot gets pushed higher.** A 0.25 N s poke at 150 mm asks for more torque than assumed
  on every version, the current one included; the largest poke there grows from 0.11 to about
  0.16 N s with the new bodies.
- **Mass budget.** The sketch's rule (the shell adds at most 10 %, the centre of mass rises at most
  5 mm, or the model is identified again) cannot hold for a robot that is meant to be taller: all
  three add 20 to 24 % to the body and raise the centre of mass 11 to 13 mm. Proposed budget for stage B: body
  at most **1.32 kg** and centre of mass at most **42 mm** above the axle (torque at the acceleration
  limit at or under 91 %), and the model is identified again on the bench with the shell on, as the
  sketch says. The gains must be regenerated from the new `mass.toml`; with the current gains the
  simulator still recovers from the standard push (peak 10 deg), so a forgotten regeneration is not
  a fall, but it is not the designed robot either.

## The parking stand

The firmware cuts the motors at 45 degrees of tilt (`safety.tilt_cutoff_rad`). Today the robot then
falls flat (91 degrees, on the top bumpers). In all three concepts a TPU stand stops it at 56 to 57
degrees, forward and backward: about 11 degrees after the cut-off, so the controller has already
given up before anything touches the floor, and nothing touches it while balancing (the stands are
still 38 to 47 mm above the floor at 15 degrees of tilt).

| | A | B | C |
| --- | --- | --- | --- |
| Rest angle forward / backward | 57.4 / 57.1 deg | 56.8 / 57.0 deg | 56.0 / 56.0 deg |
| What touches first | hand pads / backpack skid | push bars / spine tail | guard feet / guard feet |
| Next thing that would touch | 80 / 62 deg | 63 / 61 deg | 60 / 60 deg |
| Stays parked (stand ratio, under 1.10) | yes (0.67 / 0.70) | yes (0.56 / 0.74) | yes (0.70 / 0.70) |
| Energy of the fall from upright | 0.24 J (now 0.28 J, flat) | 0.22 J | 0.22 J |

"Stays parked" is a check that is easy to miss: with the motors off the wheels roll freely, so the
stand must be further ahead of the axle than the body's centre of mass, by the ratio in the table,
or the robot rolls over the stand onto its face. All three pass with room. The head, pod and visor
are never the first contact.

Standing up again on its own from the stand would take 0.40 to 0.43 N m of gravity moment, more
than the 0.377 N m both motors are assumed to give: not designed, not promised.

## Other checks

- **Interference.** Every concept part against every skeleton part, bought part and other concept
  part (the repository's 0.5 mm3 tolerance), and every body part against the wheels' swept volume
  plus 3 mm: none, apart from the overlaps listed in `work/make_concept.py` (longer cross-member
  screws through the new arm, guard and armour roots; struts bolted into saddle and pod).
- **IMU.** Untouched: still under the battery tray on the frame, 26 mm above the axle. No new part
  touches it.
- **Battery.** The pack slides out forwards as today; a check sweeps it out of its straps against
  every new part. A and C: the front hip panel is the battery door (two screws). B: the front is
  open and the push bars sit outside the pack's path.
- **USB.** A straight micro-USB plug path out of the left side window is kept clear in all three
  (each window is widened towards the rear). **Pre-existing:** the current side plate's 40 mm
  window already rubs that plug (207 mm3 of overlap for an 11.5 x 7.5 mm overmould, `[measure]`): the
  ESP32's socket sits at x = -19 mm, on the window's rounded end. Stage B should widen the side
  plate window to the rear or move the ESP32 about 6 mm forward (`electronics.esp32_x0_mm`).
- **Heat.** The side windows stay open for the drivers on all three; B's cowl has a vent slot over
  each driver. A and C enclose the deck more: stage B adds vent slots in the torso top. PETG next to
  the frame, PLA+ only for shells that do not touch the motors.
- **OLED faces (optional hardware, firmware later).** A uses both spare SSD1306 modules, B and C one.
  Two modules on one bus need different addresses (0x3C and 0x3D; most modules move a resistor,
  check the real board). The face should get the ESP32's second I2C controller on two free pins, so a
  1 KB frame (about 25 ms at 400 kHz) never delays an IMU read in the 250 Hz loop. No firmware was
  written for it.
- **Name mark.** "PÉNDULO" in Saira Expanded ExtraBold, 7 mm capitals, and "PROJECT OLIVAW · P1",
  6 mm, both debossed 0.6 mm. A and C: chest and back of the torso, vertical faces as printed. B:
  the two sides of the spine, which face up as printed (a raised 0.6 mm version would allow an
  orange layer swap instead).
- **Not verified:** nothing is printed or weighed; fill factors and the OLED and plug sizes are
  estimates; the arm, guard and spine roots have no section analysis yet; the stand contact uses the
  pad circles in the side view, not a real fall with bounce.

## Recommendation

**Detail A, Companion.** It is the one that answers what the owner asked for: two wheels and a
taller, friendlier robot, and it reads as the project's mascot rather than a vehicle. It puts both
spare OLEDs to work as eyes, its arms do a real job as the forward stand, it passes every check
above, and its centre of mass stays on the axle line (0.75 degree standing lean). It is also the
heaviest (+257 g), so stage B should take weight out of the torso hood and the hip panels first, and
give the arm root a section check, since the forward fall loads a 100 mm lever.

C is the alternative if the owner prefers armour to a mascot: its guard is the simpler and stronger
stand (one red PETG arch per wheel, a short bridge to the frame) and it balances perfectly fore and
aft. B is the most striking silhouette but the least finished: it leaves the boards exposed at the
front and needs a section check on the spine.

## Open questions for the owner

1. A, B or C? Parts can be traded (for example C's guards on A, though then A's arms go).
2. A: two OLED eyes (no spare SSD1306 left) or one OLED drawing both eyes?
3. Accept the new mass budget (body up to 1.32 kg, centre of mass up to 42 mm) and identifying the
   model again on the bench? Or lower `max_accel_m_s2` to 4.5 for more torque margin?
4. Build order: the bare frame first, brought up and identified (rule 7), then the shell bolted on
   and identified again. Agreed?
5. Moving the kill switch up to the neck pedestal (A and C): fine, or keep it on the top plate under
   an access hole?
6. The USB window fix in the side plate (it is needed whichever concept wins).
7. Is 225 mm wide acceptable? The arms and guards sit outside the wheels.

## The owner's answers (stage B)

1. A, Companion. 2. Two OLED eyes, 0x3C and 0x3D, on the ESP32's second I2C controller (GPIO 18 and
19); no face firmware yet. 3. Budget accepted (1.32 kg, 42 mm), `max_accel_m_s2` stays 5.0, the
model is identified again with the shell. 4. The bare frame first, then the shell. 5. The switch
moves to the neck pedestal. 6. Fixed by moving the ESP32 8 mm forward (6 mm was not enough). 7. 225 mm
wide is fine (the detailed robot is 224 mm).

## Files

- `work/`: the concept scripts. `run.sh` builds everything (CadQuery, the simulator, the manual's
  renderer); outputs other than the pictures go to a scratch folder. `common.py` and `shapes.py` are
  shared helpers, `concept_a.py` to `concept_c.py` the three bodies, `looks.py` their titles and
  colours, `make_concept.py` the mass model and checks, `sim_check.py` the simulator runs,
  `render.py` the pictures.
- `img/`: the pictures above and the contact sheet.

Kit gaps found (not fixed, the kit is not edited here): Saira's capital R becomes an invalid solid in
OpenCascade and empties any boolean it is in (`work/common.py` rebuilds it from its outline);
`scene.shot` always crops to the content, so a same-scale contact sheet needs its own camera
(`work/render.py`).
