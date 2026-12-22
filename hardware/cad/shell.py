"""The Companion shell as a whole: which parts, where, how they print, the hardware that holds them,
and what of the bare frame they replace. build.py calls parts(), placed(), hardware() and DROP.

Instance names start with sh_ (printed shell parts); screws and inserts keep the makerkit prefixes.
"""
import math

import cadquery as cq

import bought
import olivaw_parts as op
import shell_body as body
import shell_head as hd
import shell_limbs as limbs
import shell_marks as marks
from dims import ELEC, R_WHEEL, WHEEL, Y_OUT, Y_WHEEL, Z_TOP_TOP, mirror_y
from frame import door_boss_y, door_boss_z
from shell_dims import (CHIN_Z0, FACE_X0, FLANGE_Z1, HIP_X1, HZ0, NECK_X, PACK_X1, PED_TOP, S, TX, Y_BOSS, oriented)

ORIGIN, XA = cq.Vector(0, 0, 0), cq.Vector(1, 0, 0)

# What the shell replaces on the bare frame: the TPU bumpers (the hands and the backpack take the falls),
# the switch in the top plate (it moves to the pedestal), and the M3 x 10 of the deck and the top
# (M3 x 16 through the shoulder plates instead).
DROP = ("bumper_", "scr8_bumper", "wsh_bumper", "blk_switch", "ref_switch", "scr10_deck_", "scr10_top_")


TWO_TONE = {}   # instance -> (base, letters): the assembly STEP draws the plates in two colours


def on_axle(local, side):
    left = local.rotate(ORIGIN, XA, -90).translate(cq.Vector(0, Y_WHEEL, R_WHEEL))
    return left if side == "L" else mirror_y(left)


def _insert_pic(name, mouth, into):
    """The library's insert (top face at z = 0, body along -z) turned so its top faces out of the hole."""
    out = tuple(-c for c in into)
    rot = {(0, 0, 1): {}, (0, 0, -1): {"rx": 180}, (0, 1, 0): {"rx": -90}, (0, -1, 0): {"rx": 90},
           (1, 0, 0): {"ry": 90}, (-1, 0, 0): {"ry": -90}}[out]
    return (name, op.get("m3_insert", detail="simple"), op.loc(*mouth, **rot))


