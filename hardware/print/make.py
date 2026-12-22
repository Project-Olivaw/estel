"""Lays every printed part of ESTEL on build plates, one folder per spool, from the STLs the CAD writes
(../cad/stl/*.stl for the frame, ../cad/stl/shell/*.stl for the shell, already in print orientation).

    python3 hardware/print/make.py        # run by hardware/cad/cad.sh after the CAD

Writes <spool>/plate-<n>.stl (the parts of one plate, placed, ready for the slicer) and PLATES.md (what
is on each plate, the grams, the colour swaps). Plain Python: no CadQuery. A part printed in two colours
by a layer swap gets plates of its own, because the pause stops the whole plate.
"""
import json
import pathlib
import shutil
import struct
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent / "cad"
PARAMS = tomllib.loads((HERE.parent / "params.toml").read_text())
BED = PARAMS["print"]["bed_mm"]
MARGIN, GAP = 5.0, 6.0

# The bare frame's spools (bom.md "To print"); the shell's come from stl/shell/print.json.
FRAME = {"side_plate": "white PETG", "battery_tray": "white PETG", "deck": "white PETG", "top_plate": "orange PLA+",
         "board_clamp": "orange PLA+", "bumper": "black TPU 95A", "wheel": "black PETG", "tyre": "black TPU 95A",
         "fit_hub": "black PETG"}
FOLDER = {"white PLA+": "white-pla", "white PETG": "white-petg", "orange PLA+": "orange-pla", "black PLA+": "black-pla",
          "black PETG": "black-petg", "ice blue PLA": "iceblue-pla", "red PETG": "red-petg", "black TPU 95A": "black-tpu",
          "black PLA+, orange from 1.2 mm": "swap-black-orange-1.2mm", "black PLA+, yellow from 1.2 mm": "swap-black-yellow-1.2mm",
          "white PLA+, black from 1.2 mm": "swap-white-black-1.2mm"}


def read_stl(path):
    """Triangles [(n, v1, v2, v3)] of a binary STL (Open CASCADE writes binary)."""
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    return [struct.unpack_from("<12f", data, 84 + 50 * i) for i in range(n)]


