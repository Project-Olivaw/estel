"""Small shape builders the three concepts share: side-profile extrusions, bars, rounded shells,
wheel covers and the OLED face."""
import cadquery as cq

import olivaw_parts as op
from common import R_WHEEL, WHEEL, Y_WHEEL, box, cyl, mirror_y, soft
from dims import EPS


def xz_wp(y_start):
    """A workplane whose local (u, v) are the robot's (x, z); extrude(d) runs from y_start to y_start - d."""
    return cq.Workplane(cq.Plane(origin=(0, y_start, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))


def profile(points, y0, y1):
    """A closed side profile [(x, z), ...] extruded from y0 to y1 (y1 > y0)."""
    return xz_wp(y1).polyline(points).close().extrude(y1 - y0).val()


def spline_band(centre, width, y0, y1):
    """A band `width` wide (one number, or one per centre point) around a spline through `centre`
    [(x, z)], extruded from y0 to y1: the C spine, the fenders and the arches."""
    import math
    pts = [cq.Vector(x, 0, z) for x, z in centre]
    left, right = [], []
    widths = width if isinstance(width, (list, tuple)) else [width] * len(pts)
    for i, p in enumerate(pts):
        width = widths[i]
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        d = b - a
        n = math.hypot(d.x, d.z)
        nx, nz = -d.z / n, d.x / n
        left.append((p.x + nx * width / 2, p.z + nz * width / 2))
        right.append((p.x - nx * width / 2, p.z - nz * width / 2))
    wp = xz_wp(y1).moveTo(*left[0]).spline(left[1:], includeCurrent=True).lineTo(*right[-1])
    wp = wp.spline(list(reversed(right[:-1])), includeCurrent=True).close()
    return wp.extrude(y1 - y0).val()


def bar(a, b, width, y0, y1):
    """A straight bar with round ends from (x, z) a to b, `width` wide, from y0 to y1."""
    import math
    (ax, az), (bx, bz) = a, b
    d = math.hypot(bx - ax, bz - az)
    nx, nz = -(bz - az) / d * width / 2, (bx - ax) / d * width / 2
    body = profile([(ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)], y0, y1)
    ends = [cyl((x, y0, z), (0, 1, 0), width, y1 - y0) for x, z in (a, b)]
    return body.fuse(*ends).clean()


def rounded_shell(x0, x1, y0, y1, z0, z1, r, wall, open_face="<Z"):
    """A box with every edge rounded, hollowed to `wall`, one face left open."""
    e = 2 * r                    # both boxes run past the open face, so its edge stays square
    ext = {"<Z": (0, 0, 0, 0, -e, 0), ">Z": (0, 0, 0, 0, 0, e), "<X": (-e, 0, 0, 0, 0, 0), ">X": (0, e, 0, 0, 0, 0)}[open_face]
    ob = box(x0 + ext[0], x1 + ext[1], y0 + ext[2], y1 + ext[3], z0 + ext[4], z1 + ext[5])
    outer = cq.Workplane(obj=ob).edges().fillet(r).val()
    w = wall
    ib = box(x0 + w + ext[0] * 2, x1 - w + ext[1] * 2, y0 + w + ext[2] * 2, y1 - w + ext[3] * 2,
             z0 + w + ext[4] * 2, z1 - w + ext[5] * 2)
    inner = cq.Workplane(obj=ib).edges().fillet(max(r - w, 0.5)).val()
    return outer.cut(inner).intersect(box(x0, x1, y0, y1, z0, z1)).clean()


def split_x(solid, x=0.0, gap=0.6):
    """Front and back halves with a `gap` panel line between them (the print split)."""
    big = 400
    front = solid.intersect(box(x + gap / 2, big, -big, big, -big, big))
    back = solid.intersect(box(-big, x - gap / 2, -big, big, -big, big))
    return front, back


def wheel_cover(dome_d, dome_h, side="L"):
    """A disc that closes the open outer side of the wheel, flush with the rim, with a dome in the
    middle. It turns with the wheel; M2 screws into the hub's end face hold it (stage B)."""
    r_in = R_WHEEL - WHEEL["tyre_thickness_mm"] - WHEEL["rim_wall_mm"]
    y1 = Y_WHEEL + WHEEL["width_mm"]
    disc = cyl((0, y1 - 1.6, R_WHEEL), (0, 1, 0), 2 * (r_in - 0.4), 1.6)
    ring = cyl((0, y1 - EPS, R_WHEEL), (0, 1, 0), dome_d, dome_h * 0.5)
    cap = cyl((0, y1 - EPS, R_WHEEL), (0, 1, 0), dome_d * 0.62, dome_h)
    cap = cq.Workplane(obj=cap).faces(">Y").edges().chamfer(min(dome_h * 0.4, 2.0)).val()
    s = disc.fuse(ring, cap).clean()
    return s if side == "L" else mirror_y(s)


def oled(name, x, y, z):
    """The library's 0.96 inch SSD1306, glass facing +x, picture top up, glass front at x."""
    p = op.get("ssd1306_096")
    return (name, p, op.loc(x - 2.8, y, z, rx=90, rz=90))


def visor_window(x_face, y, z, w, h, depth, r=3.0):
    """A rounded rectangular hole through a face at x_face, for a screen."""
    b = box(x_face - depth, x_face + 1, y - w / 2, y + w / 2, z - h / 2, z + h / 2)
    return soft(b, r, "|X")


def switch(x, z):
    """The rocker switch, moved from the top plate to a part above it (cut-out top face at z)."""
    return ("ref_switch", op.get("rocker_switch"), op.loc(x, 0, z, rz=90))
