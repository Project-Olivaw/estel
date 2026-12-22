"""The arm's armour (left arm; the right is its mirror image): the orange octagonal pauldron over the
shoulder hub, six M2 into the hub's wall; the black elbow joint disc with its ice-blue cap; the black
ribbed forearm plate. They sit on the stage B arm's outer face and change nothing of the arm itself, so
the fall and the beam estimate of the arm hold as they are. Robot frame, mm."""
import math

import cadquery as cq

import shell_kit as kit
import shell_trim as trim
from shell_dims import ARM_Y1, ELBOW, HAND, SHOULDER

PAULDRON_T = 2.0            # stage C: 2.6, solid; now a 0.8 mm face with a pocket behind it
SCREW_R = 14.8              # the pauldron's screw circle round the hub, inside its 32 mm wall


def arm_plane(off=0.0):
    """The arm's outer face (y = ARM_Y1 + off), local (x, z) = robot (x, -z)."""
    return cq.Plane(origin=(0, ARM_Y1 + off, 0), xDir=(1, 0, 0), normal=(0, 1, 0))


def on_arm(pts_xz, t, ch=0.0, off=0.0):
    """A plate on the arm's outer face from a polygon in robot (x, z)."""
    return kit.prism([(x, -z) for x, z in pts_xz], arm_plane(off), t, ch_top=ch)


def pauldron_outline():
    sx, sz = SHOULDER
    return [(sx + 20, sz - 13), (sx + 20, sz + 18), (sx + 7, sz + 32), (sx - 7, sz + 32), (sx - 20, sz + 18),
            (sx - 20, sz - 13), (sx - 12, sz - 21), (sx + 12, sz - 21)]


def pauldron():
    """Orange PLA+ octagon over the shoulder hub (it hides the hub's cap recess and the two arm screws),
    held by six M2 in the hub's wall. A pocket on its back takes out what does not carry anything: a
    1.6 mm rim, a 0.8 mm face and the ring under the screws stay. Returns (pauldron, screws)."""
    t = PAULDRON_T
    g = on_arm(pauldron_outline(), t, 1.2)
    sx, sz = SHOULDER
    scr = trim.circle_screws("m2_guard", (sx, ARM_Y1 + t, sz), (0, 1, 0), SCREW_R, 6, 30.0)
    inner = kit.offset_poly(pauldron_outline(), -1.6)
    pocket = kit.prism([(x, -z) for x, z in inner], arm_plane(-0.01), t - 0.8)
    pocket = pocket.cut(kit.cyl((sx, ARM_Y1 - 1, sz), (0, 1, 0), 2 * SCREW_R + 5.0, t + 2)
                        .cut(kit.cyl((sx, ARM_Y1 - 1, sz), (0, 1, 0), 2 * SCREW_R - 5.0, t + 2)))
    holes = [kit.cyl((s[1].Center().x, ARM_Y1 - 0.5, s[1].Center().z), (0, 1, 0), 2.3, t + 1) for s in scr]
    return g.cut(pocket).cut(kit.compound(holes)), scr


def elbow_joint(d=26.0, t=2.4, ch=0.8, screw_r=7.5, n=4):
    """An exposed joint disc on the elbow (black), its screw circle, and the ice-blue hub cap.
    Returns (disc, cap, screws)."""
    ex, ez = ELBOW
    disc = kit.disc(cq.Plane(origin=(ex, ARM_Y1, ez), xDir=(1, 0, 0), normal=(0, 1, 0)), d, t, ch=ch)
    scr = trim.circle_screws("m2_elbow", (ex, ARM_Y1 + t, ez), (0, 1, 0), screw_r, n, 0)
    cap = kit.disc(cq.Plane(origin=(ex, ARM_Y1 + t, ez), xDir=(1, 0, 0), normal=(0, 1, 0)), d * 0.38, 1.6, ch=0.6)
    holes = [kit.cyl((s[1].Center().x, ARM_Y1 - 0.5, s[1].Center().z), (0, 1, 0), 2.3, t + 1) for s in scr]
    return disc.cut(kit.compound(holes)), cap, scr


def forearm_line(f0=0.30, f1=0.74):
    """Two points along the forearm (elbow to hand) at fractions f0 and f1, and the unit direction."""
    (ax, az), (bx, bz) = ELBOW, HAND
    d = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / d, (bz - az) / d
    return (ax + ux * d * f0, az + uz * d * f0), (ax + ux * d * f1, az + uz * d * f1), (ux, uz)


def forearm(width=15.0, n=6, rib_w=2.2, t=1.2, base_t=1.2):
    """Black ribbed armour on the forearm's outer face: a base strip and n raised ribs across it. Glued."""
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
