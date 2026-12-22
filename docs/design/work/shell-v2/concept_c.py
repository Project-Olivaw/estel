"""Concept C, FIELD: an armoured field droid. A black core with bolted white armour: a bevelled chest
shield, a hood, a back plate, skirt armour joined to faceted fenders, heavy shoulder armour; a low helmet
with a recessed visor and rectangular lens hoods, a side sensor pod, a long TPU whip, a carry handle on
the frame's bumper inserts, two split-loom loops (one per eye), stencils and hazard chevrons.
"""
import base

TITLE = "C  FIELD"
WALL = 1.2
base.configure(dict(torso_z1_mm=182.0, head_x0_mm=-32.0, head_x1_mm=25.6, face_mm=1.6, head_y_mm=88.0,
                    head_z0_mm=204.0, head_z1_mm=238.0, eye_y_mm=18.0, eye_z_mm=221.0))

import cadquery as cq  # noqa: E402

import kit  # noqa: E402
import parts2 as p2  # noqa: E402
from dims import BUMPER, BUMPER_SCREW_X, Z_TOP_TOP  # noqa: E402
from shell_dims import S, SHOULDER  # noqa: E402

PT = kit.plane_through
TZ1, SX = 182.0, 47.0                      # crown, chest shield face
STRIPE = (38.0, 52.0)                      # the orange band, on the robot's left
WINDOW = [(-25, 123), (-18, 116), (6, 116), (13, 123), (6, 130), (-18, 130)]
HEAD_SCREWS = [(6.0, 34.0), (6.0, -34.0), (-22.0, 32.0), (-22.0, -32.0)]
SKIRT = (-34.0, 34.0, 97.0, 131.0)
HANDLE_Y = BUMPER["screw_y_mm"]


def core_planes():
    s = [PT((0, 0, -1), (0, 0, 110)), PT((0, 0, 1), (0, 0, TZ1)), PT((0, 1, 0), (0, 79, 0)), PT((0, -1, 0), (0, -79, 0)),
         PT((-1, 0, 0), (-41, 0, 0)), PT((1, 0, 0), (41, 0, 0))]
    s += [PT((sx, sy, 0), (sx * 41, sy * 74, 0)) for sx in (1, -1) for sy in (1, -1)]
    s += [PT((1, 0, 1), (41, 0, 168)), PT((-1, 0, 1), (-41, 0, 172))] + [PT((0, sy, 1), (0, sy * 79, 172)) for sy in (1, -1)]
    return s


def core(recess_back):
    cp = core_planes()
    t = kit.hull_shell(cp, WALL, open_planes=(0,))
    holes = base.torso_holes(TZ1, WINDOW)
    holes += [kit.box(30, 50, -40, 40, 120, 158), kit.box(-50, -30, -48, 48, 126, 156)]          # under the shield and the back plate
    holes += [kit.cyl((-BUMPER_SCREW_X, sy * HANDLE_Y, TZ1 - 20), (0, 0, 1), 10.0, 30) for sy in (1, -1)]
    holes += [kit.cyl((-36.0, sy * 22.0, TZ1 - 8), (0, 0, 1), 10.0, 12) for sy in (1, -1)]     # the two looms
    holes += _hood_vents()
    return p2.cut_each(t, holes), cp


def _hood_vents():
    facet = cq.Plane(origin=(34.0, 0, 175.0), xDir=(0, 1, 0), normal=(-1, 0, -1))
    return [kit.slot_field(facet, sy * 22.0, 0.0, 4, 4.2, 14.0, 2.2, 6, along_x=False) for sy in (1, -1)]


def shield_planes():
    k = 0.6
    s = [PT((-1, 0, 0), (41, 0, 0)), PT((1, 0, 0), (SX, 0, 0)), PT((k, 0, 1), (SX - 2, 0, 166)), PT((k, 0, -1), (SX - 2, 0, 114))]
    s += [PT((k, sy, 0), (SX - 2, sy * 64, 0)) for sy in (1, -1)]
    s += [PT((k, sy * 0.83, -0.555), (SX - 2, sy * 64, 140)) for sy in (1, -1)]
    return s


