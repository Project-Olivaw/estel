"""Builds one stage C concept on the real frame and checks it the way hardware/cad/shell_build.py checks
stage B: interference, the USB plug, the pack's way out, the wheels, the bed, the lettering, the mass
model, the torque budget and the falls on the parking stands. Writes, into a scratch folder:
mass.toml (for sim_check.py), report.json, and one STL per component in place (for Blender).

    python assemble.py <concept module: concept_a | concept_b | concept_c> <out dir>
"""
import importlib
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import base  # noqa: E402  (sets the paths)

EXTRA_ALLOWED = [
    (("m2_",), ("sh_",), "a self-tapping M2 in its pilot hole in a shell part"),
    (("sh_sleeve",), ("sh_", "top_plate"), "the split loom is soft: it is pushed through its grommet hole"),
    (("sh_antenna",), ("sh_head", "sh_antenna"), "the TPU whip is pressed into its socket, the tip glued on"),
]


def instances(P):
    import kit
    out = []
    for name, sp in P.items():
        inst = sp["inst"] or f"sh_{name}"
        if sp["mirror"]:
            out.append((name, inst + "_L", sp["solid"], False))
            out.append((name, inst + "_R", kit.mirror_y(sp["solid"]), True))
        else:
            out.append((name, inst, sp["solid"], False))
    return out


def grams(sp):
    return sp["flat"].Volume() / 1000 * base.DENS[sp["material"]] * sp["fill"]


def skeleton():
    import bought
    import build
    import library
    import shell
    parts = build.printed_parts()
    keep = lambda n: not n.startswith(shell.DROP)  # noqa: E731
    items, solids, lib = [], [], []
    for part, inst, solid in build.placed(parts):
        if keep(inst):
            items.append((inst, solid, parts[part][1].Volume() / 1000 * build.density(parts[part][2]),
                          "wheel" if part in ("wheel", "tyre") else "body"))
            solids.append((inst, solid))
    for inst, solid, g, group in bought.all_bought():
        if keep(inst):
            items.append((inst, solid, g, group))
            if not library.replaced(inst):
                solids.append((inst, solid))
    for inst, part, at, _ in library.placed():
        if keep(inst):
            lib.append((inst, part, at))
    return items, solids, lib, parts


def run(mod_name, out):
    t0 = time.time()
    out = pathlib.Path(out)
    (out / "mesh").mkdir(parents=True, exist_ok=True)
    concept = importlib.import_module(mod_name)          # applies its [shell] overrides
    import checks
    import shell
    import shell_build
    import shell_checks as sc
    checks.ALLOWED += EXTRA_ALLOWED
    P = concept.parts()
    items, solids, lib, frame_parts = skeleton()
    new, problems, rows = [], [], []
    optional_g = 0.0
    for name, inst, solid, _ in instances(P):
        sp = P[name]
        if sp.get("optional"):
            optional_g += grams(sp)            # the voice box: drawn and checked, not in the mass model
        else:
            items.append((inst, solid, grams(sp), sp["group"]))
        new.append((inst, solid))
    for name, sp in P.items():
        problems += checks.bed(name, sp["flat"])
        bb = sp["flat"].BoundingBox()
        if bb.zlen > 220:
            problems.append(f"{name} is too tall for the printer: {bb.zlen:.0f} mm")
        rows.append(dict(part=name, qty=sp["qty"], size=f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}",
                         grams=round(grams(sp), 1), spool=sp["spool"], how=sp["how"]))
    hw, pics = concept.hardware()
    for it in hw:
        items.append(it)
        if not it[0].startswith(("mass_", "ins_")):
            new.append((it[0], it[1]))
    lib += pics
    print(f"built in {time.time() - t0:.0f} s; checking", flush=True)
    n_pairs, hits = shell_build.interference_new(new + [(n, p.compound(at)) for n, p, at in pics], solids)
    problems += hits
    body_new = [(n, s) for n, s in new if n.startswith("sh_") and "wheel_cover" not in n]
    door_parts = [(n, s) for n, s in body_new if not n.startswith("sh_battery_door")]
    problems += sc.usb_blockers(body_new) + sc.pack_blockers(door_parts) + sc.wheel_blockers(body_new)
    problems += concept.mark_check()
    mp = checks.mass_properties(items)
    need, have = checks.torque_budget(mp)
    fall = shell_build.falls(solids, new, mp)
    problems += fall.pop("problems")
    write_mass(out / "mass.toml", mp)
    shell_g = sum(r["grams"] * r["qty"] for r in rows)
    hw_g = sum(g for n, _, g, _ in hw)
    report = dict(concept=mod_name, title=concept.TITLE, mp=mp, need_nm=round(need, 4), have_nm=round(have, 4),
                  torque_pct=round(100 * need / have, 1), rows=rows, printed_g=round(shell_g, 1), hardware_g=round(hw_g, 1),
                  fall=fall, problems=problems, optional_g=round(optional_g, 1), n_pairs=n_pairs, n_new=len(new),
                  spools=spools(rows))
    (out / "report.json").write_text(json.dumps(report, indent=1, default=str))
    print(f"checked in {time.time() - t0:.0f} s; exporting meshes", flush=True)
    export(out / "mesh", P, solids, frame_parts, lib, hw, concept)
    print(json.dumps({k: report[k] for k in ("mp", "torque_pct", "printed_g", "hardware_g", "problems")}, indent=1))
    print(f"rest angles {fall['rest_deg']}, next {fall['next_deg']}; done in {time.time() - t0:.0f} s")
    del shell


