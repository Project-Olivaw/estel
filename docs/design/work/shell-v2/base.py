"""Stage C shells, the common ground: paths, colours, the frame (hardware/cad, read only), the stage B
parts every concept keeps unchanged, and the interfaces every torso must respect.

A concept module calls configure(OVERRIDES) before anything imports hardware/cad's shell modules: they
read params.toml's [shell] at import, so the override changes them for this process only. Nothing in
hardware/ is written.
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
CAD = REPO / "hardware" / "cad"
for p in (str(CAD), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import dims  # noqa: E402

FONT = str(REPO / "docs" / "manual" / "latex" / "fonts" / "SairaExpanded-ExtraBold.ttf")

# Render colours: brand tokens (olivaw-makerkit/brand/tokens.json, "print" block) and a few for the scene.
COLORS = {
    "white": "#F3F1EC", "orange": "#F95B16", "black": "#2B2A28", "tpu": "#242322", "ice": "#78C4E0",
    "yellow": "#FDC507", "red": "#DE2329", "steel": "#5d666f", "screen": "#78C4E0", "grey": "#6F6A62",
}
SPOOL = {
    "white": "white PLA+", "white_petg": "white PETG", "orange": "orange PLA+", "black": "black PLA+",
    "black_petg": "black PETG", "tpu": "black TPU 95A", "ice": "ice blue PLA", "yellow": "yellow PLA",
    "red": "red PETG",
}
DENS = {"PLA": 1.24, "PETG": 1.27, "TPU": 1.21}


def configure(over):
    dims.P["shell"].update(over)


def spec(solid, color, material="PLA", how="", flat=None, qty=1, fill=1.0, group="body", mirror=False,
         spool=None, show=None, inst=None):
    """One printed part. flat: the part as it lies on the bed (None: as placed). mirror: a left part whose
    right twin is its mirror image (two instances, _L and _R). show: [(suffix, solid, colour)] for parts
    printed in two colours with a layer swap (the render draws them so; the mass uses `solid`)."""
    return dict(solid=solid, color=color, material=material, how=how, flat=flat if flat is not None else solid,
                qty=2 if mirror else qty, fill=fill, group=group, mirror=mirror, spool=spool or SPOOL.get(color, color),
                show=show, inst=inst)


def stage_b_kept():
    """Stage B parts every concept keeps as they are: the hidden shoulder plates, the arm (the
    parking stand, so the fall and the beam estimate of the stage B report still hold), the hand pads,
    the backpack skid and the neck with the kill switch."""
    import shell
    from shell_dims import oriented
    import shell_limbs as limbs
    import shell_body as body
    import shell_head as hd
    thick = dims.P["shell"]["fill_factor_thick"]
    sp, arm = limbs.shoulder_plate(), limbs.arm()
    pad_flat = limbs.hand_pad(printed=True)
    skid, skid_flat = body.skid()
    n = hd.neck()
    del shell
    return {
        "shoulder_plate": spec(sp, "black", "PETG", "plate face down, bosses up", oriented(sp, (0, -1, 0)), fill=thick,
                               mirror=True, spool="black PETG"),
        "arm": spec(arm, "white", "PETG", "outer face down, tenon up (stage B arm)", oriented(arm, (0, 1, 0)), fill=thick,
                    mirror=True, spool="white PETG"),
        "hand_pad": spec(limbs.hand_pad(), "tpu", "TPU", "on its side, 0.6 mm under size", oriented(pad_flat, (0, 1, 0)),
                         fill=0.9, mirror=True),
        "skid": spec(skid, "tpu", "TPU", "flat, pegs up", skid_flat, fill=0.9),
        "neck": spec(n, "black", "PETG", "foot down; the pedestal roof bridges 23 mm", n, fill=thick, spool="black PETG"),
    }


# ---------------------------------------------------------------- interfaces a torso must respect
def torso_interfaces():
    """Numbers every torso needs: (dict). The frame's top is z 152; the shoulder plates reach y 77; the
    arm flange presses the torso's side wall at y 79 round the shoulder (x 0, z 152, flange 38 mm)."""
    from shell_dims import PED_X0, PED_X1, PED_Y, S, SHOULDER, TX, TY, TZ0, TZ1, GAP
    return dict(TX=TX, TY=TY, TZ0=TZ0, TZ1=TZ1, PED=(PED_X0 - GAP, PED_X1 + GAP, PED_Y + GAP), SHOULDER=SHOULDER,
                hub_d=S["hub_d_mm"], flange_d=S["flange_d_mm"], GAP=GAP)


