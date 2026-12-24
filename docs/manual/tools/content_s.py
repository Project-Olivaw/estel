"""Manual content, chapter F: the Lantern shell (concept A's body, concept C's head), bolted on once the bare
robot balances. The parts and the checks are in hardware/cad/shell*.py; the decision in
docs/design/2026-12-redesign-d.md."""

CATALOG = {
    "M3x16": ("M3 x 16", 16), "M2cs": ("M2 x 10 countersunk", "part-sh_m2cs"), "M2x6": ("M2 x 6", "part-sh_m2"),
    "torso": ("torso", "part-sh_torso"), "band": ("band, 3 pieces", "part-sh_band"),
    "bezel": ("window bezel", "part-sh_window_bezel"), "fender": ("fender", "part-sh_fender"),
    "belly": ("belly armour, band", "part-sh_belly"), "hazard": ("hazard stripe", "part-sh_hazard"),
    "door": ("battery door", "part-sh_battery_door"), "pack": ("backpack", "part-sh_backpack"),
    "skid": ("skid", "part-sh_skid"), "p1": ("stencil P1", "part-sh_stencil_p1"),
    "shoulder": ("shoulder plate", "part-sh_shoulder_plate"), "arm": ("arm", "part-sh_arm"),
    "pad": ("hand pad", "part-sh_hand_pad"), "pauldron": ("pauldron", "part-sh_pauldron"),
    "elbow": ("elbow joint", "part-sh_elbow_joint"), "ecap": ("elbow cap", "part-sh_elbow_cap"),
    "forearm": ("forearm plate", "part-sh_forearm"), "cover": ("wheel cover", "part-sh_wheel_cover"),
    "neck": ("neck", "part-sh_neck"), "visor": ("visor", "part-sh_visor"), "hood": ("lens hood", "part-sh_lens_hood"),
    "head": ("helmet", "part-sh_head"), "headband": ("head band", "part-sh_head_band"),
    "pod": ("lens pod and ring", "part-sh_lens_pod"), "antenna": ("antenna, socket, tip", "part-sh_antenna"),
    "e01": ("stencil E-01", "part-sh_stencil_e01"), "loom": ("split loom, 8 mm", "part-sh_sleeve"),
    "voice": ("voice box (optional)", "part-sh_voice_box"),
    "nameplate": ("name plate", "part-sh_name_plate"), "modelplate": ("model plate", "part-sh_model_plate"),
    "oled": ("SSD1306 0.96 inch OLED", "part-sh_oled"),
}

