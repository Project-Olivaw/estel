"""Stage B pictures: the detailed Companion shell, drawn with the manual's renderer from the shell
assembly STEP (hardware/cad/pendulo-shell-assembly.step), colours from docs/manual/tools/project.py.

    python render_b.py <mesh dir> <picture dir> <forward rest deg> <backward rest deg>
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / "manual" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(TOOLS))

import scene  # noqa: E402
from render import VIEWS, floor, turned  # noqa: E402

SIZE = (1200, 1000)


def main(meshdir, outdir, fwd, back):
    parts = scene.load(meshdir)
    out = pathlib.Path(outdir)
    for name, (v, up) in VIEWS.items():
        scene.shot(parts, str(out / f"detail-{name}.png"), old="*", view=v, up=up, pale=False, size=SIZE)
    scene.shot(turned(parts, 15), str(out / "detail-tilt15.png"), old="*", view=VIEWS["side"][0], pale=False, size=SIZE)
    scene.COLORS.insert(0, ("zz_floor", "#ECE7DF"))
    for tag, deg in (("parked", float(fwd)), ("parked-back", -float(back))):
        fp = turned(parts, deg)
        fp["zz_floor"] = floor(fp)
        scene.shot(fp, str(out / f"detail-{tag}.png"), old="*", view=VIEWS["side"][0], pale=False, size=(1200, 900))


if __name__ == "__main__":
    main(*sys.argv[1:5])
