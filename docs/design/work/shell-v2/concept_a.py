"""Concept A, LANTERN: cyberpunk. A faceted torso with a hexagonal prow, a gem-cut visor head with lens
eyes, an off-centre orange stripe from the brow to the battery door, hex grilles, ice-blue window bezels,
an orange hex shoulder guard over exposed joints, faceted fenders, one split-loom cable loop, a TPU whip.
"""
import base

TITLE = "A  LANTERN"
WALL = 1.2              # torso and head skin, white PLA+ (stage B: 1.6); the facets stiffen it
base.configure(dict(torso_z1_mm=184.0, head_x0_mm=-32.0, head_x1_mm=28.0, head_y_mm=80.0, head_z0_mm=204.0,
                    head_z1_mm=246.0, eye_y_mm=18.0, eye_z_mm=224.0))

import cadquery as cq  # noqa: E402

import kit  # noqa: E402
import parts2 as p2  # noqa: E402
import shell_head as hd  # noqa: E402
from shell_dims import ARM_Y1, ELBOW, HAND, S, SHOULDER  # noqa: E402

PT = kit.plane_through
TZ1, PROW = 184.0, 46.0
STRIPE = (-31.5, -15.5)            # y range of the orange stripe (the robot's right of centre)
NAME_Z, MODEL_Z = 139.0, 146.0
WINDOW = [(-25, 123), (-18, 116), (6, 116), (13, 123), (6, 130), (-18, 130)]   # side window (x, z): USB and air
HEAD_SCREWS = [(6.0, 32.0), (6.0, -32.0), (-22.0, 30.0), (-22.0, -30.0)]
GROMMET = (-29.0, 24.0)            # the eye cables leave the crown here, in the split loom


def torso_planes():
    s = []
    s += [PT((0, 0, -1), (0, 0, 110)), PT((0, 0, 1), (0, 0, TZ1)), PT((0, 1, 0), (0, 79, 0)), PT((0, -1, 0), (0, -79, 0)),
          PT((-1, 0, 0), (-41, 0, 0)), PT((1, 0, 0), (PROW, 0, 0))]
    s += [PT((41, sy * 5, 0), (41, sy * 79, 0)) for sy in (1, -1)]                       # the prow's side facets
    s += [PT((1, 0, -1), (PROW, 0, 115)), PT((1, 0, 1), (PROW, 0, 158)), PT((-1, 0, 1), (-41, 0, 176))]
    s += [PT((0, sy, 1), (0, sy * 79, 172)) for sy in (1, -1)]
    s += [PT((-1, sy, 0), (-41, sy * 74, 0)) for sy in (1, -1)]
    s += [PT((1, sy, 1.0), (PROW - 4, sy * 62, 165)) for sy in (1, -1)]                    # gem facets on the crown
    s += [PT((-1, sy, 1.3), (-37, sy * 66, TZ1 - 3)) for sy in (1, -1)]
    return s


def torso(recesses):
    tp = torso_planes()
    t = kit.hull_shell(tp, WALL, open_planes=(0,))
    holes = base.torso_holes(TZ1, WINDOW)
    holes += lattice()
    facet = cq.Plane(origin=(33.0, 0, 171.0), xDir=(0, 1, 0), normal=(-1, 0, -1))     # the hood facet, seen from inside
    holes.append(kit.hex_field(facet, -24.0, 0.0, 22.0, 22.0, 4.6, 1.3, 6))              # left driver: hex grille
    holes.append(kit.slot_field(facet, 23.5, 0.0, 4, 4.4, 12.0, 2.2, 6, along_x=False))   # right: slots through the stripe
    holes.append(kit.cyl((GROMMET[0], GROMMET[1], TZ1 - 6), (0, 0, 1), 10.0, 10))
    for z in (128.0, 162.0):                                            # panel lines
        holes.append(kit.hull(tp).cut(kit.hull(kit.hull_grow(tp, -0.5))).intersect(kit.box(-60, 60, -90, 90, z, z + 0.6)))
    holes += recesses
    for h in holes:                       # one at a time: overlapping tools in one compound confuse the boolean
        if h is not None:
            t = t.cut(h)
    return t.clean(), tp


def lattice():
    """The lantern's panes: hex lattices (5.6 mm cells, 1.4 mm webs) in the side, chest and back panels,
    framed by the solid facets; the electronics show through. Left side cut, mirrored for the right."""
    side = cq.Plane(origin=(0, 81.0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))                 # local (x, z)
    sh = (SHOULDER[0], SHOULDER[1], 21.5)
    cells = [kit.hex_field(side, x, 142.0, 13.0, 54.0, 5.6, 1.4, 5, avoid=[sh]) for x in (28.5, -28.5)]
    front = cq.Plane(origin=(50.0, 0, 0), xDir=(0, -1, 0), normal=(-1, 0, 0))                # local (-y, z)
    cells += [kit.hex_field(front, -sy * 56.0, 138.0, 32.0, 42.0, 5.6, 1.4, 8) for sy in (1, -1)]
    back = cq.Plane(origin=(-44.0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))                  # local (y, z)
    cells += [kit.hex_field(back, sy * 40.0, 124.0, 56.0, 18.0, 5.6, 1.4, 6) for sy in (1, -1)]
    left = [c for c in cells if c is not None]
    return left + [kit.mirror_y(c) for c in left[:2]]


