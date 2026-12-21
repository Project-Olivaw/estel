"""The repository's simulator on each concept's mass model. Run from sim/ (uv run python <this> <out>).

For every concept folder in <out> (base, a, b, c) it copies hardware/params.toml next to the
concept's mass.toml, points pendulo_sim at the two copies (the real files are only read), designs
the gains and runs the report's scenarios plus the standard push of docs/images/sim-push.png.
Writes <out>/sim.json.
"""
import json
import math
import pathlib
import shutil
import sys

import numpy as np

from pendulo_sim import design, lqr, params, simulate
from pendulo_sim.simulate import Scenario

PUSH_NS, PUSH_H = 0.25, 0.08          # the push of docs/images/sim-push.png: 0.25 N s, 80 mm above the axle


def peak_step_rate(d, lg):
    """Microsteps per second at the fastest moment: the wheel's speed relative to the body."""
    rim = np.abs(lg.v - d.plant.r * lg.theta_dot)
    return float(rim.max() * params.usteps_per_m(d.p))


def push_run(d, ns, h):
    lg = simulate.run(d, Scenario(controller="lqr", push_ns=ns, push_at=0.5, push_height=h, seconds=5.0, noise=False))
    return dict(push_ns=ns, height_m=h, fell=lg.fell, lost_steps=lg.lost_steps,
                peak_tilt_deg=round(math.degrees(float(np.abs(lg.theta).max())), 2),
                peak_torque_nm=round(float(lg.torque.max()), 3), torque_available_nm=round(d.torque_available, 3),
                peak_step_rate_hz=round(peak_step_rate(d, lg)),
                settle_s=round(lg.settle_time(0.5), 2), drift_mm=round(float(abs(lg.x[-1])) * 1000, 1))


def max_push_at(d, h, hi=3.0, tol=0.005):
    """simulate.max_push with the push at another height (it only pushes at 80 mm)."""
    lo = 0.0
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        lg = simulate.run(d, Scenario(controller="lqr", push_ns=mid, push_height=h, noise=False, seconds=4.0))
        if lg.fell or abs(lg.theta[-1]) > 0.05 or math.isnan(lg.theta[-1]) or lg.lost_steps:
            hi = mid
        else:
            lo = mid
    return lo


def one(folder, base_design=None):
    shutil.copy(params.PARAMS_PATH, folder / "params.toml")
    params.PARAMS_PATH = folder / "params.toml"
    params.MASS_PATH = folder / "mass.toml"
    p = params.load()
    pl = params.plant()
    d = design.make(p, pl)
    poles = np.log(lqr.closed_loop_poles(d.Ad, d.Bd, d.K).astype(complex)) / d.dt
    rec = simulate.run(d, Scenario(controller="lqr", theta0=0.10, seconds=5.0))
    still = simulate.run(d, Scenario(controller="lqr", seconds=30.0))
    need = pl.r * pl.M * p["control"]["max_accel_m_s2"] / 2
    usteps = params.usteps_per_m(p)
    out = dict(
        body_kg=round(pl.m_b, 4), com_mm=round(pl.l * 1000, 1), J=pl.J, M=round(pl.M, 3),
        pole_rad_s=round(pl.pole, 2), efold_ms=round(1000 / pl.pole),
        K=[round(float(v), 3) for v in d.K[0]],
        poles=[f"{z.real:.2f}{'' if abs(z.imag) < 1e-6 else f' {z.imag:+.2f}j'}" for z in sorted(poles, key=lambda z: z.real)],
        delay_margin_ticks=lqr.delay_margin_ticks(d.Ad, d.Bd, d.K),
        recover_01rad=None if rec.fell else round(rec.settle_time(0.0), 2),
        standing_rms_deg=round(math.degrees(float(np.sqrt(np.mean(still.theta[still.t > 2] ** 2)))), 3),
        push=push_run(d, PUSH_NS, PUSH_H),
        push_at_torso=push_run(d, PUSH_NS, 0.15),
        max_push_ns=round(simulate.max_push(d, "lqr"), 3),
        max_push_any_torque_ns=round(simulate.max_push(d, "lqr", within_torque=False), 3),
        max_push_torso_ns=round(max_push_at(d, 0.15), 3),
        accel_limit_torque_per_motor_nm=round(need, 3),
        torque_per_motor_assumed_nm=round(d.torque_available / 2, 3),
        step_rate_limit_hz=round(p["control"]["max_speed_m_s"] * usteps),
    )
    if base_design is not None:
        # The robot with this concept's body but the CURRENT gains (someone forgot to regenerate).
        b = base_design
        sc = Scenario(controller="lqr", push_ns=PUSH_NS, push_at=0.5, seconds=5.0, noise=False,
                      mass_scale=pl.m_b / b.plant.m_b, height_scale=pl.l / b.plant.l)
        lg = simulate.run(b, sc)
        out["old_gains_push"] = dict(fell=lg.fell, lost_steps=lg.lost_steps,
                                     peak_tilt_deg=round(math.degrees(float(np.abs(lg.theta).max())), 2),
                                     settle_s=round(lg.settle_time(0.5), 2))
    return out, d


def main(out):
    out = pathlib.Path(out)
    real_params, real_mass = params.PARAMS_PATH, params.MASS_PATH
    res, base = {}, None
    for name in ("base", "a", "b", "c"):
        folder = out / name
        if not (folder / "mass.toml").exists():
            continue
        r, d = one(folder, base)
        if name == "base":
            base = d
        res[name] = r
        params.PARAMS_PATH, params.MASS_PATH = real_params, real_mass
    (out / "sim.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
