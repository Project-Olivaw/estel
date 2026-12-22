"""Concept B, SOLAR: solarpunk, warm and friendly. A chamfered torso with greenhouse ribs, a sunrise of
perforations under an orange half-sun, two solar-panel inlays on the crown, round portholes, a hexagonal
honeycomb head with goggle eyes under a sun brim, a TPU stem with an orange leaf, sun discs on the
shoulders, leaf-shaped fenders and sunflower wheel covers. A printed TPU sleeve carries the eye cables.
"""
import math

import base

TITLE = "B  SOLAR"
WALL = 1.2
base.configure(dict(torso_z1_mm=180.0, head_x0_mm=-30.0, head_x1_mm=28.0, head_y_mm=84.0, head_z0_mm=204.0,
                    head_z1_mm=246.0, eye_y_mm=17.0, eye_z_mm=222.5))

import cadquery as cq  # noqa: E402

import kit  # noqa: E402
import parts2 as p2  # noqa: E402
from shell_dims import S, SHOULDER  # noqa: E402

PT = kit.plane_through
TZ1 = 180.0
PORT = (-14.0, 122.5, 11.5)                   # porthole (x, z, r): the USB plug and air
HEAD_SCREWS = [(6.0, 32.0), (6.0, -32.0), (-18.0, 26.0), (-18.0, -26.0)]
TABS = [(18.0, 30.0, 96.0, 122.0), (-36.0, -29.0, 96.0, 122.0)]
SUN = (0.0, 111.0)                            # the half-sun on the chest, centre (y, z)


def torso_planes():
    s = [PT((0, 0, -1), (0, 0, 110)), PT((0, 0, 1), (0, 0, TZ1)), PT((0, 1, 0), (0, 79, 0)), PT((0, -1, 0), (0, -79, 0)),
         PT((-1, 0, 0), (-41, 0, 0)), PT((1, 0, 0), (41, 0, 0))]
    s += [PT((sx, sy, 0), (sx * 41, sy * 74, 0)) for sx in (1, -1) for sy in (1, -1)]
    s += [PT((1, 0, 1), (41, 0, 166)), PT((-1, 0, 1), (-41, 0, 170))] + [PT((0, sy, 1), (0, sy * 79, 172)) for sy in (1, -1)]
    s += [PT((sx, sy, 1.2), (sx * 33, sy * 72, 176)) for sx in (1, -1) for sy in (1, -1)]
    return s


def torso(recesses):
    tp = torso_planes()
    t = kit.hull_shell(tp, WALL, open_planes=(0,))
    ribs = []
    for x in (24.0, 28.5, 33.0, -28.5, -33.0):                       # greenhouse ribs on both sides, above the fender tabs
        r = kit.box(x - 0.8, x + 0.8, 78.0, 80.6, 124.0, 168.0)
        ribs += [r, kit.mirror_y(r)]
    t = kit.union(t, *ribs)
    window = kit.circle_pts(PORT[2], PORT[0], PORT[1], 36)
    holes = base.torso_holes(TZ1, window)
    side = cq.Plane(origin=(0, 82.0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))                 # local (x, z)
    for x0 in (26.25, 30.75, -30.75):                                 # vents between the ribs
        h = kit.hole_field(side, x0, 146.0, 3.2, 40.0, 2.4, 4.0, 6)
        holes += [h, kit.mirror_y(h)]
    front = cq.Plane(origin=(44.0, 0, 0), xDir=(0, -1, 0), normal=(-1, 0, 0))               # local (-y, z)
    sunrise = kit.hole_field(front, 0.0, 126.0, 120.0, 30.0, 2.6, 4.4, 6,
                             keep=lambda u, z: 13.5 < math.hypot(u - SUN[0], z - SUN[1]) < 24.0 and
                             (math.degrees(math.atan2(z - SUN[1], u)) % 15) < 7.5)
    holes += [sunrise, kit.cyl((-44, 0, 168.0), (1, 0, 0), 10.0, 6)]
    holes += recesses
    return p2.cut_each(t, holes), tp


