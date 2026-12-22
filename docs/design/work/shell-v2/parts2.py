"""Builders the three concepts share, each driven by the concept's numbers: the faceted head with its
black face and OLED mounts, the voice box, the backpack, the battery door, the fenders, the wheel cover,
and the arm's add-ons (shoulder guard, elbow joint, forearm armour). Robot frame, mm."""
import math

import cadquery as cq

import base
import kit
from dims import FAST, WHEEL, R_WHEEL, X_H, FRAME
from frame import door_boss_y, door_boss_z
from shell_dims import (ARM_Y1, CHIN_Z0, ELBOW, FACE_X0, GAP, HAND, HX1, HZ0, LW, NECK_X, PACK_X1, S, SHOULDER, Y_BOSS,
                        insert_hole)
import shell_body as body
import shell_head as hd
import shell_limbs as limbs

Z = (0, 0, 1)
BOSS_H = FAST["m3_insert_depth_mm"] + 0.6


# ---------------------------------------------------------------- head
def head_set(planes, wall, face_cut, screws, bottom_index=0):
    """The head as three parts from one faceted hull: the white shell, the black face (the part of the
    skin inside `face_cut`, plus the chin under the head, one print) and the head's corner bosses.
    planes[bottom_index] is the bottom (z = HZ0). screws: (x, y) of the four M3 from under the chin.
    Returns (head, face). The face carries the OLED standoffs and windows; the shell its bosses."""
    shell = kit.hull_shell(planes, wall, open_planes=(bottom_index,))
    head = shell.cut(_grown_box(face_cut, GAP)) if face_cut is not None else shell
    bosses = [kit.cyl((x, y, HZ0), Z, FAST["m3_insert_boss_mm"], BOSS_H) for x, y in screws]
    hull = kit.hull(planes)
    head = kit.union(head, *[b.intersect(hull) for b in bosses])
    head = head.cut(kit.compound([insert_hole((x, y, HZ0), Z) for x, y in screws]))
    chin_planes = [(n, d) if i != bottom_index else (n, -CHIN_Z0) for i, (n, d) in enumerate(planes)]
    chin = kit.hull(chin_planes).intersect(kit.box(-200, 200, -200, 200, CHIN_Z0, HZ0))
    face = kit.union(shell.intersect(face_cut), chin) if face_cut is not None else chin
    holes = [kit.cyl((NECK_X, 0, CHIN_Z0 - 1), Z, S["neck_bore_mm"], 4)]
    holes += [kit.cyl((x, y, CHIN_Z0 - 1), Z, FAST["m3_clear_mm"], 4) for x, y in hd.neck_screws() + list(screws)]
    face = face.cut(kit.compound(holes + chin_pockets(screws)))
    return head, face


def chin_pockets(screws):
    """Lightening pockets through the chin, clear of the neck's and the head's screws (as stage B)."""
    out = [kit.box(0.0, 15.0, -24.0, 24.0, CHIN_Z0 - 1, HZ0 + 0.01)]
    out += [kit.box(-27.0, -3.0, s * 14.0 if s > 0 else -23.0, 23.0 if s > 0 else -14.0, CHIN_Z0 - 1, HZ0 + 0.01) for s in (1, -1)]
    return [o for o in out if not any(o.BoundingBox().xmin - 5 < x < o.BoundingBox().xmax + 5 and
                                      o.BoundingBox().ymin - 5 < y < o.BoundingBox().ymax + 5 for x, y in screws)]


def _grown_box(solid, g):
    bb = solid.BoundingBox()
    return kit.box(bb.xmin - g, bb.xmax + g, bb.ymin - g, bb.ymax + g, bb.zmin - g, bb.zmax + g)


