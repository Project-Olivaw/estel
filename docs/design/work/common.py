"""Shared by the three concept scripts: the skeleton (the repository's CAD, untouched), the mass model,
the checks and the name mark. Stage A massing models, not printable parts.

The skeleton is imported from hardware/cad exactly as build.py places it; nothing in hardware/ is
written. A concept adds its own parts as Part records and may drop skeleton parts it replaces (the
TPU top bumpers, for example).
"""
import math
import pathlib
import sys
from dataclasses import dataclass

import cadquery as cq

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "hardware" / "cad"))

import bought  # noqa: E402
import build  # noqa: E402
import checks  # noqa: E402
import library  # noqa: E402
from dims import (BAT, EPS, P, PRINT, Z_TRAY_TOP, R_WHEEL, WHEEL, Y_WHEEL, V, box, cut, cyl, mirror_x, mirror_y,  # noqa: E402,F401
                  union)

FONT = str(REPO / "docs" / "manual" / "latex" / "fonts" / "SairaExpanded-ExtraBold.ttf")
Y_WHEEL_OUT = Y_WHEEL + WHEEL["width_mm"]          # outer face of a wheel, 97 mm
DENSITY = {"PLA": PRINT["density_pla_g_cm3"], "PETG": PRINT["density_petg_g_cm3"], "TPU": PRINT["density_tpu_g_cm3"]}
CUTOFF_RAD = P["safety"]["tilt_cutoff_rad"]


@dataclass
class Part:
    """A concept part. `fill`: printed mass / solid mass (1.0 for walls of 2 mm or less, which print as
    solid perimeters; 0.6 is the repository's 3 walls and 25 % infill). `flat`: the part in its print
    orientation, for the bed check (None: same as placed)."""
    name: str
    solid: cq.Shape
    material: str          # PLA, PETG, TPU or "bought"
    spool: str             # e.g. "white PLA+", or the bought part
    orient: str
    fill: float = 1.0
    group: str = "body"    # "body" tilts, "wheel" turns
    flat: cq.Shape = None
    grams: float = None    # bought parts: the mass is given, not computed
    qty_note: str = ""

    def mass_g(self):
        if self.grams is not None:
            return self.grams
        return self.solid.Volume() / 1000 * DENSITY[self.material] * self.fill


def V3(x, y, z):
    return cq.Vector(x, y, z)


def rbox(x0, x1, y0, y1, z0, z1, r, sel="|Y"):
    """Box with rounded edges along one axis (r is clipped to what fits)."""
    b = box(x0, x1, y0, y1, z0, z1)
    r = min(r, (x1 - x0) / 2.01, (z1 - z0) / 2.01, (y1 - y0) / 2.01)
    return cq.Workplane(obj=b).edges(sel).fillet(r).val() if r > 0.2 else b


def soft(solid, r, sel=None):
    try:
        wp = cq.Workplane(obj=solid)
        return (wp.edges(sel) if sel else wp.edges()).fillet(r).val()
    except Exception:  # noqa: BLE001 - a massing model keeps the sharp edge if the fillet fails
        return solid


def chamf(solid, d, sel=None):
    try:
        wp = cq.Workplane(obj=solid)
        return (wp.edges(sel) if sel else wp.edges()).chamfer(d).val()
    except Exception:  # noqa: BLE001
        return solid


def shell_box(x0, x1, y0, y1, z0, z1, wall, r, open_faces=()):
    """A closed rounded box hollowed to `wall`; open_faces like ("<Z",) are left open."""
    b = rbox(x0, x1, y0, y1, z0, z1, r, "|Y")
    wp = cq.Workplane(obj=b)
    if open_faces:
        return wp.faces(" or ".join(open_faces)).shell(-wall).val()
    inner = rbox(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z0 + wall, z1 - wall, max(r - wall, 0.5), "|Y")
    return b.cut(inner)


def text_solid(s, size, depth, plane, origin, xdir):
    """Letters `size` em high (cap height is 0.7 em), `depth` deep, standing on the plane through
    `origin` with normal `plane` and reading along `xdir`. Cut it for a deboss, fuse it to raise."""
    flat = cq.Workplane("XY").text(s, size, depth, fontPath=FONT, halign="center", valign="center").val()
    glyphs = [g if g.isValid() else _repair(g, depth) for g in flat.Solids()]
    c = cq.Compound.makeCompound(glyphs)
    pl = cq.Plane(origin=origin, xDir=xdir, normal=plane)
    return c.transformShape(pl.rG)


