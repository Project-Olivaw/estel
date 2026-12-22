"""Manual content, chapter F: the Companion shell, bolted on once the bare robot balances.
The parts and the checks are in hardware/cad/shell*.py; the decision in docs/design/2026-12-redesign.md."""

CATALOG = {
    "M3x16": ("M3 x 16", 16), "M2cs": ("M2 x 10 countersunk", "part-sh_m2cs"),
    "torso": ("torso", "part-sh_torso"), "door": ("battery door", "part-sh_battery_door"),
    "pack": ("backpack", "part-sh_backpack"), "skid": ("skid", "part-sh_skid"),
    "shoulder": ("shoulder plate", "part-sh_shoulder_plate"), "arm": ("arm", "part-sh_arm"),
    "pad": ("hand pad", "part-sh_hand_pad"), "scap": ("shoulder cap", "part-sh_shoulder_cap"),
    "ecap": ("elbow cap", "part-sh_elbow_cap"), "cover": ("wheel cover", "part-sh_wheel_cover"),
    "neck": ("neck", "part-sh_neck"), "head": ("head", "part-sh_head"), "face": ("face", "part-sh_face"),
    "eyeframe": ("eye frame", "part-sh_eye_frame"), "ear": ("ear", "part-sh_ear"),
    "nameplate": ("name plate", "part-sh_name_plate"), "modelplate": ("model plate", "part-sh_model_plate"),
    "oled": ("SSD1306 0.96 inch OLED", "part-sh_oled"),
}

