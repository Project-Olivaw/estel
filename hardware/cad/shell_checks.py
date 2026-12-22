"""Checks only the shell needs: where a fall stops, whether the robot stays parked, the arm root under a
forward fall, and the paths that must stay open (USB plug, the pack's way out, the wheels)."""
import math

from dims import BAT, ELEC, R_WHEEL, WHEEL, Y_WHEEL, Z_BOARD_TOP, Z_TRAY_TOP, box, cyl, mirror_y
from shell_dims import ELBOW, HAND, S, SHOULDER

G = 9.80665
E_PETG_MPA, E_PLA_MPA = 2000.0, 3000.0          # [measure] typical elastic moduli of printed PETG and PLA+
STRENGTH_PETG_MPA, STRENGTH_PLA_MPA = 35.0, 40.0  # [measure] assumed bending strength of a print, in the layer plane
E_TPU_MPA, PAD_CONTACT_MM = 26.0, 6.0            # [measure] TPU 95A modulus (typical); length of the pad's footprint
MU = 0.6                                         # [measure] friction of the TPU pad on a floor


def usb_plug():
    """A straight micro-USB plug and cable out of the ESP32's socket to the left: an 11.5 x 7.5 mm
    overmould [measure] centred on the socket, from the board edge to 140 mm out."""
    e = ELEC
    xc = e["esp32_x0_mm"] + e["esp32_x_mm"] / 2
    zc = Z_BOARD_TOP + e["header_height_mm"] + e["proto_thickness_mm"] + 1.3
    return box(xc - 5.75, xc + 5.75, e["esp32_y1_mm"] + 0.5, 140.0, zc - 3.75, zc + 3.75)


def usb_blockers(solids):
    plug = usb_plug()
    return [f"{n} blocks the USB plug's straight path out of the left side ({v:.1f} mm3)"
            for n, s in solids for v in [_common(s, plug)] if v > 0.5]


def _common(a, b):
    A, B = a.BoundingBox(), b.BoundingBox()
    if A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin:
        return 0.0
    return a.intersect(b).Volume()


def pack_blockers(solids):
    """The pack slides out of its straps to the front; only the battery door may be in the way."""
    half = BAT["length_mm"] / 2 + 0.5
    path = box(0, 160, -half, half, Z_TRAY_TOP + 0.5, Z_TRAY_TOP + BAT["height_mm"] + 0.5)
    return [f"{n} blocks the pack's way out to the front" for n, s in solids
            if n != "sh_battery_door" and _common(s, path) > 0.5]


FINGER_MM, FINGER_W_MM = 12.0, 14.0             # design rule: a fingertip's thickness and width over the rocker
ROCKER_MM = 5.0                                  # the library switch's rocker above the panel (olivaw_parts)


def switch_reach(solids):
    """The kill switch must be reachable. The rocker (15 mm along x, rocking along y) sits under the chin,
    just ahead of the neck's cone: a finger presses its front part. Free height over the rocker's front
    10.5 mm (to the first part above it) at least FINGER_MM, and a corridor FINGER_W_MM wide (over that
    part and 3.5 mm beyond the rocker's front edge) at that height, clear from the rocker to outside the
    robot, from the front, the left or the right. Returns (free height mm, {direction: clear}, problems)."""
    from shell_dims import PED_TOP
    from shell_head import switch_xy
    sx, sy = switch_xy()
    top = PED_TOP + ROCKER_MM
    column = box(sx - 3.0, sx + 7.5, sy - 10.5, sy + 10.5, top + 0.05, top + 80.0)
    free = 80.0
    for _, s in solids:
        if _common(s, column) > 0.01:
            free = min(free, s.intersect(column).BoundingBox().zmin - top)
    z0, z1, hw, xa = top + 0.3, top + FINGER_MM, FINGER_W_MM / 2, sx - 3.0
    ways = {"front": box(xa, 160.0, sy - hw, sy + hw, z0, z1), "left": box(xa, xa + FINGER_W_MM, sy, 160.0, z0, z1),
            "right": box(xa, xa + FINGER_W_MM, -160.0, sy, z0, z1)}
    clear = {k: all(_common(s, b) <= 0.01 for _, s in solids) for k, b in ways.items()}
    problems = []
    if free < FINGER_MM:
        problems.append(f"the kill switch has {free:.1f} mm over its rocker, under the {FINGER_MM} mm a fingertip needs")
    if not any(clear.values()):
        problems.append("no finger-wide way to the kill switch from the front or the sides")
    return round(free, 1), clear, problems


