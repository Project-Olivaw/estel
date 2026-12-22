# Bill of materials

The robot has not been built. "Owned" and "in transit" come from the Olivaw hardware pool
(`roadmap/hardware-pool.md`, reconciled with the orders on 2026-12-20); the rest has to be bought. Every size marked `[measure]` in `params.toml` is a typical value for the part,
to be replaced by a caliper reading when the part is on the bench.

## Owned

| Part | Qty | Notes |
| --- | --- | --- |
| ESP32 DevKit V1 (ESP32-WROOM-32D, 30 pin) | 1 | The controller. Classic ESP32: Bluetooth LE, two cores, FPU |
| GY-6500 module (MPU-6500) | 1 | Gyro and accelerometer over I2C, address 0x68 |
| Prototype board, double sided, about 70 x 90 mm | 1 | From the ELEGOO kit of 32. Carries the ESP32, both drivers and the buck. `[measure]`: the kit has several sizes |
| MP1584EN buck module, 5 V version | 1 | Of the five on the bench. Pack voltage down to 5 V for the ESP32. Check the output reads 5.0 V with the multimeter **before** connecting the ESP32 |
| Pin headers, 2.54 mm, female | about 80 pins | So that no module is soldered down |
| Hook-up wire, heat shrink 5:1 | | |
| M3 x 8 screws | 16 | See "Fasteners" |
| M3 x 10 screws | 14 | |
| M3 heat-set inserts, about 5.7 mm long | 22 | `[measure]` the outer diameter: the holes are 4.0 mm |
| M3 washers | 4 | |
| M2 x 4 self-tapping screws | 2 | For the IMU. Double-sided tape works too |
| Filament: orange ELEGOO PLA+, black PETG, black TPU 95A | 49 g, 65 g, 75 g | Estimates from `CAD_REPORT.md`; which part on which spool: "To print" |

Tools on the bench, none of them part of the robot: the Fanttik T1 Max soldering iron and its
silicone mat, lead-free solder Sn99.3Cu0.7 0.8 mm with flux core (it melts at 227 °C, not the 217 °C
of the listing; run the iron at about 350 °C, and about 220 °C for the heat-set inserts), the
AstroAI multimeter, the HiLetgo USB logic analyser (the step pulse test), the VCELINK wire stripper
(14 to 24 AWG), the Creality Ender-3 V3 KE, and the B3 balance charger (2S to 3S, no storage mode).

## In transit

| Part | Qty | Notes |
| --- | --- | --- |
| LiPo 3S 2200 mAh 95C, XT60 (OVONIC, LiHV) | 1 of the 2 ordered | 13.05 V full, 11.4 V nominal. The tray is sized for 106 x 35 x 26 mm `[measure]`; the makerkit's model of this pack is 105 x 33 x 21 mm and 168 g. The car's 3S 3300 mAh (137 mm long) does not fit the tray |
| White ELEGOO Rapid PETG, 2 x 2 kg | 116 g | The body: side plates, tray, deck. Arrives about 29 December |

## To print

Nine parts, twelve prints. Print the `fit_hub` test piece first: it checks the D-bore on the real
shaft before two wheels are printed. Orientation and estimated mass are in
[`cad/CAD_REPORT.md`](cad/CAD_REPORT.md). The colours follow the Olivaw brand: a white body, orange
for the parts that show, black for what turns and what touches the ground.

| Part | Qty | Spool | Notes |
| --- | --- | --- | --- |
| `fit_hub` | 1 | Black PETG (owned) | Test piece for the shaft fit. Not part of the robot |
| `side_plate` | 2 | White ELEGOO Rapid PETG (in transit) | Motor mount and frame side |
| `battery_tray` | 1 | White ELEGOO Rapid PETG (in transit) | Lower cross member, flat on top so the pack slides out; the IMU screws under it |
| `deck` | 1 | White ELEGOO Rapid PETG (in transit) | Middle cross member; carries the board |
| `top_plate` | 1 | Orange ELEGOO PLA+ (owned) | Top cross member, with the switch cut-out |
| `board_clamp` | 2 | Orange ELEGOO PLA+ (owned) | Hold the prototype board on the deck |
| `bumper` | 2 | Black TPU 95A (owned) | On the top plate, front and back: what the robot lands on |
| `wheel` | 2 | Black PETG (owned) | D-bore hub and rim in one piece |
| `tyre` | 2 | Black TPU 95A (owned) | Printed 1 mm under size, stretched over the rim |

Black PETG works for the body too, if the white has not arrived: the brand's rule for that case is a
black body with the orange parts unchanged.

## To buy

No part number is given on purpose: these are generic parts and listings change. Prices are not
quoted because none was checked.

