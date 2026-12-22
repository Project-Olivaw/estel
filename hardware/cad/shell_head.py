"""The head's mechanics: the neck pedestal with the kill switch (stage B, unchanged), the screws that
hold the chin and the head, the two OLED eyes' mounts, and the head-set builder that splits a faceted
helmet into the white shell and the black chin-and-visor part. The helmet's look is shell_visor.py."""
import math

import cadquery as cq

import shell_kit as kit
from dims import BUMPER, BUMPER_SCREW_X, EPS, FAST, FRAME, Z_TOP_TOP, box, cut, cyl, union
from shell_dims import (CHIN_Z0, FACE_X0, FLANGE_Z1, GAP, HX1, HZ0, NECK_X, PED_TOP, PED_X0, PED_X1, PED_Y, S,
                        insert_hole, rounded_block)

Z = (0, 0, 1)
BOSS_H = FAST["m3_insert_depth_mm"] + 0.6
HEAD_SCREWS = [(6.0, 34.0), (6.0, -34.0), (-22.0, 32.0), (-22.0, -32.0)]


def neck_screws():
    """(x, y) of the three M3 that hold the chin on the neck's flange."""
    r = S["neck_screw_r_mm"]
    return [(NECK_X + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, 120, 240)]


def head_screws():
    """(x, y) of the four M3 from under the chin into the helmet's corner bosses (clear of the OLEDs)."""
    return list(HEAD_SCREWS)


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


def oled_centre(sy):
    """Centre of an OLED board (y, z): its active area is 0.4 mm above the board's centre."""
    return sy * S["eye_y_mm"], S["eye_z_mm"] - 0.4


def oled_holes(sy):
    y, z = oled_centre(sy)
    h = S["oled_hole_pitch_mm"] / 2
    return [(y + a, z + b) for a in (-h, h) for b in (-h, h)]


def head_set(planes, wall, face_cut, bottom_index=0):
    """The helmet as two parts from one faceted hull: the white shell (open at the bottom, corner bosses
    with inserts) and the black chin (one print with whatever of the skin lies inside `face_cut`).
    planes[bottom_index] is the bottom (z = HZ0). Returns (head, chin)."""
    shell = kit.hull_shell(planes, wall, open_planes=(bottom_index,))
    head = shell.cut(_grown_box(face_cut, GAP)) if face_cut is not None else shell
    bosses = [kit.cyl((x, y, HZ0), Z, FAST["m3_insert_boss_mm"], BOSS_H) for x, y in HEAD_SCREWS]
    hull = kit.hull(planes)
    head = kit.union(head, *[b.intersect(hull) for b in bosses])
    head = head.cut(kit.compound([insert_hole((x, y, HZ0), Z) for x, y in HEAD_SCREWS]))
    chin_planes = [(n, d) if i != bottom_index else (n, -CHIN_Z0) for i, (n, d) in enumerate(planes)]
    chin = kit.hull(chin_planes).intersect(kit.box(-200, 200, -200, 200, CHIN_Z0, HZ0))
    face = kit.union(shell.intersect(face_cut), chin) if face_cut is not None else chin
    holes = [kit.cyl((NECK_X, 0, CHIN_Z0 - 1), Z, S["neck_bore_mm"], 4)]
    holes += [kit.cyl((x, y, CHIN_Z0 - 1), Z, FAST["m3_clear_mm"], 4) for x, y in neck_screws() + HEAD_SCREWS]
    face = face.cut(kit.compound(holes + chin_pockets()))
    return head, face


def chin_pockets():
    """The chin is a honeycomb: hex cells (7 mm, 1.6 mm webs) through it, solid round the neck's bore, the
    flange's three screws, the head's four screws and the visor's foot."""
    keep = [(NECK_X, 0.0, S["neck_screw_r_mm"] + 3.5)] + [(x, y, 4.6) for x, y in HEAD_SCREWS]
    pl = cq.Plane(origin=(0, 0, CHIN_Z0), xDir=(1, 0, 0), normal=(0, 0, 1))
    x0, x1, hy = S["head_x0_mm"] + 4.0, S["head_x1_mm"] - S["face_mm"] - 3.0, S["head_y_mm"] / 2 - 5.0
    return [kit.hex_field(pl, (x0 + x1) / 2, 0.0, x1 - x0, 2 * hy, 7.0, 1.6, S["chin_mm"], avoid=keep)]


def _grown_box(solid, g):
    bb = solid.BoundingBox()
    return kit.box(bb.xmin - g, bb.xmax + g, bb.ymin - g, bb.ymax + g, bb.zmin - g, bb.zmax + g)


def eye_windows(face):
    """Cut the two OLED windows through the visor plate (x = FACE_X0 .. HX1) and add the four standoffs
    behind each one (M2 pilots); each board hangs on them, glass against the plate."""
    ew, eh, sd = S["eye_w_mm"], S["eye_h_mm"], S["oled_standoff_mm"]
    posts, holes = [], []
    for sy in (1, -1):
        y = sy * S["eye_y_mm"]
        holes.append(cq.Workplane(obj=kit.box(FACE_X0 - 1, HX1 + 8, y - ew / 2, y + ew / 2, S["eye_z_mm"] - eh / 2,
                                              S["eye_z_mm"] + eh / 2)).edges("|X").fillet(2.5).val())
        glass = kit.box(FACE_X0 - sd - 1, FACE_X0 + 0.02, y - 13.6, y + 13.6, oled_centre(sy)[1] - 11.0, oled_centre(sy)[1] + 9.0)
        for py, pz in oled_holes(sy):
            posts.append(kit.cyl((FACE_X0 + 0.01, py, pz), (-1, 0, 0), 4.5, sd + 0.01).cut(glass))
            holes.append(kit.cyl((FACE_X0 - sd - 0.01, py, pz), (1, 0, 0), FAST["m2_pilot_mm"], sd + S["face_mm"] - 0.6))
    return kit.union(face, *posts).cut(kit.compound(holes))