def parts():
    """name -> dict(solid placed left/front, flat, material, spool, qty, how, fill, group)."""
    thick, tpu = S["fill_factor_thick"], 0.9
    t, arm, sp = body.torso(), limbs.arm(), limbs.shoulder_plate()
    door, pack, (skid, skid_flat) = body.battery_door(), body.backpack(), body.skid()
    cover = limbs.wheel_cover_local()
    nm, nm_flat, _, _, nm_two = marks.plate("name", TX, body.mark_z())
    md, md_flat, _, _, md_two = marks.plate("model", -TX, body.mark_z())
    P = {}

    def add(name, solid, flat, material, spool, qty, how, fill=1.0, group="body"):
        P[name] = dict(solid=solid, flat=flat, material=material, spool=spool, qty=qty, how=how, fill=fill, group=group)
    add("torso", t, oriented(t, (0, 0, 1)), "PLA", "white PLA+", 1, "crown down; the side windows bridge 46 mm, the shoulder holes print as arches; no support")
    add("battery_door", door, oriented(door, (1, 0, 0)), "PLA", "black PLA+", 1, "outer face down, lips up")
    add("backpack", pack, oriented(pack, (-1, 0, 0)), "PETG", "white PETG", 1, "back face down, open side up")
    add("skid", skid, skid_flat, "TPU", "black TPU 95A", 1, "flat, pegs up", fill=tpu)
    add("shoulder_plate", sp, oriented(sp, (0, -1, 0)), "PETG", "black PETG", 2, "plate face down, bosses up", fill=thick)
    add("arm", arm, oriented(arm, (0, 1, 0)), "PETG", "white PETG", 2, "outer face down, tenon up; the flange overhangs 3 mm; no support", fill=thick)
    pad, pad_flat = limbs.hand_pad(), limbs.hand_pad(printed=True)
    add("hand_pad", pad, oriented(pad_flat, (0, 1, 0)), "TPU", "black TPU 95A", 2, "on its side; 0.6 mm under size", fill=tpu)
    sc, ec = limbs.shoulder_cap(), limbs.elbow_cap()
    add("shoulder_cap", sc, oriented(sc, (0, 1, 0)), "PLA", "ice blue PLA", 2, "cap face down, pegs up")
    add("elbow_cap", ec, oriented(ec, (0, 1, 0)), "PLA", "ice blue PLA", 2, "flat")
    add("wheel_cover", on_axle(cover, "L"), oriented(cover, (0, 0, 1)), "PLA", "orange PLA+", 2,
        "outer face down; turns with the wheel", group="wheel")
    n = hd.neck()
    add("neck", n, n, "PETG", "black PETG", 1, "foot down; the pedestal's roof bridges 23 mm", fill=thick)
    h, f = hd.head(), hd.face()
    add("head", h, oriented(h, (0, 0, 1)), "PLA", "white PLA+", 1, "crown down; 45 degree chamfers, no support")
    add("face", f, oriented(f, (1, 0, 0)), "PLA", "black PLA+", 1, "face down, chin standing up")
    ef = hd.eye_frame(1)
    add("eye_frame", ef, oriented(ef, (1, 0, 0)), "PLA", "orange PLA+", 2, "flat")
    e = hd.ear(1)
    add("ear", e, oriented(e, (0, 1, 0)), "PLA", "ice blue PLA", 2, "cap face down, peg up")
    TWO_TONE["sh_name_plate"], TWO_TONE["sh_model_plate"] = nm_two, md_two
    add("name_plate", nm, nm_flat, "PLA", "black PLA+, orange from 1.6 mm", 1, "face up; pause at 1.6 mm, orange for the letters")
    add("model_plate", md, md_flat, "PLA", "black PLA+, orange from 1.6 mm", 1, "face up; pause at 1.6 mm, orange for the letters")
    return P


def placed(P):
    """(part, instance, solid) for every printed shell copy on the robot."""
    s = {k: v["solid"] for k, v in P.items()}
    out = [("torso", "sh_torso", s["torso"]), ("battery_door", "sh_battery_door", s["battery_door"]),
           ("backpack", "sh_backpack", s["backpack"]),
           ("skid", "sh_skid", s["skid"]), ("neck", "sh_neck", s["neck"]), ("head", "sh_head", s["head"]),
           ("face", "sh_face", s["face"]), ("name_plate", "sh_name_plate", s["name_plate"]),
           ("model_plate", "sh_model_plate", s["model_plate"]),
           ("eye_frame", "sh_eye_frame_L", s["eye_frame"]), ("eye_frame", "sh_eye_frame_R", mirror_y(s["eye_frame"])),
           ("ear", "sh_ear_L", s["ear"]), ("ear", "sh_ear_R", mirror_y(s["ear"]))]
    for part in ("shoulder_plate", "arm", "hand_pad", "shoulder_cap", "elbow_cap", "wheel_cover"):
        out += [(part, f"sh_{part}_L", s[part]), (part, f"sh_{part}_R", mirror_y(s[part]))]
    return out


