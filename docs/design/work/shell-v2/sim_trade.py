"""The trade for a concept over the mass budget: the same simulator checks (../sim_check.py) with a
lower acceleration limit. Run from sim/ (uv run python <this> <out dir> <max_accel_m_s2>).

Copies each concept's mass.toml to <out>/trade<accel>/<c>/ and a params.toml with control.max_accel_m_s2
changed (the real params.toml is only read), then writes <out>/trade<accel>/sim.json.
"""
import importlib.util
import pathlib
import re
import shutil
import sys

from estel_sim import params

HERE = pathlib.Path(__file__).resolve().parent


def main(out, accel):
    out = pathlib.Path(out)
    dst = out / f"trade{accel}"
    for c in ("base", "a", "b", "c"):
        if (out / c / "mass.toml").exists():
            (dst / c).mkdir(parents=True, exist_ok=True)
            shutil.copy(out / c / "mass.toml", dst / c / "mass.toml")
    text = params.PARAMS_PATH.read_text()
    text, n = re.subn(r"(?m)^max_accel_m_s2 = [0-9.]+", f"max_accel_m_s2 = {accel}", text)
    assert n == 1, "control.max_accel_m_s2 not found once in params.toml"
    (dst / "params_trade.toml").write_text(text)
    params.PARAMS_PATH = dst / "params_trade.toml"
    spec = importlib.util.spec_from_file_location("sim_check", HERE.parent / "sim_check.py")
    sc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sc)
    sc.main(dst)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))