def eye_windows(face, eye_w=None, eye_h=None):
    """Cut the two OLED windows through the face plate (x = FACE_X0 .. HX1) and add the four standoffs
    behind each one (M2 pilots), as stage B does."""
    ew, eh, sd = eye_w or S["eye_w_mm"], eye_h or S["eye_h_mm"], S["oled_standoff_mm"]
    posts, holes = [], []
    for sy in (1, -1):
        y = sy * S["eye_y_mm"]
        holes.append(cq.Workplane(obj=kit.box(FACE_X0 - 1, HX1 + 8, y - ew / 2, y + ew / 2, S["eye_z_mm"] - eh / 2,
                                              S["eye_z_mm"] + eh / 2)).edges("|X").fillet(2.5).val())
        glass = kit.box(FACE_X0 - sd - 1, FACE_X0 + 0.02, y - 13.6, y + 13.6, hd.oled_centre(sy)[1] - 11.0, hd.oled_centre(sy)[1] + 9.0)
        for py, pz in hd.oled_holes(sy):
            posts.append(kit.cyl((FACE_X0 + 0.01, py, pz), (-1, 0, 0), 4.5, sd + 0.01).cut(glass))
            holes.append(kit.cyl((FACE_X0 - sd - 0.01, py, pz), (1, 0, 0), FAST["m2_pilot_mm"], sd + S["face_mm"] - 0.6))
    return kit.union(face, *posts).cut(kit.compound(holes))


def lens_bezels(od, id_, t, ch, x_face=None):
    """Ice-blue lens rings round the eye windows, glued on the face (left one; mirror for the right)."""
    x = x_face if x_face is not None else HX1
    pl = cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
    return kit.ring(pl, od, id_, t, S["eye_y_mm"], S["eye_z_mm"], ch)


def voice_box(x0, x1, y0, y1, z0, z1, wall=1.2):
    """Optional, for olivaw-voice (nothing depends on it): a sealed box (its inside is the 1020 speaker's
    back cavity) with, on its +y face, a 20.5 x 10.5 mm pocket for the speaker [measure], a 5.5 mm port
    and a 12.4 mm pocket for a passive buzzer [measure]. Black PLA+, two M2 to the head's bosses.
    Returns (box, back cavity in cm3)."""
    outer = kit.box(x0, x1, y0, y1, z0, z1)
    inner = kit.box(x0 + wall, x1 - wall, y0 + wall, y1 - wall, z0 + wall, z1 - wall)
    b = outer.cut(inner)
    xm, zt = (x0 + x1) / 2, z1 - 7.0
    holes = [kit.box(xm - 10.25, xm + 10.25, y1 - wall - 1, y1 + 1, zt - 5.25, zt + 5.25),
             kit.cyl((x1 - 7.0, y1 - wall - 1, z0 + 7.0), (0, 1, 0), 5.5, wall + 2),
             kit.cyl((x0 + 8.0, y1 - wall - 1, z0 + 8.0), (0, 1, 0), 12.4, wall + 2)]
    cav = inner.Volume() / 1000
    return b.cut(kit.compound(holes)), round(cav, 1)


# ---------------------------------------------------------------- body
def backpack(planes, inlays=()):
    """White PETG backward stand on the tray's back bosses, as stage B's but faceted: a hull (planes)
    hollowed to the load wall, open towards the robot (plane 0 must be x = PACK_X1), the two screw tubes
    and the skid's three peg holes on the lower back chamfer (which must be stage B's: 45 degrees,
    CH from pack_x0/pack_z0)."""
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
    return pack.cut(kit.compound(holes + list(inlays)))


def battery_door(extra_holes=(), keep_slots=True):
    """Stage B's battery door (black PLA+, hooks under the deck, two M3 into the tray's front bosses),
    with the concept's own vents cut in; keep_slots=False fills stage B's six slots first."""
    door = body.battery_door()
    if not keep_slots:
        hy = S["hip_y_mm"] / 2
        x0 = X_H + 0.2
        door = door.fuse(kit.box(x0, x0 + S["hip_mm"], -44.5, 44.5, 74.0, 100.0)).clean()
        door = door.cut(kit.compound([kit.cyl((x0 - 0.01, y, door_boss_z()), (1, 0, 0), FAST["m3_clear_mm"], 3)
                                      for y in (door_boss_y(), -door_boss_y())]))
        del hy
    return door.cut(kit.compound(list(extra_holes))) if extra_holes else door


def fender(profile_xz, y0, y1, tabs, ch=0.0, holes=()):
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
    return kit.union(arch_, *tab_solids).cut(kit.compound(pil + list(holes)))