BLOCKS = [
    ("h", "F  The Lantern shell"),
    ("img", "hero-shell-color", 0.62),
    ("p", "A faceted white torso with hex-lattice panes and an orange band over the top, orange pauldrons on "
          "the arms, armour on the belly with a hazard stripe, and a low helmet with a black visor: two OLED eyes "
          "behind ice-blue lens hoods, a lens pod, a whip antenna. It is a variant: every part bolts or glues on, "
          "nothing of the frame is reprinted, and the robot of chapters A to E stays a working robot without it. "
          "**Build the bare robot first**, bring it up and let it balance "
          "([`docs/04-bring-up.md`](../04-bring-up.md)), and measure its model ([`docs/06-tune.md`](../06-tune.md)). "
          "Then fit the shell, regenerate the gains and measure again."),
    ("p", "The shell does a job besides the looks: the arms are the forward parking stand and the backpack the "
          "backward one. The firmware cuts the motors at 45 degrees; the CAD says the robot then comes to rest on "
          "the hand pads at about 57 degrees forward and on the backpack's skid at about 54 degrees backward, and "
          "stays there."),
    ("warn", "The shell adds about 265 g and lifts the centre of mass about 14 mm. The gains of the bare robot are "
             "not the gains of this one. Set `fitted = true` under `[shell]` in `hardware/params.toml`, run "
             "`hardware/cad/cad.sh`, then `uv run estel codegen` and `uv run estel report --write` in `sim/`, "
             "and flash again. Measured `[identified]` values belong to the robot they were measured on: measure "
             "them again with the shell on."),
    ("h", "Shell parts"),
    ("p", "White PLA+ for the torso, the helmet, the belly armour and the fenders; white PETG for the arms and the "
          "backpack; black PETG for the shoulder plates and the neck; black PLA+ for the visor, the battery door, "
          "the elbow joints, the forearm plates and the small black parts; orange PLA+ for the band, the pauldrons "
          "and the wheel covers; ice blue PLA for the lens hoods, the window bezels and the caps; black TPU where "
          "it meets the floor and for the antenna. Every part by colour, with the ready print files: "
          "[`hardware/bom.md`](../../hardware/bom.md) and [`hardware/print/`](../../hardware/print/PRINT.md)."),
    ("parts", [(1, "torso"), (1, "band"), (2, "bezel"), (2, "fender"), (1, "belly"), (1, "hazard"), (1, "door"),
               (1, "pack"), (1, "skid"), (1, "p1"), (2, "shoulder"), (2, "arm"), (2, "pad"), (2, "pauldron"),
               (2, "elbow"), (2, "ecap"), (2, "forearm"), (2, "cover"), (1, "neck"), (1, "visor"), (2, "hood"),
               (1, "head"), (1, "headband"), (1, "pod"), (1, "antenna"), (1, "e01"), (1, "loom"), (1, "voice"),
               (1, "nameplate"), (1, "modelplate"), (2, "oled")]),
    ("note", "**Five parts are two colours from one nozzle:** the two plates (orange letters on black), the hazard "
             "stripe (yellow on black) and the two stencils (black on white). Their ready files pause by "
             "themselves after the 1.2 mm base. Change the filament and resume: the "
             "raised letters and stripes come out in the second colour."),
    ("p", "Hardware for the shell: 8 M3 x 16, 6 M3 x 10, 13 M3 x 8, 15 heat-set inserts, 8 M2 x 4 for the eyes, "
          "6 M2 countersunk for the wheel covers, 24 M2 x 6 for the pauldrons, the elbow joints and the fenders, "
          "about 250 mm of 8 mm split loom and of four-wire lead for the eyes, and glue for the inlays."),

    ("step", "F1", "Inserts: shoulder plates and battery tray", "", [(8, "insert")], "f1",
     "Two inserts into each shoulder plate's round boss, from the outside. Four into the bosses under the "
     "battery tray, two at the front and two at the back, pressed in horizontally: take the battery out and lay "
     "the robot on its back, then on its front.", 7.0),
    ("step", "F2", "Inserts: neck and helmet", "", [(7, "insert")], "f2",
     "Three into the neck's flange, from above. Four into the helmet's corner bosses, from below (the helmet "
     "lies on its crown).", 7.0),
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
    ("step", "F5", "Dress the torso", "", [(1, "torso"), (1, "band"), (2, "bezel"), (2, "fender"), (4, "M2x6")],
     "f5",
     "On the bench. Glue the three orange band pieces into their place on the chest and hood, the crown and the "
     "back: they line up into one band, off centre on the robot's right. Glue an ice-blue bezel round each side "
     "window. Hold a fender against each side, its two brackets flat on the wall, and drive two M2 x 6 from "
     "inside the torso into the brackets' pilots.", 10.0),
    ("step", "F6", "Torso", "", [(1, "torso")], "f6",
     "Lower the torso over the neck until it rests on the frame. The pedestal comes through the hole in its "
     "crown, the shoulder bosses sit behind the two round holes in its sides. Nothing screws the torso on: the "
     "arms hold it.", 9.5),
    ("step", "F7", "Arms", "x 2", [(1, "arm"), (1, "pad"), (1, "forearm"), (1, "elbow"), (1, "ecap"),
                                    (1, "pauldron"), (2, "M3x10"), (10, "M2x6")], "f7",
     "Stretch a hand pad over the hand, its open side towards the elbow, and glue the ribbed forearm plate on "
     "the forearm's outer face. Push the arm's hub through the torso's hole until the square tenon drops into "
     "the pocket of the shoulder boss and the flange presses the torso; two M3 x 10 through the arm into the "
     "boss's inserts. The pauldron goes over them with six M2 x 6 into the hub; the elbow joint disc with four "
     "M2 x 6, and the ice-blue cap glued in its middle.", 11.0),
    ("note", "The pauldron covers the two arm screws: to take an arm off, the six M2 come out first."),
    ("step", "F8", "Battery door and backpack", "", [(1, "door"), (1, "belly"), (1, "hazard"), (2, "M3x8"), (2, "washer"),
                                                     (1, "pack"), (1, "skid"), (1, "p1"), (2, "M3x10")], "f8",
     "Glue the belly armour on the battery door, its orange band piece over the slots and the hazard stripe "
     "above the grille. Put the battery back. The door goes on the front: its two lips hook under the deck's "
     "front edge, two M3 x 8, each with one of the washers left from the bumpers, through the armour's two holes into the front bosses. Push the skid's pegs into "
     "the backpack, glue the P1 stencil on its back face, then screw the backpack to the back bosses with two "
     "M3 x 10 down its two tubes.", 10.0),
    ("note", "The battery comes out to the front as before: two screws and the door, armour and all."),
    ("step", "F9", "Eyes", "", [(1, "visor"), (2, "oled"), (8, "M2"), (2, "hood")], "f9",
     "On one OLED module, move the address resistor on the back from 0x78 to 0x7A (the module then answers at "
     "0x3D instead of 0x3C): that one is the right eye. Solder four wires to each module, the two in parallel. "
     "Screw them onto the four posts behind each eye window, header up, with M2 x 4. Glue the two ice-blue "
     "lens hoods round the windows on the front.", 8.5),
    ("note", "Check your module before moving anything: some boards mark the address differently, some have no "
             "resistor to move. Two modules on one bus need two addresses. The posts assume a 24 mm hole pitch "
             "`[measure]`: measure your module before printing the visor."),
    ("step", "F10", "Helmet", "", [(3, "M3x8"), (1, "head"), (1, "headband"), (1, "pod"), (1, "antenna"),
                                   (1, "e01"), (1, "loom"), (4, "M3x8")], "f10",
     "Glue the orange band on the helmet's crown, the lens pod with its ice-blue ring on the left side, the E-01 "
     "stencil under it, the antenna socket at the back left; push the TPU whip into the socket and glue the red "
     "tip on it. Run the eye wires through the split loom: from the back of the helmet, into the hole at the "
     "back left of the torso's crown and on to the board (VCC, GND, SDA to GPIO 18, SCL to GPIO 19). Set the "
     "visor's chin on the neck's flange, three M3 x 8 from above. Lower the helmet over the visor and screw it "
     "from under the chin with four M3 x 8: use the short end of the 2 mm key.", 12.0),
    ("note", "The voice box (optional, the `olivaw-voice` kit) glues inside the helmet behind the slot grille on "
             "its right side, before the helmet goes on. Nothing depends on it, and its 8 g are not in the mass "
             "model."),
    ("step", "F11", "Wheel covers and plates", "", [(2, "cover"), (6, "M2cs"), (1, "nameplate"), (1, "modelplate")],
     "f11",
     "A cover into each wheel, three countersunk M2 into the pilots in the hub's end. To reach the wheel's set "
     "screw later, take the cover off. Glue the E.S.T.E.L. plate into the recess on the chest and the PROJECT "
     "OLIVAW plate into the one on the back.", 10.0),
    ("note", "The M2 countersunk screws are 10 mm in the CAD: 7 mm through the cover and 3 of the hub's 5 mm "
             "pilot. Shorter than 9 mm holds too little and 12 mm bottoms out: check the lengths in your kit."),
    ("good", "**Good:** the wheels turn freely and touch nothing; tilted by hand, the robot rests on the two hand "
             "pads forward and on the skid backward, and stays there with the motors off; a finger reaches the "
             "switch under the chin from the front and both sides, and the ESP32's USB socket can be reached "
             "through the left window."),
    ("img", "s-back", 0.5),
    ("p", "Then regenerate and flash as in the warning at the start of this chapter, and repeat "
          "[`docs/04-bring-up.md`](../04-bring-up.md) step 7, the tether through the two holes in the torso's "
          "crown. The default firmware leaves the eyes dark. To wake them, and to give the robot its buzzer "
          "voice, build it with `--features eyes,voice` "
          "([`docs/08-voice-and-eyes.md`](../08-voice-and-eyes.md)): the buzzer's transistor stage is in "
          "[`docs/02-wiring.md`](../02-wiring.md)."),
]