def torso_holes(top_z, side_window=None):
    """The holes every torso has: the pedestal collar, the two shoulder hubs, the two tether holes and,
    when given, the side windows (a polygon in (x, z), cut through both sides). The USB plug's path
    (shell_checks.usb_plug) must lie inside the window; base.check() proves it."""
    import kit
    from dims import FRAME
    f = torso_interfaces()
    x0, x1, hy = f["PED"]
    holes = [kit.box(x0, x1, -hy, hy, top_z - 12, top_z + 5)]
    holes.append(kit.cyl((f["SHOULDER"][0], -f["TY"] - 30, f["SHOULDER"][1]), (0, 1, 0), f["hub_d"], 2 * f["TY"] + 60))
    holes += [kit.cyl((0, s * FRAME["tether_hole_y_mm"], top_z - 12), (0, 0, 1), FRAME["tether_hole_mm"] + 1, 20) for s in (1, -1)]
    if side_window:
        holes.append(kit.xz_prism(side_window, -f["TY"] - 30, f["TY"] + 30))
    return holes


def plate_parts(name_x, model_x, z_name, z_model):
    """The two lettered plates of stage B (shell_marks, glyphs.py: the Saira fix), placed on the chest
    face at x = name_x and the back face at x = model_x. Returns (specs, recess cutters)."""
    import shell_marks as marks
    import kit
    out, recesses = {}, []
    for which, xf, z in (("name", name_x, z_name), ("model", model_x, z_model)):
        solid, flat, w, h, (base_, letters) = marks.plate(which, xf, z)
        s = 1 if xf > 0 else -1
        d = dims.P["shell"]["mark_mm"]
        recesses.append(kit.box(xf - d if s > 0 else xf - 3, xf + 3 if s > 0 else xf + d, -w / 2 - 0.2, w / 2 + 0.2,
                                z - h / 2 - 0.2, z + h / 2 + 0.2))
        out[f"{which}_plate"] = spec(solid, "black", "PLA", "face up; pause at 1.6 mm, orange for the letters", flat,
                                     spool="black PLA+, orange from 1.6 mm",
                                     show=[("", base_, "black"), ("_letters", letters, "orange")])
    return out, recesses


def mark_problems(faces):
    """shell_marks.problems for each plate against its own flat face: faces = {"name": (half w, half h), "model": ...}."""
    import shell_marks as marks
    out = []
    for which, (hw, hh) in faces.items():
        out += [p for p in marks.problems(hw, hh) if p.startswith(which)]
    return out


def badge(text, em, pl, base_color, letter_color, pad=(3.0, 2.0), cut=1.6, t=1.6, raise_=0.6):
    """A small lettered plate like the name plate (stencil numbers, hazard tags): base `t` thick, letters
    raised `raise_` with a layer swap. pl: the plate's back plane (normal out of the surface)."""
    import kit
    top = kit.cq.Plane(origin=pl.toWorldCoords((0, 0, t - 0.01)), xDir=pl.xDir, normal=pl.zDir)
    letters, w, h = kit.text_on(text, em, FONT, top, raise_ + 0.01)
    hl, hh = w / 2 + pad[0], h / 2 + pad[1]
    pts = [(-hl + cut, -hh), (hl, -hh), (hl, hh - cut), (hl - cut, hh), (-hl, hh), (-hl, -hh + cut)]
    base_ = kit.prism(pts, pl, t)
    solid = base_.fuse(letters).clean()
    return solid, [("", base_, base_color), ("_letters", letters, letter_color)], (2 * hl, 2 * hh)


def m2_screw(name, seat, out, length=6.0):
    """A visible M2 button-head screw (the detail the armour shows): a mass item like bought.screw."""
    import bought
    return bought.screw(name, seat, out, length, dia=2.0, head=3.8, head_h=1.3)


def circle_screws(prefix, centre, axis, r, n, start_deg=0.0, length=6.0):
    """n M2 button heads on a circle of radius r round `centre`, heads facing `axis` (a joint disc)."""
    import kit
    a = kit.V(*axis).normalized()
    ref = kit.V(0, 0, 1) if abs(a.z) < 0.9 else kit.V(1, 0, 0)
    u = ref.cross(a).normalized()
    v = a.cross(u)
    out = []
    for i in range(n):
        t = math.radians(start_deg + 360 * i / n)
        p = kit.V(*centre) + u * (r * math.cos(t)) + v * (r * math.sin(t))
        out.append(m2_screw(f"{prefix}_{i + 1}", (p.x, p.y, p.z), (a.x, a.y, a.z), length))
    return out
