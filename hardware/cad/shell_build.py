"""Builds the shell variant: exports its parts (step/shell, stl/shell, in print orientation), writes the
shell assembly STEP, checks it, and computes its mass model. build.py calls run() after the bare frame."""
import json
import math

import cadquery as cq

import checks
import shell
import shell_checks as sc
import shell_marks
from dims import HERE, P, PRINT, V
from shell_dims import S

DENSITY = {m: PRINT[f"density_{m.lower()}_g_cm3"] for m in ("PLA", "PETG", "TPU")}


def grams(spec, flat=True):
    return (spec["flat"] if flat else spec["solid"]).Volume() / 1000 * DENSITY[spec["material"]] * spec["fill"]


def export(P_):
    rows, by_spool, index = [], {}, []
    for d in ("step/shell", "stl/shell"):
        (HERE / d).mkdir(parents=True, exist_ok=True)
    problems = []
    printed = {n: sp for n, sp in P_.items() if not sp["bought"]}
    for d, ext in (("step/shell", ".step"), ("stl/shell", ".stl")):
        for f in (HERE / d).glob("*" + ext):
            if f.stem not in printed:
                f.unlink()                      # a part that no longer exists
    for name, sp in printed.items():
        flat = sp["flat"]
        problems += checks.bed(name, flat)
        bb = flat.BoundingBox()
        if bb.zlen > 220:
            problems.append(f"{name} is too tall for the printer: {bb.zlen:.0f} mm")
        flat = flat.translate(V(-bb.xmin - bb.xlen / 2, -bb.ymin - bb.ylen / 2, -bb.zmin))
        sp["solid"].exportStep(str(HERE / "step" / "shell" / f"{name}.step"))
        flat.exportStl(str(HERE / "stl" / "shell" / f"{name}.stl"), 0.02, 0.2)
        g = grams(sp)
        if not sp["optional"]:
            by_spool[sp["spool"]] = by_spool.get(sp["spool"], 0.0) + g * sp["qty"]
        opt = " (optional, not in the mass model)" if sp["optional"] else ""
        rows.append(f"| {name} | {sp['qty']} | {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} | {g:.1f} | {sp['spool']} | {sp['how']}{opt} |")
        index.append(dict(part=name, qty=sp["qty"], colour=sp["color"], spool=sp["spool"], material=sp["material"],
                          how=sp["how"], grams=round(g, 1), swap_mm=sp["swap"], optional=sp["optional"],
                          size_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)]))
    (HERE / "stl" / "shell" / "print.json").write_text(json.dumps(index, indent=1) + "\n")   # read by ../print/check.py
    return rows, by_spool, problems


def interference_new(new, old):
    """Every new solid against every old one and against the other new ones."""
    n_pairs, problems = 0, []
    every = old + new
    for i, (a, sa) in enumerate(new):
        A = sa.BoundingBox()
        for b, sb in every[: len(old)] + new[i + 1:]:
            B = sb.BoundingBox()
            if (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin
                    or A.zmax < B.zmin or B.zmax < A.zmin) or checks.allowed(a, b):
                continue
            n_pairs += 1
            v = sa.intersect(sb).Volume()
            if v > checks.TOL_MM3:
                problems.append(f"{a} and {b} intersect: {v:.1f} mm3")
    return n_pairs, problems


