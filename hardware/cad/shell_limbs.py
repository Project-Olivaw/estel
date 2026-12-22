"""Shoulders, arms, hands and wheel covers. Left side (+y) parts; the right ones are mirror images
(build.py mirrors the placed solid; a part that prints flat is the same print turned over)."""
import math

import cadquery as cq

from dims import (CROSS_SCREWS, EPS, FAST, R_SEAT, WHEEL, X_BLOCK, Y_OUT, box, cut, cyl, union)
from shell_dims import (ARM_Y0, ARM_Y1, ELBOW, FLANGE_Y0, HAND, S, SHOULDER, Y_BOSS, insert_hole)

Y = (0, 1, 0)
SHOULDER_SCREWS = [(sx * X_BLOCK, CROSS_SCREWS[m]) for m in ("deck", "top") for sx in (-1, 1)]
HEAD_SINK = 1.0                 # the cross-member screw heads sit this deep in the screw bosses
STRAP = 12.0                    # the shoulder plate is a frame of 12 mm straps round the side plate's window
SCREW_BOSS = 6.0                # screw bosses stand this high off the side plate, 1 mm under the arm boss


def _xz(points, y0, y1):
    """A closed (x, z) profile extruded from y0 to y1."""
    wp = cq.Workplane(cq.Plane(origin=(0, y1, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))
    return wp.polyline(points).close().extrude(y1 - y0).val()


def _ycyl(x, z, d, y0, y1):
    return cyl((x, y0, z), Y, d, y1 - y0)


def arm_screws():
    """(x, z) of the two M3 that hold an arm to its shoulder boss."""
    a = S["arm_screw_x_mm"]
    return [(SHOULDER[0] - a, SHOULDER[1]), (SHOULDER[0] + a, SHOULDER[1])]


def shoulder_plate():
    """Black PETG. A 3 mm frame of straps on the side plate's outer face, round its window, held by the deck
    and top cross-member screws (M3 x 16 through 6 mm bosses, heads sunk 1 mm), with the boss the arm bolts
    to: a pocket for the arm's tenon and two inserts. Printed plate face down."""
    y0, y1 = Y_OUT, Y_OUT + S["shoulder_plate_mm"]
    sx, sz = SHOULDER
    yb = y0 + SCREW_BOSS
    lz0, lz1 = CROSS_SCREWS["deck"], CROSS_SCREWS["top"]
    st = STRAP
    straps = [_bar((-X_BLOCK, lz0), (X_BLOCK, lz0), st, st, y0, y1)]                 # under the window
    straps += [_bar((sx_ * X_BLOCK, lz0), (sx_ * X_BLOCK, lz1), st, st, y0, y1) for sx_ in (-1, 1)]
    straps += [_bar((sx_ * X_BLOCK, lz1), SHOULDER, st, st, y0, y1) for sx_ in (-1, 1)]   # over it, to the arm boss
    bosses = [_ycyl(x, z, S["shoulder_screw_boss_d_mm"], y0, yb) for x, z in SHOULDER_SCREWS]
    bosses.append(_ycyl(sx, sz, S["shoulder_boss_d_mm"], y0, Y_BOSS))
    body = union(*straps, *bosses)
    holes = []
    for x, z in SHOULDER_SCREWS:
        holes += [_ycyl(x, z, FAST["m3_clear_mm"], y0 - 1, yb + 1),
                  _ycyl(x, z, S["counterbore_mm"], yb - HEAD_SINK, yb + 1)]
    kx, kz, kd = S["key_x_mm"] / 2 + 0.2, S["key_z_mm"] / 2 + 0.2, S["key_depth_mm"] + 0.2
    holes.append(box(sx - kx, sx + kx, Y_BOSS - kd, Y_BOSS + 1, sz - kz, sz + kz))
    holes += [insert_hole((x, Y_BOSS, z), (0, -1, 0)) for x, z in arm_screws()]
    return cut(body, *holes)


def _bar(a, b, wa, wb, y0, y1):
    """A tapered bar from (x, z) a (width wa) to b (width wb), round at both ends."""
    (ax, az), (bx, bz) = a, b
    d = math.hypot(bx - ax, bz - az)
    nx, nz = -(bz - az) / d, (bx - ax) / d
    pts = [(ax + nx * wa / 2, az + nz * wa / 2), (bx + nx * wb / 2, bz + nz * wb / 2),
           (bx - nx * wb / 2, bz - nz * wb / 2), (ax - nx * wa / 2, az - nz * wa / 2)]
    return union(_xz(pts, y0, y1), _ycyl(ax, az, wa, y0, y1), _ycyl(bx, bz, wb, y0, y1))


RIM, WEB = 2.6, 4.0           # the arm is a channel: full-depth rims at its edges, a web on the outer face


def _pocket(a, b, wa, wb, skip_a, skip_b):
    """The channel's pocket in a bar from a to b, open on the inner face (up as printed)."""
    (ax, az), (bx, bz) = a, b
    d = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / d, (bz - az) / d
    p0 = (ax + ux * skip_a, az + uz * skip_a)
    p1 = (bx - ux * skip_b, bz - uz * skip_b)
    f0, f1 = skip_a / d, 1 - skip_b / d
    w0, w1 = wa + (wb - wa) * f0 - 2 * RIM, wa + (wb - wa) * f1 - 2 * RIM
    return _bar(p0, p1, w0, w1, ARM_Y0 - 1, ARM_Y1 - WEB)


def arm():
    """White PETG, fixed. In the plane outside the wheel: shoulder, elbow over the wheel, the hand in
    front of it (the forward parking stand, with a TPU ring). The hub goes in through the torso's hole,
    its flange presses the torso wall on to the shoulder boss, its tenon takes the fall's torque and two
    M3 x 10 (heads deep in the hub) hold it. Printed outer face down; the hub's closed end bridges."""
    y0, y1, wr, wh = ARM_Y0, ARM_Y1, S["arm_w_root_mm"], S["arm_w_hand_mm"]
    hd, fl = S["hub_d_mm"], S["flange_mm"]
    sx, sz = SHOULDER
    wel = (wr + wh) / 2
    parts = [_bar(SHOULDER, ELBOW, wr, wel, y0, y1), _bar(ELBOW, HAND, wel, wh, y0, y1),
             _ycyl(*ELBOW, wel + 4, y0, y1)]
    hx, hz = HAND
    parts += [_ycyl(hx, hz, S["hand_d_mm"], y0, y1), _ycyl(hx, hz, S["hand_d_mm"] + 2, y0, y0 + 1),
              _ycyl(hx, hz, S["hand_d_mm"] + 2, y1 - 1, y1)]                       # lips that keep the pad on
    f1 = FLANGE_Y0 + fl
    parts += [_ycyl(sx, sz, hd, f1 - EPS, y1), _ycyl(sx, sz, S["flange_d_mm"], FLANGE_Y0, f1),
              _ycyl(sx, sz, hd - 0.4, Y_BOSS, FLANGE_Y0 + EPS)]
    kx, kz = S["key_x_mm"] / 2, S["key_z_mm"] / 2
    parts.append(box(sx - kx, sx + kx, Y_BOSS - S["key_depth_mm"] + 0.4, Y_BOSS + EPS, sz - kz, sz + kz))
    body = union(*parts)
    body = cut(body, _pocket(SHOULDER, ELBOW, wr, wel, hd / 2 + 1.5, (wel + 4) / 2 + 1.5),
               _pocket(ELBOW, HAND, wel, wh, (wel + 4) / 2 + 1.5, S["hand_d_mm"] / 2 + 1.5))
    floor = Y_BOSS + S["screw_floor_mm"]
    lw = S["load_wall_mm"]
    hollow = _ycyl(sx, sz, hd - 2 * lw, floor, y1 - lw)               # the hub is a tube with a closed end
    tubes = [_ycyl(x, z, S["counterbore_mm"] + 2 * lw, floor - EPS, y1) for x, z in arm_screws()]
    holes = [hollow.cut(union(*tubes))]
    for x, z in arm_screws():
        holes += [_ycyl(x, z, S["counterbore_mm"], floor, y1 + 1), _ycyl(x, z, FAST["m3_clear_mm"], Y_BOSS - 5, floor + EPS)]
    holes.append(_ycyl(sx, sz, cap_d() + 0.4, y1 - 0.8, y1 + 1))               # recess for the shoulder cap
    holes.append(_ycyl(*ELBOW, 14.4, y1 - 0.8, y1 + 1))                        # and the elbow cap
    return cut(body, *holes)


def cap_d():
    return S["hub_d_mm"] - 6.0


def shoulder_cap():
    """Ice-blue cap over the two arm screws: two pegs into the counterbores. Pull it off to reach them."""
    sx, sz = SHOULDER
    y1 = ARM_Y1 - 0.8
    disc = _ycyl(sx, sz, cap_d(), y1, y1 + S["cap_mm"])
    pegs = [_ycyl(x, z, S["counterbore_mm"] + 0.1, y1 - 3.0, y1 + EPS) for x, z in arm_screws()]
    return union(disc, *pegs)


def elbow_cap():
    y1 = ARM_Y1 - 0.8
    return _ycyl(*ELBOW, 14.0, y1, y1 + S["cap_mm"])


def hand_pad(printed=False):
    """Black TPU C round the hand, between its two lips, open where the arm joins: it wraps 250 degrees,
    so it snaps on and stays. Printed under size so it grips."""
    hx, hz = HAND
    shrink = S["pad_stretch_mm"] / 2 if printed else 0.0
    d = S["hand_d_mm"] - 2 * shrink
    y0, y1 = ARM_Y0 + 1 + 0.2, ARM_Y1 - 1 - 0.2
    ring = cut(_ycyl(hx, hz, d + 2 * S["pad_mm"], y0, y1), _ycyl(hx, hz, d, y0 - 1, y1 + 1))
    a = math.atan2(ELBOW[1] - hz, ELBOW[0] - hx)            # where the arm joins the hand: the C is open there
    r, half = 30.0, math.radians(55.0)
    wedge = _xz([(hx, hz), (hx + r * math.cos(a - half), hz + r * math.sin(a - half)),
                 (hx + r * math.cos(a), hz + r * math.sin(a)), (hx + r * math.cos(a + half), hz + r * math.sin(a + half))],
                y0 - 1, y1 + 1)
    return cut(ring, wedge)


def wheel_cover_local():
    """Orange PLA+ disc in the wheel's open outer side, in the wheel's own frame (axis +z, inner face at
    z = 0): flush with the rim, a ring down to the hub's end, three countersunk M2 into the hub's pilots.
    Printed outer face down, so the two debossed rings come out clean."""
    w, h, t = WHEEL["width_mm"], WHEEL["hub_length_mm"], S["cover_mm"]
    r_in = R_SEAT - WHEEL["rim_wall_mm"]
    z = (0, 0, 1)
    disc = cyl((0, 0, w - t), z, 2 * (r_in - 0.4), t)
    ring = cyl((0, 0, h), z, 20.0, w - t - h + EPS)
    body = union(disc, ring)
    holes = [cyl((0, 0, h - EPS), z, 6.0, w - t - h)]
    r = WHEEL["cover_pilot_radius_mm"]
    for a in (60, 180, 300):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        holes.append(cyl((r * c, r * s, h), z, 2.2, w))
        holes.append(cq.Solid.makeCone(1.1, 2.0, 0.9, cq.Vector(r * c, r * s, w - 0.9 + EPS), cq.Vector(0, 0, 1)))
    for r0, r1 in ((26.0, 27.2), (14.0, 15.2)):
        holes.append(cut(cyl((0, 0, w - 0.6), z, 2 * r1, 1), cyl((0, 0, w - 0.7), z, 2 * r0, 1.2)))
    return cut(body, *holes)
