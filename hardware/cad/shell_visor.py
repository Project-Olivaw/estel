"""The head (concept C FIELD): a low octagonal helmet with a recessed black visor, two ice-blue
rectangular lens hoods round the OLED eyes, a side lens pod on the left, a slot grille on the right
over the optional voice box, the orange stripe on the crown in line with the body's band, the TPU
whip antenna at the back left and the split loom's way in at the back. Robot frame, mm."""
import cadquery as cq

import shell_head as hd
import shell_kit as kit
import shell_trim as trim
from shell_dims import S

PT = kit.plane_through
WALL = S["wall_mm"]
FRONT = 30.0                               # the helmet's front; the visor face (head_x1_mm) is recessed behind it
VISOR = (209.0, 233.0, 34.0)               # the visor slot: z0, z1, half width
STRIPE = (-31.5, -15.5)                    # y range of the orange band (the robot's right), shared with the body
ANTENNA = (-24.0, 30.0, 237.0)             # the whip's socket on the crown, back left
LOOM_IN = (-33.5, 20.0, 221.0)             # where the split loom enters the back of the helmet
POD = (-8.0, 52.0, 228.0)                  # the side lens pod's barrel (left side, looking forward)
GRILLE = (-7.5, 222.0)                     # the voice grille's centre on the right side (x, z)


def head_planes():
    z0, z1, hy = S["head_z0_mm"], S["head_z1_mm"], S["head_y_mm"] / 2
    x0 = S["head_x0_mm"]
    P = [PT((0, 0, -1), (0, 0, z0)), PT((0, 0, 1), (0, 0, z1)), PT((1, 0, 0), (FRONT, 0, 0)), PT((-1, 0, 0), (x0, 0, 0)),
         PT((0, 1, 0), (0, hy, 0)), PT((0, -1, 0), (0, -hy, 0))]
    P += [PT((1, sy, 0), (FRONT, sy * 36, 0)) for sy in (1, -1)] + [PT((-1, sy, 0), (x0, sy * 38, 0)) for sy in (1, -1)]
    P += [PT((1, 0, 1), (FRONT, 0, z1 - 3)), PT((1, 0, -1), (FRONT, 0, z0 + 1)), PT((-1, 0, 1), (x0, 0, z1 - 6))]
    P += [PT((0, sy, 1), (0, sy * hy, z1 - 5)) for sy in (1, -1)]
    return P


def head():
    """(white helmet, black chin-and-visor, orange crown stripe). The helmet prints crown down; its visor
    slot is one 69 mm bridge. The visor part prints chin down, the tray standing up from it."""
    hp = head_planes()
    z0, z1, hy = VISOR
    hx1, fx0 = S["head_x1_mm"], S["head_x1_mm"] - S["face_mm"]
    h, chin = hd.head_set(hp, WALL, None)
    h = h.cut(kit.box(hx1 - 0.4, FRONT + 10, -hy - 0.4, hy + 0.4, z0 - 0.4, z1 + 0.4))
    tray = kit.box(fx0, hx1 + 4.0, -hy, hy, z0, z1).cut(kit.box(hx1, FRONT + 1, -hy + 1.2, hy - 1.2, z0 + 1.2, z1 - 1.2))
    plate = kit.box(fx0, hx1, -hy, hy, S["head_z0_mm"] - 0.01, z0 + 0.01)
    face = hd.eye_windows(kit.union(chin, tray, plate))
    right = cq.Plane(origin=(0, -S["head_y_mm"] / 2 - 3.0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))     # local (x, -z)
    h = trim.cut_each(h, [kit.slot_field(right, GRILLE[0], -GRILLE[1], 5, 3.6, 34.0, 1.8, 8),
                          kit.cyl((ANTENNA[0], ANTENNA[1], ANTENNA[2] - 5), (0, 0, 1), 3.4, 10),
                          kit.cyl((LOOM_IN[0] - 2.5, LOOM_IN[1], LOOM_IN[2]), (1, 0, 0), 9.0, 6)])
    stripe = kit.hull_skin(hp, 1.0, kit.box(-60, 60, STRIPE[0], STRIPE[1], S["head_z1_mm"] - 4.0, 260))
    return h, face, stripe


def lens_hood(sy=1):
    """Ice-blue rectangular hood round an eye window, standing 5 mm out of the visor. Its opening (25.2 x
    14.2 mm) frames the window, which frames the OLED's 21.7 x 10.9 mm active area."""
    y, z, x = sy * S["eye_y_mm"], S["eye_z_mm"], S["head_x1_mm"]
    outer = cq.Workplane(obj=kit.box(x, x + 5.0, y - 14.8, y + 14.8, z - 10.0, z + 10.0)).edges("|X").fillet(2.0).val()
    inner = cq.Workplane(obj=kit.box(x - 1, x + 7, y - 12.6, y + 12.6, z - 7.1, z + 7.1)).edges("|X").fillet(2.6).val()
    return outer.cut(inner)


def voice_box():
    """Optional (olivaw-voice; nothing depends on it): see shell_trim.voice_box. Behind the right grille."""
    return trim.voice_box(x0=-28.5, x1=12.5, y_in=-4.0, y_out=-30.0, z0=211.5, z1=233.5, wall_y=-S["head_y_mm"] / 2 + WALL)


def antenna():
    """(socket, whip, tip): black socket, black TPU whip leaning back and out, red PETG ball tip."""
    return trim.antenna(ANTENNA, (-0.25, 0.18, 1.0), 62.0)


def sensor_pod():
    """(pod, ring): the black barrel on its bracket (one print) and the ice-blue lens ring."""
    bar, ring, _ = trim.sensor_pod(POD, (1, 0, 0), 15.0, 14.0, 8.0)
    hy = S["head_y_mm"] / 2
    bore = kit.cyl((POD[0] - 1, POD[1], POD[2]), (1, 0, 0), 12.6, 13.0)          # hollow: 1.2 mm walls, open behind
    return kit.union(bar, kit.box(-6.0, 4.0, hy, POD[1], 222.0, 234.0)).cut(bore), ring


def stencil():
    """The stencil "E-01" on the left side of the helmet, under the lens pod: concept C's."""
    pl = cq.Plane(origin=(-2.0, S["head_y_mm"] / 2, 212.0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    return trim.badge("E-01", S["stencil_em_mm"], pl)


def sleeve_path(grommet, crown_z):
    """The split loom from the crown's grommet, up behind the neck, into the back of the helmet."""
    gx, gy = grommet
    return [(gx, gy, crown_z - 2), (gx - 10, gy + 2, crown_z + 8), (-46.0, 23.0, 204.0), (-44.0, 21.0, 216.0),
            (LOOM_IN[0], LOOM_IN[1], LOOM_IN[2])]
