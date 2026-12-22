"""Below the torso (concept A LANTERN, with concept C FIELD's hazard stripe and stencil): the white
belly armour on the battery door with its hex grille, the yellow-and-black hazard stripe, the faceted
fenders, the orange wheel covers with sector windows, and the faceted backpack with the "P1" stencil.
Robot frame, mm."""
import cadquery as cq

import shell_kit as kit
import shell_trim as trim
from frame import door_boss_y, door_boss_z
from shell_dims import HIP_X1, PACK_X1, S, TY
from shell_torso import STRIPE

PT = kit.plane_through
WALL = S["wall_mm"]
BELLY_X0 = HIP_X1                   # glued on the battery door's face
BELLY_X1 = BELLY_X0 + 4.7
TABS = [(18.0, 30.0, 96.0, 122.0), (-36.0, -29.0, 96.0, 122.0)]     # the fender's brackets on the torso side
HAZARD = (13.0, 94.5, 23.0, 4.6)                                    # centre y, z; half length, half height (over the grille)


def belly_planes():
    x0, x1 = BELLY_X0, BELLY_X1
    out = [PT((-1, 0, 0), (x0, 0, 0)), PT((1, 0, 0), (x1, 0, 0)), PT((0, 0, -1), (0, 0, 53.0)), PT((0, 0, 1), (0, 0, 106.0)),
           PT((1, 0, -1), (x1, 0, 58.0)), PT((1, 0, 1), (x1, 0, 101.0))]
    out += [PT((24, sy * 4.7, 0), (x0, sy * 62.0, 0)) for sy in (1, -1)]
    return out


def belly_holes():
    """Holes to reach the door's two screws, and slots under the band."""
    out = [kit.cyl((38, y, door_boss_z()), (1, 0, 0), 9.0, 10) for y in (door_boss_y(), -door_boss_y())]
    front = cq.Plane(origin=(38, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))              # local (y, z)
    out.append(kit.slot_field(front, sum(STRIPE) / 2, 80.0, 5, 4.2, 12.0, 2.2, 10))
    return out


def belly():
    """White PLA+ armour on the battery door: a faceted shell, a hex grille over the pack, slots under the
    band, holes to reach the door's two screws. Glued to the door; it comes off with it."""
    bp = belly_planes()
    b = kit.hull_shell(bp, WALL, open_planes=(0,))
    grille = kit.hex_field(cq.Plane(origin=(38, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)), 11.0, 79.5, 44.0, 17.0, 4.6, 1.3, 10)
    return b.cut(kit.compound(belly_holes() + [grille]))


def hazard():
    """Concept C's hazard stripe on the belly's front, over the grille: black PLA+ 1.2 mm, yellow diagonal stripes
    raised 0.6 mm from the first layer above (a layer swap). Glued. Returns (solid, base, stripes)."""
    y, z, hl, hh = HAZARD
    pl = cq.Plane(origin=(BELLY_X1, y, z), xDir=(0, 1, 0), normal=(1, 0, 0))
    base_ = kit.prism(kit.chamfered_rect(hl, hh, 2.0), pl, 1.2)
    top = cq.Plane(origin=(BELLY_X1 + 1.19, y, z), xDir=(0, 1, 0), normal=(1, 0, 0))
    bars = kit.compound([kit.prism([(u - 2.6, -hh), (u + 1.4, -hh), (u + 5.4, hh), (u + 1.4, hh)], top, 0.61)
                         for u in range(-int(hl) - 4, int(hl) + 4, 8)])
    bars = bars.intersect(kit.prism(kit.chamfered_rect(hl - 1.0, hh - 0.8, 1.4), pl, 3.0))
    return base_.fuse(bars).clean(), base_, bars


def fender():
    """White PLA+ faceted arch over the left wheel (four facets, 1.4 mm), two brackets screwed to the torso side."""
    return trim.fender(trim.arch(52.0, 1.4, -62, 62, 4), TY, 98.0, TABS, ch=0.6)


def wheel_cover():
    """Stage B's cover (three countersunk M2 into the hub) with six sector windows, in the wheel's frame."""
    import shell_limbs as limbs
    return limbs.wheel_cover_local().cut(kit.compound(trim.sector_windows(6, 17.0, 31.0, 34.0, 1.6)))


def backpack_planes():
    x0, x1, z0, z1, hy = S["pack_x0_mm"], PACK_X1, S["pack_z0_mm"], S["pack_z1_mm"], S["pack_y_mm"] / 2
    ch = S["chamfer_mm"]
    pl = [PT((1, 0, 0), (x1, 0, 0)), PT((-1, 0, 0), (x0, 0, 0)), PT((0, 0, -1), (0, 0, z0)), PT((0, 0, 1), (0, 0, z1)),
          PT((0, 1, 0), (0, hy, 0)), PT((0, -1, 0), (0, -hy, 0)), PT((-1, 0, -1), (x0, 0, z0 + ch)), PT((-1, 0, 1), (x0, 0, z1 - 10))]
    pl += [PT((0, sy, sz), (0, sy * hy, (z1 if sz > 0 else z0) - sz * 9)) for sy in (1, -1) for sz in (1, -1)]
    pl += [PT((-1, sy, 0), (x0, sy * (hy - 7), 0)) for sy in (1, -1)]
    return pl


def backpack():
    """White PETG, the backward stand. The load goes skid, lower chamfer, the two tubes, the screws: hex
    panes (5.6 mm cells) lighten the top and the two sides, which carry little of it."""
    x0, x1 = S["pack_x0_mm"], PACK_X1
    top = cq.Plane(origin=(0, 0, S["pack_z1_mm"] + 1.0), xDir=(1, 0, 0), normal=(0, 0, -1))
    side = cq.Plane(origin=(0, S["pack_y_mm"] / 2 + 1.0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))   # local (x, z)
    panes = [kit.hex_field(top, (x0 + 10 + x1) / 2, 0.0, 14.0, 44.0, 5.6, 1.4, 4.4),
             kit.hex_field(side, (x0 + 7 + x1) / 2, 81.0, 15.0, 22.0, 5.6, 1.4, 4.4)]
    panes.append(kit.mirror_y(panes[1]))
    return trim.cut_each(trim.backpack(backpack_planes()), panes)


def stencil():
    """The stencil "P1" on the backpack's back face, between its two screw tubes: concept C's."""
    pl = cq.Plane(origin=(S["pack_x0_mm"], 0.0, 88.5), xDir=(0, -1, 0), normal=(-1, 0, 0))
    return trim.badge("P1", S["stencil_em_mm"], pl)