def write_stl(path, tris, name):
    head = name.encode()[:80].ljust(80, b" ")
    with open(path, "wb") as f:
        f.write(head + struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<12fH", *t, 0))


def bounds(tris):
    xs = [t[k] for t in tris for k in (3, 6, 9)]
    ys = [t[k] for t in tris for k in (4, 7, 10)]
    zs = [t[k] for t in tris for k in (5, 8, 11)]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def moved(tris, dx, dy, dz, turn=False):
    """The triangles shifted (and turned 90 degrees about z first, if turn)."""
    out = []
    for t in tris:
        p = list(t)
        if turn:
            for k in (0, 3, 6, 9):
                p[k], p[k + 1] = -p[k + 1], p[k]
        for k in (3, 6, 9):
            p[k] += dx
            p[k + 1] += dy
            p[k + 2] += dz
        out.append(tuple(p))
    return out


def pieces():
    """(spool, label, stl path, grams each, swap mm, how) for every copy to print."""
    out = []
    frame = {r["part"]: r for r in _frame_rows()}
    for name, spool in FRAME.items():
        r = frame[name]
        out += [(spool, f"{name}" + (f" {i + 1}" if r["qty"] > 1 else ""), CAD / "stl" / f"{name}.stl", r["grams"], None, r["how"])
                for i in range(r["qty"])]
    for r in json.loads((CAD / "stl" / "shell" / "print.json").read_text()):
        tag = " (optional)" if r["optional"] else ""
        out += [(r["spool"], f"{r['part']}" + (f" {'LR'[i]}" if r["qty"] == 2 else "") + tag, CAD / "stl" / "shell" / f"{r['part']}.stl",
                 r["grams"], r["swap_mm"], r["how"]) for i in range(r["qty"])]
    return out


def _frame_rows():
    """The bare frame's rows of CAD_REPORT.md: part, quantity, grams, orientation."""
    rows = []
    for line in (CAD / "CAD_REPORT.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 7 and cells[0] in FRAME:
            rows.append(dict(part=cells[0], qty=int(cells[1]), grams=float(cells[4]), how=cells[6]))
    return rows


def _g(g):
    return f"{g:.1f}" if g < 9.5 else f"{g:.0f}"


def pack(items):
    """Shelf packing on BED x BED: [(item, x, y, turn)] per plate. items: (key, w, d)."""
    use = BED - 2 * MARGIN
    plates, shelf_y, shelf_h, x, cur = [], 0.0, 0.0, 0.0, []
    turned = [(key, d, w, True) if w > use else (key, w, d, False) for key, w, d in items]
    for key, w, d, turn in sorted(turned, key=lambda i: (-i[2], -i[1])):
        if x + w > use:
            shelf_y, shelf_h, x = shelf_y + shelf_h + GAP, 0.0, 0.0
        if shelf_y + d > use:
            plates.append(cur)
            cur, shelf_y, shelf_h, x = [], 0.0, 0.0, 0.0
        cur.append((key, MARGIN + x, MARGIN + shelf_y, turn))
        x += w + GAP
        shelf_h = max(shelf_h, d)
    if cur:
        plates.append(cur)
    return plates


def main():
    for d in HERE.iterdir():
        if d.is_dir():
            shutil.rmtree(d)
    groups = {}
    for p in pieces():
        groups.setdefault(p[0], []).append(p)
    lines = ["# Print plates", "", "Generated by `make.py` from the CAD's STLs. Do not edit. Nothing here has been printed.",
             f"Bed {BED:.0f} x {BED:.0f} mm, {MARGIN:.0f} mm margin, {GAP:.0f} mm between parts. Grams are the CAD's "
             "estimates (`../cad/CAD_REPORT.md`).", ""]
    total = 0.0
    for spool in sorted(groups, key=lambda s: FOLDER[s]):
        mesh = {}
        items = []
        for i, (_, label, path, g, swap, how) in enumerate(groups[spool]):
            tris = mesh.setdefault(path, read_stl(path))
            x0, x1, y0, y1, _, _ = bounds(tris)
            items.append(((i, label, path, g, swap, how), x1 - x0, y1 - y0))
        folder = HERE / FOLDER[spool]
        folder.mkdir()
        grams = sum(it[0][3] for it in items)
        total += sum(it[0][3] for it in items if "optional" not in it[0][1])
        swap = groups[spool][0][4]
        lines += [f"## {spool}: `{FOLDER[spool]}/`, {_g(grams)} g", ""]
        if swap:
            lines += [f"Layer swap: pause at the first layer above {swap} mm (with 0.2 mm layers, after layer "
                      f"{round(swap / 0.2)}), change filament, resume.", ""]
        for n, plate in enumerate(pack(items), 1):
            tris = []
            for (_, _, path, *_), x, y, turn in plate:
                t = mesh[path]
                x0, x1, y0, y1, z0, _ = bounds(moved(t, 0, 0, 0, turn))
                tris += moved(t, x - x0, y - y0, -z0, turn)
            write_stl(folder / f"plate-{n}.stl", tris, f"ESTEL {spool} plate {n}")
            names = ", ".join(e[0][1] for e in plate)
            lines.append(f"- `plate-{n}.stl`: {names} ({_g(sum(e[0][3] for e in plate))} g)")
        lines.append("")
    lines += [f"All plates but the optional voice box: about {total:.0f} g of filament."]
    (HERE / "PLATES.md").write_text("\n".join(lines) + "\n")
    print(f"print plates: {sum(1 for _ in HERE.glob('*/plate-*.stl'))} in {len(groups)} folders")


if __name__ == "__main__":
    main()
