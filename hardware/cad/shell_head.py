"""Neck pedestal, head, the face with the two OLED eyes, eye frames and ears."""
import math

import cadquery as cq

from dims import BUMPER, BUMPER_SCREW_X, EPS, FAST, FRAME, Z_TOP_TOP, box, cut, cyl, union
from shell_dims import (CH, CHIN_Z0, FACE_X0, FLANGE_Z1, GAP, HX0, HX1, HY, HZ0, HZ1, NECK_X, PED_TOP, PED_X0,
                        PED_X1, PED_Y, S, W, insert_hole, rounded_block)

Z = (0, 0, 1)


def neck_screws():
    """(x, y) of the three M3 that hold the chin on the neck's flange."""
    r = S["neck_screw_r_mm"]
    return [(NECK_X + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, 120, 240)]


def head_screws():
    """(x, y) of the four M3 from under the chin into the head's corner bosses (clear of the OLEDs)."""
    y = HY - 6.0
    return [(x, s * y) for x in (8.0, HX0 + 8.0) for s in (1, -1)]


def foot_screws():
    return [(sx * BUMPER_SCREW_X, sy * BUMPER["screw_y_mm"]) for sx in (1, -1) for sy in (1, -1)]


def switch_xy():
    return S["switch_x_mm"], 0.0


def neck():
    """Black PETG, foot down. An H-shaped foot on the four bumper inserts (M3 x 8), a hollow pedestal with
    the kill switch in its 2 mm roof (the clips catch under it), and the neck column: a 45-degree cone up to
    the flange that carries the head, with three inserts from above. The OLED wires go down the bore and
    out through the top plate's old switch cut-out."""
    f, fb, fy = S["foot_mm"], S["foot_bar_mm"] / 2, S["foot_y_mm"] / 2
    z0 = Z_TOP_TOP
    bars = [rounded_block(sx * BUMPER_SCREW_X - fb, sx * BUMPER_SCREW_X + fb, -fy, fy, z0, z0 + f, 4.0)
            for sx in (1, -1)]
    spine = box(PED_X1 - 1, BUMPER_SCREW_X, -6.0, 6.0, z0, z0 + f)
    pw = S["pedestal_wall_mm"]
    ped = rounded_block(PED_X0, PED_X1, -PED_Y, PED_Y, z0, PED_TOP, 3.0)
    roof = S["pedestal_roof_mm"]
    inner = rounded_block(PED_X0 + pw, PED_X1 - pw, -PED_Y + pw, PED_Y - pw, z0 - 1, PED_TOP - roof, 1.5)
    nd, fl = S["neck_d_mm"], S["neck_flange_mm"]
    fd = S["neck_flange_d_mm"]
    zf0 = FLANGE_Z1 - fl
    cone_h = (fd - nd) / 2
    col = cyl((NECK_X, 0, PED_TOP - EPS), Z, nd, zf0 - cone_h - PED_TOP + 2 * EPS)
    cone = cq.Solid.makeCone(nd / 2, fd / 2, cone_h, cq.Vector(NECK_X, 0, zf0 - cone_h), cq.Vector(*Z))
    flange = cyl((NECK_X, 0, zf0 - EPS), Z, fd, fl + EPS)
    body = union(*bars, spine, ped.cut(inner), col, cone, flange)
    sx, sy = switch_xy()
    holes = [box(sx - FRAME["switch_cutout_x_mm"] / 2, sx + FRAME["switch_cutout_x_mm"] / 2,
                 sy - FRAME["switch_cutout_y_mm"] / 2, sy + FRAME["switch_cutout_y_mm"] / 2, PED_TOP - roof - 1, PED_TOP + 1)]
    holes.append(cyl((NECK_X, 0, PED_TOP - roof - 1), Z, S["neck_bore_mm"], FLANGE_Z1 - PED_TOP + roof + 2))
    holes += [cyl((x, y, z0 - 1), Z, FAST["m3_clear_mm"], f + 2) for x, y in foot_screws()]
    holes += [insert_hole((x, y, FLANGE_Z1), (0, 0, -1)) for x, y in neck_screws()]
    return cut(body, *holes)


def head():
    """White PLA+ shell, open at the bottom and in a U at the front where the face sits. Printed open
    side down: the crown's 45-degree chamfers need no support and its flat middle bridges. Four corner
    bosses take inserts from below; two holes take the ears' pegs."""
    ci = CH - W * (2 - math.sqrt(2))
    outer = rounded_block(HX0, HX1, -HY, HY, HZ0, HZ1, S["head_r_mm"], ch=CH)
    inner = rounded_block(HX0 + W, HX1 - W, -HY + W, HY - W, HZ0 - 1, HZ1 - W, S["head_r_mm"] - W, ch=ci)
    body = outer.cut(inner)
    bosses = [cyl((x, y, HZ0), Z, FAST["m3_insert_boss_mm"], FAST["m3_insert_depth_mm"] + 0.6) for x, y in head_screws()]
    zb = HZ0 + FAST["m3_insert_depth_mm"] + 0.6
    walls = [box(x - 2.5, x + 2.5, min(y, math.copysign(HY - W / 2, y)), max(y, math.copysign(HY - W / 2, y)), HZ0, zb)
             for x, y in head_screws()]
    body = union(body, *[b.intersect(outer) for b in bosses + walls])
    fy, fz = S["face_y_mm"] / 2 + GAP / 2, S["face_z1_mm"] + GAP / 2
    u = cq.Workplane(obj=box(HX1 - 3 * W, HX1 + 1, -fy, fy, HZ0 - 5, fz)).edges("|X").fillet(4.0).val()
    holes = [u] + [insert_hole((x, y, HZ0), Z) for x, y in head_screws()]
    holes += [cyl((ear_x(), s * (HY + 1), S["eye_z_mm"]), (0, -s, 0), S["peg_d_mm"] + 0.2, W + 2) for s in (1, -1)]
    return cut(body, *holes)


