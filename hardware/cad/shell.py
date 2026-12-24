"""The Lantern shell as a whole (docs/design/2026-12-redesign-d.md): concept A LANTERN's body with
concept C FIELD's head. Which parts, where, in which colour, how they print, the hardware that holds
them, and what of the bare frame they replace. shell_build.py calls parts(), instances(), hardware()
and DROP.

A part is a dict (spec()): the solid placed on the robot (left side for a mirrored pair), the solid as
it lies on the bed, colour, spool, material, quantity, how it prints. Instance names start with sh_;
screws and inserts keep the makerkit prefixes.
"""
import math

import cadquery as cq

import bought
import olivaw_parts as op
import shell_armour as armour
import shell_body as body
import shell_head as hd
import shell_kit as kit
import shell_limbs as limbs
import shell_lower as lower
import shell_marks as marks
import shell_torso as torso
import shell_trim as trim
import shell_visor as visor
from dims import ELEC, R_WHEEL, WHEEL, Y_OUT, Y_WHEEL, Z_TOP_TOP, mirror_y
from frame import door_boss_y, door_boss_z
from shell_dims import (CHIN_Z0, FACE_X0, FLANGE_Z1, HIP_X1, HZ0, NECK_X, PACK_X1, PED_TOP, S, TX, Y_BOSS, oriented)

ORIGIN, XA = cq.Vector(0, 0, 0), cq.Vector(1, 0, 0)

# What the shell replaces on the bare frame: the TPU bumpers (the hands and the backpack take the falls),
# the switch in the top plate (it moves to the pedestal), and the M3 x 10 of the deck and the top
# (M3 x 16 through the shoulder plates instead).
DROP = ("bumper_", "scr8_bumper", "wsh_bumper", "blk_switch", "ref_switch", "scr10_deck_", "scr10_top_")

SPOOL = {"white": "white PLA+", "orange": "orange PLA+", "black": "black PLA+", "ice": "ice blue PLA",
         "tpu": "black TPU 95A", "red": "red PETG", "yellow": "yellow PLA"}


def spec(solid, color, how, flat=None, material="PLA", qty=1, fill=1.0, group="body", mirror=False, spool=None,
         show=None, inst=None, optional=False, bought_=False, swap=None):
    """One part. flat: the part as it lies on the bed (None: as placed). mirror: a left part whose right
    twin is its mirror image (instances _L and _R; qty 2). show: [(suffix, solid, colour)] for a part
    printed in two colours with a layer swap (drawn so; the mass uses `solid`); swap: the height of the
    swap above the bed, mm. optional: drawn and checked, not in the mass model. bought_: not printed."""
    return dict(solid=solid, color=color, material=material, how=how, flat=flat if flat is not None else solid,
                qty=2 if mirror else qty, fill=fill, group=group, mirror=mirror, spool=spool or SPOOL[color],
                show=show, inst=inst, optional=optional, bought=bought_, swap=swap)


def on_axle(local, side):
    left = local.rotate(ORIGIN, XA, -90).translate(cq.Vector(0, Y_WHEEL, R_WHEEL))
    return left if side == "L" else mirror_y(left)


def _insert_pic(name, mouth, into):
    """The library's insert (top face at z = 0, body along -z) turned so its top faces out of the hole."""
    out = tuple(-c for c in into)
    rot = {(0, 0, 1): {}, (0, 0, -1): {"rx": 180}, (0, 1, 0): {"rx": -90}, (0, -1, 0): {"rx": 90},
           (1, 0, 0): {"ry": 90}, (-1, 0, 0): {"ry": -90}}[out]
    return (name, op.get("m3_insert", detail="simple"), op.loc(*mouth, **rot))