def hardware():
    """(mass items, library pictures). Mass items are bought.py reference bodies (name, solid, g, group);
    names starting with mass_ are for the mass model only. The pictures are (name, part, location) of the
    makerkit's models: the OLEDs, the switch, the inserts."""
    items, pics = [], []
    for side, sg in (("L", 1), ("R", -1)):
        for i, (x, z) in enumerate(limbs.SHOULDER_SCREWS, 1):
            y = sg * (Y_OUT + limbs.SCREW_BOSS - limbs.HEAD_SINK)
            items.append(bought.screw(f"scr16_shoulder_{side}_{i}", (x, y, z), (0, sg, 0), 16))
        y_floor = Y_BOSS + S["screw_floor_mm"]
        for i, (x, z) in enumerate(limbs.arm_screws(), 1):
            items.append(bought.screw(f"scr10_arm_{side}_{i}", (x, sg * y_floor, z), (0, sg, 0), 10))
            items.append(bought.insert(f"ins_arm_{side}_{i}", (x, sg * Y_BOSS, z), (0, -sg, 0)))
            pics.append(_insert_pic(f"ins_arm_{side}_{i}", (x, sg * Y_BOSS, z), (0, -sg, 0)))
        for i, a in enumerate((60, 180, 300), 1):
            r = WHEEL["cover_pilot_radius_mm"]
            loc_x, loc_z = r * math.cos(math.radians(a)), -r * math.sin(math.radians(a))
            y = sg * (Y_WHEEL + WHEEL["width_mm"])
            items.append(bought.screw(f"m2_cover_{side}_{i}", (loc_x, y, R_WHEEL + loc_z), (0, sg, 0), 10, dia=2.0,
                                      head=3.8, head_h=0.01, group="wheel"))
    for i, (x, y) in enumerate(hd.foot_screws(), 1):
        items.append(bought.screw(f"scr8_foot_{i}", (x, y, Z_TOP_TOP + S["foot_mm"]), (0, 0, 1), 8))
    for i, (x, y) in enumerate(hd.neck_screws(), 1):
        items.append(bought.screw(f"scr8_chin_{i}", (x, y, HZ0), (0, 0, 1), 8))
        items.append(bought.insert(f"ins_neck_{i}", (x, y, FLANGE_Z1), (0, 0, -1)))
        pics.append(_insert_pic(f"ins_neck_{i}", (x, y, FLANGE_Z1), (0, 0, -1)))
    for i, (x, y) in enumerate(hd.head_screws(), 1):
        items.append(bought.screw(f"scr8_head_{i}", (x, y, CHIN_Z0), (0, 0, -1), 8))
        items.append(bought.insert(f"ins_head_{i}", (x, y, HZ0), (0, 0, 1)))
        pics.append(_insert_pic(f"ins_head_{i}", (x, y, HZ0), (0, 0, 1)))
    for end, sx in (("F", 1), ("B", -1)):
        for i, y in enumerate((door_boss_y(), -door_boss_y()), 1):
            mouth = (sx * 38.0, y, door_boss_z())
            items.append(bought.insert(f"ins_door_{end}_{i}", mouth, (-sx, 0, 0)))
            pics.append(_insert_pic(f"ins_door_{end}_{i}", mouth, (-sx, 0, 0)))
    for i, y in enumerate((door_boss_y(), -door_boss_y()), 1):
        items.append(bought.screw(f"scr8_door_{i}", (HIP_X1, y, door_boss_z()), (1, 0, 0), 8))
        items.append(bought.screw(f"scr10_pack_{i}", (PACK_X1 - S["screw_floor_mm"], y, door_boss_z()), (-1, 0, 0), 10))
    for side, sg in (("L", 1), ("R", -1)):
        y, z = hd.oled_centre(sg)
        board_back = FACE_X0 - S["oled_standoff_mm"] - 1.2
        pics.append((f"pcb_oled_{side}", op.get("ssd1306_096"), op.loc(board_back, y, z, rx=90, rz=90)))
        items.append((f"mass_oled_{side}", cq.Solid.makeBox(4, 28, 28, cq.Vector(board_back - 2.8, y - 14, z - 14)), 3.0, "body"))
        for i, (hy, hz) in enumerate(hd.oled_holes(sg), 1):
            items.append(bought.screw(f"m2_oled_{side}_{i}", (board_back, hy, hz), (-1, 0, 0), 4, dia=2.0,
                                      head=3.8, head_h=1.3))
    sx, sy = hd.switch_xy()
    pics.append(("ref_switch", op.get("rocker_switch"), op.loc(sx, sy, PED_TOP, rz=90)))
    items.append(("mass_switch", cq.Solid.makeBox(13, 20, 20, cq.Vector(sx - 6.5, sy - 10, PED_TOP - 20)), ELEC["switch_mass_g"], "body"))
    wz = (PED_TOP + HZ0) / 2
    items.append(("mass_face_wires", cq.Solid.makeBox(4, 4, 4, cq.Vector(NECK_X - 2, -2, wz - 2)), 4.0, "body"))
    return items, pics