def fender_screws(tabs, y0):
    return [base.m2_screw(f"m2_fender_{i + 1}", ((bx0 + bx1) / 2, y0 - 1.2, bz1 - 4.5), (0, -1, 0), 6)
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


def wheel_cover(windows=(), raised=()):
    """Stage B's wheel cover (three countersunk M2 into the hub) in the wheel's own frame, with the
    concept's windows cut through the disc and raised details added on its outer face."""
    c = limbs.wheel_cover_local()
    if windows:
        c = c.cut(kit.compound(list(windows)))
    if raised:
        c = kit.union(c, *raised)
    return c


def cover_face():
    """Plane of the cover's outer face in the wheel frame (axis +z)."""
    return cq.Plane(origin=(0, 0, WHEEL["width_mm"]), xDir=(1, 0, 0), normal=(0, 0, 1))


def sector_windows(n, r0, r1, open_deg, t, rot=0.0):
    """n annular-sector windows (r0..r1, open_deg wide each) through a disc t thick (wheel frame)."""
    out = []
    for i in range(n):
        a0 = math.radians(rot + 360 * i / n - open_deg / 2)
        a1 = math.radians(rot + 360 * i / n + open_deg / 2)
        pts = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
               (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
        pl = cq.Plane(origin=(0, 0, WHEEL["width_mm"] - t - 1), xDir=(1, 0, 0), normal=(0, 0, 1))
        out.append(kit.prism(pts, pl, t + 2))
    return out


# ---------------------------------------------------------------- arm add-ons (left arm; mirrored for the right)
def arm_plane(off=0.0):
    """The arm's outer face (y = ARM_Y1 + off), local (x, z) = robot (x, z)."""
    return cq.Plane(origin=(0, ARM_Y1 + off, 0), xDir=(1, 0, 0), normal=(0, 1, 0))  # local y = -z


def on_arm(pts_xz, t, ch=0.0, off=0.0):
    """A plate on the arm's outer face from a polygon in robot (x, z)."""
    return kit.prism([(x, -z) for x, z in pts_xz], arm_plane(off), t, ch_top=ch)


def shoulder_guard(pts_xz, t, ch, screw_r, n_screws, rot=30.0):
    """A plate over the shoulder hub (it hides stage B's cap recess and the two arm screws), held by
    n M2 in the hub's wall. Returns (guard, screws)."""
    g = on_arm(pts_xz, t, ch)
    sx, sz = SHOULDER
    scr = base.circle_screws("m2_guard", (sx, ARM_Y1 + t, sz), (0, 1, 0), screw_r, n_screws, rot)
    holes = [kit.cyl((s[1].Center().x, ARM_Y1 - 0.5, s[1].Center().z), (0, 1, 0), 2.3, t + 1) for s in scr]
    return g.cut(kit.compound(holes)), scr


def elbow_joint(d, t, ch, screw_r, n):
    """An exposed joint disc on the elbow (black), its screw circle, and the ice-blue hub cap."""
    ex, ez = ELBOW
    pl = arm_plane()
    disc = kit.disc(cq.Plane(origin=(ex, ARM_Y1, ez), xDir=(1, 0, 0), normal=(0, 1, 0)), d, t, ch=ch)
    del pl
    scr = base.circle_screws("m2_elbow", (ex, ARM_Y1 + t, ez), (0, 1, 0), screw_r, n, 0)
    cap = kit.disc(cq.Plane(origin=(ex, ARM_Y1 + t, ez), xDir=(1, 0, 0), normal=(0, 1, 0)), d * 0.38, 1.6, ch=0.6)
    holes = [kit.cyl((s[1].Center().x, ARM_Y1 - 0.5, s[1].Center().z), (0, 1, 0), 2.3, t + 1) for s in scr]
    return disc.cut(kit.compound(holes)), cap, scr


def forearm_line(f0=0.30, f1=0.74):
    """Two points along the forearm (elbow to hand) at fractions f0 and f1, and the unit direction."""
    (ax, az), (bx, bz) = ELBOW, HAND
    d = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / d, (bz - az) / d
    return (ax + ux * d * f0, az + uz * d * f0), (ax + ux * d * f1, az + uz * d * f1), (ux, uz)


def forearm_ribs(width, n, rib_w, t, base_t=1.2):
    """Ribbed armour on the forearm's outer face: a base strip and n raised ribs across it."""
    (ax, az), (bx, bz), (ux, uz) = forearm_line()
    nx, nz = -uz, ux
    hw = width / 2
    strip = [(ax + nx * hw, az + nz * hw), (bx + nx * hw * 0.85, bz + nz * hw * 0.85),
             (bx - nx * hw * 0.85, bz - nz * hw * 0.85), (ax - nx * hw, az - nz * hw)]
    parts = [on_arm(strip, base_t, 0.4)]
    L = math.hypot(bx - ax, bz - az)
    for i in range(n):
        f = (i + 0.5) / n
        cx, cz = ax + ux * L * f, az + uz * L * f
        w = hw * (1 - 0.15 * f) + 0.8
        r = [(cx + ux * rib_w / 2 + nx * w, cz + uz * rib_w / 2 + nz * w), (cx - ux * rib_w / 2 + nx * w, cz - uz * rib_w / 2 + nz * w),
             (cx - ux * rib_w / 2 - nx * w, cz - uz * rib_w / 2 - nz * w), (cx + ux * rib_w / 2 - nx * w, cz + uz * rib_w / 2 - nz * w)]
        parts.append(on_arm(r, t, 0.5, off=base_t - 0.01))
    return kit.union(*parts)


def antenna(base_pt, direction, length, socket_d=8.0, socket_h=4.0):
    """Black socket on the head and a flexible TPU whip with a ball tip: (socket, whip, tip)."""
    sock = kit.cyl(base_pt, (0, 0, 1), socket_d, socket_h)
    sock = cq.Workplane(obj=sock).faces(">Z").chamfer(1.2).val()
    top = (base_pt[0], base_pt[1], base_pt[2] + socket_h - 1.0)
    whip, tip = kit.whip(top, direction, length, 3.2, 1.6, 4.5)
    sock = sock.cut(kit.cyl(top, direction, 3.2, 10))
    return sock, whip.cut(kit.box(-500, 500, -500, 500, -500, base_pt[2] + 0.5)), tip


def sensor_pod(centre, axis, d, length, lens_d):
    """A side sensor pod (it holds nothing: a look, and a place for a future sensor): a black barrel
    with a 45-degree front chamfer and an ice-blue lens ring. (barrel, ring, glass)."""
    a = kit.V(*axis).normalized()
    pl = cq.Plane(origin=centre, xDir=(1, 0, 0) if abs(a.x) < 0.9 else (0, 1, 0), normal=tuple(a))
    barrel = kit.disc(pl, d, length, ch=1.5)
    front = cq.Plane(origin=tuple(kit.V(*centre) + a * length), xDir=pl.xDir, normal=tuple(a))
    ring = kit.ring(front, lens_d + 3.0, lens_d, 1.4, ch=0.5)
    glass = kit.disc(cq.Plane(origin=tuple(kit.V(*centre) + a * (length - 0.6)), xDir=pl.xDir, normal=tuple(a)), lens_d, 0.8)
    return barrel, ring, glass


__all__ = ["FRAME", "PACK_X1", "Y_BOSS", "FACE_X0"]


# ---------------------------------------------------------------- shared by the concept files
def hardware(head_screws, left_extra=(), centre_extra=()):
    """Stage B's shell hardware (shell.hardware(): screws, inserts, OLEDs, switch, face wires) with this
    head's screws, plus the concept's own M2: left_extra is mirrored for the right side."""
    import shell
    hd.head_screws = lambda: list(head_screws)
    items, pics = shell.hardware()
    for n, s, g, grp in left_extra:
        items += [(n + "_L", s, g, grp), (n + "_R", kit.mirror_y(s), g, grp)]
    items += list(centre_extra)
    return items, pics


def eye_scene(w=9.0, h=8.0):
    """Render-only: the eyes as the firmware might draw them (ice-blue pills on the OLEDs)."""
    out = []
    for sy in (1, -1):
        pl = cq.Plane(origin=(FACE_X0 + 0.02, sy * S["eye_y_mm"], S["eye_z_mm"]), xDir=(0, 1, 0), normal=(1, 0, 0))
        pill = cq.Workplane(pl).rect(w, h).extrude(0.1).edges("|X").fillet(min(w, h) / 2 - 0.1).val()
        out.append((f"eye_{'L' if sy > 0 else 'R'}", pill, "screen"))
    return out


def on_axle_left(local):
    import shell
    return shell.on_axle(local, "L")


def cut_each(solid, tools):
    """Cut tools one at a time (overlapping tools in one compound confuse OCC's boolean)."""
    for t in tools:
        if t is not None:
            solid = solid.cut(t)
    return solid.clean()