def wheel_blockers(solids, clear=3.0):
    r = R_WHEEL + clear
    left = cyl((0, Y_WHEEL - clear, R_WHEEL), (0, 1, 0), 2 * r, WHEEL["width_mm"] + 2 * clear)
    env = [left, mirror_y(left)]
    return [f"{n} enters the wheels' swept volume plus {clear:.0f} mm" for n, s in solids
            if sum(_common(s, e) for e in env) > 0.5]


def points_xz(shape, tol=0.5):
    """Side-view points of a solid's surface (its tessellation), for the floor-contact search."""
    verts, _ = shape.tessellate(tol, 0.3)
    return [(v.x, v.z) for v in verts]


def contact_angle(points, sign):
    """Smallest tilt (degrees; sign +1 forward, -1 backward) at which any point reaches the floor, the
    wheels on the floor and the body turning about the axle. A point (x, z) is at height
    R + (z' cos t - x sin t) = R + r cos(t + phi), with z' = z - R, r = hypot(x, z'), phi = atan2(x, z'):
    it touches the floor first at t + phi = acos(-R / r)."""
    best = 180.0
    for x, z in points:
        x, zp = sign * x, z - R_WHEEL
        r = math.hypot(x, zp)
        if r <= R_WHEEL:
            continue
        u0, phi = math.acos(-R_WHEEL / r), math.atan2(x, zp)
        t = u0 - phi
        if t < 0:
            t = 0.0 if phi <= 2 * math.pi - u0 else t + 2 * math.pi
        best = min(best, math.degrees(t))
    return round(best, 1)


def lowest(points, deg):
    t = math.radians(deg)
    return min(points, key=lambda p: -p[0] * math.sin(t) + (p[1] - R_WHEEL) * math.cos(t))


def clearance(points, deg):
    t = math.radians(deg)
    return round(min(R_WHEEL + (-x * math.sin(t) + (z - R_WHEEL) * math.cos(t)) for x, z in points), 1)


def parks(points, mp, deg):
    """Lying on its stand at `deg` with the motors off, the wheels roll freely: the stand must be further
    from the axle (horizontally) than the body's centre of mass by the ratio below, or the robot rolls
    over the stand. Same test as stage A (docs/design/work/make_concept.py)."""
    t = math.radians(deg)
    lx, lz = lowest(points, deg)
    d_p = lx * math.cos(t) + (lz - R_WHEEL) * math.sin(t)
    d_b = mp["com_forward_m"] * 1000 * math.cos(t) + mp["com_height_m"] * 1000 * math.sin(t)
    limit = (mp["body_mass_kg"] + mp["wheels_mass_kg"]) / mp["body_mass_kg"]
    ratio = d_b / d_p
    return dict(ratio=round(ratio, 2), limit=round(limit, 2), stays=bool(0 < ratio < limit))


def fall_energy_j(mp, deg):
    return mp["body_mass_kg"] * G * mp["com_height_m"] * (1 - math.cos(math.radians(deg)))


def _arm_line(step=1.0):
    """Points (x, z, section width) along the arm's centre line, from the hub's edge to the hand."""
    from shell_limbs import RIM, WEB  # noqa: F401  (the channel's sizes, for the caller)
    wr, wh = S["arm_w_root_mm"], S["arm_w_hand_mm"]
    wel = (wr + wh) / 2
    out = []
    for (ax, az), (bx, bz), wa, wb, skip in ((SHOULDER, ELBOW, wr, wel, S["hub_d_mm"] / 2), (ELBOW, HAND, wel, wh, 0.0)):
        d = math.hypot(bx - ax, bz - az)
        n = int((d - skip) / step)
        for i in range(n + 1):
            f = (skip + i * step) / d
            out.append((ax + (bx - ax) * f, az + (bz - az) * f, wa + (wb - wa) * f))
    return out


