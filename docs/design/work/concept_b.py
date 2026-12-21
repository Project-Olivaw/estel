"""Concept B, "Monowheel": Doug Chiang's armoured monowheel language (roadmap sk-pendulo-monowheel).
No face. A C-shaped spine climbs behind the frame, arches over it and ends in a sensor pod held on
two exposed struts; layered armour and fenders over the wheels, big hub caps, the motors and the
pack left in view at the front. The spine's root is the tail skid; a TPU push bar is the chin skid.

Massing model around the unchanged skeleton (hardware/cad). Names start with cB_.
"""
from common import Part, box, chamf, cyl, deboss, mirror_y, soft
from looks import LOOKS
from shapes import bar, oled, profile, rounded_shell, spline_band, visor_window, wheel_cover

TITLE = LOOKS["b"]["title"]
DROP = ("bumper_", "scr8_bumper", "wsh_bumper")

# Spine centre line in the side view (x, z), root at the back, end over the front. Band 12 x 30 mm.
SPINE = [(-54, 64), (-58, 110), (-58, 160), (-48, 205), (-24, 236), (8, 249), (36, 244), (52, 230)]
SPINE_W = [18.0, 17.0, 15.0, 13.0, 12.0, 11.0, 11.0, 11.0]   # tapers from root to tip
SPINE_HALF, SPLIT_Z = 15.0, 196.0
TAIL = (-54.0, 62.0, 9.0)                    # TPU cap on the spine root: centre x, z and radius
POD = (26.0, 78.0, -24.0, 24.0, 200.0, 238.0)
BAR = (62.0, 72.0, 8.0)                      # chin push bars: centre x, z and radius
BAR_Y = (54.5, 60.0)                         # each bar spans this |y|: the pack slides out between them
ARMOUR_Z0, ARMOUR_Z1 = 98.0, 150.0


def spine():
    s = spline_band(SPINE, SPINE_W, -SPINE_HALF, SPINE_HALF)
    s = chamf(s, 2.0, "|Y")
    s = deboss(s, "PÉNDULO", 10.0, (-58, SPINE_HALF, 128), (0, 1, 0), (0, 0, 1))
    s = deboss(s, "PROJECT OLIVAW · P1", 8.6, (-58, -SPINE_HALF, 140), (0, -1, 0), (0, 0, 1))
    seam = box(-200, 200, -50, 50, SPLIT_Z - 0.3, SPLIT_Z + 0.3)
    lower = s.intersect(box(-200, 200, -50, 50, 0, SPLIT_Z - 0.3))
    upper = s.intersect(box(-200, 200, -50, 50, SPLIT_Z + 0.3, 400))
    return lower, upper.cut(seam)


def cowl():
    """White cowl over the deck, screwed to the saddle: the armour's top layer. Openings for the kill
    switch, the tether, the struts and the spine; a vent slot over each driver."""
    s = rounded_shell(-44, 44, -60, 60, 156.6, 174, 8.0, 1.6, "<Z")
    s = s.cut(box(-5, 13, -13, 13, 160, 180))
    for sy in (1, -1):
        s = s.cut(cyl((0, sy * 38, 160), (0, 0, 1), 10, 20))
        s = s.cut(soft(box(14, 34, sy * 12 - 6 if sy > 0 else -30, sy * 30 if sy > 0 else -6, 160, 180), 2.0, "|Z"))
        s = s.cut(cyl((32, sy * 16, 150), (0, 0, 1), 10, 30))
    return s.cut(box(-70, -39.6, -SPINE_HALF - 4.4, SPINE_HALF + 4.4, 150, 180)).cut(spine_solid())


def saddle():
    """PETG plate on the top plate, on the four old bumper inserts; the spine and the struts bolt to it.
    Cut-outs keep the kill switch and the tether holes reachable."""
    s = soft(box(-46, 40, -42, 42, 152.2, 156.2), 6.0, "|Z")
    s = s.fuse(soft(box(-62, -40, -SPINE_HALF - 4, SPINE_HALF + 4, 152.2, 166), 4.0, "|Z"))      # spine root block
    s = s.cut(box(-4, 12, -12, 12, 150, 160))
    for sy in (1, -1):
        s = s.cut(cyl((0, sy * 38, 150), (0, 0, 1), 10, 10))
    return s.cut(spine_solid())


def spine_solid():
    return spline_band(SPINE, SPINE_W, -SPINE_HALF, SPINE_HALF)


def pod():
    x0, x1, y0, y1, z0, z1 = POD
    s = rounded_shell(x0, x1, y0, y1, z0, z1, 9.0, 1.6, "<X")
    s = s.cut(visor_window(x1, 0, (z0 + z1) / 2, 30, 13, 4, 2))
    return s.cut(spine_solid())


