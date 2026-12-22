"""The Lantern shell on the real frame as one STL per visible component, in place, with index.json
(file -> colour: a key of render_blender.COLORS or a hex), for the Blender pictures. Reads the
production CAD (hardware/cad); writes nothing in hardware/.

    python meshes.py <out dir>
"""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "hardware" / "cad"))

import bought  # noqa: E402
import build  # noqa: E402
import cadquery as cq  # noqa: E402
import library  # noqa: E402
import shell  # noqa: E402
import shell_kit as kit  # noqa: E402
from olivaw_parts import FINISHES, finish_of  # noqa: E402
from shell_dims import FACE_X0, S  # noqa: E402

FRAME_COLORS = [("side_plate", "white"), ("battery_tray", "white"), ("deck", "white"), ("top_plate", "orange"),
                ("board_clamp", "orange"), ("tyre", "tpu"), ("wheel", "black"), ("ref_strap", "#3b4652"),
                ("pcb_proto", "#3c8d5a"), ("blk_cap", "#3b4652"), ("blk_", "#2b3340"), ("scr", "steel"), ("m2_", "steel"),
                ("ins_", "#c99d3a"), ("wsh", "steel")]


def eyes():
    """Render only: the eyes as the firmware might draw them (ice-blue rounded bars on the OLEDs)."""
    out = []
    for sy in (1, -1):
        pl = cq.Plane(origin=(FACE_X0 + 0.02, sy * S["eye_y_mm"], S["eye_z_mm"]), xDir=(0, 1, 0), normal=(1, 0, 0))
        pill = cq.Workplane(pl).rect(12.0, 6.0).extrude(0.1).edges("|X").fillet(2.9).val()
        out.append((f"eye_{'L' if sy > 0 else 'R'}", pill, "screen"))
    return out


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    keep = lambda n: not n.startswith(shell.DROP)  # noqa: E731
    index = {}

    def put(name, shape, color, tol=0.04):
        f = f"{name}.stl"
        shape.exportStl(str(out / f), tol, 0.2)
        index[f] = color
    parts = build.printed_parts()
    for part, inst, solid in build.placed(parts):
        if keep(inst):
            put(inst, solid, next((c for pre, c in FRAME_COLORS if inst.startswith(pre)), "grey"), 0.08)
    for inst, solid, _, _ in bought.all_bought():
        if keep(inst) and not library.replaced(inst):
            put(inst, solid, next((c for pre, c in FRAME_COLORS if inst.startswith(pre)), "grey"), 0.08)
    P = shell.parts()
    two = shell.two_tone(P)
    for name, inst, solid, mirrored in shell.instances(P):
        if inst in two:
            for suffix, piece, col in two[inst]:
                put(inst + suffix, kit.mirror_y(piece) if mirrored else piece, col)
        else:
            put(inst, solid, P[name]["color"])
    hw, pics = shell.hardware()
    lib = [(n, p, at) for n, p, at, _ in library.placed() if keep(n)] + pics
    for n, part, at in lib:
        for leaf, s in part.subs:
            col = FINISHES.get(finish_of(leaf), ("#999999", "body"))[0]
            if "glass" in leaf or leaf.startswith("screen"):
                col = "screen"
            put(f"{n}__{leaf}".replace("/", "_"), s.moved(at), col, 0.08)
    for n, s, _, _ in hw:
        if n.startswith(("scr", "m2_")):
            put(n, s, "steel", 0.08)
    for n, s, col in eyes():
        put(n, s, col)
    (out / "index.json").write_text(json.dumps(index, indent=1))
    print(f"{len(index)} meshes in {out}")


if __name__ == "__main__":
    main(sys.argv[1])