def _arm_load(nx, nz, e_mod):
    """Compliance of one arm along a force (nx, nz) at the pad, and its stress per newton: the root and the worst point."""
    from shell_limbs import RIM, WEB
    r_pad = S["hand_d_mm"] / 2 + S["pad_mm"]
    t_floor = math.atan2(-NORMAL[0], NORMAL[1])
    cx, cz = HAND[0] + math.sin(t_floor) * r_pad, HAND[1] - math.cos(t_floor) * r_pad   # contact point
    b = S["arm_mm"]
    comp, worst, root = 0.0, (0.0, None, 0.0), None
    for x, z, w in _arm_line():
        d = abs((x - cx) * nz - (z - cz) * nx)
        i_full = b * w ** 3 / 12
        comp += d * d / (e_mod * i_full)                  # mm/N per mm of arm (step 1 mm)
        i_ch = i_full - (b - WEB) * max(w - 2 * RIM, 0) ** 3 / 12
        k = d / (i_ch / (w / 2))                          # stress per newton
        root = root or (d, k)
        if k > worst[0]:
            worst = (k, (round(x, 1), round(z, 1)), d)
    return comp, root, worst


NORMAL = [0.0, 1.0]   # the floor's normal in the body frame; arm_root sets it for the rest angle


def arm_root(mp, deg, material="PETG"):
    """Simple beam estimate of the arm under a forward fall on to both hands.

    The fall's energy (body only, from upright to the rest angle) goes into the two arms, each a curved
    cantilever from the hub loaded at the pad by the floor's push F. The bending moment at a point of the
    arm is F d, d its distance from the force's line; the compliance along the force is the integral of
    d^2 / (E I) along the arm (full section: stiffer, so a higher force). The TPU pad is a spring in
    series (E A / t over an assumed footprint); with it rigid too the force is an upper bound, also
    returned. The frame is taken as rigid. Peak force from E_fall = F_both^2 C_both / 2. Stress from the
    channel's section (rims RIM, web WEB): conservative. The push is normal to the floor; floor friction
    (MU, `[measure]`) can turn it by up to atan(MU) either way, and the worse of the two is returned too."""
    e_mod, strength = (E_PETG_MPA, STRENGTH_PETG_MPA) if material == "PETG" else (E_PLA_MPA, STRENGTH_PLA_MPA)
    t = math.radians(deg)
    NORMAL[:] = [-math.sin(t), math.cos(t)]
    e_j = fall_energy_j(mp, deg)
    pad_width = S["arm_mm"] - 2.4
    comp_pad = S["pad_mm"] / (E_TPU_MPA * pad_width * PAD_CONTACT_MM)   # the pad as a spring, in series with the arm

    def case(turn):
        nx = NORMAL[0] * math.cos(turn) - NORMAL[1] * math.sin(turn)
        nz = NORMAL[0] * math.sin(turn) + NORMAL[1] * math.cos(turn)
        comp, root, worst = _arm_load(nx, nz, e_mod)
        f = math.sqrt(2 * e_j * 1000 / ((comp + comp_pad) / 2)) / 2    # two arms in parallel: compliance halves
        f_rigid = math.sqrt(2 * e_j * 1000 / (comp / 2)) / 2
        return f, f_rigid, comp, root, worst

    f, f_rigid, comp, root, worst = case(0.0)
    fr = max((case(a) for a in (math.atan(MU), -math.atan(MU))), key=lambda c: c[0] * c[4][0])
    m_root = f * root[0]
    bearing = 3 * m_root / ((S["key_depth_mm"] - 0.4) * S["key_z_mm"] ** 2)   # tenon: p = 3 M / (d L^2)
    sigma = f * worst[0]
    sigma_fr = fr[0] * fr[4][0]
    return dict(material=material, fall_energy_j=round(e_j, 3), force_per_hand_n=round(f, 0),
                rigid_force_n=round(f_rigid, 0), rigid_stress_mpa=round(f_rigid * worst[0], 1),
                deflection_mm=round(f * comp, 2), root_lever_mm=round(root[0], 1), root_moment_nm=round(m_root / 1000, 2),
                root_stress_mpa=round(f * root[1], 1), worst_at=worst[1], worst_lever_mm=round(worst[2], 1),
                worst_stress_mpa=round(sigma, 1), strength_mpa=strength, safety=round(strength / sigma, 1),
                tenon_bearing_mpa=round(bearing, 1), friction_force_n=round(fr[0], 0),
                friction_lever_mm=round(fr[4][2], 1), friction_stress_mpa=round(sigma_fr, 1),
                friction_safety=round(strength / sigma_fr, 1))


def static_lean_deg(mp):
    return round(math.degrees(mp["static_lean_rad"]), 2)