def armour(cp, recesses):
    """White armour: chest shield, hood (with the stripe let in flush), back plate."""
    sp = shield_planes()
    shield = kit.hull_shell(sp, WALL, open_planes=(0,)).cut(recesses[0])
    hood_zone = kit.box(17.0, 60, -70, 70, 169.5, 195)
    band = kit.box(-60, 60, STRIPE[0], STRIPE[1], 100, 260)
    hood = kit.hull_skin(cp, 1.6, hood_zone).cut(_grow_box(band, 0.3)).cut(kit.compound(_hood_vents()))
    hood_stripe = kit.hull_skin(cp, 1.6, hood_zone.intersect(band))
    shield_stripe = kit.hull_skin(sp, 1.0, band.intersect(kit.box(40, 60, -70, 70, 100, 200)), keep=(0,))
    pl = cq.Plane(origin=(-41.0, 0, 0), xDir=(0, -1, 0), normal=(-1, 0, 0))                    # local (-y, z)
    back = kit.prism(kit.chamfered_rect(58.0, 19.0, 8.0, 0.0, 141.0), pl, 1.2, ch_top=0.6).cut(recesses[1])
    return shield, hood, hood_stripe, shield_stripe, back


def _grow_box(b, g):
    bb = b.BoundingBox()
    return kit.box(bb.xmin - g, bb.xmax + g, bb.ymin - g, bb.ymax + g, bb.zmin - g, bb.zmax + g)


def head_planes():
    P = [PT((0, 0, -1), (0, 0, 204)), PT((0, 0, 1), (0, 0, 238)), PT((1, 0, 0), (30, 0, 0)), PT((-1, 0, 0), (-32, 0, 0)),
         PT((0, 1, 0), (0, 44, 0)), PT((0, -1, 0), (0, -44, 0))]
    P += [PT((1, sy, 0), (30, sy * 36, 0)) for sy in (1, -1)] + [PT((-1, sy, 0), (-32, sy * 38, 0)) for sy in (1, -1)]
    P += [PT((1, 0, 1), (30, 0, 235)), PT((1, 0, -1), (30, 0, 205)), PT((-1, 0, 1), (-32, 0, 232))]
    P += [PT((0, sy, 1), (0, sy * 44, 233)) for sy in (1, -1)]
    return P


VISOR = (209.0, 233.0, 34.0)               # the recessed visor slot: z0, z1, half width


def head():
    hp = head_planes()
    z0, z1, hy = VISOR
    h, chin = p2.head_set(hp, WALL, None, HEAD_SCREWS)                 # the face is built below: a recessed visor
    slot = kit.box(25.6 - 0.4, 40, -hy - 0.4, hy + 0.4, z0 - 0.4, z1 + 0.4)
    h = h.cut(slot)
    tray = kit.box(24.0, 29.6, -hy, hy, z0, z1).cut(kit.box(25.6, 31, -hy + 1.2, hy - 1.2, z0 + 1.2, z1 - 1.2))
    plate = kit.box(24.0, 25.6, -hy, hy, 204.0 - 0.01, z0 + 0.01)
    face = p2.eye_windows(kit.union(chin, tray, plate))
    right = cq.Plane(origin=(0, -47.0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))                 # local (x, -z)
    h = p2.cut_each(h, [kit.slot_field(right, -10.0, -221.0, 4, 4.0, 20.0, 2.0, 8),
                        kit.cyl((-24.0, -30.0, 232.0), (0, 0, 1), 3.4, 10)]
                    + [kit.cyl((-36, sy * 20.0, 221.0), (1, 0, 0), 9.0, 6) for sy in (1, -1)])
    stripe = kit.hull_skin(hp, 1.0, kit.box(-60, 60, STRIPE[0] - 10, STRIPE[1] - 10, 234.0, 260))
    vb, cav = p2.voice_box(-28.0, 6.0, 6.0, 32.0, 211.5, 234.0)
    return h, face, kit.mirror_y(vb), cav, stripe


def lens_hood():
    """Ice-blue rectangular lens hood round the left eye window, standing 5 mm out of the visor."""
    y, z = S["eye_y_mm"], S["eye_z_mm"]
    outer = cq.Workplane(obj=kit.box(25.6, 30.6, y - 14.8, y + 14.8, z - 10.0, z + 10.0)).edges("|X").fillet(2.0).val()
    inner = cq.Workplane(obj=kit.box(25, 32, y - 12.6, y + 12.6, z - 7.1, z + 7.1)).edges("|X").fillet(2.6).val()
    return outer.cut(inner)


