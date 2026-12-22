"""The torso (concept A LANTERN): a faceted hood with a hexagonal prow, the crown and the shoulders cut
at 45 degrees, hex-lattice panes through the chest corners, the sides and the back, a hex grille and
slots on the hood facet, the side windows with ice-blue bezels, and the orange band over the top (three
inlays). Built in the robot frame where it sits; shell.py turns it for the bed."""
import cadquery as cq

import shell_kit as kit
from dims import FRAME
from shell_dims import GAP, PED_X0, PED_X1, PED_Y, S, SHOULDER, TX, TY, TZ0, TZ1

PT = kit.plane_through
WALL = S["wall_mm"]
PROW = 46.0                         # the chest's ridge, ahead of the frame's front (x = 41)
STRIPE = (-31.5, -15.5)             # y range of the orange band (the robot's right of centre)
NAME_Z, MODEL_Z = 139.0, 146.0      # the two plates' centres, on the prow and on the back face
WINDOW = [(-25, 123), (-18, 116), (6, 116), (13, 123), (6, 130), (-18, 130)]   # side window (x, z): USB and air
GROMMET = (-29.0, 24.0)             # the eye cables leave the crown here, in the split loom
HOOD = cq.Plane(origin=(33.0, 0, 171.0), xDir=(0, 1, 0), normal=(-1, 0, -1))   # the hood facet, seen from inside


def planes():
    s = []
    s += [PT((0, 0, -1), (0, 0, TZ0)), PT((0, 0, 1), (0, 0, TZ1)), PT((0, 1, 0), (0, TY, 0)), PT((0, -1, 0), (0, -TY, 0)),
          PT((-1, 0, 0), (-TX, 0, 0)), PT((1, 0, 0), (PROW, 0, 0))]
    s += [PT((TX, sy * 5, 0), (TX, sy * TY, 0)) for sy in (1, -1)]                       # the prow's side facets
    s += [PT((1, 0, -1), (PROW, 0, 115)), PT((1, 0, 1), (PROW, 0, 158)), PT((-1, 0, 1), (-TX, 0, 176))]
    s += [PT((0, sy, 1), (0, sy * TY, 172)) for sy in (1, -1)]
    s += [PT((-1, sy, 0), (-TX, sy * 74, 0)) for sy in (1, -1)]
    s += [PT((1, sy, 1.0), (PROW - 4, sy * 62, 165)) for sy in (1, -1)]                    # gem facets on the crown
    s += [PT((-1, sy, 1.3), (-37, sy * 66, TZ1 - 3)) for sy in (1, -1)]
    return s


def interface_holes():
    """The holes every torso has: the pedestal collar, the two shoulder hubs, the two tether holes over the
    top plate's, and the side windows (the USB plug's straight path lies inside the left one)."""
    holes = [kit.box(PED_X0 - GAP, PED_X1 + GAP, -PED_Y - GAP, PED_Y + GAP, TZ1 - 12, TZ1 + 5)]
    holes.append(kit.cyl((SHOULDER[0], -TY - 30, SHOULDER[1]), (0, 1, 0), S["hub_d_mm"], 2 * TY + 60))
    holes += [kit.cyl((0, s * FRAME["tether_hole_y_mm"], TZ1 - 12), (0, 0, 1), FRAME["tether_hole_mm"] + 1, 20) for s in (1, -1)]
    holes.append(kit.xz_prism(WINDOW, -TY - 30, TY + 30))
    return holes


def vents():
    """The slots on the hood facet, through the orange band (the chest inlay is cut by the same tools)."""
    return kit.slot_field(HOOD, 23.5, 0.0, 4, 4.4, 12.0, 2.2, 6, along_x=False)


