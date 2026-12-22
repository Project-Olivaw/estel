"""The shell's body parts: torso, hip panels (the front one is the battery door), backpack and its
TPU skid. Every part is built in the robot frame where it sits; build.py turns it for the bed."""
import math

import cadquery as cq

import shell_marks
from dims import EPS, FAST, FRAME, X_H, box, cut, cyl, union
from frame import door_boss_y, door_boss_z
from shell_dims import (CH, GAP, HIP_X0, HIP_X1, HIP_Z1, LW, PACK_X1, PED_X0, PED_X1, PED_Y, S, SHOULDER, TX, TY,
                        TZ0, TZ1, W, rounded_block)



def mark_z():
    """Height of the two plates: the middle of the torso's flat face."""
    return (TZ0 + TZ1 - CH) / 2


def _soft_rect_x(x0, x1, y0, y1, z0, z1, r):
    """A box with its edges along x rounded: a window or slot cut through a wall facing +-y."""
    return cq.Workplane(obj=box(x0, x1, y0, y1, z0, z1)).edges("|Y").fillet(r).val()


def torso():
    """White PLA+ hood, crown down on the bed. Holes: the pedestal collar, the two shoulders, a window in
    each side (the USB plug on the left, air for the drivers), vent slots over the drivers, the two tether
    holes over the top plate's, and the recesses the name and model plates are glued into."""
    r, ci = S["torso_r_mm"], CH - W * (2 - math.sqrt(2))
    outer = rounded_block(-TX, TX, -TY, TY, TZ0, TZ1, r, ch=CH)
    inner = rounded_block(-TX + W, TX - W, -TY + W, TY - W, TZ0 - 1, TZ1 - W, r - W, ch=ci)
    body = outer.cut(inner)
    g = GAP
    holes = [rounded_block(PED_X0 - g, PED_X1 + g, -PED_Y - g, PED_Y + g, TZ1 - 3 * W, TZ1 + 1, 3.0)]
    holes.append(cyl((SHOULDER[0], -TY - 1, SHOULDER[1]), (0, 1, 0), S["hub_d_mm"], 2 * TY + 2))
    wx0, wx1, wz0, wz1 = S["torso_window_x0_mm"], S["torso_window_x1_mm"], S["torso_window_z0_mm"], S["torso_window_z1_mm"]
    holes.append(_soft_rect_x(wx0, wx1, -TY - 1, TY + 1, wz0, wz1, 4.0))
    holes += [cyl((0, s * FRAME["tether_hole_y_mm"], TZ1 - 3 * W), (0, 0, 1), FRAME["tether_hole_mm"] + 1, 4 * W) for s in (1, -1)]
    n, sw, sl = S["vent_slots"], S["vent_slot_mm"], S["vent_slot_length_mm"]
    for sy in (1, -1):
        for i in range(n):
            y = sy * (22.0 + (i - (n - 1) / 2) * 2 * sw)
            holes.append(rounded_block(17.0, 17.0 + sl, y - sw / 2, y + sw / 2, TZ1 - 3 * W, TZ1 + 1, sw / 2.01))
    for which, xf in (("name", TX), ("model", -TX)):
        holes.append(plate_recess(which, xf))
    return cut(body, *holes)


def plate_recess(which, x_face):
    """The plate's outline, 0.2 mm larger all round, 0.6 mm into the face."""
    _, _, w, h, _ = shell_marks.plate(which, x_face, mark_z())
    s = 1 if x_face > 0 else -1
    d = S["mark_mm"]
    return box(x_face - s * d if s > 0 else x_face - 1, x_face + 1 if s > 0 else x_face + d,
               -w / 2 - 0.2, w / 2 + 0.2, mark_z() - h / 2 - 0.2, mark_z() + h / 2 + 0.2)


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
    holes = [cyl((HIP_X0 - EPS, y, door_boss_z()), (1, 0, 0), FAST["m3_clear_mm"], S["hip_mm"] + 2 * EPS)
             for y in (door_boss_y(), -door_boss_y())]
    n, z_a, z_b = S["hip_slots"], 76.0, 98.0
    for i in range(n):
        z = z_a + i * (z_b - z_a) / (n - 1)
        holes.append(cq.Workplane(obj=box(HIP_X0 - 1, HIP_X1 + 1, -44, 44, z - 1.5, z + 1.5)).edges("|X").fillet(1.49).val())
    return cut(panel, *holes)


def backpack():
    """White PETG, 2.4 mm walls: the backward parking stand. Open towards the robot; printed back face down,
    so the edges round the back are 45-degree chamfers and the four edges along x are round. Two tubes
    carry an M3 x 10 each (heads deep in the tubes) into the tray's back bosses: a fall's load goes
    straight into the frame. Three holes in the lower chamfer take the skid."""
    x0, x1, hy, z0, z1, r = S["pack_x0_mm"], PACK_X1, S["pack_y_mm"] / 2, S["pack_z0_mm"], S["pack_z1_mm"], S["pack_r_mm"]
    ci = CH - LW * (2 - math.sqrt(2))

    def block(a0, a1, b, c0, c1, rr, ch):
        wp = cq.Workplane(obj=box(a0, a1, -b, b, c0, c1)).edges("|X").fillet(rr)
        return wp.faces("<X").edges().chamfer(ch).val() if ch > 0 else wp.val()
    outer = block(x0, x1, hy, z0, z1, r, CH)
    inner = block(x0 + LW, x1 + 1, hy - LW, z0 + LW, z1 - LW, r - LW, ci)
    body = outer.cut(inner)
    td, cb, fl = S["tube_d_mm"], S["counterbore_mm"], S["screw_floor_mm"]
    tubes, holes = [], []
    for y in (door_boss_y(), -door_boss_y()):
        tubes.append(cyl((x0 + 1, y, door_boss_z()), (1, 0, 0), td, x1 - x0 - 1))
        holes.append(cyl((x0 - 1, y, door_boss_z()), (1, 0, 0), cb, x1 - fl - x0 + 1))
        holes.append(cyl((x1 - fl - 1, y, door_boss_z()), (1, 0, 0), FAST["m3_clear_mm"], fl + 2))
    body = union(body, *tubes).intersect(outer)
    holes += [cyl(p, n, 4.0, 2 * LW + 2) for p, n in skid_pegs(back=True)]
    return cut(body, *holes)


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
    L, wdt, th = S["pack_y_mm"] - 2 * S["pack_r_mm"], 9.0, 4.0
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