def solar_panel(sy):
    """Black PLA+ panel with an ice-blue cell grid raised 0.4 mm (layer swap), on the crown beside the pedestal."""
    x0, x1, y0, y1 = -29.0, 23.0, 18.0, 64.0
    pl = cq.Plane(origin=(0, 0, TZ1), xDir=(1, 0, 0), normal=(0, 0, 1))
    pts = kit.chamfered_rect((x1 - x0) / 2, (y1 - y0) / 2, 3.0, (x0 + x1) / 2, sy * (y0 + y1) / 2)
    plate = kit.prism(pts, pl, 1.2, ch_top=0.4)
    lines = []
    top = cq.Plane(origin=(0, 0, TZ1 + 1.19), xDir=(1, 0, 0), normal=(0, 0, 1))
    for i in range(1, 6):
        x = x0 + (x1 - x0) * i / 6
        lines.append(kit.prism([(x - 0.5, sy * y0 + 2), (x + 0.5, sy * y0 + 2), (x + 0.5, sy * y1 - 2), (x - 0.5, sy * y1 - 2)], top, 0.41))
    for j in range(1, 4):
        y = sy * (y0 + (y1 - y0) * j / 4)
        lines.append(kit.prism([(x0 + 2, y - 0.5), (x1 - 2, y - 0.5), (x1 - 2, y + 0.5), (x0 + 2, y + 0.5)], top, 0.41))
    grid = kit.union(*lines)
    return plate.fuse(grid).clean(), plate, grid


def head_planes():
    P = [PT((0, 0, -1), (0, 0, 204)), PT((0, 0, 1), (0, 0, 246)), PT((1, 0, 0), (28, 0, 0)), PT((-1, 0, 0), (-30, 0, 0)),
         PT((0, 1, 0), (0, 42, 0)), PT((0, -1, 0), (0, -42, 0))]
    P += [PT((10, sy * 14, 0), (28, sy * 34, 0)) for sy in (1, -1)] + [PT((-1, sy, 0), (-12, sy * 42, 0)) for sy in (1, -1)]
    P += [PT((1, 0, 1), (28, 0, 238.5)), PT((1, 0, -1), (28, 0, 208.5)), PT((-1, 0, 1), (-30, 0, 238))]
    P += [PT((0, sy, 1), (0, sy * 42, 238)) for sy in (1, -1)]
    return P


def head():
    hp = head_planes()
    h, f = p2.head_set(hp, WALL, kit.box(24.0, 60, -60, 60, 150, 238.9), HEAD_SCREWS)
    f = p2.eye_windows(f)
    right = cq.Plane(origin=(0, -45.0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))                 # local (x, -z)
    h = p2.cut_each(h, [kit.hole_field(right, -2.0, -222.0, 18.0, 20.0, 2.4, 3.6, 8),         # voice grille (right cheek)
                        kit.cyl((-14.0, 20.0, 240.0), (0, 0, 1), 3.4, 10), kit.cyl((-34, 0.0, 220.0), (1, 0, 0), 9.0, 6)])
    vb, cav = p2.voice_box(-24.0, 6.0, 4.0, 28.0, 211.5, 240.0)
    vb = kit.mirror_y(vb)                                               # its speaker face towards the right cheek
    brim = kit.xz_prism([(22.0, 239.2), (37.0, 239.2), (37.0, 240.6), (29.4, 248.2), (22.0, 248.2)], -30.0, 30.0)
    brim = brim.intersect(kit.hull([(n, d + 12.0) for n, d in hp])).cut(kit.hull(hp))
    return h, f, vb, cav, brim


def sun_disc():
    sx, sz = SHOULDER
    return p2.shoulder_guard(kit.star(12, 17.5, 22.0, sx, sz, 0), 2.6, 0.9, 14.8, 6)