def ear_x():
    return (HX0 + HX1) / 2


def _eye_rect(x0, x1, y, z, w, h, r):
    return cq.Workplane(obj=box(x0, x1, y - w / 2, y + w / 2, z - h / 2, z + h / 2)).edges("|X").fillet(r).val()


def oled_centre(sy):
    """Centre of an OLED board (y, z): its active area is 0.4 mm above the board's centre."""
    return sy * S["eye_y_mm"], S["eye_z_mm"] - 0.4


def oled_holes(sy):
    y, z = oled_centre(sy)
    return [(y + a, z + b) for a in (-12.0, 12.0) for b in (-12.0, 12.0)]


def face():
    """Black PLA+: the face plate with two eye windows and the chin under the head, one part. Each OLED
    hangs on four standoffs behind its window (M2 x 4 into pilots), glass against the plate. Printed face
    down; the chin stands up as a wall. Three M3 x 8 hold it on the neck, four M3 x 8 hold the head on it."""
    fy, fz1, sd = S["face_y_mm"] / 2, S["face_z1_mm"], S["oled_standoff_mm"]
    plate = cq.Workplane(obj=box(FACE_X0, HX1, -fy, fy, HZ0 - EPS, fz1)).edges("|X and >Z").fillet(4.0).val()
    chin = rounded_block(HX0, HX1, -HY, HY, CHIN_Z0, HZ0, S["head_r_mm"])
    posts = [cyl((FACE_X0 + EPS, y, z), (-1, 0, 0), 4.5, sd + EPS) for sy in (1, -1) for y, z in oled_holes(sy)]
    glass = [box(FACE_X0 - sd - 1, FACE_X0 + EPS, sy * S["eye_y_mm"] - 13.6, sy * S["eye_y_mm"] + 13.6,
                 oled_centre(sy)[1] - 1.0 - 10.0, oled_centre(sy)[1] - 1.0 + 10.0) for sy in (1, -1)]
    posts = [p.cut(g) for p in posts for g in glass if p.BoundingBox().ymin * g.BoundingBox().ymin > 0]   # clear of the glass
    body = union(plate, chin, *posts)
    ew, eh, fw, fh = S["eye_w_mm"], S["eye_h_mm"], S["eye_frame_w_mm"], S["eye_frame_h_mm"]
    holes = []
    for sy in (1, -1):
        y = sy * S["eye_y_mm"]
        holes.append(_eye_rect(FACE_X0 - 1, HX1 + 1, y, S["eye_z_mm"], ew, eh, 2.5))
        holes.append(_eye_rect(HX1 - S["mark_mm"], HX1 + 1, y, S["eye_z_mm"], fw + 0.4, fh + 0.4, 6.2))
        holes += [cyl((FACE_X0 - sd - EPS, y, z), (1, 0, 0), FAST["m2_pilot_mm"], sd + S["face_mm"] - 0.6) for y, z in oled_holes(sy)]
    holes.append(cyl((NECK_X, 0, CHIN_Z0 - 1), Z, S["neck_bore_mm"], S["chin_mm"] + 2))
    holes += [cyl((x, y, CHIN_Z0 - 1), Z, FAST["m3_clear_mm"], S["chin_mm"] + 2) for x, y in neck_screws() + head_screws()]
    holes += [rounded_block(2.0, FACE_X0 - 3.0, -HY + 8.0, HY - 8.0, CHIN_Z0 - 1, HZ0 + 1, 4.0)]
    holes += [rounded_block(HX0 + 3.0, NECK_X - 12.0, s * 8.0 if s > 0 else -HY + 4.0, HY - 4.0 if s > 0 else -8.0,
                            CHIN_Z0 - 1, HZ0 + 1, 3.0) for s in (1, -1)]
    return cut(body, *holes)


def eye_frame(sy):
    """Orange PLA+ ring round an eye window, glued into the face's 0.6 mm recess (stands 1.0 mm proud)."""
    y, z, x0 = sy * S["eye_y_mm"], S["eye_z_mm"], HX1 - S["mark_mm"]
    ring = _eye_rect(x0, x0 + S["eye_frame_mm"], y, z, S["eye_frame_w_mm"], S["eye_frame_h_mm"], 6.0)
    return ring.cut(_eye_rect(x0 - 1, x0 + 3, y, z, S["eye_w_mm"] + 0.4, S["eye_h_mm"] + 0.4, 2.7))


def ear(sy):
    """Ice-blue cap on the side of the head, a peg glued into the head's hole."""
    y = sy * HY
    disc = cyl((ear_x(), y, S["eye_z_mm"]), (0, sy, 0), S["ear_d_mm"], S["ear_mm"])
    disc = cq.Workplane(obj=disc).faces(">Y" if sy > 0 else "<Y").edges().chamfer(1.0).val()
    peg = cyl((ear_x(), y + sy * EPS, S["eye_z_mm"]), (0, -sy, 0), S["peg_d_mm"], 3.0)
    return union(disc, peg)
