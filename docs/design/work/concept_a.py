"""Concept A, "Companion": the friendly character (owner's image 14). A rounded torso over the
wheels, a head on a neck with two OLED eyes, and arms beside the wheels that are also the parking
stand: the hands stop a forward fall; a small backpack with a TPU skid stops a backward one.

Massing model around the unchanged skeleton (hardware/cad). Names start with cA_.
"""
from common import Part, box, cyl, deboss, mirror_y, soft
from looks import LOOKS
from shapes import bar, oled, rounded_shell, switch, visor_window, wheel_cover

TITLE = LOOKS["a"]["title"]
DROP = ("bumper_", "scr8_bumper", "wsh_bumper", "blk_switch", "ref_switch")  # arms take the falls; the switch moves up

# Torso: one rounded hood over the frame's top half, above the wheels, printed crown down.
TX, TY, TZ0, TZ1, WALL = 46.0, 78.0, 104.0, 180.0, 1.6
# Arm, in the side view (x, z): shoulder, elbow over the wheel, hand in front of it.
SHOULDER, ELBOW, HAND = (0.0, 150.0), (16.0, 104.0), (54.0, 70.0)
PACK = (-64.0, -40.2, -40.0, 40.0, 60.0, 104.0)          # backpack x0 x1 y0 y1 z0 z1
SKID_R = 5.0
ARM_Y0, ARM_T = 102.0, 8.0
PAD_HAND = 13.0
NECK_X, NECK_D = -14.0, 22.0
HEAD = (-30.0, 28.0, -44.0, 44.0, 206.0, 256.0)        # x0 x1 y0 y1 z0 z1
EYE_Y, EYE_Z = 18.0, 230.0
COLLAR = (-36.0, 15.0, -24.0, 24.0)                     # x0 x1 y0 y1 of the pedestal that carries neck and switch


def torso():
    s = rounded_shell(-TX, TX, -TY, TY, TZ0, TZ1, 14.0, WALL, "<Z")
    x0, x1, y0, y1 = COLLAR
    holes = [soft(box(-30, 22, -TY - 1, TY + 1, 115, 139), 4.0, "|Y"),          # vents; USB on the left
             soft(box(x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, TZ1 - 6, TZ1 + 1), 6.0, "|Z"),
             cyl((SHOULDER[0], -TY - 2, SHOULDER[1]), (0, 1, 0), 27, 2 * TY + 4)]
    holes += [cyl((0, sy * 38, TZ1 - 6), (0, 0, 1), 9, 8) for sy in (1, -1)]       # bring-up tether
    for h in holes:
        s = s.cut(h)
    s = deboss(s, "PÉNDULO", 10.0, (TX, 0, 150), (1, 0, 0), (0, 1, 0))
    return deboss(s, "PROJECT OLIVAW · P1", 8.6, (-TX, 0, 150), (-1, 0, 0), (0, -1, 0))


def hips():
    """Front and back panels between the wheels, under the torso. The front one is the battery door."""
    front = soft(box(38.4, 40.0, -64, 64, 28, TZ0 + 3), 1.0, "|X")
    return front, front.mirror("YZ")


def shoulder(side):
    """Structural arm root: a PETG plate on the side plate's outer face above the wheel, held by the
    four deck and top cross-member screws (longer M3), and the round joint the arm bolts to."""
    plate = soft(box(-38, 38, 70.2, 73.8, 98, 164), 6.0, "|Y")
    plate = plate.cut(soft(box(-30, 22, 70, 75, 115, 139), 4.0, "|Y"))
    hub = cyl((SHOULDER[0], 70.2, SHOULDER[1]), (0, 1, 0), 26, ARM_Y0 - 70.2 - 0.4)
    hub = hub.cut(cyl((SHOULDER[0], 73.8, SHOULDER[1]), (0, 1, 0), 18, ARM_Y0))
    s = plate.fuse(hub).clean()
    return s if side == "L" else mirror_y(s)


def arm(side):
    y0, y1 = ARM_Y0, ARM_Y0 + ARM_T
    s = bar(SHOULDER, ELBOW, 17, y0, y1).fuse(bar(ELBOW, HAND, 13, y0, y1)).clean()
    s = s.fuse(cyl((HAND[0], y0, HAND[1]), (0, 1, 0), 2 * PAD_HAND - 4, ARM_T)).clean()      # the hand
    s = s.fuse(cyl((SHOULDER[0], y0, SHOULDER[1]), (0, 1, 0), 24, ARM_T)).clean()
    return s if side == "L" else mirror_y(s)


def joints(side):
    """Ice-blue caps on elbow and shoulder, and the TPU pads on hand and elbow that meet the floor."""
    y1 = ARM_Y0 + ARM_T
    caps = [cyl((x, y1, z), (0, 1, 0), d, 2.5) for (x, z), d in ((ELBOW, 14), (SHOULDER, 16))]
    a = arm("L")
    pad = cyl((HAND[0], ARM_Y0, HAND[1]), (0, 1, 0), 2 * PAD_HAND, ARM_T).cut(a)
    m = (lambda s: s) if side == "L" else mirror_y
    return m(caps[0].fuse(caps[1])), m(pad)