def fender():
    arch = p2.arch(52.0, 1.8, -68, 66, 6)
    f = p2.fender(arch, 79.0, 99.0, TABS, ch=0.6)
    leaf = kit.xy_prism([(-62.0, 79.0)] + [(x, 79.0 + 20.0 * math.sin(math.pi * (x + 62) / 124) ** 0.7) for x in range(-56, 61, 8)]
                        + [(62.0, 79.0)], 40.0, 120.0)
    vein = kit.xz_prism(p2.arch(53.6, 1.0, -60, 58, 6), 88.2, 89.6)
    return kit.union(f.intersect(kit.union(leaf, kit.box(-40, 40, 79, 80.7, 90, 125))), vein.intersect(leaf))


def backpack():
    x0, x1, z0, z1, hy = S["pack_x0_mm"], p2.PACK_X1, S["pack_z0_mm"], S["pack_z1_mm"], S["pack_y_mm"] / 2
    pl = [PT((1, 0, 0), (x1, 0, 0)), PT((-1, 0, 0), (x0, 0, 0)), PT((0, 0, -1), (0, 0, z0)), PT((0, 0, 1), (0, 0, z1)),
          PT((0, 1, 0), (0, hy, 0)), PT((0, -1, 0), (0, -hy, 0)), PT((-1, 0, -1), (x0, 0, z0 + 7)), PT((-1, 0, 1), (x0, 0, z1 - 7))]
    pl += [PT((0, sy, sz), (0, sy * hy, (z1 if sz > 0 else z0) - sz * 6)) for sy in (1, -1) for sz in (1, -1)]
    grooves = [kit.box(x0 - 1, x0 + 0.8, y - 0.6, y + 0.6, z0 + 10, z1 - 10) for y in (-16.0, -8.0, 0.0, 8.0, 16.0)]
    return p2.backpack(pl, inlays=grooves)


