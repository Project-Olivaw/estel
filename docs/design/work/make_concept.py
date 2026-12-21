"""Builds one concept: mass and centre of mass, the checks, the assembly STEP for the pictures, and a
mass.toml the simulator can read. Writes only to the output folder given (a scratch folder).

    python make_concept.py <a|b|c|base> <out dir>
"""
import importlib
import json
import math
import pathlib
import sys

import cadquery as cq

import common
from common import CUTOFF_RAD, R_WHEEL, box, checks, rest_angle, skeleton

ALLOWED = [  # concept part prefix, skeleton prefix, why
    ("_shoulder", "scr10_", "the cross-member screws get longer and go through the arm root"),
    ("_guard", "scr10_", "the cross-member screws get longer and go through the guard root"),
    ("_armour", "scr10_", "the cross-member screws get longer and go through the armour root"),
    ("_saddle", "ins_bumper", "the saddle's screws go into the old bumper inserts"),
    ("_visor", "cC_helmet", "the visor is glued into the helmet's front recess"),
    ("_strut", "cB_", "the struts bolt into the saddle and the pod"),
    ("_neck", "ref_switch", "the switch's snap clips pressed against the cut-out wall"),
    ("_spine", "ref_switch", "the switch's snap clips pressed against the cut-out wall"),
    ("_helmet", "ref_switch", "the switch's snap clips pressed against the cut-out wall"),
]


def allowed(a, b):
    for pa, pb, _ in ALLOWED:
        for x, y in ((a, b), (b, a)):
            if pa in x and y.startswith(pb):
                return True
    return False


