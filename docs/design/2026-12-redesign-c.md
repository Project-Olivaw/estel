# E.S.T.E.L. shell, stage C: three concepts for the owner to choose from

> **Decision (2026-12-21):** A LANTERN's body with C FIELD's head and C's stencils and hazard stripe:
> the Lantern shell, now the production shell. Stage D, `2026-12-redesign-d.md`.

Stage B (the Companion shell, `2026-12-redesign-b.md`) met the budget and read as a stack of
boxes. Stage C keeps everything stage B settled underneath (the frame, the arms as parking
stands, the battery door, the USB path, the neck, the plates) and redraws the outside three
ways. Nothing here has been printed or built: every number is from the CAD and the simulator.

Pictures: `img/v2-a-hero.png`, `img/v2-b-hero.png`, `img/v2-c-hero.png` (one per concept,
1600 px), `img/v2-a-sheet.png` ... `img/v2-c-sheet.png` (three-quarter front, side, back, the
face, parked forward on the hands, parked back on the skid), `img/v2-lineup.png` (the three side
by side). Code: `work/shell-v2/` (`run.sh` builds, checks, simulates and renders everything; it
writes nothing in `hardware/`).

## The three concepts

**A LANTERN (cyberpunk).** A hexagonal prow: the chest comes to a vertical ridge, the crown and
the shoulders are cut at 45 degrees, and hex-lattice panes are cut through the chest corners, the
sides and the back. One orange band runs over the top from the belly to the backpack (off centre,
on the robot's right). Gem-cut head with a black wraparound visor and ice-blue lens rings, a hex
voice grille on its left cheek, tall orange octagonal pauldrons with six M2 each, white faceted
fenders, orange wheel covers with six sector windows, a TPU whip antenna with a red tip, a sensor
pod on the right and a split-loom sleeve from the crown to the head.

**B SOLAR (solarpunk).** Calmer and warmer: greenhouse ribs on the sides with vents between them,
a round porthole each side (ice ring), a sunrise on the chest (an orange sun disc and arc, with a
fan of perforations), two solar panels on the crown (black with an ice-blue grid, layer swap).
Hex-plan head with goggle eyes (ice lenses, orange rims) under an orange sun brim, a hole grille
on the right cheek, orange twelve-ray sun discs on the shoulders, leaf fenders with a vein, a
battery door with vents that grow toward the floor, sunflower wheel covers and a sprout antenna
with an orange leaf.

**C FIELD (armoured droid).** A black core with white armour bolted on: a bevelled chest shield
(four M2), a hood with slot vents, a back plate, skirt armour joined to faceted fenders, angular
shoulder armour with an orange band. Raised stencils "E-01" (left skirt) and "P1" (right skirt),
hazard chevrons on the belly, a black carry handle behind the head on the frame's back bumper
inserts, two split-loom loops (one per eye) from the crown to the back of the head. Low octagonal
helmet with a recessed visor and two ice-blue rectangular lens hoods, a sensor pod on the left,
the antenna at the back right.

All three keep the two OLED eyes, the name plate "E.S.T.E.L." on the chest and the "PROJECT
OLIVAW · P1" plate on the back (stage B parts: raised letters, strokes and full stops 0.8 mm or
more), and a sealed voice box (an optional part, outside the mass) with a pocket for a 1 W 8 ohm
"1020" speaker [measure], a 5.5 mm port and a 12.4 mm passive buzzer pocket [measure]. Nothing
depends on it. Colour is never paint: separate inlay parts (stripes, bands, rings, covers) or a
layer swap on one part (plates, stencils, chevrons, solar grid), named per part in the reports.

## Numbers

Method: the same as stage B. The CAD solids on the real frame give `mass.toml`; `work/sim_check.py`
runs the simulator's gains, poles, delay margin and pushes on it; `shell-v2/sim_trade.py` runs the
same at `max_accel_m_s2 = 4.5` (a copy of `params.toml`; the real one is unchanged).

