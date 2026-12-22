"""The shell's numbers: params.toml [shell] plus what follows from it and from the frame.

Robot frame as everywhere: x forward, y left, z up, origin on the floor under the axle.
"""
import cadquery as cq

from dims import (EPS, FAST, FRAME, P, R_WHEEL, WHEEL, X_H, Y_OUT, Y_WHEEL, Z_DECK, Z_TOP_TOP, box, cyl)

S = P["shell"]
W, LW, CH, GAP = S["wall_mm"], S["load_wall_mm"], S["chamfer_mm"], S["panel_gap_mm"]

TX, TY = S["torso_x_mm"] / 2, S["torso_y_mm"] / 2
TZ0, TZ1 = S["torso_z0_mm"], S["torso_z1_mm"]
Y_BOSS = Y_OUT + S["shoulder_boss_mm"]               # face of the shoulder bosses, 77
Y_TORSO_IN = TY - W                                   # inner face of the torso's side wall
SHOULDER = (S["shoulder_x_mm"], S["shoulder_z_mm"])
ELBOW = (S["elbow_x_mm"], S["elbow_z_mm"])
HAND = (S["hand_x_mm"], S["hand_z_mm"])
ARM_Y0, ARM_Y1 = S["arm_y0_mm"], S["arm_y0_mm"] + S["arm_mm"]
FLANGE_Y0 = TY - 0.1                                  # the flange presses the torso wall 0.1 mm onto the boss
Y_WHEEL_OUT = Y_WHEEL + WHEEL["width_mm"]

PED_X0, PED_X1, PED_Y = S["pedestal_x0_mm"], S["pedestal_x1_mm"], S["pedestal_y_mm"] / 2
PED_TOP = TZ1 + S["pedestal_rise_mm"]
NECK_X = S["neck_x_mm"]
HX0, HX1, HY, HZ0, HZ1 = S["head_x0_mm"], S["head_x1_mm"], S["head_y_mm"] / 2, S["head_z0_mm"], S["head_z1_mm"]
CHIN_Z0 = HZ0 - S["chin_mm"]
FLANGE_Z1 = CHIN_Z0
FACE_X0 = HX1 - S["face_mm"]

HIP_X0 = X_H + 0.2                                    # inner face of a hip panel, 0.2 mm off the frame
HIP_X1 = HIP_X0 + S["hip_mm"]
HIP_Z1 = Z_DECK - 0.4                                 # its hook ends under the deck's edge
PACK_X1 = -HIP_X0                                     # the backpack's open face, 0.2 mm off the frame's back


def oriented(solid, normal_to_bed):
    """Turn a part so that `normal_to_bed` (a unit axis of the robot frame) points down, onto the bed."""
    n = cq.Vector(*normal_to_bed)
    if n.z < -0.5:
        return solid
    if n.z > 0.5:
        return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    axis = cq.Vector(0, 0, -1).cross(n)
    return solid.rotate(cq.Vector(0, 0, 0), axis, -90)


def chamfer_top(solid, size, z_face):
    """45-degree chamfer on every edge of the face at z_face (crown edges)."""
    return cq.Workplane(obj=solid).faces(cq.selectors.NearestToPointSelector((0, 0, z_face))).edges().chamfer(size).val()


def shell_out(outer, wall, inner_fn):
    """outer minus inner_fn(wall) (inner_fn gives the same body shrunk by wall)."""
    return outer.cut(inner_fn(wall)).clean()


def rounded_block(x0, x1, y0, y1, z0, z1, r, ch=0.0, ch_bottom=0.0):
    """Box with vertical edges rounded r and the top (and bottom) edges chamfered 45 degrees."""
    b = box(x0, x1, y0, y1, z0, z1)
    r = min(r, (x1 - x0) / 2.01, (y1 - y0) / 2.01)
    wp = cq.Workplane(obj=b)
    if r > 0.2:
        wp = wp.edges("|Z").fillet(r)
    if ch > 0:
        wp = wp.faces(">Z").edges().chamfer(ch)
    if ch_bottom > 0:
        wp = wp.faces("<Z").edges().chamfer(ch_bottom)
    return wp.val()


def screw_hole(p, axis, length):
    return cyl(p, axis, FAST["m3_clear_mm"], length)


def insert_hole(mouth, into):
    d = FAST["m3_insert_depth_mm"]
    a = cq.Vector(*into)
    start = cq.Vector(*mouth) - a * EPS
    return cyl(tuple(start), into, FAST["m3_insert_hole_mm"], d + EPS)


__all__ = ["S", "W", "LW", "CH", "GAP", "EPS", "FAST", "FRAME", "R_WHEEL", "X_H", "Y_OUT", "Z_TOP_TOP"]
