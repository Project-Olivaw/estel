# Péndulo: assembly manual

**Juan Manuel Young Hoyos** · [@Youngermaster](https://github.com/Youngermaster) · Project Olivaw

[This robot](https://github.com/Project-Olivaw/pendulo) · [Build guide](https://github.com/Project-Olivaw/pendulo/tree/master/docs) · [Project Olivaw](https://github.com/Project-Olivaw)

PDF version: [pendulo-assembly-manual.pdf](pendulo-assembly-manual.pdf)

<p align="center"><img src="img/hero.png" width="640"></p>

Two NEMA 17 steppers, two TMC2209 drivers, an IMU and an ESP32 in a printed frame that stands on two wheels. 13 printed pieces and one test piece, 30 M3 screws, 22 heat-set inserts; chapter F adds the Companion shell, 25 more printed pieces. The robot in these pictures has not been built yet: the manual is drawn from the CAD so the build finds its mistakes on paper first.

> **Warning.** **This robot has not been built.** Every picture is drawn from the CAD, and every step is the plan, not a record. The motors and drivers are not bought yet and their sizes are typical values. Measure your parts first ([`docs/01-parts.md`](../01-parts.md)), and expect to correct this manual.

## How this manual works

A fit test, then five small builds. Do them in this order.

<p align="center"><img src="img/map.png" width="74%"></p>

|  | Build | What you make |
| --- | --- | --- |
| **T** | Fit test | one small print that proves the wheel fits the motor shaft |
| **A** | Inserts | 22 heat-set inserts in five printed parts |
| **B** | Wheels | two wheels with their tyres |
| **C** | Deck | the wired board clamped on the deck |
| **D** | Frame | motors, IMU, three cross members between two side plates, bumpers, switch |
| **E** | Finish | battery, straps, wheels |

In every picture the **coloured** parts are the ones you add in that step. **Pale** parts are already there. A blue arrow shows the way a part goes on.

Screws are colour-coded by length in the pictures (real ones are all the same colour):

| Screw | Colour in the pictures |
| --- | --- |
| M3 x 8 | blue |
| M3 x 10 | purple |
| M3 x 16 | yellow |

Yellow cylinders are heat-set inserts, light grey discs are washers.

## Parts

Printed parts. The number is how many you need. The body is white PETG, the top plate and the clamps orange PLA+, the wheels black PETG, tyres and bumpers black TPU. Files, spools and print orientation: [`hardware/bom.md`](../../hardware/bom.md) and [`hardware/cad/CAD_REPORT.md`](../../hardware/cad/CAD_REPORT.md).

| <img src="img/part-side_plate.png" width="150"> | <img src="img/part-battery_tray.png" width="150"> | <img src="img/part-deck.png" width="150"> | <img src="img/part-top_plate.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** side plate | **1 x** battery tray | **1 x** deck | **1 x** top plate |

| <img src="img/part-board_clamp.png" width="150"> | <img src="img/part-bumper.png" width="150"> | <img src="img/part-wheel.png" width="150"> | <img src="img/part-tyre.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** board clamp | **2 x** bumper | **2 x** wheel | **2 x** tyre |


Bought parts. The board is the prototype board with the ESP32, both TMC2209 drivers, the buck module and the two capacitors, wired and tested on the bench as in [`docs/02-wiring.md`](../02-wiring.md) and [`docs/04-bring-up.md`](../04-bring-up.md), steps 1 to 5.

| <img src="img/part-motor.png" width="150"> | <img src="img/part-board.png" width="150"> | <img src="img/part-imu.png" width="150"> | <img src="img/part-switch.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** NEMA 17 motor | **1 x** wired board | **1 x** GY-6500 IMU | **1 x** rocker switch |

| <img src="img/part-battery.png" width="150"> |
| :---: |
| **1 x** 3S battery |


| Hardware | Qty | Where |
| --- | --- | --- |
| M3 x 8 | 16 | 8 motor screws, 4 board clamp screws, 4 bumper screws |
| M3 x 10 | 14 | 12 through the side plates, 2 wheel set screws |
| M3 washer | 4 | under the bumper screws |
| M3 heat-set insert | 22 | see Inserts |
| M2 x 4 self-tapping screw | 2 | IMU |
| 20 mm hook-and-loop strap | 2 | battery |
| Tools |  | 2 mm hex key, soldering iron, multimeter, calipers, small cross-head screwdriver |

## T  Fit test

### T1  The hub on the shaft  (`fit_hub`, black PETG)

**You need:** 1 x NEMA 17 motor

<p align="center"><img src="img/t1.png" width="640"></p>

Print `fit_hub` before anything else: ten minutes. Line up the flat in its bore with the flat on the motor shaft and push it on by hand.

> **Good:** it slides on with a light push, does not rock, and cannot turn on the shaft.

| If | Then | Change in `hardware/params.toml` |
| --- | --- | --- |
| it will not go on by hand | too tight | `wheel.bore_clearance_mm` from 0.10 to 0.15 |
| it rocks or turns on the shaft | too loose | `wheel.bore_clearance_mm` from 0.10 to 0.05 |
| the flat is in the wrong place | your shaft differs | measure it: `motor.shaft_flat_to_centre_mm` |

> After a change run `hardware/cad/cad.sh` and print `fit_hub` again. Print the wheels only when the test piece fits. The same piece is the place to practise one heat-set insert.

## A  Inserts

Iron at about 220 °C for PETG and 200 °C for PLA+. Set the insert on the hole, let its own weight and the heat do the work, stop when it is flush, and press the hot part flat on the table for a second so the insert ends up square. An insert that stands proud keeps two parts from closing.

### A1  Ends of the three cross members  (x 12)

**You need:** 12 x M3 insert

<p align="center"><img src="img/a1.png" width="640"></p>

Two inserts in each end of the top plate (orange, with the switch hole), the deck (with the four small pads) and the battery tray (with the strap slots). They go in along the length of the part, flush with the end face.

### A2  Deck: the clamp pads  (x 4)

**You need:** 4 x M3 insert

<p align="center"><img src="img/a2.png" width="640"></p>

One insert in each of the four pads on top of the deck, from above.

### A3  Top plate: the bumpers  (x 4)

**You need:** 4 x M3 insert

<p align="center"><img src="img/a3.png" width="640"></p>

One insert near each corner of the top face. The two large holes are for a tether and take no insert.

### A4  Wheel hub  (x 2)

**You need:** 1 x M3 insert

<p align="center"><img src="img/a4.png" width="640"></p>

One insert in the side of each hub, from inside the cup of the wheel. Go slowly: this one holds the set screw, and it must not close the bore. Look through the bore afterwards.

## B  Wheels

### B1  Tyre on the wheel  (x 2)

**You need:** 1 x wheel, 1 x tyre

<p align="center"><img src="img/b1.png" width="640"></p>

The tyre is printed 1 mm smaller than the rim. Warm it in your hands, hook one side over the low lip on the **outer** side of the wheel and work it round until it sits against the tall flange on the inner side.

> **Good:** the tyre sits flat all round and does not turn on the rim when you twist it by hand. If it does, a drop of cyanoacrylate under it in three places.

## C  Deck

### C1  Board on the deck

**You need:** 1 x deck, 1 x wired board

<p align="center"><img src="img/c1.png" width="640"></p>

Lay the wired board on the two ribs of the deck. The ESP32's USB socket points to the **left** side of the robot, the two drivers are at the **front**. Solder joints under the board must clear the ribs.

### C2  Two clamps

**You need:** 2 x board clamp, 4 x M3 x 8 (blue)

<p align="center"><img src="img/c2.png" width="640"></p>

A clamp over each long edge of the board, lip over the board, two M3 x 8 each. Snug, not hard: the clamp should hold the board without bending it.

> If your prototype board is not 70 x 90 mm, set `electronics.proto_x_mm` and `proto_y_mm` and rebuild the CAD before printing the deck and the clamps.

## D  Frame

### D1  Motor on a side plate  (x 2)

**You need:** 1 x side plate, 1 x NEMA 17 motor, 4 x M3 x 8 (blue)

<p align="center"><img src="img/d1.png" width="640"></p>

Stand a motor on its back, shaft up. Lower a side plate over it: the round boss of the motor fits the large hole. Turn the motor so that its cable leaves towards the **top** of the plate (the end with the long window). Four M3 x 8 into the motor's own threads. Do the same with the second plate: the two are identical.

> **Warning.** The motor's threads are about 4.5 mm deep. An M3 x 8 through the 5 mm plate uses 3 mm of them. A longer screw bottoms out and can damage the winding.

### D2  IMU under the battery tray

**You need:** 1 x battery tray, 1 x GY-6500 IMU, 2 x M2 x 4 screw

<p align="center"><img src="img/d2.png" width="640"></p>

Turn the battery tray upside down. Solder four wires to the IMU first (VCC, GND, SCL, SDA), about 120 mm long. The board goes on the centre line with the chip facing **away** from the tray and its two holes towards the front. Two M2 screws into the pilot holes, gently: they cut their own thread in 2.4 mm of plastic.

> The firmware assumes the chip's X arrow points to the front of the robot. If your module is printed differently, mount it as it fits and correct `imu.forward_axis` and `imu.up_axis` in `params.toml`. Step 2 of the bring-up checks the sign. The pilot holes are typical values `[measure]`: if your board's holes do not line up, hold it with double-sided tape.

### D3  Left side plate

**You need:** 6 x M3 x 10 (purple)

<p align="center"><img src="img/d3.png" width="640"></p>

Stand the top plate, the deck and the battery tray on their right-hand ends, in that order, all with their top faces the same way. The top plate's corner blocks point **down** into the robot, like the tray's; the deck's point up. Lower the left plate with its motor over them and put in six M3 x 10. Leave them one turn loose.

### D4  Right side plate

**You need:** 6 x M3 x 10 (purple)

<p align="center"><img src="img/d4.png" width="640"></p>

Turn it over onto the left plate, with the motor shaft hanging over the edge of the table. Feed the motor cables and the IMU wires up through the notches of the tray and the deck. Lower the right plate, six M3 x 10. Stand the frame on a flat table and tighten all twelve.

> **Good:** the frame does not rock on the table and the two motor shafts are on one line: a ruler laid along one shaft points at the other.

### D5  Bumpers and switch

**You need:** 2 x bumper, 4 x M3 x 8 (blue), 4 x M3 washer, 1 x rocker switch

<p align="center"><img src="img/d5.png" width="640"></p>

A bumper on the front edge and one on the back edge of the top plate, nose down over the edge, two M3 x 8 with washers each. TPU creeps under a screw head: stop when the washer starts to sink in. Push the switch into its cut-out from above until it clicks, with its wires already soldered.

> If the switch is loose or will not go in, measure its body and set `frame.switch_cutout_x_mm` and `switch_cutout_y_mm`. The top plate is a short print.

## E  Finish

### E1  Battery

**You need:** 1 x 3S battery

<p align="center"><img src="img/e1.png" width="640"></p>

Slide the pack onto the tray from the front, long side first, until it is centred between the strap slots. There is 12 mm at each end for the leads. Do not connect it yet.

### E2  Two straps

<p align="center"><img src="img/e2.png" width="640"></p>

A strap through each pair of slots, round the pack, pulled firm. The pack must not slide when you shake the robot: a pack that moves changes the balance point.

### E3  Wheels  (x 2)

**You need:** 1 x wheel, 1 x M3 x 10 (purple)

<p align="center"><img src="img/e3.png" width="640"></p>

Push a wheel on each shaft, flat to flat, until the hub is 3 mm from the side plate (a 3 mm hex key laid against the plate is the gauge). Tighten the M3 x 10 set screw onto the flat of the shaft.

> **Good:** each wheel spins freely by hand with the power off, does not touch the screw heads on the plate, and cannot turn on its shaft.

## Before you switch on

<p align="center"><img src="img/done.png" width="62%"></p>

Connect the motors to the drivers, the IMU to the board and the switch and fuse between the battery and the board, as in [`docs/02-wiring.md`](../02-wiring.md). Then, before the battery is plugged in:

| Check | How |
| --- | --- |
| Nothing rubs | spin each wheel by hand: at least two free turns |
| Nothing is loose | shake the robot: no rattle, the pack does not move |
| No wire near a wheel | motor cables tied to the frame, nothing hangs below the tray |
| Switch is off | then plug in the battery |
| Tether | a string through the two large holes in the top plate, held slack in your hand |

> **Warning.** Never plug or unplug a motor while its driver has power: it destroys the driver. Charge the pack out of the robot, in a LiPo bag, on a balance charger.

Next: [`docs/04-bring-up.md`](../04-bring-up.md), from step 5.

## How it works

Three pictures of what the robot does once it runs. They are drawn from the model and the design, not from a build; the live versions are in `docs/figures/`.

<p align="center"><img src="img/fig-balance.png" width="80%"></p>

**It stands by driving under its fall.** A push tips the body forward; the controller turns the wheels forward faster than the body falls, which leans it back, then brings it home. See [the model](../derivations/01-model.md) and [the gains](../derivations/03-lqr.md).

<p align="center"><img src="img/fig-steps.png" width="80%"></p>

**The motors move one microstep per pulse.** The ESP32 sends a pulse on STEP for each microstep and holds DIR for the direction; the pack feeds the driver's VM pin with the 470 uF capacitor next to it. At 8 microsteps a turn is 1600 pulses. Bring-up step 6 checks this with a marked hub. See [the step derivation](../derivations/05-steps.md).

<p align="center"><img src="img/fig-tilt.png" width="80%"></p>

**It knows its tilt by mixing two sensors.** The gyro is fast but drifts; the accelerometer does not drift but jumps whenever the robot accelerates. The complementary filter takes the fast part of one and the slow part of the other. See [the filter derivation](../derivations/04-tilt-filters.md).

## F  Companion shell

<p align="center"><img src="img/hero-shell.png" width="62%"></p>

A head with two OLED eyes on a neck, a white torso, arms that hang outside the wheels and a backpack. It is a variant: every part bolts on, nothing of the frame is reprinted, and the robot of chapters A to E stays a working robot without it. **Build the bare robot first**, bring it up and let it balance ([`docs/04-bring-up.md`](../04-bring-up.md)), and measure its model ([`docs/06-tune.md`](../06-tune.md)). Then fit the shell, regenerate the gains and measure again.

The shell does a job besides the looks: the arms are the forward parking stand and the backpack the backward one. The firmware cuts the motors at 45 degrees; the CAD says the robot then comes to rest on the hand pads at about 57 degrees forward and on the backpack's skid at about 54 degrees backward, and stays there.

> **Warning.** The shell adds about 260 g and lifts the centre of mass about 15 mm. The gains of the bare robot are not the gains of this one. Set `fitted = true` under `[shell]` in `hardware/params.toml`, run `hardware/cad/cad.sh`, then `uv run pendulo codegen` and `uv run pendulo report --write` in `sim/`, and flash again. Measured `[identified]` values belong to the robot they were measured on: measure them again with the shell on.

## Shell parts

White PLA+ for the torso and the head, white PETG for the arms and the backpack, black PETG for the parts that carry load next to the frame, black PLA+ for the face and the battery door, orange PLA+ for the eye frames and the wheel covers, ice blue PLA for the caps and the ears, black TPU where it meets the floor. Orientation and mass of each part: [`hardware/cad/CAD_REPORT.md`](../../hardware/cad/CAD_REPORT.md).

| <img src="img/part-sh_torso.png" width="150"> | <img src="img/part-sh_battery_door.png" width="150"> | <img src="img/part-sh_backpack.png" width="150"> | <img src="img/part-sh_skid.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** torso | **1 x** battery door | **1 x** backpack | **1 x** skid |

| <img src="img/part-sh_shoulder_plate.png" width="150"> | <img src="img/part-sh_arm.png" width="150"> | <img src="img/part-sh_hand_pad.png" width="150"> | <img src="img/part-sh_shoulder_cap.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** shoulder plate | **2 x** arm | **2 x** hand pad | **2 x** shoulder cap |

| <img src="img/part-sh_elbow_cap.png" width="150"> | <img src="img/part-sh_wheel_cover.png" width="150"> | <img src="img/part-sh_neck.png" width="150"> | <img src="img/part-sh_head.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **2 x** elbow cap | **2 x** wheel cover | **1 x** neck | **1 x** head |

| <img src="img/part-sh_face.png" width="150"> | <img src="img/part-sh_eye_frame.png" width="150"> | <img src="img/part-sh_ear.png" width="150"> | <img src="img/part-sh_name_plate.png" width="150"> |
| :---: | :---: | :---: | :---: |
| **1 x** face | **2 x** eye frame | **2 x** ear | **1 x** name plate |

| <img src="img/part-sh_model_plate.png" width="150"> | <img src="img/part-sh_oled.png" width="150"> |
| :---: | :---: |
| **1 x** model plate | **2 x** SSD1306 0.96 inch OLED |


> **The two plates are two colours from one nozzle.** Print them black, face up, and pause the print at 1.6 mm (with 0.2 mm layers: after layer 8, before layer 9). Change to orange and resume: the raised letters come out orange on a black plate.

Hardware for the shell: 8 M3 x 16, 6 M3 x 10, 13 M3 x 8, 15 heat-set inserts, 8 M2 x 4 for the eyes, 6 M2 countersunk for the wheel covers, about 250 mm of four-wire lead for the eyes, and glue for the plates and the elbow caps.

### F1  Inserts: shoulder plates and battery tray

**You need:** 8 x M3 insert

<p align="center"><img src="img/f1.png" width="640"></p>

Two inserts into each shoulder plate's round boss, from the outside. Four into the bosses under the battery tray, two at the front and two at the back, pressed in horizontally: take the battery out and lay the robot on its back, then on its front.

### F2  Inserts: neck and head

**You need:** 7 x M3 insert

<p align="center"><img src="img/f2.png" width="640"></p>

Three into the neck's flange, from above. Four into the head's corner bosses, from below (the head lies on its crown).

### F3  Neck and switch

**You need:** 1 x neck, 4 x M3 x 8 (blue)

<p align="center"><img src="img/f3.png" width="640"></p>

Take off the two bumpers (four M3 x 8 and their washers) and push the switch out of the top plate. Set the neck on the top plate, its foot over the four bumper inserts, and put in four M3 x 8 without washers. Thread the switch wires up through the hollow pedestal and click the switch into the pedestal's roof.

> The switch moves up about 30 mm: lengthen its wires if they are tight.

### F4  Shoulder plates  (x 2)

**You need:** 1 x shoulder plate, 4 x M3 x 16 (yellow)

<p align="center"><img src="img/f4.png" width="640"></p>

On one side, take out the four M3 x 10 of the deck and the top plate, two at a time so the frame keeps its shape. Lay the shoulder plate on the side plate, its round boss outwards and up, and screw it on with four M3 x 16 through its bosses into the same inserts. Keep the M3 x 10: the bare robot needs them again.

### F5  Torso

**You need:** 1 x torso

<p align="center"><img src="img/f5.png" width="640"></p>

Lower the torso over the neck until it rests on the frame. The pedestal comes through the hole in its crown, the shoulder bosses sit behind the two round holes in its sides. Nothing screws the torso on: the arms hold it.

### F6  Arms  (x 2)

**You need:** 1 x arm, 1 x hand pad, 1 x elbow cap, 1 x shoulder cap, 2 x M3 x 10 (purple)

<p align="center"><img src="img/f6.png" width="640"></p>

Stretch a hand pad over the hand, its open side towards the elbow, and glue an elbow cap into the elbow. Push the arm's hub through the torso's hole until the square tenon drops into the pocket of the shoulder boss and the flange presses the torso. Two M3 x 10 through the arm into the boss's inserts. Press the shoulder cap in: its two pegs go into the screw counterbores.

### F7  Battery door and backpack

**You need:** 1 x battery door, 2 x M3 x 8 (blue), 1 x backpack, 1 x skid, 2 x M3 x 10 (purple)

<p align="center"><img src="img/f7.png" width="640"></p>

Put the battery back. The battery door goes on the front: its two lips hook under the deck's front edge, two M3 x 8 into the front bosses. Push the skid's three pegs into the backpack, then screw the backpack to the back bosses with two M3 x 10 down its two tubes.

> The battery comes out to the front as before: two screws and the door.

### F8  Eyes

**You need:** 1 x face, 2 x SSD1306 0.96 inch OLED, 8 x M2 x 4 screw, 2 x eye frame

<p align="center"><img src="img/f8.png" width="640"></p>

On one OLED module, move the address resistor on the back from 0x78 to 0x7A (the module then answers at 0x3D instead of 0x3C): that one is the right eye. Solder four wires to each module, the two in parallel. Screw them onto the four posts behind each eye window, header up, with M2 x 4. Glue the orange eye frames into their recesses on the front.

> Check your module before moving anything: some boards mark the address differently, some have no resistor to move. Two modules on one bus need two addresses.

### F9  Face and head

**You need:** 3 x M3 x 8 (blue), 1 x head, 2 x ear, 4 x M3 x 8 (blue)

<p align="center"><img src="img/f9.png" width="640"></p>

Feed the eye wires down the neck and out through the switch cut-out to the board (VCC, GND, SDA to GPIO 18, SCL to GPIO 19). Set the face's chin on the neck's flange, three M3 x 8 from above. Lower the head over the face and screw it from under the chin with four M3 x 8: use the short end of the 2 mm key. Press the two ears into the sides.

### F10  Wheel covers and plates

**You need:** 2 x wheel cover, 6 x M2 x 10 countersunk, 1 x name plate, 1 x model plate

<p align="center"><img src="img/f10.png" width="640"></p>

A cover into each wheel, three countersunk M2 into the pilots in the hub's end. To reach the wheel's set screw later, take the cover off. Glue the PÉNDULO plate into the recess on the chest and the PROJECT OLIVAW plate into the one on the back.

> The M2 countersunk screws are 10 mm in the CAD: 7 mm through the cover and 3 of the hub's 5 mm pilot. Shorter than 9 mm holds too little and 12 mm bottoms out: check the lengths in your kit.

> **Good:** the wheels turn freely and touch nothing; tilted by hand, the robot rests on the two hand pads forward and on the skid backward, and stays there with the motors off; the switch and the ESP32's USB socket can be reached.

<p align="center"><img src="img/s-back.png" width="50%"></p>

Then regenerate and flash as in the warning at the start of this chapter, and repeat [`docs/04-bring-up.md`](../04-bring-up.md) step 7, the tether through the two holes in the torso's crown. The eyes need firmware that is not written yet: the wiring above leaves them dark.

## About this manual

The pictures are drawn from `hardware/cad/pendulo-assembly.step` by the scripts in [`tools/`](tools/); the text lives in `tools/content_a.py` and `tools/content_b.py` and `tools/content_s.py`. To rebuild everything after a CAD change, run `./build.sh` in this folder.