def circle_points(stand):
    pts = []
    for x, z, r in stand:
        pts += [(x + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(0, 360, 2)]
    return pts


def park(points, mp, deg):
    """Does the robot stay on its stand? Lying at `deg`, the wheels free (motors off), the body's weight
    has to be carried by the stand and the tyre: the wheel takes no torque, so the stand must be
    further from the axle (horizontally) than the body's centre of mass by the ratio below, or the
    robot rolls over the stand on to its face. Returns the numbers and the verdict."""
    t = math.radians(deg)
    low = min(points, key=lambda p: -p[0] * math.sin(t) + (p[1] - R_WHEEL) * math.cos(t))
    d_p = low[0] * math.cos(t) + (low[1] - R_WHEEL) * math.sin(t)
    d_b = mp["com_forward_m"] * 1000 * math.cos(t) + mp["com_height_m"] * 1000 * math.sin(t)
    limit = (mp["body_mass_kg"] + mp["wheels_mass_kg"]) / mp["body_mass_kg"]
    ratio = d_b / d_p
    return dict(tilt_deg=deg, stand_ahead_mm=round(d_p, 1), com_ahead_mm=round(d_b, 1), ratio=round(ratio, 2),
                limit=round(limit, 2), stays=bool(0 < ratio < limit))


def clash(parts, solids):
    """Concept parts against everything else, and against each other. Returns [text]."""
    out = []
    others = list(solids)
    for i, p in enumerate(parts):
        bp = p.solid.BoundingBox()
        for name, s in others + [(q.name, q.solid) for q in parts[i + 1:]]:
            if allowed(p.name, name):
                continue
            bs = s.BoundingBox()
            if bp.xmax < bs.xmin or bs.xmax < bp.xmin or bp.ymax < bs.ymin or bs.ymax < bp.ymin or bp.zmax < bs.zmin or bs.zmax < bp.zmin:
                continue
            v = p.solid.intersect(s).Volume()
            if v > checks.TOL_MM3:
                out.append(f"{p.name} and {name} intersect: {v:.1f} mm3")
    return out


def pack_exit(parts):
    """The 3S pack slides out of its straps forwards (106 mm long across the robot, on the tray). Only
    a part named as the battery door may stand in that path."""
    from common import BAT, Z_TRAY_TOP
    half = BAT["length_mm"] / 2 + 0.5
    path = box(0, 160, -half, half, Z_TRAY_TOP + 0.5, Z_TRAY_TOP + BAT["height_mm"] + 0.5)
    return [f"{p.name} blocks the pack's way out to the front" for p in parts
            if p.group == "body" and "hip_front" not in p.name and p.solid.intersect(path).Volume() > checks.TOL_MM3]


def usb_reach(parts):
    """A micro-USB plug and its cable going straight out of the ESP32's socket through the left side
    window (library.board_parts: board centre x = -19.25, socket at the +y edge, top of the module
    about z = 124): nothing of the concept may be in the way."""
    plug = box(-25.0, -13.5, 44.0, 140.0, 121.5, 129.0)
    out = []
    for p in parts:
        if p.group == "body" and p.solid.intersect(plug).Volume() > checks.TOL_MM3:
            out.append(f"{p.name} blocks the USB plug's straight path out of the left window")
    return out


def wheel_clash(parts, clear):
    out = []
    env = common.wheel_envelope(clear)
    for p in parts:
        if p.group == "wheel":
            continue
        v = sum(p.solid.intersect(e).Volume() for e in env)
        if v > checks.TOL_MM3:
            out.append(f"{p.name} enters the wheels' swept volume plus {clear} mm: {v:.1f} mm3")
    return out


def bed(p):
    bb = (p.flat or p.solid).BoundingBox()
    d = sorted([bb.xlen, bb.ylen, bb.zlen])
    ok = d[0] <= 200 and d[1] <= 200 and d[2] <= 220
    return d, ok


def main(letter, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if letter == "base":
        c = dict(parts=[], lib=[], drop=(), stand=[], title="Current frame", wires=None)
    else:
        c = importlib.import_module(f"concept_{letter}").concept()
    items, solids, lib = skeleton(c["drop"])
    for name, part, at in c["lib"]:
        items.append((name, part.envelope_solid(at), part.mass_g, "body"))
    libsolids = [(n, p.compound(at)) for n, p, at in lib + c["lib"]]
    if c.get("wires"):
        (x, y, z), g = c["wires"]
        items.append(("wires_head", box(x - 2, x + 2, y - 2, y + 2, z - 2, z + 2), g, "body"))
    parts = c["parts"]
    mp = common.mass_properties(items, parts)
    problems = clash(parts, solids + libsolids) + wheel_clash(parts, 3.0) + usb_reach(parts) + pack_exit(parts)
    rows = []
    for p in parts:
        d, ok = bed(p)
        if not ok:
            problems.append(f"{p.name} does not fit the bed: {d[0]:.0f} x {d[1]:.0f} x {d[2]:.0f}")
        rows.append(dict(name=p.name, material=p.material, spool=p.spool, orient=p.orient, fill=p.fill,
                         grams=round(p.mass_g(), 1), size=[round(v, 1) for v in d], group=p.group))
    # Fall: where the stand stops it, and that nothing else reaches the floor first.
    body_pts = []
    for name, s in solids + libsolids:
        if not name.startswith(("wheel_", "tyre_", "scr10_wheel", "ins_wheel")):
            body_pts += common.vertices_xz(s)
    for p in parts:
        if p.group == "body" and p.material != "TPU":
            body_pts += common.vertices_xz(p.solid)
    stand_pts = circle_points(c["stand"])
    fwd_any, back_any = rest_angle(body_pts)
    fall = dict(body_first_contact_deg=[fwd_any, back_any])
    if stand_pts:
        fwd, back = rest_angle(stand_pts)
        fall.update(stand_deg=[fwd, back], stand_first=fwd <= fwd_any and back <= back_any,
                    clearance_15deg_mm=[round(common.ground_clearance(stand_pts, t), 1) for t in (15, -15)])
    if stand_pts:
        fall["parks"] = [park(stand_pts, mp, fwd), park(stand_pts, mp, -back)]
    rest = min(fall.get("stand_deg", [fwd_any, back_any]))
    fall["cutoff_deg"] = round(math.degrees(CUTOFF_RAD), 1)
    fall["gravity_moment_at_rest_nm"] = round(mp["body_mass_kg"] * 9.80665 * mp["com_height_m"] * math.sin(math.radians(rest)), 3)
    allz = [s.BoundingBox().zmax for _, s in solids] + [p.solid.BoundingBox().zmax for p in parts]
    ally = [s.BoundingBox().ymax for _, s in solids] + [p.solid.BoundingBox().ymax for p in parts]
    allx = [(s.BoundingBox().xmin, s.BoundingBox().xmax) for _, s in solids] + [(p.solid.BoundingBox().xmin, p.solid.BoundingBox().xmax) for p in parts]
    size = dict(height_mm=round(max(allz), 1), width_mm=round(2 * max(ally), 1),
                depth_mm=round(max(x for _, x in allx) - min(x for x, _ in allx), 1))
    added = sum(p.mass_g() for p in parts) + sum(part.mass_g for _, part, _ in c["lib"]) + (c["wires"][1] if c.get("wires") else 0)
    rep = dict(concept=letter, title=c["title"], mass=mp, size=size, fall=fall, parts=rows, problems=problems,
               added_g=round(added, 1), dropped=list(c["drop"]))
    (out / "report.json").write_text(json.dumps(rep, indent=1))
    (out / "mass.toml").write_text("[mass]\n" + "\n".join(f"{k} = {v}" for k, v in mp.items()) + "\n")
    asm = cq.Assembly(name=f"pendulo_{letter}")
    for name, s in solids:
        asm.add(s, name=name)
    for name, part, at in lib + c["lib"]:
        asm.add(part.assembly(name, at))
    for p in parts:
        asm.add(p.solid, name=p.name)
    asm.export(str(out / "assembly.step"))
    print(json.dumps(dict(mass=mp, size=size, fall=fall, added_g=rep["added_g"], problems=problems), indent=1))


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    main(sys.argv[1], sys.argv[2])