def head_planes():
    P = []
    P += [PT((0, 0, -1), (0, 0, 204)), PT((0, 0, 1), (0, 0, 246)), PT((1, 0, 0), (28, 0, 0)), PT((-1, 0, 0), (-32, 0, 0)),
          PT((0, 1, 0), (0, 40, 0)), PT((0, -1, 0), (0, -40, 0))]
    P += [PT((1, sy, 0), (28, sy * 33, 0)) for sy in (1, -1)] + [PT((-1, sy, 0), (-32, sy * 32, 0)) for sy in (1, -1)]
    P += [PT((1, 0, 1), (28, 0, 238)), PT((1, 0, -1), (28, 0, 210)), PT((-1, 0, 1), (-32, 0, 236))]
    P += [PT((0, sy, 1), (0, sy * 40, 236)) for sy in (1, -1)] + [PT((1, sy, 1), (28, sy * 31, 238)) for sy in (1, -1)]
    return P


def head():
    hp = head_planes()
    face_cut = kit.box(21.0, 60, -60, 60, 150, 238.5)
    h, f = p2.head_set(hp, WALL, face_cut, HEAD_SCREWS)
    f = p2.eye_windows(f)
    f = f.cut(kit.slot_field(cq.Plane(origin=(25.0, 0, 207.0), xDir=(0, 1, 0), normal=(1, 0, -1)), 0, 0, 3, 3.6, 30, 1.8, 6))
    vb, cav = p2.voice_box(-27.0, 1.0, 6.0, 34.0, 211.5, 237.0)
    grille = kit.hex_field(cq.Plane(origin=(0, 36, 0), xDir=(1, 0, 0), normal=(0, 1, 0)), -13.0, -224.0, 22.0, 18.0, 3.6, 1.2, 8)
    h = h.cut(grille).cut(kit.cyl((-16.0, 22.0, 240), (0, 0, 1), 3.4, 10))
    h = h.cut(kit.cyl((-34, 22.0, 220.0), (1, 0, 0), 9.0, 6))                  # the split loom's way in
    stripe = kit.hull_skin(hp, 1.0, kit.box(-60, 60, STRIPE[0], STRIPE[1], 239.5, 260), base=kit.hull(hp))
    return h, f, vb, cav, stripe


def stripes(tp, recesses, bp):
    """The orange band: chest and hood facet, crown, back (three inlays) and the belly plate's."""
    vents = kit.slot_field(cq.Plane(origin=(33.0, 0, 171.0), xDir=(0, 1, 0), normal=(-1, 0, -1)), 23.5, 0.0, 4, 4.4, 12.0, 2.2, 6, along_x=False)
    y0, y1 = STRIPE
    chest = kit.hull_skin(tp, 1.2, kit.box(19.4, 70, y0, y1, 110.0, TZ1 + 10)).cut(kit.compound(recesses[:1] + [vents]))
    crown = kit.hull_skin(tp, 1.2, kit.box(-33.0 + 0.2, 19.0, y0, y1, TZ1 - 1, TZ1 + 10))
    back = kit.hull_skin(tp, 1.2, kit.box(-70, -33.4, y0, y1, 110.0, TZ1 + 10)).cut(recesses[1])
    belly = kit.hull_skin(bp, 1.0, kit.box(41.0, 60, y0, y1, 50, 110)).cut(kit.compound(_belly_holes()))
    return chest, crown, back, belly


BELLY_X0, BELLY_X1 = 39.8, 44.5


def belly_planes():
    x0, x1 = BELLY_X0, BELLY_X1
    out = [PT((-1, 0, 0), (x0, 0, 0)), PT((1, 0, 0), (x1, 0, 0)), PT((0, 0, -1), (0, 0, 53.0)), PT((0, 0, 1), (0, 0, 106.0)),
           PT((1, 0, -1), (x1, 0, 58.0)), PT((1, 0, 1), (x1, 0, 101.0))]
    out += [PT((24, sy * 4.7, 0), (x0, sy * 62.0, 0)) for sy in (1, -1)]
    return out


def _belly_holes():
    from frame import door_boss_y, door_boss_z
    out = [kit.cyl((38, y, door_boss_z()), (1, 0, 0), 9.0, 10) for y in (door_boss_y(), -door_boss_y())]
    front = cq.Plane(origin=(38, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))              # local (y, z)
    out.append(kit.slot_field(front, sum(STRIPE) / 2, 80.0, 5, 4.2, 12.0, 2.2, 10))
    return out