def kept():
    """Stage B's parts, unchanged: the shoulder plates, the arms (the forward stand), the hand pads, the
    backpack's skid and the neck with the kill switch."""
    thick = S["fill_factor_thick"]
    sp, arm = limbs.shoulder_plate(), limbs.arm()
    skid, skid_flat = body.skid()
    n = hd.neck()
    return {
        "shoulder_plate": spec(sp, "black", "plate face down, bosses up", oriented(sp, (0, -1, 0)), "PETG", fill=thick,
                               mirror=True, spool="black PETG"),
        "arm": spec(arm, "white", "outer face down, tenon up; the flange overhangs 3 mm; no support", oriented(arm, (0, 1, 0)),
                    "PETG", fill=thick, mirror=True, spool="white PETG"),
        "hand_pad": spec(limbs.hand_pad(), "tpu", "on its side; 0.6 mm under size, stretched on",
                         oriented(limbs.hand_pad(printed=True), (0, 1, 0)), "TPU", fill=0.9, mirror=True),
        "skid": spec(skid, "tpu", "flat, pegs up", skid_flat, "TPU", fill=0.9),
        "neck": spec(n, "black", "foot down; the pedestal's roof bridges 23 mm", n, "PETG", fill=thick, spool="black PETG"),
    }


def parts():
    """name -> spec, for every part of the shell."""
    P = kept()
    recesses = [marks.recess("name", torso.PROW, torso.NAME_Z), marks.recess("model", -TX, torso.MODEL_Z)]
    t = torso.torso(recesses)
    P["torso"] = spec(t, "white", "crown down; 45-degree facets, the windows bridge; no support", oriented(t, (0, 0, 1)))
    for which, xf, z in (("name", torso.PROW, torso.NAME_Z), ("model", -TX, torso.MODEL_Z)):
        solid, flat, _, _, (base_, letters) = marks.plate(which, xf, z)
        P[f"{which}_plate"] = spec(solid, "black", "face up; pause at 1.2 mm, orange for the letters", flat,
                                   spool="black PLA+, orange from 1.2 mm", swap=1.2,
                                   show=[("", base_, "black"), ("_letters", letters, "orange")])
    chest, crown, back, belly_band = torso.band(recesses, lower.belly_planes(), lower.belly_holes())
    P["band_chest"] = spec(chest, "orange", "prow leg down; the hood leg rises at 45 degrees", oriented(chest, (1, 0, 0)))
    P["band_crown"] = spec(crown, "orange", "flat, crown face down", oriented(crown, (0, 0, 1)))
    P["band_back"] = spec(back, "orange", "back leg down; the crown leg rises at 45 degrees", oriented(back, (-1, 0, 0)))
    bz = torso.window_bezel()
    P["window_bezel"] = spec(bz, "ice", "flat, chamfer up", oriented(bz, (0, -1, 0)), mirror=True)
    b = lower.belly()
    P["belly"] = spec(b, "white", "front face down, open side up; 45-degree facets", oriented(b, (1, 0, 0)))
    P["belly_band"] = spec(belly_band, "orange", "front face down", oriented(belly_band, (1, 0, 0)))
    hz, hz_base, hz_bars = lower.hazard()
    P["hazard"] = spec(hz, "black", "face up; pause at 1.2 mm, yellow for the stripes", oriented(hz, (-1, 0, 0)),
                       spool="black PLA+, yellow from 1.2 mm", swap=1.2,
                       show=[("", hz_base, "black"), ("_stripes", hz_bars, "yellow")])
    door = trim.battery_door([kit.box(30, 50, -56, 56, 71, 99)])
    P["battery_door"] = spec(door, "black", "outer face down, lips up; a window behind the belly's grille", oriented(door, (1, 0, 0)))
    pack = lower.backpack()
    P["backpack"] = spec(pack, "white", "back face down, open side up", oriented(pack, (-1, 0, 0)), "PETG", spool="white PETG")
    st, st_base, st_letters, _ = lower.stencil()
    P["stencil_p1"] = spec(st, "white", "face up; pause at 1.2 mm, black for the letters", oriented(st, (1, 0, 0)),
                           spool="white PLA+, black from 1.2 mm", swap=1.2,
                           show=[("", st_base, "white"), ("_letters", st_letters, "black")])
    f = lower.fender()
    P["fender"] = spec(f, "white", "bracket face down; the arch rises straight", oriented(f, (0, -1, 0)), mirror=True)
    cover = lower.wheel_cover()
    P["wheel_cover"] = spec(on_axle(cover, "L"), "orange", "outer face down; turns with the wheel", oriented(cover, (0, 0, 1)),
                            group="wheel", mirror=True)
    pd, _ = armour.pauldron()
    P["pauldron"] = spec(pd, "orange", "outer face down, pocket up", oriented(pd, (0, 1, 0)), mirror=True)
    d, cap, _ = armour.elbow_joint()
    P["elbow_joint"] = spec(d, "black", "outer face down", oriented(d, (0, 1, 0)), mirror=True)
    P["elbow_cap"] = spec(cap, "ice", "flat, chamfer down", oriented(cap, (0, 1, 0)), mirror=True)
    fa = armour.forearm()
    P["forearm"] = spec(fa, "black", "base down, ribs up", oriented(fa, (0, -1, 0)), mirror=True)
    P.update(head_parts())
    sl = kit.sleeve(visor.sleeve_path(torso.GROMMET, S["torso_z1_mm"]), 8.0)
    P["sleeve"] = spec(sl, "tpu", "bought: 8 mm split loom, 25 cm", material="TPU", fill=0.45, inst="sh_sleeve",
                       spool="8 mm split loom (bought), 25 cm", bought_=True)
    return P