def guard():
    sx, sz = SHOULDER
    pts = [(sx - 22, sz - 14), (sx + 22, sz - 14), (sx + 27, sz), (sx + 22, sz + 24), (sx - 12, sz + 31), (sx - 25, sz + 18), (sx - 27, sz)]
    return p2.shoulder_guard(pts, 2.4, 1.0, 14.8, 6)


def guard_band():
    sx, sz = SHOULDER
    band = [(sx - 25, sz + 13), (sx + 25, sz + 9), (sx + 23.5, sz + 16), (sx - 22.5, sz + 21)]
    return p2.on_arm(band, 1.0, 0.3, off=2.4).intersect(p2.on_arm(_guard_pts(), 2.0, 0, off=1.4))


def _guard_pts():
    sx, sz = SHOULDER
    return [(sx - 21.0, sz - 13.0), (sx + 21.0, sz - 13.0), (sx + 26.0, sz), (sx + 21.0, sz + 23.0), (sx - 11.8, sz + 30.0),
            (sx - 24.0, sz + 17.4), (sx - 26.0, sz)]


TABS = [(SKIRT[0], SKIRT[1], SKIRT[2], SKIRT[3])]


def skirt_fender(text, side):
    """White skirt armour on the torso's side, joined to a faceted fender; raised black stencil letters
    on the skirt (printed skirt face down, black from the letters' first layer). side +1 left, -1 right."""
    x0, x1, z0, z1 = SKIRT
    fend = kit.xz_prism(p2.arch(51.5, 1.8, -66, 64, 5), 79.0, 98.5, ch=1.0)
    plate = kit.xz_prism([(x0, z0), (x1, z0), (x1, z1 - 8), (x1 - 8, z1), (x0 + 8, z1), (x0, z1 - 8)], 79.0, 80.4, ch=0.4)
    plate = plate.cut(kit.xz_prism(kit.offset_poly(WINDOW, 1.0), 70, 90))
    body = kit.union(fend, plate)
    pl = cq.Plane(origin=(0.0, 80.4 - 0.01, 106.0), xDir=(-1, 0, 0) if side > 0 else (1, 0, 0), normal=(0, 1, 0))
    letters, _, _ = kit.text_on(text, 9.0, base.FONT, pl, 0.61)
    if side < 0:
        letters = kit.mirror_y(letters)                               # built on the left, read from the right
    return body, letters