| Part | Qty | Why, and what to check |
| --- | --- | --- |
| NEMA 17 stepper, 34 to 40 mm body, 1.5 to 2 A, 5 mm D-shaft | 2 | The actuators. Holding torque 0.40 N m or more. The model assumes 280 g each `[measure]` |
| TMC2209 driver module (step-stick) with UART pin | 2 | Current and microstepping are set over UART. Read the sense resistor value printed on the board `[measure]` (110 mOhm assumed) |
| Electrolytic capacitor 470 uF, 25 V or more | 2 | One across VM and GND at each driver. A driver without it can be destroyed by the supply spike |
| Fuse holder with 5 A blade fuse | 1 | Between the battery and everything else |
| Rocker switch, snap-in, 13 x 20 mm cut-out, 6 A or more | 1 | `[measure]` the body before printing `top_plate` |
| XT60 female pigtail | 1 | To the battery |
| Hook-and-loop strap, 20 mm wide, about 250 mm | 2 | Hold the battery on the tray |
| Resistors: 10 kOhm, 1 kOhm, 100 kOhm, 22 kOhm | 1 each | EN pull-up, UART series resistor, battery divider |
| 3S LiPo cell alarm | 1 | A second, independent warning for a low cell |
| LiPo-safe charging bag | 1 | The B3 balance charger on the bench handles 3S; it has no storage mode, so leave an unused pack at about 11.4 V |

Planned, not needed for the first build:

| Part | Qty | Why |
| --- | --- | --- |
| AS5600 magnetic encoder with magnet | 1 | Ground truth for the tilt filters on a pivot rig ([derivation 04](../docs/derivations/04-tilt-filters.md)) |
| ICM-42688-P module | 1 | The IMU the roadmap names. The firmware supports the MPU-6500 only |

## Fasteners

| Fastener | Qty | Where |
| --- | --- | --- |
| M3 x 8 | 8 | Motors to the side plates (four each), into the motor's own thread |
| M3 x 8 | 4 | Board clamps to the deck |
| M3 x 8, with washer | 4 | Bumpers to the top plate |
| M3 x 10 | 12 | Side plates to the three cross members (two per joint) |
| M3 x 10 | 2 | Wheel set screws, onto the flat of the shaft |
| M3 heat-set insert | 12 | Ends of the three cross members |
| M3 heat-set insert | 4 | Deck, for the board clamps |
| M3 heat-set insert | 4 | Top plate, for the bumpers |
| M3 heat-set insert | 2 | Wheel hubs, radial |
| M2 x 4 self-tapping | 2 | IMU under the battery tray |

## The Companion shell (manual chapter F)

A variant fitted after the bare robot balances and has been measured (`[shell] fitted` in
`params.toml`, see [`docs/design/2026-12-redesign.md`](../docs/design/2026-12-redesign.md)). The
battery tray already carries the four door bosses and the wheel hubs the three cover pilots, so the
bare frame needs no reprint. Files in `cad/step/shell/` and `cad/stl/shell/`; orientation, size
and mass of every part in [`cad/CAD_REPORT.md`](cad/CAD_REPORT.md).

| Part | Qty | Spool | Notes |
| --- | --- | --- | --- |
| `torso` | 1 | White ELEGOO PLA+ (ordered, about 21 December) | Crown down. Held by the arms, no screws of its own |
| `head` | 1 | White ELEGOO PLA+ | Crown down |
| `arm` | 2 | White ELEGOO Rapid PETG (in transit) | The forward parking stand. PETG for toughness in a fall |
| `backpack` | 1 | White ELEGOO Rapid PETG | The backward parking stand and the back panel |
| `shoulder_plate` | 2 | Black PETG (owned) | Carries the arm; replaces the deck and top-plate screws on its side |
| `neck` | 1 | Black PETG (owned) | On the bumper inserts; the switch moves to its roof |
| `battery_door` | 1 | Black ELEGOO PLA+ (ordered, about 23 December) | Two screws; the pack still slides out to the front |
| `face` | 1 | Black ELEGOO PLA+ | Carries the two OLED eyes |
| `name_plate`, `model_plate` | 1 each | Black PLA+, orange PLA+ from 1.6 mm | Pause at 1.6 mm (after layer 8 with 0.2 mm layers) and swap to orange |
| `wheel_cover`, `eye_frame` | 2 each | Orange ELEGOO PLA+ (owned) | |
| `shoulder_cap`, `elbow_cap`, `ear` | 2 each | Ice blue ELEGOO PLA matte (ordered, about 28 to 31 December) | |
| `hand_pad`, `skid` | 2, 1 | Black TPU 95A (owned) | Where it lands |

Filament, estimated: 95 g white PLA+, 33 g black PLA+, 81 g white PETG, 41 g black PETG, 21 g
orange PLA+, 7 g ice blue PLA, 4 g TPU.

| Bought part or fastener | Qty | Notes |
| --- | --- | --- |
| SSD1306 0.96 inch I2C OLED | 2 | The two spares of the six owned. Move the right eye's address resistor (0x3D) |
| M3 x 16 | 8 | Shoulder plates, through the frame into the deck and top-plate inserts. The M3 x 10 they replace are kept |
| M3 x 10 | 6 | Arms into the shoulder plates (4), backpack (2) |
| M3 x 8 | 13 | Neck foot (4), face chin (3), head (4), battery door (2) |
| M3 heat-set insert | 15 | Shoulder plates (4), battery tray door bosses (4), neck flange (3), head (4) |
| M2 x 4 | 8 | The OLEDs onto the face's posts. `[measure]` how many the bench has |
| M2 countersunk, 10 mm | 6 | Wheel covers into the hub pilots. From the Taiss M2 to M5 kit (arrives about 30 December): check its M2 lengths, 9 to 11 mm work |
| Four-wire lead, about 250 mm | 1 | The eyes to GPIO 18 and 19 |

The two bumpers and their four M3 x 8 come off when the shell goes on (the hands and the backpack
take the falls); keep them for the bare robot.
