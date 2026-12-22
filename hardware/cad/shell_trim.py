"""Builders the shell's parts share, each driven by the numbers its caller passes: the optional voice
box, the backpack hull, the battery door with extra vents, the fenders, the wheel cover's windows, the
antenna, the lens pod, the stencil badges and the visible M2 screws. Robot frame, mm. (From the stage C
concepts, docs/design/work/shell-v2/parts2.py and base.py.)"""
import math

import cadquery as cq

import bought
import shell_body as body
import shell_kit as kit
from dims import FAST, R_WHEEL, WHEEL
from frame import door_boss_y, door_boss_z
from shell_dims import LW, PACK_X1, S


# ---------------------------------------------------------------- screws you see
def m2_screw(name, seat, out, length=6.0):
    """A visible M2 button-head screw, self-tapping into a pilot: a mass item like bought.screw."""
    return bought.screw(name, seat, out, length, dia=2.0, head=3.8, head_h=1.3)


def circle_screws(prefix, centre, axis, r, n, start_deg=0.0, length=6.0):
    """n M2 button heads on a circle of radius r round `centre`, heads facing `axis`."""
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


def cut_each(solid, tools):
    """Cut tools one at a time (overlapping tools in one compound confuse OCC's boolean)."""
    for t in tools:
        if t is not None:
            solid = solid.cut(t)
    return solid.clean()


# ---------------------------------------------------------------- the voice provision (olivaw-voice)
def voice_box(x0, x1, y_in, y_out, z0, z1, wall_y, wall=1.2):
    """Optional, for olivaw-voice; nothing depends on it. Black PLA+, glued by its two feet to the inside
    of the helmet's right wall, behind the slot grille. A sealed box (its inside is the speaker's back
    cavity) with, on its outer (-y) face: a through pocket for the 1 W 8 ohm "1020" speaker, 20.5 x 10.5
    mm [measure], a 5.5 mm port, and a rimmed seat for the KY-006 buzzer module, 18.9 x 15.4 mm with the
    board 1.6 mm [measure], buzzer facing the grille. Returns (box, back cavity in cm3)."""
    outer = kit.box(x0, x1, y_out, y_in, z0, z1)
    inner = kit.box(x0 + wall, x1 - wall, y_out + wall, y_in - wall, z0 + wall, z1 - wall)
    b = outer.cut(inner)
    zm = (z0 + z1) / 2
    ky = (x0 + 10.65, zm)                                                    # the KY-006 board's centre (x, z)
    rim = kit.box(ky[0] - 10.65, ky[0] + 10.65, y_out - 1.8, y_out + 0.01, ky[1] - 8.9, ky[1] + 8.9)
    rim = rim.cut(kit.box(ky[0] - 9.45, ky[0] + 9.45, y_out - 2, y_out + 0.02, ky[1] - 7.7, ky[1] + 7.7))
    sp_x, port_x = x1 - 13.0, x1 - 4.0
    feet = [kit.box(x, x + 1.6, wall_y + 0.1, y_out + 0.01, z0, z1 - 2.5) for x in (x0 + 21.5, x1 - 1.6)]
    holes = [kit.box(sp_x - 5.25, sp_x + 5.25, y_out - 1, y_out + wall + 1, zm - 10.25, zm + 10.25),
             kit.cyl((port_x, y_out - 1, zm), (0, 1, 0), 5.5, wall + 2)]
    cav = inner.Volume() / 1000 - 0.8                                        # less the speaker's own back
    return kit.union(b, rim, *feet).cut(kit.compound(holes)), round(cav, 1)


# ---------------------------------------------------------------- body
def backpack(planes):
    """White PETG backward stand on the tray's back bosses: a faceted hull (planes) hollowed to the load
    wall, open towards the robot (plane 0 must be x = PACK_X1), the two screw tubes and the skid's three
    peg holes on the lower back chamfer (45 degrees, chamfer_mm from pack_x0/pack_z0)."""
    outer = kit.hull(planes)
    pack = kit.hull_shell(planes, LW, open_planes=(0,))
    td, cb, fl = S["tube_d_mm"], S["counterbore_mm"], S["screw_floor_mm"]
    x0 = S["pack_x0_mm"]
    tubes, holes = [], []
    for y in (door_boss_y(), -door_boss_y()):
        tubes.append(kit.cyl((x0 + 1, y, door_boss_z()), (1, 0, 0), td, PACK_X1 - x0 - 1))
        holes.append(kit.cyl((x0 - 1, y, door_boss_z()), (1, 0, 0), cb, PACK_X1 - fl - x0 + 1))
        holes.append(kit.cyl((PACK_X1 - fl - 1, y, door_boss_z()), (1, 0, 0), FAST["m3_clear_mm"], fl + 2))
    pack = kit.union(pack, *[t.intersect(outer) for t in tubes])
    holes += [kit.cyl(p, n, 4.0, 2 * LW + 2) for p, n in body.skid_pegs(back=True)]
    return pack.cut(kit.compound(holes))


def battery_door(extra_holes=()):
    """Stage B's battery door (black PLA+, hooks under the deck, two M3 into the tray's front bosses) with
    more vents cut in."""
    door = body.battery_door()
    return door.cut(kit.compound(list(extra_holes))) if extra_holes else door