def spools(rows):
    out = {}
    for r in rows:
        out[r["spool"]] = round(out.get(r["spool"], 0.0) + r["grams"] * r["qty"], 1)
    return out


def write_mass(path, mp):
    lines = ["# Stage C concept mass model (docs/design/work/shell-v2/assemble.py). An ESTIMATE: nothing was weighed.",
             "", "[mass]"] + [f"{k} = {v}" for k, v in mp.items()]
    path.write_text("\n".join(lines) + "\n")


FRAME_COLORS = [("side_plate", "white"), ("battery_tray", "white"), ("deck", "white"), ("top_plate", "orange"),
                ("board_clamp", "orange"), ("tyre", "tpu"), ("wheel", "black"), ("ref_strap", "#3b4652"),
                ("pcb_proto", "#3c8d5a"), ("blk_cap", "#3b4652"), ("blk_", "#2b3340"), ("scr", "steel"), ("m2_", "steel"),
                ("ins_", "#c99d3a"), ("wsh", "steel")]


def export(mdir, P, solids, frame_parts, lib, hw, concept):
    """One STL per visible component, in place, and index.json: file -> colour (a key of base.COLORS or a hex)."""
    from olivaw_parts import FINISHES, finish_of
    import kit
    index = {}

    def put(name, shape, color, tol=0.04):
        f = f"{name}.stl"
        shape.exportStl(str(mdir / f), tol, 0.2)
        index[f] = color
    for name, inst, solid, mirrored in instances(P):
        sp = P[name]
        if sp["show"]:
            for suffix, s, col in sp["show"]:
                put(inst + suffix, kit.mirror_y(s) if mirrored else s, col)
        else:
            put(inst, solid, sp["color"])
    for n, s in solids:
        col = next((c for pre, c in FRAME_COLORS if n.startswith(pre)), "grey")
        put(n, s, col, 0.08)
    for n, part, at in lib:
        for leaf, s in part.subs:
            col = FINISHES.get(finish_of(leaf), ("#999999", "body"))[0]
            if leaf.startswith(("glass", "screen")) or "glass" in leaf:
                col = "screen"
            put(f"{n}__{leaf}".replace("/", "_"), s.moved(at), col, 0.08)
    for n, s, _, _ in hw:
        if n.startswith(("scr", "m2_")):
            put(n, s, "steel", 0.08)
    for n, s, col in concept.scene():
        put(n, s, col)
    (mdir / "index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
