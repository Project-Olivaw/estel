"""Concept C, "Sentinel": the blend. The character's proportions (a torso and a head with a face)
built in the armour language (chamfered plates, panel seams, exposed guards). Each wheel has a red
PETG guard arched over it, outside the tyre: a fender to look at, a crash bar, and the parking stand
in both directions (TPU feet at its two ends).

Massing model around the unchanged skeleton (hardware/cad). Names start with cC_.
"""
import math

import cadquery as cq

from common import Part, box, chamf, cyl, deboss, mirror_y, soft
from looks import LOOKS
from shapes import oled, spline_band, switch, visor_window, wheel_cover

TITLE = LOOKS["c"]["title"]
DROP = ("bumper_", "scr8_bumper", "wsh_bumper", "blk_switch", "ref_switch")

TX, TY, TZ0, TZ1, SEAM_Z, WALL = 46.0, 78.0, 101.0, 186.0, 140.0, 1.6
HELM = (-26.0, 32.0, -44.0, 44.0, 200.0, 240.0)
VISOR_Z = 219.0
NECK_X, NECK_D = -14.0, 20.0
COLLAR = (-36.0, 15.0, -24.0, 24.0)
GUARD_R, GUARD_W, GUARD_Y0, GUARD_T = 60.0, 11.0, 102.0, 9.0
FOOT_DEG, FOOT_R = 16.0, 6.5                 # feet this far above the horizontal, front and back


def chamfered_shell(x0, x1, y0, y1, z0, z1, c_side, c_top, wall):
    """A box with chamfered vertical and top edges, open at the bottom, hollowed to `wall`."""
    def solid(dx, dz0):
        b = box(x0 + dx, x1 - dx, y0 + dx, y1 - dx, z0 - 30 + dz0, z1 - dx)
        b = cq.Workplane(obj=b).edges(">Z and |X").chamfer(max(c_top - dx * 0.4, 0.5)).val()
        b = cq.Workplane(obj=b).edges(">Z and |Y").chamfer(max(c_top * 0.5 - dx * 0.4, 0.5)).val()
        return cq.Workplane(obj=b).edges("|Z").chamfer(max(c_side - dx * 0.4, 0.5)).val()
    return solid(0, 0).cut(solid(wall, 0)).intersect(box(x0, x1, y0, y1, z0, z1)).clean()


def torso():
    s = chamfered_shell(-TX, TX, -TY, TY, TZ0, TZ1, 8.0, 18.0, WALL)
    x0, x1, y0, y1 = COLLAR
    s = s.cut(soft(box(-30, 22, -TY - 1, TY + 1, 115, 139), 4.0, "|Y"))
    s = s.cut(soft(box(x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, TZ1 - 8, TZ1 + 1), 4.0, "|Z"))
    for sy in (1, -1):
        s = s.cut(cyl((0, sy * 38, TZ1 - 8), (0, 0, 1), 9, 10))
    s = deboss(s, "PÉNDULO", 10.0, (TX, 0, 163), (1, 0, 0), (0, 1, 0))
    s = deboss(s, "PROJECT OLIVAW · P1", 8.6, (-TX, 0, 163), (-1, 0, 0), (0, -1, 0))
    lower = s.intersect(box(-99, 99, -99, 99, 0, SEAM_Z - 0.3))
    upper = s.intersect(box(-99, 99, -99, 99, SEAM_Z + 0.3, 300))
    return lower, upper


def hips():
    front = chamf(box(38.4, 40.0, -64, 64, 28, TZ0 + 3), 0.6, "|X")
    return front, front.mirror("YZ")


def shoulder(side):
    """Structural root of the guard: a PETG plate on the cross-member screws (longer M3), and a
    bridge over the wheel (above its swept volume) out to the guard."""
    plate = soft(box(-38, 38, 70.2, 73.8, 94, 160), 6.0, "|Y")
    plate = plate.cut(soft(box(-30, 22, 70, 75, 115, 139), 4.0, "|Y"))
    bridge = chamf(box(-22, 22, 70.2, GUARD_Y0, 94, 100), 1.0, "|Y")
    s = plate.fuse(bridge).clean()
    return s if side == "L" else mirror_y(s)


def guard(side):
    """Red PETG arch over the wheel, from a front foot to a back foot, outside the tyre."""
    angles = [FOOT_DEG + i * (180 - 2 * FOOT_DEG) / 12 for i in range(13)]
    pts = [(GUARD_R * math.cos(math.radians(a)), 45 + GUARD_R * math.sin(math.radians(a))) for a in angles]
    widths = [GUARD_W + 5 * math.sin(math.radians(a)) for a in angles]
    s = chamf(spline_band(pts, widths, GUARD_Y0, GUARD_Y0 + GUARD_T), 1.2, "|Y")
    for a in (FOOT_DEG, 180 - FOOT_DEG):
        x, z = feet_xz(a)
        s = s.fuse(cyl((x, GUARD_Y0, z), (0, 1, 0), 2 * FOOT_R - 3, GUARD_T)).clean()
    return s if side == "L" else mirror_y(s)


def feet_xz(a):
    return GUARD_R * math.cos(math.radians(a)), 45 + GUARD_R * math.sin(math.radians(a))