def fender(profile_xz, y0, y1, tabs, ch=0.0):
    """A fender over the left wheel: a faceted arch (a polygon in x, z) from y0 to y1, and bracket tabs
    (x0, x1, z0, z1) on the torso's side wall (y0 to y0 + 1.6), each with an M2 pilot near its top for a
    screw from inside the torso. Printed tab face down: the arch rises straight from it."""
    arch_ = kit.xz_prism(profile_xz, y0, y1, ch=ch)
    tab_solids, pil = [], []
    for bx0, bx1, bz0, bz1 in tabs:
        c = min(3.0, (bx1 - bx0) / 3)
        tab_solids.append(kit.xz_prism([(bx0, bz0), (bx1, bz0), (bx1, bz1 - c), (bx1 - c, bz1), (bx0 + c, bz1), (bx0, bz1 - c)],
                                       y0, y0 + 1.6))
        pil.append(kit.cyl(((bx0 + bx1) / 2, y0 - 0.01, bz1 - 4.5), (0, 1, 0), FAST["m2_pilot_mm"], 1.4))
    return kit.union(arch_, *tab_solids).cut(kit.compound(pil))


def fender_screws(tabs, y0):
    return [m2_screw(f"m2_fender_{i + 1}", ((bx0 + bx1) / 2, y0 - 1.2, bz1 - 4.5), (0, -1, 0), 6)
            for i, (bx0, bx1, bz0, bz1) in enumerate(tabs)]


def arch(r_in, t, a0, a1, n, cz=R_WHEEL):
    """A polygonal arch round the axle: n flat facets from angle a0 to a1 (degrees from straight up,
    positive forward), the inner corners on radius r_in, every facet t thick. Returns (x, z) points."""
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    half = math.radians((a1 - a0) / n / 2)
    inner = [(r_in * math.sin(a), cz + r_in * math.cos(a)) for a in angs]
    ro = [r_in + t / math.cos(half)] * (n + 1)
    ro[0] = ro[-1] = r_in + t
    outer = [(r * math.sin(a), cz + r * math.cos(a)) for r, a in zip(ro, angs)]
    return outer + inner[::-1]


def sector_windows(n, r0, r1, open_deg, t, rot=0.0):
    """n annular-sector windows (r0..r1, open_deg wide each) through the wheel cover (wheel frame, axis +z)."""
    out = []
    for i in range(n):
        a0 = math.radians(rot + 360 * i / n - open_deg / 2)
        a1 = math.radians(rot + 360 * i / n + open_deg / 2)
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
               (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
        pl = cq.Plane(origin=(0, 0, WHEEL["width_mm"] - t - 1), xDir=(1, 0, 0), normal=(0, 0, 1))
        out.append(kit.prism(pts, pl, t + 2))
    return out


# ---------------------------------------------------------------- head accessories and lettering
def antenna(base_pt, direction, length, socket_d=8.0, socket_h=4.0):
    """Black socket on the helmet and a flexible TPU whip with a red ball tip: (socket, whip, tip)."""
    sock = kit.cyl(base_pt, (0, 0, 1), socket_d, socket_h)
    sock = cq.Workplane(obj=sock).faces(">Z").chamfer(1.2).val()
    top = (base_pt[0], base_pt[1], base_pt[2] + socket_h - 1.0)
    whip, tip = kit.whip(top, direction, length, 3.2, 1.6, 4.5)
    sock = sock.cut(kit.cyl(top, direction, 3.2, 10))
    return sock, whip.cut(kit.box(-500, 500, -500, 500, -500, base_pt[2] + 0.5)), tip


def sensor_pod(centre, axis, d, length, lens_d):
    """A side lens pod (it holds nothing yet: a look, and a place for a future sensor): a black barrel
    with a 45-degree front chamfer and an ice-blue lens ring. (barrel, ring, glass)."""
    a = kit.V(*axis).normalized()
    pl = cq.Plane(origin=centre, xDir=(1, 0, 0) if abs(a.x) < 0.9 else (0, 1, 0), normal=tuple(a))
    barrel = kit.disc(pl, d, length, ch=1.5)
    front = cq.Plane(origin=tuple(kit.V(*centre) + a * length), xDir=pl.xDir, normal=tuple(a))
    ring = kit.ring(front, lens_d + 3.0, lens_d, 1.4, ch=0.5)
    glass = kit.disc(cq.Plane(origin=tuple(kit.V(*centre) + a * (length - 0.6)), xDir=pl.xDir, normal=tuple(a)), lens_d, 0.8)
    return barrel, ring, glass


def badge(text, em, pl, pad=(3.0, 2.0), cut=1.6, t=1.2, raise_=0.6):
    """A stencil badge glued on a flat face: a white PLA+ plate `t` thick with the letters raised `raise_`,
    black from the first layer above the plate (a layer swap). pl: the plate's back plane, its normal out
    of the surface, its x the reading direction. Returns (solid, base, letters, (width, height))."""
    import shell_marks
    top = kit.cq.Plane(origin=pl.toWorldCoords((0, 0, t - 0.01)), xDir=pl.xDir, normal=pl.zDir)
    letters, w, h = kit.text_on(text, em, shell_marks.FONT, top, raise_ + 0.01)
    hl, hh = w / 2 + pad[0], h / 2 + pad[1]
    pts = [(-hl + cut, -hh), (hl, -hh), (hl, hh - cut), (hl - cut, hh), (-hl, hh), (-hl, -hh + cut)]
    base_ = kit.prism(pts, pl, t)
    return base_.fuse(letters).clean(), base_, letters, (2 * hl, 2 * hh)