def run(bare_items, bare_solids, bare_lib):
    """bare_items: the bare mass model; bare_solids: (name, solid) for the interference check; bare_lib:
    (name, part, location) of the library parts. Returns a dict with the mass model and the report."""
    keep = lambda n: not n.startswith(shell.DROP)  # noqa: E731
    P_ = shell.parts()
    rows, by_spool, problems = export(P_)
    items = [it for it in bare_items if keep(it[0])]
    solids = [(n, s) for n, s in bare_solids if keep(n)]
    new, optional_g = [], 0.0
    for part, inst, solid, _ in shell.instances(P_):
        sp = P_[part]
        if sp["optional"]:
            optional_g += grams(sp)             # the voice box: drawn and checked, not in the mass model
        else:
            items.append((inst, solid, grams(sp), sp["group"]))
        new.append((inst, solid))
    hw, pics = shell.hardware()
    for it in hw:
        items.append(it)
        if not it[0].startswith(("mass_", "ins_")):
            new.append((it[0], it[1]))
    lib = [(n, p, at) for n, p, at in bare_lib if keep(n)] + pics
    new += [(n, p.compound(at)) for n, p, at in pics]
    n_pairs, hits = interference_new(new, solids)
    problems += hits
    body_new = [(n, s) for n, s in new if n.startswith("sh_") and "wheel_cover" not in n]
    door_parts = [(n, s) for n, s in body_new if not n.startswith(("sh_battery_door", "sh_belly", "sh_hazard"))]
    problems += sc.usb_blockers(body_new) + sc.pack_blockers(door_parts) + sc.wheel_blockers(body_new)
    problems += shell_marks.problems(FACES)
    switch = sc.switch_reach([(n, s) for n, s in solids + new if not n.startswith(("ref_switch", "mass_"))])
    problems += switch[2]
    mp = checks.mass_properties(items)
    need, have = checks.torque_budget(mp)
    if need > have:
        problems.append(f"torque with the shell: {need:.3f} N m needed per motor, {have:.3f} assumed available")
    fall = falls(solids, new, mp)
    problems += fall.pop("problems")
    asm = cq.Assembly(name=f"{P['robot']['slug']}_shell")
    libnames = {n for n, _, _ in lib}
    two = shell.two_tone(P_)
    for n, s in solids + new:
        if n in two:
            for suffix, piece, _ in two[n]:
                asm.add(piece, name=n + suffix)
        elif n not in libnames:
            asm.add(s, name=n)
    for n, p, at in lib:
        asm.add(p.assembly(n, at))
    asm.export(str(HERE / f"{P['robot']['slug']}-shell-assembly.step"))
    shell_g = sum(grams(sp) * sp["qty"] for sp in P_.values() if not sp["optional"] and not sp["bought"])
    n_printed = sum(sp["qty"] for sp in P_.values() if not sp["optional"] and not sp["bought"])
    return dict(mp=mp, need=need, have=have, rows=rows, by_spool=by_spool, problems=problems, n_pairs=n_pairs,
                n_new=len(new), fall=fall, printed_g=shell_g, n_printed=n_printed, hw=hw, optional_g=optional_g,
                switch=switch[:2], parts=P_)


# The plates' flat faces, half sizes round each plate's centre: the prow's front face (x = 46, y +-38,
# z 115 to 158 round z 139) and the back face between the lattice panes and the crown facet (x = -41).
FACES = {"name": (38.0, 19.0), "model": (74.0, 13.0)}


def falls(solids, new, mp):
    """Where a fall forward and backward stops, what touches, and the checks on the stands."""
    stand_f = [p for n, s in new if n.startswith("sh_hand_pad") for p in sc.points_xz(s)]
    stand_b = [p for n, s in new if n.startswith("sh_skid") for p in sc.points_xz(s)]
    arms = [p for n, s in new if n.startswith("sh_arm") for p in sc.points_xz(s)]
    pack = [p for n, s in new if n.startswith("sh_backpack") for p in sc.points_xz(s)]
    body = []
    for n, s in solids + new:
        if n.startswith(("wheel_", "tyre_", "scr10_wheel", "ins_wheel", "sh_wheel_cover", "m2_cover", "sh_hand_pad", "sh_skid",
                         "sh_arm", "sh_backpack")):
            continue
        body += sc.points_xz(s, 1.0)
    out = dict(problems=[])
    fwd, back = sc.contact_angle(stand_f, 1), sc.contact_angle(stand_b, -1)
    other_f, other_b = sc.contact_angle(body, 1), sc.contact_angle(body, -1)
    out["carrier_deg"] = [sc.contact_angle(arms, 1), sc.contact_angle(pack, -1)]
    cut = math.degrees(P["safety"]["tilt_cutoff_rad"])
    out.update(rest_deg=[fwd, back], next_deg=[other_f, other_b], cutoff_deg=round(cut, 1),
               clearance_15_mm=[sc.clearance(stand_f, 15), sc.clearance(stand_b, -15)],
               parks=[sc.parks(stand_f, mp, fwd), sc.parks(stand_b, mp, -back)],
               energy_j=[round(sc.fall_energy_j(mp, a), 3) for a in (fwd, back)],
               arm=sc.arm_root(mp, fwd, "PETG"), arm_pla=sc.arm_root(mp, fwd, "PLA"),
               get_up_nm=round(mp["body_mass_kg"] * sc.G * mp["com_height_m"] * math.sin(math.radians(min(fwd, back))), 3))
    if not (cut < fwd < min(other_f, out["carrier_deg"][0]) and cut < back < min(other_b, out["carrier_deg"][1])):
        out["problems"].append(f"the stands do not stop the fall first, after the cut-off: forward {fwd} (next {other_f}), "
                               f"backward {back} (next {other_b}), cut-off {cut:.0f} degrees")
    for p in out["parks"]:
        if not p["stays"]:
            out["problems"].append(f"the robot does not stay on its stand: ratio {p['ratio']} of {p['limit']}")
    return out


