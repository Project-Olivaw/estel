"""The family mark on the shell: "E.S.T.E.L." on the chest's prow, "PROJECT OLIVAW · P1" on the back,
and the lettering checks for them and for the two stencils ("E-01", "P1", shell_trim.badge).

Each is a black PLA+ plate (plate_mm, 1.2 mm) with the letters raised 0.6 mm on its top face as
printed. Print it face up and pause at the first layer above 1.2 mm (layer 7 with 0.2 mm layers,
0.2 mm first layer): change to orange PLA+ and the letters come out orange on black. The plate is
glued (cyanoacrylate gel) into a recess_mm (0.4 mm) recess in the torso's 1.0 mm skin. glyphs.py rebuilds Saira's self-crossing R.
"""
import cadquery as cq
from OCP.gp import gp_Trsf

import glyphs
from dims import HERE
from shell_dims import S

FONT = str(HERE.parents[1] / "docs" / "manual" / "latex" / "fonts" / "SairaExpanded-ExtraBold.ttf")
PAD_X, PAD_Y, CUT = 5.0, 3.5, 2.5        # plate margin round the letters, cut corners like Lazaro's plate

NAME = "E.S.T.E.L."
MODEL = "PROJECT OLIVAW · P1"
MIN_FEATURE_MM = 0.8                     # the thinnest stroke or full stop that prints clean, raised 0.6 mm


def _plate_local(text, em):
    """Plate in its own frame: x along the reading direction, y up the letters, base z in [0, plate],
    letters z in [plate, plate + mark]. Returns (solid, width, height)."""
    t, m = S["plate_mm"], S["mark_mm"]
    letters, w, h = glyphs.solid(text, em, FONT, t - 0.01, t + m)
    hl, hh = w / 2 + PAD_X, h / 2 + PAD_Y
    pts = [(-hl + CUT, -hh), (hl, -hh), (hl, hh - CUT), (hl - CUT, hh), (-hl, hh), (-hl, -hh + CUT)]
    base = cq.Workplane("XY").polyline(pts).close().extrude(t).val()
    return base.fuse(letters).clean(), 2 * hl, 2 * hh, base, letters


def outline_size(text, em):
    _, w, h, _, _ = _plate_local(text, em)
    return w, h


def _place(shape, ex, ey, ez, origin):
    t = gp_Trsf()
    rows = [(ex[i], ey[i], ez[i], origin[i]) for i in range(3)]
    t.SetValues(*rows[0], *rows[1], *rows[2])
    return shape.moved(cq.Location(t))


def plate(which, x_face, z):
    """(placed solid, flat solid for the bed, width, height, (placed base, placed letters)). which: "name" on the chest (x_face > 0,
    read from the front) or "model" on the back (x_face < 0, read from behind). The plate's back sits
    0.6 mm inside the torso face, in its recess."""
    text, em = (NAME, S["name_em_mm"]) if which == "name" else (MODEL, S["model_em_mm"])
    flat, w, h, base, letters = _plate_local(text, em)
    s = 1 if x_face > 0 else -1
    back = x_face - s * S["recess_mm"]
    frame = ((0, s, 0), (0, 0, 1), (s, 0, 0), (back, 0, z))
    return _place(flat, *frame), flat, w, h, (_place(base, *frame), _place(letters, *frame))


def recess(which, x_face, z):
    """The plate's outline, 0.2 mm larger all round, recess_mm into the face at x_face."""
    from dims import box
    _, _, w, h, _ = plate(which, x_face, z)
    d = S["recess_mm"]
    x0, x1 = (x_face - d, x_face + 3) if x_face > 0 else (x_face - 3, x_face + d)
    return box(x0, x1, -w / 2 - 0.2, w / 2 + 0.2, z - h / 2 - 0.2, z + h / 2 + 0.2)


STENCILS = (("E-01", "stencil_em_mm"), ("P1", "stencil_em_mm"))


def strokes(label, text, em):
    """No stroke or full stop thinner than MIN_FEATURE_MM: eroding a letter by half of it must leave
    it whole, not split or gone."""
    out = []
    geom = glyphs.outline(text, em, FONT)
    for p in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        core = p.buffer(-MIN_FEATURE_MM / 2)
        if core.is_empty or hasattr(core, "geoms"):
            out.append(f"{label}: a stroke or dot near x = {p.bounds[0]:.1f} mm is under {MIN_FEATURE_MM} mm")
    return out


def problems(faces):
    """Each plate: strokes() and the plate with its 0.2 mm recess margin inside its flat face, given as
    half sizes round the plate's centre: faces = {"name": (half w, half h), "model": ...}. Then the
    stencils' strokes."""
    out = []
    for which, text, em in (("name", NAME, S["name_em_mm"]), ("model", MODEL, S["model_em_mm"])):
        face_half_width_mm, face_half_height_mm = faces[which]
        geom = glyphs.outline(text, em, FONT)
        out += strokes(f"{which} plate", text, em)
        x0, y0, x1, y1 = geom.bounds
        hw, hh = (x1 - x0) / 2 + PAD_X + 0.2, (y1 - y0) / 2 + PAD_Y + 0.2
        if hw > face_half_width_mm or hh > face_half_height_mm:
            out.append(f"{which} plate: {2 * hw:.1f} x {2 * hh:.1f} mm with its recess does not fit the torso's "
                       f"flat face ({2 * face_half_width_mm:.1f} x {2 * face_half_height_mm:.1f} mm)")
    for text, key in STENCILS:
        out += strokes(f"stencil {text}", text, S[key])
    return out