def _repair(glyph, depth):
    """Saira's R has a self-overlapping outline that OCC turns into an invalid solid, which empties
    any boolean it takes part in. Rebuild it from its outline made valid (shapely)."""
    from shapely.geometry import Polygon
    from shapely.validation import make_valid

    face = [f for f in glyph.Faces() if f.normalAt().z < -0.99][0]

    def pts(w):
        return [(p.x, p.y) for e in w.Edges() for p in (e.positionAt(i / 12) for i in range(12))]

    def wire(coords):
        return cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in list(coords)[:-1]], close=True)
    g = make_valid(Polygon(pts(face.outerWire()), [pts(w) for w in face.innerWires()]))
    polys = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
    out = [cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire(p.exterior.coords), [wire(i.coords) for i in p.interiors]),
                                  cq.Vector(0, 0, depth)) for p in polys]
    return out[0] if len(out) == 1 else out[0].fuse(*out[1:]).clean()


def deboss(solid, s, size, origin, normal, xdir, depth=0.6):
    """Cut `s` 0.6 mm into the face through `origin` whose outward normal is `normal`."""
    n = cq.Vector(*normal)
    o = cq.Vector(*origin) - n * depth
    t = text_solid(s, size, depth + 0.5, n, o, cq.Vector(*xdir))
    return solid.cut(t)


def skeleton(drop=()):
    """The repository's robot as build.py assembles it: (items for the mass model, solids for the
    pictures and the interference check, library parts for the STEP). drop: name prefixes to leave out."""
    parts = build.printed_parts()
    keep = lambda n: not n.startswith(tuple(drop)) if drop else True  # noqa: E731
    items, solids, lib = [], [], []
    for part, inst, solid in build.placed(parts):
        if not keep(inst):
            continue
        grams = parts[part][1].Volume() / 1000 * build.density(parts[part][2])
        items.append((inst, solid, grams, "wheel" if part in ("wheel", "tyre") else "body"))
        solids.append((inst, solid))
    for inst, solid, grams, group in bought.all_bought():
        if not keep(inst):
            continue
        items.append((inst, solid, grams, group))
        if not library.replaced(inst):
            solids.append((inst, solid))
    for inst, part, at, _ in library.placed():
        if keep(inst):
            lib.append((inst, part, at))
    return items, solids, lib


def mass_properties(items, extra):
    """checks.mass_properties over the skeleton items plus the concept parts."""
    allitems = list(items) + [(p.name, p.solid, p.mass_g(), p.group) for p in extra]
    return checks.mass_properties(allitems)


def rest_angle(points):
    """Smallest forward and backward tilt (deg) at which any of `points` (x, z in the robot frame)
    reaches the floor, the body turning about the axle with the wheels on the floor. A point (x, z')
    relative to the axle is at -x sin(t) + z' cos(t) after a tilt t (positive forward)."""
    best = {1: 180.0, -1: 180.0}
    for x, z in points:
        zr = z - R_WHEEL
        for sgn in (1, -1):
            for i in range(1, 1800):
                t = math.radians(i / 10) * sgn
                if -x * math.sin(t) + zr * math.cos(t) <= -R_WHEEL:
                    best[sgn] = min(best[sgn], i / 10)
                    break
    return best[1], best[-1]


def ground_clearance(points, tilt_deg):
    """Lowest height above the floor of `points` at a tilt (deg, positive forward)."""
    t = math.radians(tilt_deg)
    return min(R_WHEEL + (-x * math.sin(t) + (z - R_WHEEL) * math.cos(t)) for x, z in points)


def wheel_envelope(clear=3.0):
    """Swept volume of both wheels and tyres plus `clear` all round: nothing on the body may enter it."""
    r = R_WHEEL + clear
    left = cyl((0, Y_WHEEL - clear, R_WHEEL), (0, 1, 0), 2 * r, WHEEL["width_mm"] + 2 * clear)
    return [left, mirror_y(left)]


def vertices_xz(solid):
    return [(v.X, v.Z) for v in solid.Vertices()]
