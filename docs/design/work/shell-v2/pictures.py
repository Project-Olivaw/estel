"""The stage C pictures: writes the Blender jobs (render_blender.py) and composes the sheets.

    python pictures.py jobs <out dir> <img dir>      # job_<a|b|c>.json, job_lineup.json in <out dir>
    python pictures.py sheets <out dir> <img dir>    # v2-<a|b|c>-sheet.png from the rendered panels

Pictures (docs/design/img): v2-<c>-hero.png (1600 x 1600), v2-<c>-sheet.png (six views and the numbers),
v2-lineup.png (the three side by side). Panels are kept in <out dir>/panels.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "manual" / "latex" / "fonts"
CONCEPTS = {"a": "LANTERN", "b": "SOLAR", "c": "FIELD"}
LINE = {"a": "Cyberpunk lantern: hexagonal prow, hex lattice panes, gem-cut visor head, one orange band over the top.",
        "b": "Solarpunk: greenhouse ribs, a sunrise of perforations, solar-panel crown, goggle eyes under a sun brim, a sprout.",
        "c": "Armoured field droid: black core, bolted white armour, stencils, hazard tape, carry handle, two cable loops."}
PANELS = [("front", 38, 13, "body", 0.0, "Three-quarter front"), ("side", 90, 4, "body", 0.0, "Side (left)"),
          ("back", 145, 14, "body", 0.0, "Three-quarter back"), ("head", 22, 9, "head", 0.0, "The face"),
          ("parked", 70, 6, "body", None, "Parked on the hands"), ("parked_back", 110, 6, "body", "back", "Parked on the skid")]


def jobs(out, img):
    out, img = pathlib.Path(out), pathlib.Path(img)
    (out / "panels").mkdir(parents=True, exist_ok=True)
    for c in CONCEPTS:
        rep = json.loads((out / c / "report.json").read_text())
        fwd, back = rep["fall"]["rest_deg"]
        mesh = str(out / c / "mesh")
        shots = [dict(out=str(img / f"v2-{c}-hero.png"), az=36, el=11, size=[1600, 1600], fill=0.86, lens=60)]
        upright = [dict(out=str(out / "panels" / f"{c}-{n}.png"), az=az, el=el, size=[900, 900], target=t,
                        fill=0.62 if t == "head" else 0.86, lens=70) for n, az, el, t, tilt, _ in PANELS if tilt == 0.0]
        (out / f"job_{c}.json").write_text(json.dumps(dict(robots=[dict(mesh=mesh)], shots=shots + upright, samples=128)))
        for n, az, el, t, tilt, _ in PANELS:
            if tilt is None or tilt == "back":
                deg = fwd if tilt is None else -back
                job = dict(robots=[dict(mesh=mesh, tilt=deg)], samples=96,
                           shots=[dict(out=str(out / "panels" / f"{c}-{n}.png"), az=az, el=el, size=[900, 900], fill=0.8, lens=70)])
                (out / f"job_{c}_{n}.json").write_text(json.dumps(job))
    robots = [dict(mesh=str(out / c / "mesh"), y=y) for c, y in zip(CONCEPTS, (-300.0, 0.0, 300.0))]
    (out / "job_lineup.json").write_text(json.dumps(dict(robots=robots, samples=128, shots=[
        dict(out=str(out / "panels" / "lineup.png"), az=24, el=9, size=[2400, 1200], fill=0.93, lens=50)])))


def _font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONTS / name), size)


def sheets(out, img):
    from PIL import Image, ImageDraw
    out, img = pathlib.Path(out), pathlib.Path(img)
    title, label, small = _font("SairaExpanded-ExtraBold.ttf", 54), _font("SourceSansPro-Semibold.otf", 30), _font("SourceSansPro-Regular.otf", 27)
    ink, grey, orange, paper = (31, 29, 26), (111, 106, 98), (249, 91, 22), (249, 245, 238)
    sim = json.loads((out / "sim.json").read_text()) if (out / "sim.json").exists() else {}
    tr = out / "trade4.5" / "sim.json"
    trade = json.loads(tr.read_text()) if tr.exists() else {}
    for c, name in CONCEPTS.items():
        rep = json.loads((out / c / "report.json").read_text())
        W, P, top = 2700, 900, 210
        sheet = Image.new("RGB", (W, top + 2 * P + 150), paper)
        d = ImageDraw.Draw(sheet)
        d.rectangle([0, 0, W, 14], fill=orange)
        d.text((60, 44), f"E.S.T.E.L.  CONCEPT {c.upper()}  {name}", font=title, fill=ink)
        d.text((60, 128), LINE[c], font=label, fill=grey)
        for i, (n, *_, cap) in enumerate(PANELS):
            p = Image.open(out / "panels" / f"{c}-{n}.png").convert("RGB")
            x, y = (i % 3) * P, top + (i // 3) * P
            sheet.paste(p, (x, y))
            d.rectangle([x + 24, y + 22, x + 24 + 12, y + 22 + 34], fill=orange)
            d.text((x + 48, y + 20), cap, font=label, fill=(235, 232, 226))
        mp, s = rep["mp"], sim.get(c, {})
        nums = (f"Body {mp['body_mass_kg'] * 1000:.0f} g (budget 1320)   CoM {mp['com_height_m'] * 1000:.1f} mm (budget 42)   "
                f"torque at 5 m/s2 {rep['torque_pct']:.0f} %   "
                f"rest {rep['fall']['rest_deg'][0]} / {rep['fall']['rest_deg'][1]} deg")
        if c in trade:
            t = trade[c]
            nums += f"at 4.5 m/s2 {100 * t['accel_limit_torque_per_motor_nm'] / t['torque_per_motor_assumed_nm']:.0f} %   "
        if s:
            nums += f"   push 80 mm {s['max_push_ns']} N s   delay margin {s['delay_margin_ticks']} periods"
        d.text((60, top + 2 * P + 40), nums, font=small, fill=ink)
        d.text((60, top + 2 * P + 88), "Designed and simulated, not built. CadQuery parts on the real frame; Blender render.",
               font=small, fill=grey)
        sheet.save(img / f"v2-{c}-sheet.png", optimize=True)
    lu = Image.open(out / "panels" / "lineup.png").convert("RGB")
    W, H = lu.size
    canvas = Image.new("RGB", (W, H + 170), paper)
    canvas.paste(lu, (0, 170))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 14], fill=orange)
    d.text((60, 44), "E.S.T.E.L.  STAGE C  THREE SHELLS ON ONE FRAME", font=title, fill=ink)
    for c, x in zip(CONCEPTS, (0.18, 0.5, 0.82)):
        t = f"{c.upper()}  {CONCEPTS[c]}"
        w = d.textlength(t, font=label)
        d.text((W * x - w / 2, 120), t, font=label, fill=ink)
    canvas.save(img / "v2-lineup.png", optimize=True)


if __name__ == "__main__":
    {"jobs": jobs, "sheets": sheets}[sys.argv[1]](sys.argv[2], sys.argv[3])