def head_parts():
    P = {}
    h, face, band = visor.head()
    P["head"] = spec(h, "white", "crown down; the visor slot is one 69 mm bridge; no support", oriented(h, (0, 0, 1)))
    P["visor"] = spec(face, "black", "chin down; the tray stands up from it")
    P["head_band"] = spec(band, "orange", "crown face down", oriented(band, (0, 0, 1)))
    lh = visor.lens_hood()
    P["lens_hood"] = spec(lh, "ice", "front face down", oriented(lh, (1, 0, 0)), mirror=True)
    vb, cav = visor.voice_box()
    P["voice_box"] = spec(vb, "black", f"inner face down; the outer face bridges 23 mm; back cavity {cav} cm3 (optional)",
                          oriented(vb, (0, 1, 0)), optional=True)
    pod, ring = visor.sensor_pod()
    P["lens_pod"] = spec(pod, "black", "bracket face down", oriented(pod, (0, -1, 0)))
    P["lens_ring"] = spec(ring, "ice", "flat, chamfer up", oriented(ring, (-1, 0, 0)))
    sock, whip, tip = visor.antenna()
    upright = trim.antenna((0, 0, 0), (0, 0, 1), 62.0)[1]
    P["antenna_socket"] = spec(sock, "black", "flat, chamfer up")
    P["antenna"] = spec(whip, "tpu", "standing; flexible, it survives the falls", upright, "TPU")
    P["antenna_tip"] = spec(tip, "red", "flat; glued on the whip", material="PETG", spool="red PETG")
    st, st_base, st_letters, _ = visor.stencil()
    P["stencil_e01"] = spec(st, "white", "face up; pause at 1.2 mm, black for the letters", oriented(st, (0, -1, 0)),
                            spool="white PLA+, black from 1.2 mm", swap=1.2,
                            show=[("", st_base, "white"), ("_letters", st_letters, "black")])
    return P


def instances(P):
    """(part, instance, placed solid, mirrored) for every copy on the robot."""
    out = []
    for name, sp in P.items():
        inst = sp["inst"] or f"sh_{name}"
        if sp["mirror"]:
            out += [(name, inst + "_L", sp["solid"], False), (name, inst + "_R", kit.mirror_y(sp["solid"]), True)]
        else:
            out.append((name, inst, sp["solid"], False))
    return out


def two_tone(P):
    """instance -> [(suffix, solid, colour)] for the parts printed in two colours (the assembly draws them so)."""
    return {(sp["inst"] or f"sh_{n}"): sp["show"] for n, sp in P.items() if sp["show"]}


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
        items.append(bought.screw(f"scr8_door_{i}", (HIP_X1 + body.WASHER_MM, y, door_boss_z()), (1, 0, 0), 8))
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
    _, scr = armour.pauldron()
    _, _, escr = armour.elbow_joint()
    for n, s, g, grp in scr + escr + trim.fender_screws(lower.TABS, S["torso_y_mm"] / 2):
        items += [(n + "_L", s, g, grp), (n + "_R", kit.mirror_y(s), g, grp)]
    return items, pics