def budget():
    return S["fitted"]


def sh_loom(sh):
    return sum(grams(sp) for sp in sh["parts"].values() if sp["bought"])


def report_lines(sh, mp_bare, fitted):
    mp, f, a, ap = sh["mp"], sh["fall"], sh["fall"]["arm"], sh["fall"]["arm_pla"]
    hw_g = sum(g for n, _, g, _ in sh["hw"])
    sw_free, sw_ways = sh["switch"]
    r = ["", "## The shell (Lantern: concept A's body, concept C's head)", "",
         f"`[shell] fitted = {'true' if fitted else 'false'}` in `params.toml`: `mass.toml` describes "
         f"{'the frame with the shell on' if fitted else 'the bare frame'}. The shell's parts are in `step/shell/` and "
         "`stl/shell/`, the robot with the shell in `estel-shell-assembly.step`. Build bare first, bring it up and "
         "identify it; then fit the shell, set `fitted = true`, regenerate, and identify again "
         "(`docs/design/2026-12-redesign-d.md`). Every STL lies in its print orientation; `hardware/print/` "
         "has them ready to print by colour (`hardware/print/PRINT.md`).", "",
         "| Part | Qty | Size as printed (mm) | Mass each (g) | Spool | Orientation |", "| --- | --- | --- | --- | --- | --- |"]
    r += sh["rows"]
    r += ["", f"{sh['n_printed']} printed pieces, {sh['printed_g']:.0f} g. Filament: "
          + ", ".join(f"{g:.0f} g {s}" for s, g in sh["by_spool"].items())
          + f". The optional voice box (olivaw-voice) adds {sh['optional_g']:.0f} g printed, outside the mass model.", "",
          "| Quantity | Bare frame | With the shell |", "| --- | --- | --- |",
          f"| Body (everything that tilts) | {mp_bare['body_mass_kg'] * 1000:.0f} g | {mp['body_mass_kg'] * 1000:.0f} g |",
          f"| Wheels with what turns with them | {mp_bare['wheels_mass_kg'] * 1000:.0f} g | {mp['wheels_mass_kg'] * 1000:.0f} g |",
          f"| Centre of mass above the axle, l | {mp_bare['com_height_m'] * 1000:.1f} mm | {mp['com_height_m'] * 1000:.1f} mm |",
          f"| Static lean | {mp_bare['static_lean_rad'] * 57.2958:.2f} degrees | {mp['static_lean_rad'] * 57.2958:.2f} degrees |",
          f"| Body inertia about the axle, J | {mp_bare['body_inertia_axle_kgm2']:.3e} kg m2 | {mp['body_inertia_axle_kgm2']:.3e} kg m2 |",
          f"| Torque per motor at {P['control']['max_accel_m_s2']} m/s2 | | {sh['need']:.3f} of {sh['have']:.3f} N m ({100 * sh['need'] / sh['have']:.0f} %) |",
          f"| Shell hardware in the mass model (screws, inserts, OLEDs, switch, wires, split loom) | | {hw_g + sh_loom(sh):.0f} g |", "",
          f"Budget (`docs/design/2026-12-redesign.md`): body at most 1320 g, centre of mass at most 42 mm above the axle: "
          f"{'met' if mp['body_mass_kg'] <= 1.32 and mp['com_height_m'] <= 0.042 else 'NOT MET'}.", "",
          "### Falls and the parking stands", "",
          "| | Forward (hands) | Backward (backpack skid) |", "| --- | --- | --- |",
          f"| Rest angle (motors cut at {f['cutoff_deg']} degrees) | {f['rest_deg'][0]} degrees | {f['rest_deg'][1]} degrees |",
          f"| The stand's own part (arm, backpack) would touch at | {f['carrier_deg'][0]} degrees | {f['carrier_deg'][1]} degrees |",
          f"| Next other part that would touch | {f['next_deg'][0]} degrees | {f['next_deg'][1]} degrees |",
          f"| Stand above the floor at 15 degrees of tilt | {f['clearance_15_mm'][0]} mm | {f['clearance_15_mm'][1]} mm |",
          f"| Stays parked (ratio, under the limit) | {f['parks'][0]['ratio']} of {f['parks'][0]['limit']} | {f['parks'][1]['ratio']} of {f['parks'][1]['limit']} |",
          f"| Energy of the fall from upright | {f['energy_j'][0]} J | {f['energy_j'][1]} J |", "",
          f"Standing up again from the stand would need {f['get_up_nm']} N m of gravity moment: not designed.", "",
          "### The arm root under a forward fall (simple beam estimate)", "",
          "All the fall's energy goes into the two arms bending as curved cantilevers from the hub, loaded at the "
          "pad by the floor's push, with the TPU pad as a spring in series (26 MPa over a 6 mm footprint, "
          "`[measure]`); the frame is taken as rigid. `shell_checks.arm_root`.", "",
          "| | White PETG (chosen) | Orange PLA+ |", "| --- | --- | --- |",
          f"| Peak force per hand | {a['force_per_hand_n']:.0f} N | {ap['force_per_hand_n']:.0f} N |",
          f"| Upper bound, pad rigid too: force, highest stress | {a['rigid_force_n']:.0f} N, {a['rigid_stress_mpa']} MPa | "
          f"{ap['rigid_force_n']:.0f} N, {ap['rigid_stress_mpa']} MPa |",
          f"| Hand deflection along the force | {a['deflection_mm']} mm | {ap['deflection_mm']} mm |",
          f"| Root (hub edge): lever, moment, stress | {a['root_lever_mm']} mm, {a['root_moment_nm']} N m, {a['root_stress_mpa']} MPa | "
          f"{ap['root_lever_mm']} mm, {ap['root_moment_nm']} N m, {ap['root_stress_mpa']} MPa |",
          f"| Highest stress (at x, z = {a['worst_at']}, lever {a['worst_lever_mm']} mm) | {a['worst_stress_mpa']} MPa | {ap['worst_stress_mpa']} MPa |",
          f"| Assumed strength of a print, layer plane `[measure]` | {a['strength_mpa']} MPa | {ap['strength_mpa']} MPa |",
          f"| Safety factor | {a['safety']} | {ap['safety']} |",
          f"| Tenon bearing pressure in the shoulder boss | {a['tenon_bearing_mpa']} MPa | {ap['tenon_bearing_mpa']} MPa |",
          f"| Floor friction 0.6 `[measure]`, worse direction: force, lever, stress | {a['friction_force_n']:.0f} N, "
          f"{a['friction_lever_mm']} mm, {a['friction_stress_mpa']} MPa | {ap['friction_force_n']:.0f} N, "
          f"{ap['friction_lever_mm']} mm, {ap['friction_stress_mpa']} MPa |",
          f"| Safety factor with that friction | {a['friction_safety']} | {ap['friction_safety']} |", "",
          "### Shell checks", ""]
    if sh["problems"]:
        r += [f"- PROBLEM: {p}" for p in sh["problems"]]
    else:
        r += [f"- {sh['n_new']} more components; {sh['n_pairs']} close pairs with them intersected: none overlaps by more "
              f"than {checks.TOL_MM3} mm3, apart from the allowed overlaps above.",
              "- Every shell part fits the bed in its print orientation, at most 220 mm tall.",
              "- A straight micro-USB plug leaves the ESP32 through the side plate, the shoulder plate, the torso and past the arm.",
              "- The pack slides out to the front once the battery door is off; nothing else is in its way.",
              "- No body part comes within 3 mm of the wheels' swept volume.",
              f"- The kill switch: {sw_free} mm free over the rocker (a fingertip needs {sc.FINGER_MM:.0f}); a "
              f"{sc.FINGER_W_MM:.0f} mm finger reaches it from "
              + ", ".join(k for k, v in sw_ways.items() if v) + " (blocked: "
              + (", ".join(k for k, v in sw_ways.items() if not v) or "none") + ").",
              f"- Lettering: every stroke and full stop of the two plates and the two stencils is {shell_marks.MIN_FEATURE_MM} mm or more; "
              "the plates fit their flat faces.",
              "- The stands stop both falls after the motors are cut and before anything else touches; the robot stays on them."]
    return r