def backpack():
    """Rear stand and cosmetic pack: PETG, 2.4 mm, on two new M3 bosses at the back of each side
    plate (stage B). Its lower back edge carries a TPU skid."""
    x0, x1, y0, y1, z0, z1 = PACK
    s = rounded_shell(x0, x1, y0, y1, z0, z1, 10.0, 2.4, ">X")
    skid = cyl((x0 + SKID_R - 1, y0 + 4, z0 + SKID_R - 1), (0, 1, 0), 2 * SKID_R, y1 - y0 - 8)
    return s, skid.cut(s)


def neck():
    """Pedestal on the top plate (rear bumper inserts) that carries the neck and, on its top, the kill
    switch moved up from the top plate so it stays under a finger."""
    x0, x1, y0, y1 = COLLAR
    foot = soft(box(-38, -22, -42, 42, 152.2, 155.2), 3.0, "|Z")
    ped = soft(box(x0, x1, y0, y1, 152.2, TZ1 + 2), 6.0, "|Z")
    ped = ped.cut(soft(box(x0 + 2.4, x1 - 2.4, y0 + 2.4, y1 - 2.4, 150, TZ1 - 0.4), 4.0, "|Z"))
    ped = ped.cut(box(-2.5, 10.5, -10, 10, TZ1 - 3, TZ1 + 3))                       # rocker switch cut-out
    col = cyl((NECK_X, 0, TZ1 + 1), (0, 0, 1), NECK_D, HEAD[4] - TZ1 + 1)
    col = col.cut(cyl((NECK_X, 0, TZ1 - 1), (0, 0, 1), NECK_D - 6, HEAD[4] - TZ1 + 4))
    return foot.fuse(ped, col).clean()


def head():
    x0, x1, y0, y1, z0, z1 = HEAD
    s = rounded_shell(x0, x1, y0, y1, z0, z1, 16.0, WALL, "<Z")
    for sy in (1, -1):
        s = s.cut(visor_window(x1, sy * EYE_Y, EYE_Z, 24, 14, 6))
    return s


def visor():
    """The black face plate the eyes look through, on the head's front."""
    x1 = HEAD[1]
    v = soft(box(x1, x1 + 2.0, -36, 36, EYE_Z - 14, EYE_Z + 14), 9.0, "|X")
    for sy in (1, -1):
        v = v.cut(visor_window(x1 + 2.0, sy * EYE_Y, EYE_Z, 24, 14, 3))
    return v


def eye_frame(sy):
    x1 = HEAD[1] + 2.0
    ring = soft(box(x1, x1 + 2.0, sy * EYE_Y - 16, sy * EYE_Y + 16, EYE_Z - 11, EYE_Z + 11), 7.0, "|X")
    return ring.cut(visor_window(x1 + 2.0, sy * EYE_Y, EYE_Z, 24, 14, 4))


def concept():
    hf, hb = hips()
    pack, skid = backpack()
    parts = [
        Part("cA_torso", torso(), "PLA", "white PLA+", "crown down on the bed, walls straight up, no support"),
        Part("cA_hip_front", hf, "PLA", "black PLA+", "flat; battery door, two M3 screws"),
        Part("cA_hip_back", hb, "PLA", "black PLA+", "flat"),
        Part("cA_pack", pack, "PETG", "white PETG", "open face down, 2.4 mm walls (it stops backward falls)"),
        Part("cA_skid", skid, "TPU", "black TPU 95A", "on its side"),
        Part("cA_neck", neck(), "PETG", "black PETG", "foot down; on the rear bumper inserts", fill=0.8),
        Part("cA_head", head(), "PLA", "white PLA+", "open bottom down; 16 mm crown radius bridges"),
        Part("cA_visor", visor(), "PLA", "black PLA+", "flat"),
        Part("cA_eyeframe_L", eye_frame(1), "PLA", "orange PLA+", "flat"),
        Part("cA_eyeframe_R", eye_frame(-1), "PLA", "orange PLA+", "flat"),
    ]
    for side, sy in (("L", 1), ("R", -1)):
        ear = cyl((0, sy * HEAD[3], EYE_Z), (0, sy, 0), 18, 4)
        caps, pad_h = joints(side)
        parts += [
            Part(f"cA_shoulder_{side}", shoulder(side), "PETG", "black PETG", "plate face down; load in the layer plane", fill=0.6),
            Part(f"cA_arm_{side}", arm(side), "PETG", "white PETG", "flat on its side: falls load it in the layer plane", fill=0.8),
            Part(f"cA_caps_{side}", caps, "PLA", "ice blue PLA", "flat"),
            Part(f"cA_pad_hand_{side}", pad_h, "TPU", "black TPU 95A", "flat; stretched over the hand", fill=1.0),
            Part(f"cA_ear_{side}", ear, "PLA", "ice blue PLA", "flat"),
            Part(f"cA_cover_{side}", wheel_cover(30, 2.5, side), "PLA", "orange PLA+", "outer face up", group="wheel"),
        ]
    lib = [oled("pcb_oled_L", HEAD[1] - 2.0, EYE_Y, EYE_Z - 1.4), oled("pcb_oled_R", HEAD[1] - 2.0, -EYE_Y, EYE_Z - 1.4),
           switch(4.0, TZ1 + 2)]
    stand = [(HAND[0], HAND[1], PAD_HAND), (PACK[0] + SKID_R - 1, PACK[4] + SKID_R - 1, SKID_R)]   # side view: centre, radius
    return dict(parts=parts, lib=lib, drop=DROP, stand=stand, title=TITLE, wires=((NECK_X, 0, 195), 4.0))