| | Stage B | A LANTERN | B SOLAR | C FIELD |
|---|---|---|---|---|
| Body (everything that tilts) | 1319 g | 1339 g | 1344 g | 1378 g |
| Centre of mass above the axle | 41.8 mm | 41.6 mm | 42.5 mm | 44.2 mm |
| Static lean (CoM off the axle) | | -0.27 deg | -0.15 deg | -0.38 deg |
| Body inertia about the axle | | 6.09 g m2 | 6.36 g m2 | 6.82 g m2 |
| Unstable pole | 6.18 rad/s | 6.19 rad/s | 6.18 rad/s | 6.20 rad/s |
| Gains K (tilt, rate, position, speed) | | -40.9, -5.18, -23.3, -20.3 | -41.1, -5.24, -23.3, -20.3 | -41.5, -5.30, -23.3, -20.1 |
| Closed-loop poles (rad/s) | -21.3, -10.5, -1.55 +-1.36j | -21.4, -10.5, -1.55 +-1.36j | -21.1, -10.5, -1.56 +-1.37j | -20.7, -10.6, -1.58 +-1.38j |
| Delay margin | 9 periods | 9 periods | 9 periods | 9 periods |
| Standard push (0.25 N s at 80 mm): peak tilt, settles in | 7.5 deg, 1.1 s | 7.4 deg, 1.14 s | 7.3 deg, 1.13 s | 6.8 deg, 1.12 s |
| Standard push: peak torque, step rate | 0.119 N m, 2648 /s | 0.121 N m, 2616 /s | 0.117 N m, 2577 /s | 0.119 N m, 2456 /s |
| Same push with stage B's gains left in | | no fall, 9.6 deg | no fall, 9.6 deg | no fall, 9.3 deg |
| Largest push at 80 mm in the torque budget | 0.59 N s | 0.59 N s | 0.60 N s | 0.62 N s |
| Largest push at 150 mm | 0.18 N s | 0.17 N s | 0.18 N s | 0.19 N s |
| Torque per motor at 5 m/s2 (of 0.189 N m) | 0.173 (92 %) | 0.175 (93 %) | 0.175 (93 %) | 0.179 (95 %) |
| At 4.5 m/s2: torque, largest push 80 / 150 mm | | 0.157 (83 %), 0.55 / 0.17 N s | 0.158 (84 %), 0.55 / 0.18 N s | 0.161 (85 %), 0.57 / 0.19 N s |
| Parked forward / back (rest angle) | 56.8 / 53.7 deg | 56.8 / 53.7 deg | 56.8 / 53.7 deg | 56.8 / 53.7 deg |
| Next part to touch the floor (fwd / back) | | 84.8 / 84.8 deg | 80.8 / 78.8 deg | 83.6 / 81.6 deg |
| Printed shell parts | | 297 g, 45 pieces | 301 g, 42 pieces | 330 g, 47 pieces |
| Shell hardware (screws, inserts, loom) | | 55 g | 56 g | 61 g |
| Optional voice box | | 6 g | 6 g | 6 g |

All three pass the stage B checks with nothing found: no part touches another or the frame,
nothing within 3 mm of the wheels' sweep, the battery slides out, the USB plug's path is clear,
every part fits the 200 x 200 mm bed, the arms carry the fall
(safety 2.0 or more) and rest on the hand pads forward and the skid backward. The head's underside
stays at stage B's height (204 mm) over the kill switch, so the switch keeps stage B's free space
above the rocker; that was not checked again separately.

**The budget.** 1320 g and 42 mm. A is 19 g over and under on CoM; B is 24 g and 0.5 mm over; C is
58 g and 2.2 mm over. At `max_accel_m_s2` 5.0 the torque the simulator asks for rises from 92 %
(stage B) to 93 % (A, B) and 95 % (C) of the derated 0.189 N m, which is itself a `[measure]`
guess. The trade, if a concept is chosen as it stands: set `max_accel_m_s2` to 4.5 and the torque
falls to 83 to 85 %, the delay margin stays 9 periods, and the largest push at 80 mm falls by
about 8 % (to 0.55 to 0.57 N s, still nearly twice the bare frame's 0.33). The cost is a slower
top acceleration, about 10 %. Trimming instead is not cheap: the accessories are light (antenna,
sensor pod and loom together 4 to 7 g), so the excess is in the bigger torso,
head and armour. Reaching 1320 g means thinner walls or a smaller head; that was not computed here.

## What each one costs

- **A LANTERN**: the most cutting (hex lattice through the torso and the chest); the torso
  prints crown down with the 45-degree facets self-supporting. Three layer-swap parts (plates,
  hazard tag), seven inlay parts (band pieces, pauldrons, covers, rings). About 40 M2 button
  heads. Spools: white PLA+ 90 g, white PETG 81 g, orange 34 g, black 79 g.
- **B SOLAR**: the simplest to print (ribs and holes, no lattice); the solar panels need two
  colours by layer swap, the goggle rims and sun discs are inlays. Four layer-swap parts. About 44
  M2. Its round porthole and sunrise are the shapes CadQuery draws least well: faceted circles
  and hard edges where a solarpunk object wants soft blends (see Fusion, below).
- **C FIELD**: the most parts and the most mass (47 pieces, 330 g printed) and the most screws
  (about 48 M2, plus two M3 x 40 through the handle posts into the back bumper inserts, in place of
  the neck foot's two M3 x 8 [measure]). Armour is a skin with a 0.3 mm gap to the core, so the
  core can be printed in black and the armour in white without a swap. Five layer-swap parts
  (plates, two stencilled skirts, chevrons). Two 22 cm lengths of 8 mm split loom, bought.

## What Fusion 360 would add

CadQuery builds every part here from planes, extrusions and booleans, which suits faceted,
armoured, hexagonal shapes (A and C) and is weakest at soft forms (B). Fusion would add:
variable-radius fillets and G2 blends where facets meet (A's prow, B's brim, C's helmet), true
lofted and swept surfaces (a sleeve that follows a curved path, a brim that wraps the head, leaf
fenders with a real camber), surface patterns on curved faces (the hex lattice and the sunrise on
a curved chest instead of a flat one), and T-spline forms for the sprout and the pauldrons. The
CAD here is exact for fit, mass and print; a Fusion pass would change the look, not the numbers,
if it keeps the same envelopes (head, torso and fenders within the boxes in `shell-v2/base.py`).

## Not done

No part has been printed and nothing has been weighed. The speaker and buzzer pockets, the M3 x 40
handle screws and the loom lengths are `[measure]`. Choosing a concept means moving its parts into
`hardware/cad/` and regenerating (`hardware/cad/cad.sh && cd sim && uv run estel codegen`), which
this stage did not do.