def belly(bp):
    """White PLA+ belly armour on the battery door: a faceted shell, a hex grille over the pack, slots
    under the stripe, holes to reach the door's two screws. Glued to the door; it comes off with it."""
    b = kit.hull_shell(bp, WALL, open_planes=(0,))
    grille = kit.hex_field(cq.Plane(origin=(38, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)), 11.0, 79.5, 44.0, 17.0, 4.6, 1.3, 10)
    return b.cut(kit.compound(_belly_holes() + [grille]))


TABS = [(18.0, 30.0, 96.0, 122.0), (-36.0, -29.0, 96.0, 122.0)]


def fender():
    return p2.fender(p2.arch(52.0, 1.8, -62, 62, 4), 79.0, 98.0, TABS, ch=0.8)


def guard():
    sx, sz = SHOULDER
    pauldron = [(sx + 20, sz - 13), (sx + 20, sz + 18), (sx + 7, sz + 32), (sx - 7, sz + 32), (sx - 20, sz + 18), (sx - 20, sz - 13),
                (sx - 12, sz - 21), (sx + 12, sz - 21)]
    return p2.shoulder_guard(pauldron, 2.6, 1.2, 14.8, 6)


def wheel_cover():
    wins = p2.sector_windows(6, 17.0, 31.0, 34.0, 1.6)
    return p2.wheel_cover(wins)


def parts():
    P = base.stage_b_kept()
    plates, recesses = base.plate_parts(PROW, -41.0, NAME_Z, MODEL_Z)
    t, tp = torso(recesses)
    P["torso"] = base.spec(t, "white", how="crown down; 45-degree facets, the windows bridge, no support",
                           flat=t.rotate((0, 0, 0), (1, 0, 0), 180))
    P.update(plates)
    bp = belly_planes()
    chest, crown, back, s_belly = stripes(tp, recesses, bp)
    P["stripe_chest"] = base.spec(chest, "orange", how="on its long leg; the hood leg rises at 45 degrees")
    P["stripe_crown"] = base.spec(crown, "orange", how="flat")
    P["stripe_back"] = base.spec(back, "orange", how="on its long leg; the crown leg rises at 45 degrees")
    P["battery_door_belly"] = base.spec(belly(bp), "white", how="open side up; 45-degree facets")
    P["battery_door_stripe"] = base.spec(s_belly, "orange", how="on its back")
    h, f, vb, cav, s_head = head()
    P["head"] = base.spec(h, "white", how="crown down; gem facets at 45 degrees", flat=h.rotate((0, 0, 0), (1, 0, 0), 180))
    P["face"] = base.spec(f, "black", how="visor face down; the chin facet rises at 45 degrees")
    P["voice_box"] = base.spec(vb, "black", how=f"open side up, lid glued; back cavity {cav} cm3 (optional)")
    P["voice_box"]["optional"] = True
    P["stripe_head"] = base.spec(s_head, "orange", how="flat on its crown leg")
    P["bezel"] = base.spec(p2.lens_bezels(28.0, 26.0, 2.6, 0.9), "ice", how="flat", mirror=True)
    P["window_bezel"] = base.spec(_window_bezel(), "ice", how="flat", mirror=True)
    g, _ = guard()
    P["shoulder_guard"] = base.spec(g, "orange", how="face down", mirror=True)
    d, cap, _ = p2.elbow_joint(26.0, 3.0, 0.8, 7.5, 4)
    P["elbow_joint"] = base.spec(d, "black", how="face down", mirror=True)
    P["elbow_cap"] = base.spec(cap, "ice", how="flat", mirror=True)
    P["forearm"] = base.spec(p2.forearm_ribs(15.0, 6, 2.2, 1.2), "black", how="ribs up", mirror=True)
    P["fender"] = base.spec(fender(), "white", how="bracket face down; the arch rises straight", mirror=True)
    P["battery_door"] = base.spec(p2.battery_door([kit.box(30, 50, -42, 42, 72, 101)]), "black", how="outer face down, lips up (stage B, with a window)")
    P["backpack"] = base.spec(_backpack(), "white", "PETG", "back face down, open side up", spool="white PETG")
    P["wheel_cover"] = base.spec(_on_axle(wheel_cover()), "orange", how="outer face down; turns with the wheel",
                                 flat=wheel_cover(), group="wheel", mirror=True)
    sock, whip, tip = p2.antenna((-16.0, 22.0, 245.0), (-0.25, 0.18, 1.0), 62.0)
    P["antenna_socket"] = base.spec(sock, "black", how="flat")
    P["antenna"] = base.spec(whip, "tpu", "TPU", "standing; flexible, it survives the falls", fill=1.0)
    P["antenna_tip"] = base.spec(tip, "red", "PETG", "flat", spool="red PETG")
    bar, ring, _glass = p2.sensor_pod((-6.0, -40.0, 226.0), (0, -1, 0), 15.0, 7.0, 8.0)
    P["sensor_pod"] = base.spec(bar, "black", how="lens face up")
    P["sensor_ring"] = base.spec(ring, "ice", how="flat")
    P["battery_door_tag"], _ = _hazard()
    P["sleeve"] = base.spec(_sleeve(), "tpu", "TPU", "real 8 mm split loom, bought", fill=0.45, inst="sh_sleeve")
    P["sleeve"]["spool"] = "8 mm split loom (bought), 25 cm"
    return P


