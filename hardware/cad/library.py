"""The bought parts as the makerkit's detailed models (olivaw_parts), placed where bought.py puts its
reference bodies. They go into the assembly STEP (so the manual draws the real ESP32, drivers, motors,
pack, switch and inserts) and into the interference check. The mass model stays in bought.py: its
reference bodies and the params.toml masses give mass.toml, so swapping the pictures moved no gain.

Each entry is (instance name, part, placement). Where a library part and this project's mount
disagree, the mount wins and CAD_REPORT.md says so (MISMATCHES below).
"""
import dataclasses

import cadquery as cq

import olivaw_parts as op
from dims import (BUMPER, BUMPER_SCREW_X, CLAMP_SCREW_Y, CROSS_SCREWS, ELEC, MOTOR, R_WHEEL, SWITCH_X, WHEEL, X_BLOCK,
                  Y_END, Y_IN, Y_WHEEL, Z_BOARD, Z_BOARD_TOP, Z_TOP_TOP, Z_TRAY, Z_TRAY_TOP)
from frame import clamp_pad_x

loc = op.loc

# Reference bodies in bought.py that the library parts replace in the STEP and the interference check.
REPLACED_PREFIXES = ("ref_motor_", "pcb_esp32", "blk_esp32_can", "blk_esp32_usb", "pcb_tmc_", "blk_tmc_L_sink",
                     "blk_tmc_R_sink", "pcb_buck", "pcb_imu", "blk_imu_chip", "bat_lipo", "blk_switch", "ins_")

MISMATCHES = [
    "GY-6500: the library board has its two holes at (+-5, +5) mm along the long side; the tray's M2 pilots "
    "are at x = +10, y = +-5 (params.toml, the Lazaro numbers). Both are [measure]: the tray is kept; read "
    "the real board's holes before printing `battery_tray`, or hold the board with double-sided tape",
    "LiPo: the library's OVONIC 3S 2200 is 105 x 33 x 21 mm and 168 g; the tray and the straps are sized for "
    "106 x 35 x 26 mm and the mass model uses 185 g (params.toml, [measure]). Kept: the straps tighten on a "
    "lower pack. The pack is drawn without its leads: they leave the right end 7 mm from the side plate and "
    "bend up there, which a straight library lead cannot show",
    "Rocker switch: the library's snap clips stand 0.4 to 1.2 mm proud of a 13 mm cut-out, made for a 1 to 2 mm "
    "panel; the top plate is 6 mm thick, so the clips press on the cut-out wall instead of catching under it. "
    "Kept: check the fit on the real switch; a drop of glue holds it if the clips do not",
    "ESP32 DevKit V1 and TMC2209: the library draws male headers with a 2.5 mm plastic spacer under the board; "
    "the project's 8.5 mm female headers are boxes under the same board, so pins and spacer sit inside them. "
    "The real stack is a little taller [measure]",
    "M3 heat-set inserts: drawn at their 4.6 mm outer size in the project's 4.0 mm holes, as melted in",
]


def nema17(side):
    """Left shaft along +y, right along -y; the D flat faces +x on both (the wheels' set screws are there).
    The shaft turns, so the stator is drawn turned half a turn on the left: both connectors face down,
    away from the battery tray."""
    p = op.get("nema17", body=MOTOR["body_length_mm"])
    if side == "L":
        half = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
        p = dataclasses.replace(p, subs=[(n, s if n == "steel.shaft" else s.moved(half)) for n, s in p.subs])
        return (f"ref_motor_{side}", p, loc(0, Y_IN, R_WHEEL, rx=-90))
    return (f"ref_motor_{side}", p, loc(0, -Y_IN, R_WHEEL, rx=90))


def battery():
    p = op.get("lipo_3s_2200")
    keep = set(p.body_leaves) | {n for n, _ in p.subs if n.endswith(".label") or n.endswith(".endcap")}
    p = dataclasses.replace(p, subs=[(n, s) for n, s in p.subs if n in keep])
    return ("bat_lipo", p, loc(0, 0, Z_TRAY_TOP, rz=-90))          # lead end towards -y, as before


def board_parts():
    e, z1 = ELEC, Z_BOARD_TOP + ELEC["header_height_mm"]
    ex, ey = e["esp32_x0_mm"] + e["esp32_x_mm"] / 2, e["esp32_y1_mm"] - e["esp32_y_mm"] / 2
    tx, ty = e["tmc_x0_mm"] + e["tmc_x_mm"] / 2, e["tmc_y0_mm"] + e["tmc_y_mm"] / 2
    bx, by = e["buck_x0_mm"] + e["buck_x_mm"] / 2, e["buck_y0_mm"] + e["buck_y_mm"] / 2
    return [("pcb_esp32", op.get("esp32_devkit_v1"), loc(ex, ey, z1, rz=-90)),       # USB to +y, antenna to -y
            ("pcb_tmc_L", op.get("tmc2209"), loc(tx, ty, z1)),
            ("pcb_tmc_R", op.get("tmc2209"), loc(tx, -ty, z1, rz=180)),             # trimmers at the outer ends
            ("pcb_buck", op.get("mp1584en"), loc(bx, by, Z_BOARD_TOP + 2, rz=90)),
            ("pcb_imu", op.get("gy6500"), loc(0, 0, Z_TRAY, rx=180)),                # chip down, under the tray
            ("ref_switch", op.get("rocker_switch"), loc(SWITCH_X, 0, Z_TOP_TOP, rz=90))]


def _insert(name, mouth, into):
    """The library insert has its top face at z = 0 and its body along -z: turn +z to point out of the hole."""
    out = tuple(-c for c in into)
    rot = {(0, 0, 1): {}, (0, 1, 0): {"rx": -90}, (0, -1, 0): {"rx": 90}, (1, 0, 0): {"ry": 90}}[out]
    return (name, op.get("m3_insert", detail="simple"), loc(*mouth, **rot))


def inserts():
    out = []
    for member, z in CROSS_SCREWS.items():
        for side, sgn in (("L", 1), ("R", -1)):
            for i, sx in enumerate((-1, 1), 1):
                out.append(_insert(f"ins_{member}_{side}_{i}", (sx * X_BLOCK, sgn * Y_END, z), (0, -sgn, 0)))
    for i, (sy, sx) in enumerate([(sy, sx) for sy in (1, -1) for sx in (-1, 1)], 1):
        out.append(_insert(f"ins_clamp_{i}", (sx * clamp_pad_x(), sy * CLAMP_SCREW_Y, Z_BOARD), (0, 0, -1)))
    for i, (sx, sy) in enumerate([(sx, sy) for sx in (1, -1) for sy in (1, -1)], 1):
        out.append(_insert(f"ins_bumper_{i}", (sx * BUMPER_SCREW_X, sy * BUMPER["screw_y_mm"], Z_TOP_TOP), (0, 0, -1)))
    for side, sgn in (("L", 1), ("R", -1)):
        y = sgn * (Y_WHEEL + WHEEL["grub_from_inner_face_mm"])
        out.append(_insert(f"ins_wheel_{side}", (WHEEL["hub_diameter_mm"] / 2, y, R_WHEEL), (-1, 0, 0)))
    return out


def placed():
    """(instance, part, placement, group) for every library part in the robot."""
    rows = [nema17("L"), nema17("R"), battery()] + board_parts()
    out = [(n, p, at, "body") for n, p, at in rows]
    out += [(n, p, at, "wheel" if n.startswith("ins_wheel") else "body") for n, p, at in inserts()]
    return out


def replaced(name):
    return name.startswith(REPLACED_PREFIXES)