BLOCKS = [
    ("h", "F  Companion shell"),
    ("img", "hero-shell", 0.62),
    ("p", "A head with two OLED eyes on a neck, a white torso, arms that hang outside the wheels and a backpack. "
          "It is a variant: every part bolts on, nothing of the frame is reprinted, and the robot of chapters A "
          "to E stays a working robot without it. **Build the bare robot first**, bring it up and let it balance "
          "([`docs/04-bring-up.md`](../04-bring-up.md)), and measure its model ([`docs/06-tune.md`](../06-tune.md)). "
          "Then fit the shell, regenerate the gains and measure again."),
    ("p", "The shell does a job besides the looks: the arms are the forward parking stand and the backpack the "
          "backward one. The firmware cuts the motors at 45 degrees; the CAD says the robot then comes to rest on "
          "the hand pads at about 57 degrees forward and on the backpack's skid at about 54 degrees backward, and "
          "stays there."),
    ("warn", "The shell adds about 260 g and lifts the centre of mass about 15 mm. The gains of the bare robot are "
             "not the gains of this one. Set `fitted = true` under `[shell]` in `hardware/params.toml`, run "
             "`hardware/cad/cad.sh`, then `uv run pendulo codegen` and `uv run pendulo report --write` in `sim/`, "
             "and flash again. Measured `[identified]` values belong to the robot they were measured on: measure "
             "them again with the shell on."),
    ("h", "Shell parts"),
    ("p", "White PLA+ for the torso and the head, white PETG for the arms and the backpack, black PETG for the "
          "parts that carry load next to the frame, black PLA+ for the face and the battery door, orange PLA+ "
          "for the eye frames and the wheel covers, ice blue PLA for the caps and the ears, black TPU where it "
          "meets the floor. Orientation and mass of each part: [`hardware/cad/CAD_REPORT.md`]"
          "(../../hardware/cad/CAD_REPORT.md)."),
    ("parts", [(1, "torso"), (1, "door"), (1, "pack"), (1, "skid"), (2, "shoulder"), (2, "arm"), (2, "pad"),
               (2, "scap"), (2, "ecap"), (2, "cover"), (1, "neck"), (1, "head"), (1, "face"), (2, "eyeframe"),
               (2, "ear"), (1, "nameplate"), (1, "modelplate"), (2, "oled")]),
    ("note", "**The two plates are two colours from one nozzle.** Print them black, face up, and pause the print "
             "at 1.6 mm (with 0.2 mm layers: after layer 8, before layer 9). Change to orange and resume: the "
             "raised letters come out orange on a black plate."),
    ("p", "Hardware for the shell: 8 M3 x 16, 6 M3 x 10, 13 M3 x 8, 15 heat-set "
          "inserts, 8 M2 x 4 for the eyes, 6 M2 countersunk for the wheel covers, about 250 mm of four-wire lead "
          "for the eyes, and glue for the plates and the elbow caps."),

    ("step", "F1", "Inserts: shoulder plates and battery tray", "", [(8, "insert")], "f1",
     "Two inserts into each shoulder plate's round boss, from the outside. Four into the bosses under the "
     "battery tray, two at the front and two at the back, pressed in horizontally: take the battery out and lay "
     "the robot on its back, then on its front.", 7.0),
    ("step", "F2", "Inserts: neck and head", "", [(7, "insert")], "f2",
     "Three into the neck's flange, from above. Four into the head's corner bosses, from below (the head lies "
     "on its crown).", 7.0),
    ("step", "F3", "Neck and switch", "", [(1, "neck"), (4, "M3x8")], "f3",
     "Take off the two bumpers (four M3 x 8 and their washers) and push the switch out of the top plate. Set "
     "the neck on the top plate, its foot over the four bumper inserts, and put in four M3 x 8 without "
     "washers. Thread the switch wires up through the hollow pedestal and click the switch into the pedestal's "
     "roof.", 8.5),
    ("note", "The switch moves up about 30 mm: lengthen its wires if they are tight."),
    ("step", "F4", "Shoulder plates", "x 2", [(1, "shoulder"), (4, "M3x16")], "f4",
     "On one side, take out the four M3 x 10 of the deck and the top plate, two at a time so the frame keeps "
     "its shape. Lay the shoulder plate on the side plate, its round boss outwards and up, and screw it on with "
     "four M3 x 16 through its bosses into the same inserts. Keep the M3 x 10: the bare robot needs them again.",
     9.0),
    ("step", "F5", "Torso", "", [(1, "torso")], "f5",
     "Lower the torso over the neck until it rests on the frame. The pedestal comes through the hole in its "
     "crown, the shoulder bosses sit behind the two round holes in its sides. Nothing screws the torso on: the "
     "arms hold it.", 9.5),
    ("step", "F6", "Arms", "x 2", [(1, "arm"), (1, "pad"), (1, "ecap"), (1, "scap"), (2, "M3x10")], "f6",
     "Stretch a hand pad over the hand, its open side towards the elbow, and glue an elbow cap into the elbow. "
     "Push the arm's hub through the torso's hole until the square tenon drops into the pocket of the shoulder "
     "boss and the flange presses the torso. Two M3 x 10 through the arm into the boss's inserts. Press the "
     "shoulder cap in: its two pegs go into the screw counterbores.", 10.0),
    ("step", "F7", "Battery door and backpack", "", [(1, "door"), (2, "M3x8"), (1, "pack"), (1, "skid"),
                                                     (2, "M3x10")], "f7",
     "Put the battery back. The battery door goes on the front: its two lips hook under the deck's front edge, "
     "two M3 x 8 into the front bosses. Push the skid's three pegs into the backpack, then screw the backpack "
     "to the back bosses with two M3 x 10 down its two tubes.", 9.0),
    ("note", "The battery comes out to the front as before: two screws and the door."),
    ("step", "F8", "Eyes", "", [(1, "face"), (2, "oled"), (8, "M2"), (2, "eyeframe")], "f8",
     "On one OLED module, move the address resistor on the back from 0x78 to 0x7A (the module then answers at "
     "0x3D instead of 0x3C): that one is the right eye. Solder four wires to each module, the two in parallel. "
     "Screw them onto the four posts behind each eye window, header up, with M2 x 4. Glue the orange eye "
     "frames into their recesses on the front.", 8.5),
    ("note", "Check your module before moving anything: some boards mark the address differently, some have no "
             "resistor to move. Two modules on one bus need two addresses."),
    ("step", "F9", "Face and head", "", [(3, "M3x8"), (1, "head"), (2, "ear"), (4, "M3x8")], "f9",
     "Feed the eye wires down the neck and out through the switch cut-out to the board (VCC, GND, SDA to "
     "GPIO 18, SCL to GPIO 19). Set the face's chin on the neck's flange, three M3 x 8 from above. Lower the "
     "head over the face and screw it from under the chin with four M3 x 8: use the short end of the 2 mm key. "
     "Press the two ears into the sides.", 11.5),
    ("step", "F10", "Wheel covers and plates", "", [(2, "cover"), (6, "M2cs"), (1, "nameplate"), (1, "modelplate")],
     "f10",
     "A cover into each wheel, three countersunk M2 into the pilots in the hub's end. To reach the wheel's set "
     "screw later, take the cover off. Glue the PÉNDULO plate into the recess on the chest and the PROJECT "
     "OLIVAW plate into the one on the back.", 10.0),
    ("note", "The M2 countersunk screws are 10 mm in the CAD: 7 mm through the cover and 3 of the hub's 5 mm "
             "pilot. Shorter than 9 mm holds too little and 12 mm bottoms out: check the lengths in your kit."),
    ("good", "**Good:** the wheels turn freely and touch nothing; tilted by hand, the robot rests on the two hand "
             "pads forward and on the skid backward, and stays there with the motors off; the switch and the "
             "ESP32's USB socket can be reached."),
    ("img", "s-back", 0.5),
    ("p", "Then regenerate and flash as in the warning at the start of this chapter, and repeat "
          "[`docs/04-bring-up.md`](../04-bring-up.md) step 7, the tether through the two holes in the torso's crown. The eyes need "
          "firmware that is not written yet: the wiring above leaves them dark."),
]