def _on_axle(local):
    import shell
    return shell.on_axle(local, "L")


def _window_bezel():
    outer = kit.offset_poly([(x, z) for x, z in WINDOW], 3.0)
    ring = kit.xz_prism(outer, 79.0, 80.4, ch=0.5).cut(kit.xz_prism(WINDOW, 70, 90))
    return ring


def _backpack():
    x0, x1, z0, z1, hy = S["pack_x0_mm"], p2.PACK_X1, S["pack_z0_mm"], S["pack_z1_mm"], S["pack_y_mm"] / 2
    pl = [PT((1, 0, 0), (x1, 0, 0)), PT((-1, 0, 0), (x0, 0, 0)), PT((0, 0, -1), (0, 0, z0)), PT((0, 0, 1), (0, 0, z1)),
          PT((0, 1, 0), (0, hy, 0)), PT((0, -1, 0), (0, -hy, 0)), PT((-1, 0, -1), (x0, 0, z0 + 7)), PT((-1, 0, 1), (x0, 0, z1 - 10))]
    pl += [PT((0, sy, sz), (0, sy * hy, (z1 if sz > 0 else z0) - sz * 9)) for sy in (1, -1) for sz in (1, -1)]
    pl += [PT((-1, sy, 0), (x0, sy * (hy - 7), 0)) for sy in (1, -1)]
    return p2.backpack(pl)


def _hazard():
    pl = cq.Plane(origin=(BELLY_X1, 24.0, 94.5), xDir=(0, 1, 0), normal=(1, 0, 0))
    base_ = kit.prism(kit.chamfered_rect(14.0, 4.5, 1.5), pl, 1.2)
    chev = [kit.prism([(x - 2.4, -4.5), (x, -4.5), (x + 3.0, 0), (x, 4.5), (x - 2.4, 4.5), (x + 0.6, 0)], cq.Plane(
        origin=(BELLY_X1 + 1.2 - 0.01, 24.0, 94.5), xDir=(0, 1, 0), normal=(1, 0, 0)), 0.6) for x in (-9, -3, 3, 9)]
    letters = kit.compound(chev).intersect(kit.prism(kit.chamfered_rect(13.0, 3.6, 1.0), pl, 2.0))
    solid = base_.fuse(letters).clean()
    return base.spec(solid, "black", how="face up; pause at 1.2 mm, yellow for the chevrons", spool="black PLA+, yellow from 1.2 mm",
                     show=[("", base_, "black"), ("_chevrons", letters, "yellow")]), None


def _sleeve():
    gx, gy = GROMMET
    return kit.sleeve([(gx, gy, TZ1 - 2), (gx - 10, gy + 2, TZ1 + 8), (-46, 24.0, 204), (-44, 23.0, 216), (-31.0, 22.0, 220.0)], 8.0)


def hardware():
    import shell
    hd.head_screws = lambda: HEAD_SCREWS
    items, pics = shell.hardware()
    _, scr = guard()
    _, _, escr = p2.elbow_joint(26.0, 3.0, 0.8, 7.5, 4)
    extra = scr + escr + p2.fender_screws(TABS, 79.0)
    for n, s, g, grp in extra:
        items.append((n + "_L", s, g, grp))
        items.append((n + "_R", kit.mirror_y(s), g, grp))
    return items, pics


def mark_check():
    return base.mark_problems({"name": (38.0, (172 - 115) / 2), "model": (74.0, (176 - 110) / 2)})


def scene():
    """Render-only: the eyes as the firmware might draw them (ice-blue pills on the OLEDs)."""
    out = []
    for sy in (1, -1):
        pl = cq.Plane(origin=(p2.FACE_X0 + 0.02, sy * S["eye_y_mm"], S["eye_z_mm"]), xDir=(0, 1, 0), normal=(1, 0, 0))
        pill = cq.Workplane(pl).rect(9.0, 8.0).extrude(0.1).edges("|X").fillet(3.9).val()
        out.append((f"eye_{'L' if sy > 0 else 'R'}", pill, "screen"))
    return out


del ARM_Y1, ELBOW, HAND