def parts():
    P = base.stage_b_kept()
    plates, recesses = base.plate_parts(41.0, -41.0, 147.0, 147.0)
    t, tp = torso(recesses)
    P["torso"] = base.spec(t, "white", how="crown down; the ribs stand on the bed side up, 45-degree crown", flat=t.rotate((0, 0, 0), (1, 0, 0), 180))
    P.update(plates)
    disc = kit.yz_prism(kit.circle_pts(10.0, SUN[0], SUN[1], 48), 30, 60)
    arc = kit.yz_prism(kit.circle_pts(28.5, SUN[0], SUN[1], 72), 30, 60).cut(kit.yz_prism(kit.circle_pts(25.0, SUN[0], SUN[1], 72), 29, 61))
    sun = kit.hull_skin(tp, 1.2, kit.union(disc, arc)).intersect(kit.box(30, 60, -40, 40, 110.0, 139.0))
    P["chest_sun"] = base.spec(sun, "orange", how="flat")
    for side, sy in (("L", 1), ("R", -1)):
        sol, plate, grid = solar_panel(sy)
        P[f"solar_{side}"] = base.spec(sol, "black", how="face up; pause at 1.2 mm, ice blue for the grid",
                                       spool="black PLA+, ice blue from 1.2 mm", show=[("", plate, "black"), ("_grid", grid, "ice")])
    h, f, vb, cav, brim = head()
    P["head"] = base.spec(h, "white", how="crown down; hexagonal walls, no support", flat=h.rotate((0, 0, 0), (1, 0, 0), 180))
    P["face"] = base.spec(f, "black", how="face down; the chin facet rises at 45 degrees")
    P["brim"] = base.spec(brim, "orange", how="flat underside down; the top is a 45-degree slope")
    P["voice_box"] = base.spec(vb, "black", how=f"open side up, lid glued; back cavity {cav} cm3 (optional)")
    P["voice_box"]["optional"] = True
    P["goggle"] = base.spec(p2.lens_bezels(28.4, 25.2, 3.2, 1.0), "ice", how="flat", mirror=True)
    P["goggle_rim"] = base.spec(p2.lens_bezels(31.0, 28.8, 1.4, 0.0), "orange", how="flat", mirror=True)
    P["porthole"] = base.spec(kit.xz_prism(kit.circle_pts(PORT[2] + 1.4, PORT[0], PORT[1], 40), 79.0, 80.4, ch=0.5).cut(
        kit.xz_prism(kit.circle_pts(PORT[2] + 0.2, PORT[0], PORT[1], 40), 70, 90)), "ice", how="flat", mirror=True)
    g, _ = sun_disc()
    P["shoulder_sun"] = base.spec(g, "orange", how="face down", mirror=True)
    d, cap, _ = p2.elbow_joint(24.0, 3.0, 0.8, 7.0, 6)
    P["elbow_joint"] = base.spec(d, "black", how="face down", mirror=True)
    P["elbow_cap"] = base.spec(cap, "yellow", how="flat", mirror=True)
    P["forearm"] = base.spec(p2.forearm_ribs(14.0, 8, 1.6, 1.6, base_t=1.0), "black", how="ribs up", mirror=True)
    P["fender"] = base.spec(fender(), "white", how="tab face down; the leaf rises straight", mirror=True)
    P["battery_door"] = base.spec(_door(), "black", how="outer face down, lips up (stage B, perforated)")
    P["backpack"] = base.spec(backpack(), "white", "PETG", "back face down (the grooves print on the bed)", spool="white PETG")
    cover = p2.wheel_cover(p2.sector_windows(12, 18.0, 31.5, 15.0, 1.6))
    P["wheel_cover"] = base.spec(p2.on_axle_left(cover), "orange", how="outer face down; turns with the wheel",
                                 flat=cover, group="wheel", mirror=True)
    sock, stem, leaf = _sprout()
    P["antenna_socket"] = base.spec(sock, "black", how="flat")
    P["antenna"] = base.spec(stem, "tpu", "TPU", "standing; flexible, it survives the falls")
    P["antenna_leaf"] = base.spec(leaf, "orange", how="flat")
    P["sleeve"] = base.spec(kit.sleeve([(-41.5, 0.0, 168.0), (-52.0, 0.0, 180.0), (-50.0, 0.0, 204.0), (-31.0, 0.0, 220.0)], 9.0, 2.8),
                            "tpu", "TPU", "printed TPU 95A bellows, split along its length", fill=0.6, inst="sh_sleeve")
    return P


def _door():
    """Stage B's door with its slots filled and a field of round vents that grow towards the bottom."""
    from dims import X_H
    holes = []
    for j, z in enumerate((97.0, 91.0, 85.0, 79.0, 73.0)):
        d = 2.2 + 0.5 * j
        for i in range(-7, 8):
            if abs(i) < 1:
                continue
            holes.append(kit.cyl((X_H - 1.0, i * 5.6, z), (1, 0, 0), d, 4))
    return p2.battery_door([kit.compound(holes)], keep_slots=False)


def _sprout():
    sock, stem, _tip = p2.antenna((-14.0, 20.0, 245.0), (-0.12, 0.2, 1.0), 44.0)
    a = kit.V(-0.12, 0.2, 1.0).normalized()
    tip = kit.V(-14.0, 20.0, 249.0) + a * 44.0
    ax = kit.V(-0.75, 0.0, 0.66).normalized()
    pl = cq.Plane(origin=(tip.x, tip.y - 0.7, tip.z), xDir=(ax.x, ax.y, ax.z), normal=(0, 1, 0))
    leaf = kit.prism(kit.leaf_pts(26.0, 12.0), pl, 1.4, ch_top=0.4)
    return sock, stem, leaf


def hardware():
    _, scr = sun_disc()
    _, _, escr = p2.elbow_joint(24.0, 3.0, 0.8, 7.0, 6)
    return p2.hardware(HEAD_SCREWS, scr + escr + p2.fender_screws(TABS, 79.0))


def mark_check():
    return base.mark_problems({"name": (74.0, (166 - 110) / 2 - 4), "model": (74.0, (170 - 110) / 2)})


def scene():
    return p2.eye_scene(8.0, 9.0)