def parts():
    P = base.stage_b_kept()
    plates, recesses = base.plate_parts(SX, -42.2, 148.0, 141.0)
    t, cp = core(recesses[1])
    P["torso"] = base.spec(t, "black", how="crown down; 45-degree crown, the windows bridge", flat=t.rotate((0, 0, 0), (1, 0, 0), 180))
    P.update(plates)
    shield, hood, hood_s, shield_s, back = armour(cp, recesses)
    P["chest_shield"] = base.spec(shield, "white", how="open side up; bevelled rim at 31 degrees from the bed... see note")
    P["chest_shield"]["how"] = "face down; the bevelled rim rises at 59 degrees"
    P["hood"] = base.spec(hood, "white", how="on its crown leg; the facet leg rises at 45 degrees")
    P["hood_stripe"] = base.spec(hood_s, "orange", how="on its crown leg")
    P["shield_stripe"] = base.spec(shield_s, "orange", how="face down")
    P["back_plate"] = base.spec(back, "white", how="face down")
    h, f, vb, cav, hs = head()
    P["head"] = base.spec(h, "white", how="crown down; the visor slot bridges 80 mm (a single bridge)", flat=h.rotate((0, 0, 0), (1, 0, 0), 180))
    P["face"] = base.spec(f, "black", how="chin down; the tray stands up from it")
    P["head_stripe"] = base.spec(hs, "orange", how="flat")
    P["voice_box"] = base.spec(vb, "black", how=f"open side up, lid glued; back cavity {cav} cm3 (optional)")
    P["voice_box"]["optional"] = True
    P["lens_hood"] = base.spec(lens_hood(), "ice", how="face down", mirror=True)
    g, _ = guard()
    P["shoulder_armour"] = base.spec(g, "white", how="face down", mirror=True)
    P["shoulder_band"] = base.spec(guard_band(), "orange", how="flat", mirror=True)
    d, cap, _ = p2.elbow_joint(26.0, 3.2, 0.8, 7.5, 6)
    P["elbow_joint"] = base.spec(d, "black", how="face down", mirror=True)
    P["elbow_cap"] = base.spec(cap, "ice", how="flat", mirror=True)
    P["forearm"] = base.spec(_forearm(), "white", how="face down", mirror=True)
    for side, sy, text in (("L", 1, "E-01"), ("R", -1, "P1")):
        body, letters = skirt_fender(text, sy)
        if sy < 0:
            body = kit.mirror_y(body)
        P[f"skirt_{side}"] = base.spec(body.fuse(letters).clean(), "white", how="skirt face down; pause for black letters",
                                       spool="white PLA+, black from 1.6 mm", show=[("", body, "white"), ("_letters", letters, "black")])
    P["battery_door"] = base.spec(p2.battery_door(), "black", how="outer face down, lips up (stage B)")
    P["battery_door_tag"] = _chevrons()
    P["backpack"] = base.spec(_backpack(), "white", "PETG", "back face down, open side up", spool="white PETG")
    cover = p2.wheel_cover(p2.sector_windows(5, 17.0, 31.0, 40.0, 1.6), _bolts())
    P["wheel_cover"] = base.spec(p2.on_axle_left(cover), "orange", how="outer face down; turns with the wheel", flat=cover,
                                 group="wheel", mirror=True)
    sock, whip, tip = p2.antenna((-24.0, -30.0, 237.0), (-0.3, -0.12, 1.0), 82.0)
    P["antenna_socket"] = base.spec(sock, "black", how="flat")
    P["antenna"] = base.spec(whip, "tpu", "TPU", "standing; flexible, it survives the falls")
    P["antenna_tip"] = base.spec(tip, "red", "PETG", "flat", spool="red PETG")
    bar, ring, _ = p2.sensor_pod((-8.0, 52.0, 228.0), (1, 0, 0), 15.0, 14.0, 8.0)
    P["sensor_pod"] = base.spec(kit.union(bar, kit.box(-6.0, 4.0, 44.0, 52.0, 222.0, 234.0)), "black", how="on its side")
    P["sensor_ring"] = base.spec(ring, "ice", how="flat")
    P["handle"] = base.spec(_handle(), "black", "PETG", "on its side", spool="black PETG", fill=0.8)
    for sy, side in ((1, "L"), (-1, "R")):
        P[f"sleeve_{side}"] = base.spec(kit.sleeve([(-36.0, sy * 22, TZ1 - 2), (-48.0, sy * 22, 190), (-47.0, sy * 21, 213),
                                                    (-33.5, sy * 20, 221.0)], 8.0), "tpu", "TPU", "real 8 mm split loom, bought",
                                        fill=0.45, inst=f"sh_sleeve_{side}")
        P[f"sleeve_{side}"]["spool"] = "8 mm split loom (bought), 2 x 22 cm"
    return P


def _forearm():
    (ax, az), (bx, bz), (ux, uz) = p2.forearm_line()
    nx, nz = -uz, ux
    w = 8.2
    pts = [(ax + nx * w, az + nz * w), (bx + nx * w * 0.8, bz + nz * w * 0.8), (bx - nx * w * 0.8, bz - nz * w * 0.8), (ax - nx * w, az - nz * w)]
    return p2.on_arm(pts, 2.4, 1.0)


def _bolts():
    import math
    pl = p2.cover_face()
    return [kit.prism(kit.hexagon(3.0, 24.0 * math.cos(math.radians(36 + 72 * i)), 24.0 * math.sin(math.radians(36 + 72 * i))), pl, 1.4, ch_top=0.4)
            for i in range(5)]


