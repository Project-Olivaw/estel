"""Stage B's body parts the Lantern shell keeps: the battery door (black PLA+, under the belly armour)
and the backpack's TPU skid. The torso is shell_torso.py, the backpack and the belly shell_lower.py.
Every part is built in the robot frame where it sits; shell.py turns it for the bed."""
import math

import cadquery as cq

from dims import EPS, FAST, FRAME, X_H, box, cut, cyl, union
from frame import door_boss_y, door_boss_z
from shell_dims import CH, HIP_X0, HIP_X1, HIP_Z1, LW, S, TZ0, GAP


PAD_MM = 0.4


def battery_door():
    """Black PLA+, between the wheels at the front. A flat panel 0.2 mm off the frame's front, up to just
    under the torso, two lips that hook under the deck's front edge (clear of the cable notch), two M3 x 8
    into the tray's front door bosses, and vent slots over the pack."""
    hy, z0 = S["hip_y_mm"] / 2, S["hip_z0_mm"]
    panel = cq.Workplane(obj=box(HIP_X0, HIP_X1, -hy, hy, z0, TZ0 - GAP)).edges("|X").fillet(4.0).val()
    notch = FRAME["cable_notch_width_mm"] / 2 + 4.0
    lips = [box(X_H - 8.0, HIP_X0 + EPS, s * notch if s > 0 else -50.0, 50.0 if s > 0 else -notch,
                HIP_Z1 - S["hook_mm"], HIP_Z1) for s in (1, -1)]
    panel = union(panel, *lips)
    pads = [cyl((HIP_X1 - EPS, y, door_boss_z()), (1, 0, 0), 7.0, PAD_MM + EPS) for y in (door_boss_y(), -door_boss_y())]
    panel = union(panel, *pads)                  # the screws' seats: an M3 x 8 reaches the insert as with a 1.6 mm door
    holes = [cyl((HIP_X0 - EPS, y, door_boss_z()), (1, 0, 0), FAST["m3_clear_mm"], S["hip_mm"] + PAD_MM + 2 * EPS)
             for y in (door_boss_y(), -door_boss_y())]
    n, z_a, z_b = S["hip_slots"], 76.0, 98.0
    for i in range(n):
        z = z_a + i * (z_b - z_a) / (n - 1)
        holes.append(cq.Workplane(obj=box(HIP_X0 - 1, HIP_X1 + 1, -44, 44, z - 1.5, z + 1.5)).edges("|X").fillet(1.49).val())
    return cut(panel, *holes)


PEG_Y = (-13.0, 0.0, 13.0)        # between the two screw tubes


def skid_pegs(back=False):
    """(point, direction) of the three pegs on the lower back chamfer of the backpack; back=True gives
    points just outside the chamfer face, going in, for the holes."""
    x0, z0 = S["pack_x0_mm"], S["pack_z0_mm"]
    c = CH / 2
    px, pz = x0 + c, z0 + c                     # middle of the chamfer face
    n = (-1 / math.sqrt(2), 0, -1 / math.sqrt(2))
    out = []
    for y in PEG_Y:
        p = (px + n[0] * (LW + 1), y, pz + n[2] * (LW + 1)) if back else (px, y, pz)
        out.append((p, (-n[0], 0, -n[2]) if back else n))
    return out


def skid():
    """Black TPU strip on the backpack's lower back chamfer, held by three barbed pegs pushed through
    4 mm holes. Built flat (pegs up), then placed."""
    L, wdt, th = S["pack_y_mm"] - 20.0, 9.0, 4.0
    strip = cq.Workplane("XY").box(wdt, L, th, centered=(True, True, False)).edges("|Y").fillet(1.9).val()
    strip = cq.Workplane(obj=strip).edges("|X").fillet(1.9).val()
    pegs = []
    for y in PEG_Y:
        pegs.append(cyl((0, y, th - EPS), (0, 0, -1), 3.6, LW + th))       # shaft goes down = into the wall
        barb = cq.Solid.makeCone(1.6, 2.6, 1.6, cq.Vector(0, y, -LW - 1.6), cq.Vector(0, 0, 1))
        pegs.append(barb)
    flat = union(strip, *pegs)                    # strip face z in [0, th]; pegs below z = 0
    x0, z0 = S["pack_x0_mm"], S["pack_z0_mm"]
    c = CH / 2
    placed = flat.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -135)     # strip's +z now points (-1, 0, -1)
    placed = placed.translate(cq.Vector(x0 + c, 0, z0 + c))
    return placed, flat.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
