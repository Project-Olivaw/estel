"""The Lantern shell's pictures: writes the Blender jobs (../shell-v2/render_blender.py) and composes the
sheet. Run by run.sh.

    python pictures.py jobs <out dir> <repo>      # job_*.json in <out dir>
    python pictures.py sheet <out dir> <repo>     # docs/design/img/d-sheet.png from the panels

Pictures: docs/manual/img/hero-shell-color.png (README and manual chapter F), docs/design/img/d-face.png,
docs/design/img/d-sheet.png (six views and the numbers).
"""
import json
import pathlib
import sys

PANELS = [("front", 38, 13, "body", 0.0, "Three-quarter front"), ("side", 90, 4, "body", 0.0, "Side (left)"),
          ("back", 145, 14, "body", 0.0, "Three-quarter back"), ("head", 24, 8, "head", 0.0, "The face"),
          ("parked", 70, 6, "body", "fwd", "Parked on the hands"), ("parked_back", 110, 6, "body", "back", "Parked on the skid")]
REST = (56.8, 53.7)        # CAD_REPORT.md: rest angles forward and backward


def jobs(out, repo):
    out, repo = pathlib.Path(out), pathlib.Path(repo)
    (out / "panels").mkdir(parents=True, exist_ok=True)
    mesh = str(out / "mesh")
    shots = [dict(out=str(repo / "docs/manual/img/hero-shell-color.png"), az=34, el=10, size=[1600, 1500], fill=0.86, lens=60),
             dict(out=str(repo / "docs/design/img/d-face.png"), az=20, el=6, size=[1600, 1000], target="head", fill=0.7, lens=70)]
    shots += [dict(out=str(out / "panels" / f"{n}.png"), az=az, el=el, size=[900, 900], target=t,
                   fill=0.62 if t == "head" else 0.86, lens=70) for n, az, el, t, tilt, _ in PANELS if tilt == 0.0]
    (out / "job_main.json").write_text(json.dumps(dict(robots=[dict(mesh=mesh)], shots=shots, samples=160)))
    for n, az, el, t, tilt, _ in PANELS:
        if tilt in ("fwd", "back"):
            deg = REST[0] if tilt == "fwd" else -REST[1]
            job = dict(robots=[dict(mesh=mesh, tilt=deg)], samples=110,
                       shots=[dict(out=str(out / "panels" / f"{n}.png"), az=az, el=el, size=[900, 900], fill=0.8, lens=70)])
            (out / f"job_{n}.json").write_text(json.dumps(job))


def sheet(out, repo):
    from PIL import Image, ImageDraw, ImageFont
    out, repo = pathlib.Path(out), pathlib.Path(repo)
    fonts = repo / "docs/manual/latex/fonts"
    f = lambda n, s: ImageFont.truetype(str(fonts / n), s)  # noqa: E731
    title, label, small = f("SairaExpanded-ExtraBold.ttf", 54), f("SourceSansPro-Semibold.otf", 30), f("SourceSansPro-Regular.otf", 27)
    ink, grey, orange, paper = (31, 29, 26), (111, 106, 98), (249, 91, 22), (249, 245, 238)
    nums = json.loads((out / "numbers.json").read_text())
    W, P, top = 2700, 900, 210
    im = Image.new("RGB", (W, top + 2 * P + 150), paper)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=orange)
    d.text((60, 44), "E.S.T.E.L.  THE LANTERN SHELL", font=title, fill=ink)
    d.text((60, 128), "Concept A LANTERN's body with concept C FIELD's head: hex lattice panes, the orange band, "
           "pauldrons, a visor with lens hoods round the OLED eyes.", font=label, fill=grey)
    for i, (n, *_, cap) in enumerate(PANELS):
        p = Image.open(out / "panels" / f"{n}.png").convert("RGB")
        x, y = (i % 3) * P, top + (i // 3) * P
        im.paste(p, (x, y))
        d.rectangle([x + 24, y + 22, x + 36, y + 56], fill=orange)
        d.text((x + 48, y + 20), cap, font=label, fill=(235, 232, 226))
    d.text((60, top + 2 * P + 40), nums["line"], font=small, fill=ink)
    d.text((60, top + 2 * P + 88), "Designed and simulated, not built. CadQuery parts on the real frame; Blender render.",
           font=small, fill=grey)
    im.save(repo / "docs/design/img/d-sheet.png", optimize=True)


if __name__ == "__main__":
    {"jobs": jobs, "sheet": sheet}[sys.argv[1]](sys.argv[2], sys.argv[3])