def _chevrons():
    from dims import X_H
    x = X_H + 0.2 + S["hip_mm"]
    pl = cq.Plane(origin=(x, 0, 57.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    base_ = kit.prism(kit.chamfered_rect(46.0, 4.6, 2.0), pl, 1.2)
    top = cq.Plane(origin=(x + 1.19, 0, 57.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    stripes = kit.compound([kit.prism([(y - 2.6, -4.6), (y + 1.4, -4.6), (y + 5.4, 4.6), (y + 1.4, 4.6)], top, 0.61) for y in range(-44, 44, 8)])
    stripes = stripes.intersect(kit.prism(kit.chamfered_rect(45.0, 3.8, 1.4), pl, 3.0))
    return base.spec(base_.fuse(stripes).clean(), "black", how="face up; pause at 1.2 mm, yellow for the stripes",
                     spool="black PLA+, yellow from 1.2 mm", show=[("", base_, "black"), ("_stripes", stripes, "yellow")])


def _backpack():
    x0, x1, z0, z1, hy = S["pack_x0_mm"], p2.PACK_X1, S["pack_z0_mm"], S["pack_z1_mm"], S["pack_y_mm"] / 2
    pl = [PT((1, 0, 0), (x1, 0, 0)), PT((-1, 0, 0), (x0, 0, 0)), PT((0, 0, -1), (0, 0, z0)), PT((0, 0, 1), (0, 0, z1)),
          PT((0, 1, 0), (0, hy, 0)), PT((0, -1, 0), (0, -hy, 0)), PT((-1, 0, -1), (x0, 0, z0 + 7)), PT((-1, 0, 1), (x0, 0, z1 - 12))]
    pl += [PT((-1, sy, 0), (x0, sy * (hy - 9), 0)) for sy in (1, -1)]
    return p2.backpack(pl)


HANDLE_X, HANDLE_TOP = -34.0, 195.0


def _handle():
    """Black PETG carry handle: two posts on the neck foot's back bar (the frame's back bumper inserts,
    through the crown) and a bar behind the head, clear of the neck's cone. One M3 x 40 down each post
    into the bumper insert [measure], in place of the foot's M3 x 8."""
    x, zb = -BUMPER_SCREW_X, Z_TOP_TOP + S["foot_mm"]
    posts = [kit.cyl((x, sy * HANDLE_Y, zb), (0, 0, 1), 8.0, HANDLE_TOP - 4 - zb) for sy in (1, -1)]
    bar = kit.yz_prism(kit.chamfered_rect(HANDLE_Y + 4.0, 3.5, 1.8, 0.0, HANDLE_TOP - 3.5), HANDLE_X - 3.0, HANDLE_X + 3.0, ch=0.8)
    h = kit.union(*posts, bar)
    holes = []
    for sy in (1, -1):
        holes += [kit.cyl((x, sy * HANDLE_Y, zb - 1), (0, 0, 1), 3.4, HANDLE_TOP - zb + 4),
                  kit.cyl((x, sy * HANDLE_Y, HANDLE_TOP - 6), (0, 0, 1), 6.5, 10)]
    return p2.cut_each(h, holes)


def hardware():
    import bought
    _, scr = guard()
    _, _, escr = p2.elbow_joint(26.0, 3.2, 0.8, 7.5, 6)
    corners = [base.m2_screw(f"m2_shield_{i}", (SX, y, z), (1, 0, 0), 8) for i, (y, z) in
               enumerate(((56.0, 160.0), (-56.0, 160.0), (46.0, 124.0), (-46.0, 124.0)), 1)]
    skirt = [base.m2_screw(f"m2_skirt_{i}", (x, 80.4, z), (0, 1, 0), 6) for i, (x, z) in enumerate(((-29.0, 125.0), (29.0, 125.0)), 1)]
    handle = [bought.screw(f"scr40_handle_{i}", (-BUMPER_SCREW_X, sy * HANDLE_Y, HANDLE_TOP - 6), (0, 0, 1), 40) for i, sy in enumerate((1, -1), 1)]
    items, pics = p2.hardware(HEAD_SCREWS, scr + escr + skirt, corners + handle)
    items = [it for it in items if it[0] not in ("scr8_foot_3", "scr8_foot_4")]      # the handle's M3 x 40 replace them
    return items, pics


def mark_check():
    return base.mark_problems({"name": (60.0, (166 - 114) / 2), "model": (60.0, 24.0)})


def scene():
    return p2.eye_scene(10.0, 6.0)