def lens_frame():
    """Orange frame round the scanner window: the one bright mark on the front."""
    x1, zc = POD[1], (POD[4] + POD[5]) / 2
    f = soft(box(x1, x1 + 2.0, -21, 21, zc - 11, zc + 11), 5.0, "|X")
    return f.cut(visor_window(x1 + 2.0, 0, zc, 30, 13, 4, 2))


def struts():
    """Two exposed struts from the saddle's front corners to the pod: they make the spine a closed
    frame, so the pod does not ride on a 200 mm cantilever."""
    out = []
    for sy in (1, -1):
        out.append(bar((32, 161.5), (46, POD[4] - 4.5), 8, sy * 16 - 4, sy * 16 + 4))
    return out


def armour(side):
    """Layered side armour above the wheel on the cross-member screws, with a fender over the wheel's
    back and top. A window over the side plate's vent: USB on the left, the drivers' air."""
    y0 = 70.2
    base = soft(box(-38, 38, y0, y0 + 2.4, ARMOUR_Z0, ARMOUR_Z1), 5.0, "|Y")
    top = chamf(box(-30, 34, y0 + 2.4, y0 + 4.0, ARMOUR_Z0 + 8, ARMOUR_Z1 - 6), 1.2, "|Y")
    s = base.fuse(top).cut(soft(box(-30, 22, y0 - 1, y0 + 8, 116, 138), 4.0, "|Y"))
    import math
    angles = list(range(35, 166, 10))
    arc = [(54 * math.cos(math.radians(a)), 45 + 54 * math.sin(math.radians(a))) for a in angles]
    fender = chamf(spline_band(arc, [3 + 5 * math.sin(math.radians(a)) for a in angles], 70.2, 100.0), 1.0, "|Y")
    s = s.fuse(fender).clean()
    return s if side == "L" else mirror_y(s)


def chin():
    """Push bar between the wheels: the forward fall lands on it. PETG brackets on new bosses at the
    front of the side plates (stage B), a TPU sleeve on a 6 mm rod."""
    x, z, r = BAR
    y0, y1 = BAR_Y
    br = [soft(profile([(38.4, z - 14), (x, z - 7), (x, z + 7), (38.4, z + 10)], sy * 64 - 4, sy * 64 + 4), 2.0, "|Y")
          for sy in (1, -1)]
    rod = [cyl((x, y0, z), (0, 1, 0), 2 * r, y1 - y0), cyl((x, -y1, z), (0, 1, 0), 2 * r, y1 - y0)]
    sleeves = rod[0].fuse(rod[1]).cut(cyl((x, -70, z), (0, 1, 0), 6.4, 140))
    return br[0].fuse(br[1]).cut(rod[0]).cut(rod[1]), sleeves


def concept():
    lower, upper = spine()
    brackets, sleeve = chin()
    s1, s2 = struts()
    tx, tz, tr = TAIL
    tail = cyl((tx, -SPINE_HALF - 1, tz), (0, 1, 0), 2 * tr, 2 * SPINE_HALF + 2).cut(spine_solid())
    parts = [
        Part("cB_spine_lower", lower, "PETG", "white PETG", "on its side, split at y = 0 into two halves; carries backward falls", fill=0.45),
        Part("cB_spine_upper", upper, "PETG", "white PETG", "on its side, two halves", fill=0.45),
        Part("cB_saddle", saddle(), "PETG", "black PETG", "flat", fill=0.6),
        Part("cB_cowl", cowl(), "PLA", "white PLA+", "crown down, 1.6 mm walls, no support"),
        Part("cB_pod", pod(), "PLA", "white PLA+", "nose up, 1.6 mm walls"),
        Part("cB_frame", lens_frame(), "PLA", "orange PLA+", "flat"),
        Part("cB_strut_L", s1, "PETG", "black PETG", "flat", fill=0.8),
        Part("cB_strut_R", s2, "PETG", "black PETG", "flat", fill=0.8),
        Part("cB_tail", tail, "TPU", "black TPU 95A", "on its side; pushed on the spine root", fill=1.0),
        Part("cB_bracket", brackets, "PETG", "black PETG", "flat, two pieces", fill=0.8),
        Part("cB_bar", sleeve, "TPU", "black TPU 95A", "upright, two sleeves on 6 mm rods", fill=0.9),
    ]
    for side in ("L", "R"):
        parts += [
            Part(f"cB_armour_{side}", armour(side), "PLA", "white PLA+", "outer face down; fender arc prints as a wall", fill=1.0),
            Part(f"cB_hubcap_{side}", wheel_cover(48, 6.0, side), "PLA", "orange PLA+", "outer face up", group="wheel", fill=0.7),
        ]
    zc = (POD[4] + POD[5]) / 2
    lib = [oled("pcb_oled_1", POD[1] - 2.2, 0, zc - 1.4)]
    stand = [(BAR[0], BAR[1], BAR[2]), TAIL]
    return dict(parts=parts, lib=lib, drop=DROP, stand=stand, title=TITLE, wires=((20, 0, 200), 4.0))