def torso(recesses):
    """White PLA+, printed crown down: the 45-degree facets need no support and the windows bridge.
    recesses: the two plates' 0.6 mm pockets (shell_marks.recess)."""
    tp = planes()
    t = kit.hull_shell(tp, WALL, open_planes=(0,))
    holes = interface_holes() + lattice()
    holes.append(kit.hex_field(HOOD, -24.0, 0.0, 22.0, 22.0, 4.6, 1.3, 6))      # over the left driver
    holes.append(vents())
    holes.append(kit.cyl((GROMMET[0], GROMMET[1], TZ1 - 6), (0, 0, 1), 10.0, 10))
    t = kit.union(t, *ribs(tp))
    for z in PANEL_Z:                                                           # panel lines, 0.5 mm deep, over the ribs
        holes.append(kit.hull(tp).cut(kit.hull(kit.hull_grow(tp, -0.5))).intersect(kit.box(-60, 60, -90, 90, z, z + 0.6)))
    holes += recesses
    for h in holes:                       # one at a time: overlapping tools in one compound confuse the boolean
        if h is not None:
            t = t.cut(h)
    return t.clean()


PANEL_Z = (128.0, 162.0)


def ribs(tp, depth=0.6, height=1.8):
    """Inside the skin, a rib ring behind each panel line: the skin stays 1.0 mm, the groove does not
    thin it, and the big side and back panels get a stiff edge. Cut by the holes like the skin."""
    inside = kit.hull(kit.hull_grow(tp, -WALL + 0.01))
    band = inside.cut(kit.hull(kit.hull_grow(tp, -WALL - depth)))
    return [band.intersect(kit.box(-60, 60, -90, 90, z - 0.6, z - 0.6 + height)) for z in PANEL_Z]


def lattice():
    """The lantern's panes: hex lattices (5.6 mm cells, 1.4 mm webs) in the side, chest and back panels,
    framed by the solid facets; the electronics show through. Left side cut, mirrored for the right."""
    side = cq.Plane(origin=(0, TY + 2.0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))             # local (x, z)
    sh = (SHOULDER[0], SHOULDER[1], 21.5)
    cells = [kit.hex_field(side, x, 142.0, 16.0, 54.0, 5.6, 1.4, 5, avoid=[sh]) for x in (28.5, -28.5)]
    front = cq.Plane(origin=(50.0, 0, 0), xDir=(0, -1, 0), normal=(-1, 0, 0))                # local (-y, z)
    cells += [kit.hex_field(front, -sy * 56.0, 138.0, 32.0, 42.0, 5.6, 1.4, 8) for sy in (1, -1)]
    back = cq.Plane(origin=(-TX - 3.0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))              # local (y, z)
    cells += [kit.hex_field(back, sy * 40.0, 124.0, 56.0, 22.0, 5.6, 1.4, 6) for sy in (1, -1)]
    left = [c for c in cells if c is not None]
    return left + [kit.mirror_y(c) for c in left[:2]]


def band(recesses, belly_planes, belly_holes):
    """The orange band, four PLA+ inlays laid on the facets: chest and hood, crown, back, and the belly's
    (on the battery door's armour). Each is a skin 1.2 mm (belly 1.0) on the body it covers, glued."""
    tp = planes()
    y0, y1 = STRIPE
    chest = kit.hull_skin(tp, 1.2, kit.box(19.4, 70, y0, y1, TZ0, TZ1 + 10)).cut(kit.compound(recesses[:1] + [vents()]))
    crown = kit.hull_skin(tp, 1.2, kit.box(-33.0 + 0.2, 19.0, y0, y1, TZ1 - 1, TZ1 + 10))
    back = kit.hull_skin(tp, 1.2, kit.box(-70, -33.4, y0, y1, TZ0, TZ1 + 10)).cut(recesses[1])
    belly = kit.hull_skin(belly_planes, 1.0, kit.box(41.0, 60, y0, y1, 50, 110)).cut(kit.compound(belly_holes))
    return chest, crown, back, belly


def window_bezel():
    """Ice-blue PLA ring round the left side window, glued on (the right one is its mirror image)."""
    outer = kit.offset_poly(list(WINDOW), 3.0)
    return kit.xz_prism(outer, TY, TY + 1.4, ch=0.5).cut(kit.xz_prism(WINDOW, 70, 90))
