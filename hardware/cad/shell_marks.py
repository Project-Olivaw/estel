"""The family mark on the shell: "PÉNDULO" on the chest, "PROJECT OLIVAW · P1" on the back.

Each is a black PLA+ plate (1.6 mm) with the letters raised 0.6 mm on its top face as printed. Print
it face up and pause at the first layer above 1.6 mm (layer 9 with 0.2 mm layers, 0.2 mm first
layer): change to orange PLA+ and the letters come out orange on black. The plate is glued
(cyanoacrylate gel) into a 0.6 mm recess in the torso. glyphs.py rebuilds Saira's self-crossing R.
"""
import cadquery as cq
from OCP.gp import gp_Trsf

import glyphs
from dims import HERE
from shell_dims import S

FONT = str(HERE.parents[1] / "docs" / "manual" / "latex" / "fonts" / "SairaExpanded-ExtraBold.ttf")
PAD_X, PAD_Y, CUT = 5.0, 3.5, 2.5        # plate margin round the letters, cut corners like Lazaro's plate

NAME = "PÉNDULO"
MODEL = "PROJECT OLIVAW · P1"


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
    back = x_face - s * S["mark_mm"]
    frame = ((0, s, 0), (0, 0, 1), (s, 0, 0), (back, 0, z))
    return _place(flat, *frame), flat, w, h, (_place(base, *frame), _place(letters, *frame))
