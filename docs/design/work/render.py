"""Pictures of the concepts with the manual's renderer (docs/manual/tools/scene.py: colour by name
prefix, brand colours, the same lights). Reads the meshes step2mesh.py made from each concept's STEP.

    python render.py views <letter> <mesh dir> <picture dir>
    python render.py sheet <picture dir> <mesh dir a> <mesh dir b> <mesh dir c>
"""
import importlib
import json
import math
import pathlib
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / "manual" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(TOOLS))

from looks import LOOKS  # noqa: E402

_manual = importlib.import_module("project")          # the manual's own colours for the skeleton
COLORS = [c for look in LOOKS.values() for c in look["colors"]] + [("pcb_oled", "#23282e")]
fake = types.ModuleType("project")
fake.COLORS = COLORS + list(_manual.COLORS)
sys.modules["project"] = fake

import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402
from PIL import Image  # noqa: E402

import scene  # noqa: E402

AXLE_Z = 45.0
VIEWS = {  # name: (view direction, up)
    "front": ((1, -1.2, 0.8), (0, 0, 1)),
    "side": ((0, -1, 0.0001), (0, 0, 1)),
    "top": ((0.0001, 0, 1), (1, 0, 0)),
    "back": ((-1, 1.1, 0.7), (0, 0, 1)),
}


def tilt(deg):
    """4x4: the body turned `deg` forward about the axle (the wheels stay where they are)."""
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    T = np.eye(4)
    T[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    T[:3, 3] = np.array([0, 0, AXLE_Z]) - T[:3, :3] @ np.array([0, 0, AXLE_Z])
    return T


def turned(parts, deg):
    """Body parts tilted, wheels (and what turns with them) left in place."""
    T = tilt(deg)
    out = {}
    for n, m in parts.items():
        wheel = n.startswith(("wheel_", "tyre_", "scr10_wheel", "ins_wheel")) or "_cover_" in n or "_hubcap_" in n
        out[n] = m if wheel else m.transform(T, inplace=False)
    return out


def floor(parts, margin=40):
    b = np.array([m.bounds for m in parts.values()])
    x0, x1, y0, y1 = b[:, 0].min() - margin, b[:, 1].max() + margin, b[:, 2].min() - margin, b[:, 3].max() + margin
    return pv.Box(bounds=(x0, x1, y0, y1, -3, 0))


def views(letter, meshdir, outdir):
    parts = scene.load(meshdir)
    out = pathlib.Path(outdir)
    every = "*"
    for name, (v, up) in VIEWS.items():
        scene.shot(parts, str(out / f"{letter}-{name}.png"), old=every, view=v, up=up, pale=False, size=(1200, 1000))
    tp = turned(parts, 15)
    scene.shot(tp, str(out / f"{letter}-tilt15.png"), old=every, view=VIEWS["side"][0], pale=False, size=(1200, 1000))
    fall = json.loads((pathlib.Path(meshdir).parent / "report.json").read_text())["fall"]
    if "stand_deg" in fall:
        rest = fall["stand_deg"][0]
        fp = turned(parts, rest)
        fp["zz_floor"] = floor(fp)
        scene.COLORS.insert(0, ("zz_floor", "#ECE7DF"))
        scene.shot(fp, str(out / f"{letter}-parked.png"), old=every, view=VIEWS["side"][0], pale=False,
                   size=(1200, 900))


def fixed(parts, view, up, size, scale, centre):
    """One render at a fixed scale (mm per half screen height), for the contact sheet."""
    pl = pv.Plotter(off_screen=True, window_size=(size[0] * scene.SS, size[1] * scene.SS))
    pl.set_background("white")
    pl.enable_parallel_projection()
    lit = []
    for n, m in parts.items():
        lt = scene.is_light(n)
        scene._add(pl, m, scene.color_of(n), weight=scene.weight_of(n), light=lt)
        lit.append(lt)
    pl.remove_all_lights()
    pl.enable_ssao(radius=8, bias=0.8, kernel_size=64, blur=True)
    for pos, inten in (((1, -1.5, 2.2), 0.95), ((-1.5, -0.4, 0.8), 0.45), ((0.3, 1.5, 0.6), 0.3)):
        light = pv.Light(position=pos, focal_point=(0, 0, 0), intensity=inten, light_type="camera light")
        light.positional = False
        pl.add_light(light)
    c = np.array(centre, float)
    pl.camera.focal_point = c
    pl.camera.position = c + np.array(view, float) / np.linalg.norm(view) * 2000
    pl.camera.up = up
    pl.camera.parallel_scale = scale
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img.resize((size[0], size[1]), Image.LANCZOS)


def sheet(outdir, *meshdirs):
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(str(TOOLS.parent / "latex" / "fonts" / "SourceSansPro-Bold.otf"), 34)
    tiles = []
    for letter, md in zip("abc", meshdirs):
        parts = scene.load(md)
        title = LOOKS[letter]["title"]
        img = fixed(parts, (1, -1.2, 0.8), (0, 0, 1), (760, 900), 175, (0, 0, 125))
        d = ImageDraw.Draw(img)
        d.text((380, 860), f"{letter.upper()}  {title}", font=font, fill=(30, 40, 48), anchor="mm")
        tiles.append(img)
    w = sum(t.width for t in tiles)
    out = Image.new("RGB", (w, tiles[0].height), "white")
    x = 0
    for t in tiles:
        out.paste(t, (x, 0))
        x += t.width
    out.convert("P", palette=Image.ADAPTIVE, colors=256).save(pathlib.Path(outdir) / "concepts.png", optimize=True)


if __name__ == "__main__":
    if sys.argv[1] == "views":
        views(*sys.argv[2:5])
    else:
        sheet(sys.argv[2], *sys.argv[3:6])