def feet(side):
    g = guard("L")
    out = None
    for a in (FOOT_DEG, 180 - FOOT_DEG):
        x, z = feet_xz(a)
        f = cyl((x, GUARD_Y0 - 1, z), (0, 1, 0), 2 * FOOT_R, GUARD_T + 2).cut(g)
        out = f if out is None else out.fuse(f)
    return out if side == "L" else mirror_y(out)


def neck():
    """Pedestal on the rear bumper inserts: carries the helmet and the kill switch on its top."""
    x0, x1, y0, y1 = COLLAR
    foot = soft(box(-38, -22, -42, 42, 152.2, 155.2), 3.0, "|Z")
    ped = soft(box(x0, x1, y0, y1, 152.2, TZ1 + 2), 4.0, "|Z")
    ped = ped.cut(soft(box(x0 + 2.4, x1 - 2.4, y0 + 2.4, y1 - 2.4, 150, TZ1 - 0.4), 3.0, "|Z"))
    ped = ped.cut(box(-2.5, 10.5, -10, 10, TZ1 - 3, TZ1 + 3))
    col = cyl((NECK_X, 0, TZ1 + 1), (0, 0, 1), NECK_D, HELM[4] - TZ1 + 1)
    col = col.cut(cyl((NECK_X, 0, TZ1 - 1), (0, 0, 1), NECK_D - 6, HELM[4] - TZ1 + 4))
    return foot.fuse(ped, col).clean()


def helmet_solid():
    x0, x1, y0, y1, z0, z1 = HELM
    b = box(x0, x1, y0, y1, z0, z1)
    b = cq.Workplane(obj=b).edges("|Z").chamfer(9.0).val()
    return cq.Workplane(obj=b).edges(">Z").chamfer(8.0).val()


def helmet():
    x0, x1, y0, y1, z0, z1 = HELM
    s = chamfered_shell(x0, x1, y0, y1, z0, z1, 9.0, 8.0, WALL)
    return s.cut(box(x1 - 6, x1 + 1, -38, 38, VISOR_Z - 10, VISOR_Z + 14))           # the visor sits in it


def visor():
    x1 = HELM[1]
    v = chamf(box(x1 - 6, x1 + 2.4, -38, 38, VISOR_Z - 10, VISOR_Z + 10), 1.0, "|X")
    v = v.fuse(chamf(box(x1 - 6, x1 + 5.0, -40, 40, VISOR_Z + 10, VISOR_Z + 14), 1.2, "|Y"))         # brow
    v = v.cut(helmet_solid())
    return v.cut(visor_window(x1 + 2.4, 0, VISOR_Z, 26, 13, 4, 2))


def antenna():
    x, z = HELM[0] + 10, HELM[5]
    rod = cyl((x, -24, z), (0, 0, 1), 3.0, 20)
    tip = cyl((x, -24, z + 20), (0, 0, 1), 6.0, 5)
    return rod, tip


def concept():
    lower, upper = torso()
    hf, hb = hips()
    rod, tip = antenna()
    parts = [
        Part("cC_torso_lower", lower, "PLA", "white PLA+", "seam face down, 1.6 mm walls"),
        Part("cC_torso_upper", upper, "PLA", "white PLA+", "crown down; chamfers print without support"),
        Part("cC_hip_front", hf, "PLA", "black PLA+", "flat; battery door, two M3 screws"),
        Part("cC_hip_back", hb, "PLA", "black PLA+", "flat"),
        Part("cC_neck", neck(), "PETG", "black PETG", "foot down; on the rear bumper inserts", fill=0.8),
        Part("cC_helmet", helmet(), "PLA", "white PLA+", "open bottom down; 45 deg chamfers"),
        Part("cC_visor", visor(), "PLA", "black PLA+", "flat"),
        Part("cC_antenna", rod, "PETG", "black PETG", "upright", fill=1.0),
        Part("cC_tip", tip, "PLA", "matte yellow PLA", "upright"),
    ]
    for side, sy in (("L", 1), ("R", -1)):
        light = cyl((4, sy * HELM[3], VISOR_Z), (0, sy, 0), 10, 2.5)
        parts += [
            Part(f"cC_shoulder_{side}", shoulder(side), "PETG", "black PETG", "plate face down", fill=0.7),
            Part(f"cC_guard_{side}", guard(side), "PETG", "red PETG", "flat on its side: falls load it in the layer plane", fill=0.8),
            Part(f"cC_feet_{side}", feet(side), "TPU", "black TPU 95A", "flat; pushed on the guard ends", fill=1.0),
            Part(f"cC_light_{side}", light, "PLA", "ice blue PLA", "flat"),
            Part(f"cC_hubcap_{side}", wheel_cover(40, 4.0, side), "PETG", "red PETG", "outer face up", group="wheel", fill=0.8),
        ]
    lib = [oled("pcb_oled_1", HELM[1] - 2.3, 0, VISOR_Z - 1.4), switch(4.0, TZ1 + 2)]
    stand = [(*feet_xz(a), FOOT_R) for a in (FOOT_DEG, 180 - FOOT_DEG)]
    return dict(parts=parts, lib=lib, drop=DROP, stand=stand, title=TITLE, wires=((NECK_X, 0, 195), 4.0))
