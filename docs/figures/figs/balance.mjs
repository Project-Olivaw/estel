// Fig 1: the inverted pendulum on wheels. A 100 g steel ball on a 90 mm string, released from an
// electromagnet, hits the back bumper (the push test of docs/06-tune.md). The robot is the model of
// docs/derivations/01-model.md, equation (8), under the continuous LQR of numbers.md: the wheels
// run under the fall, then lean it the other way to stop, and it comes back to where it stood.
import { benchPlate } from "../kit/parts/bench.mjs";
import { builder } from "../kit/core/part.mjs";
import * as g from "../kit/core/geo.mjs";
import { AXLE_Z, deg, robot } from "./lib/robot.mjs";
import { push, step } from "./lib/pendulum.mjs";

const RAD = Math.PI / 180;
const BALL = { m: 0.1, r: 14.5, L: 90 }; // kg, mm, mm: a 100 g steel ball is 29 mm across
const HIT_Z = 110; // mm above the axle: the middle of the bumper
const A_HIT = 10 * RAD; // the string's angle when the ball meets the bumper
// Released from rest at A0, the ball arrives at A_HIT at 1 m/s: a 0.1 N s push.
const V_HIT = 1.0;
const A0 = -Math.acos(Math.cos(A_HIT) - (V_HIT * V_HIT) / (2 * 9.81 * BALL.L / 1000));
const PIVOT = [-42 - BALL.r - BALL.L * Math.sin(A_HIT), 0, AXLE_Z + HIT_Z + BALL.L * Math.cos(A_HIT)];
const POST = { x: -186, w: 12 };
const BEAM_Z = PIVOT[2] + 4;
const RELEASE_AT = 0.5;

const ballAt = (a) => [PIVOT[0] + BALL.L * Math.sin(a), 0, PIVOT[2] - BALL.L * Math.cos(a)];

function stand(P) {
  const b = builder(P, { at: [POST.x, 0, 0] }, "stand");
  const h = POST.w / 2;
  b.mat("black-alu", () => {
    b.box({ x: -26, y: -24, w: 52, d: 48, r: 3 }, 0, 6, { tone: "mid", name: "foot" }, { bevel: 0.6 });
    b.box({ x: -h, y: -h, w: POST.w, d: POST.w, r: 1 }, 6, BEAM_Z + 8 - 6, { tone: "hi", name: "post" }, { steps: 2, bevel: 0.4 });
  });
  b.mat("steel", () => b.dotsAt([[-20, -18, 6], [20, -18, 6], [-20, 18, 6], [20, 18, 6]], { size: 1.3, tone: "mid" }));
  const beamLen = PIVOT[0] - POST.x + 12;
  b.mat("black-alu", () => b.box({ x: h, y: -5, w: beamLen - h, d: 10, r: 0.8 }, BEAM_Z, 8, { tone: "hi", name: "beam" }, { steps: 2, bevel: 0.4 }));
  // the pivot: a small block under the beam with the string's eye
  const px = PIVOT[0] - POST.x;
  b.mat("steel", () => b.box({ x: px - 4, y: -4, w: 8, d: 8, r: 0.6 }, PIVOT[2], BEAM_Z - PIVOT[2], { tone: "mid", name: "pivot" }, { steps: 2, bevel: 0.3 }));
  // the electromagnet that holds the ball before the push, on an arm from the post
  const rel = ballAt(A0);
  const mz = rel[2];
  const face = rel[0] - BALL.r - POST.x;
  b.mat("black-alu", () => b.box({ x: h, y: -4, w: face - 12 - h, d: 8, r: 0.6 }, mz - 4, 8, { tone: "mid", name: "arm" }, { steps: 2, bevel: 0.3 }));
  b.mat("steel", () => b.turned([face - 12, 0, mz], [1, 0, 0], [[0, 8.5], [10, 8.5, 1], [12, 7.5, 1]], { tone: "mid", name: "magnet" }));
  b.mat("copper", () => b.line(g.path(b.F, P, [[face - 6, -8.6, mz - 2], [face - 6, -8.6, mz + 2]]), { tone: "mid", free: true }));
  b.anchor("magnet", [face, 0, mz]);
  return b.done();
}

/** The ball on its string: the string is drawn as a thin rod, so the audit sees what holds the ball. */
function ball(P, a) {
  const b = builder(P, { at: [0, 0, 0] }, "ball");
  const c = ballAt(a);
  const down = [Math.sin(a), 0, -Math.cos(a)];
  b.mat("wire-white", () => b.turned(PIVOT, down, [[0, 0.4], [BALL.L - BALL.r, 0.4]], { tone: "hi", name: "string" }));
  b.mat("steel", () => b.ball(c, BALL.r, { tone: "hi" }));
  return b.done();
}

export default {
  id: "balance",
  fig: "Fig 1",
  title: "Wheels under the fall",
  hint: "a 0.1 N s push, then the recovery",
  caption: "A 100 g ball on a 90 mm string hits the back bumper at 1 m/s: a 0.1 N s push. The robot tips forward, the LQR drives the wheels under the fall, leans it back to stop, and brings it home. Model: equation (8) of the derivations with the gains in numbers.md; nothing here was measured.",
  keys: [{ mark: "lit", label: "top plate: the tilt" }, { mark: "mid", label: "striker and its electromagnet" }],
  width: 900,
  height: 560,
  camera: { azimuth: 34, pad: 22 },
  model: {
    duration: 6,
    init: () => ({ th: 0, w: 0, x: 0, v: 0, u: 0, phi: 0, a: A0, ad: 0, armed: true, p: 0 }),
    input: (t) => ({ hold: t < RELEASE_AT }),
    step(s, u, dt) {
      const r = step(s, dt);
      let { a, ad, armed, p } = s;
      if (u.hold) {
        a += (A0 - a) * Math.min(1, dt / 0.12);
        ad = 0;
        armed = true;
      } else {
        ad += (-(9810 / BALL.L) * Math.sin(a) - (armed ? 0 : ad / 0.5)) * dt;
        a += ad * dt;
      }
      let out = { ...r, a, ad, armed, p };
      if (armed && !u.hold && a >= A_HIT && ad > 0) {
        p = (BALL.m * BALL.L * ad) / 1000;
        out = { ...push(out, p, HIT_Z / 1000), a: A_HIT, ad: 0, armed: false, p };
      }
      return out;
    },
    readout: (s) => `tilt ${deg(s.th) >= 0 ? "+" : ""}${deg(s.th).toFixed(1)}° · axle ${s.x >= 0 ? "+" : ""}${(s.x * 1000).toFixed(0)} mm${s.p ? ` · push ${s.p.toFixed(2)} N s` : ""}`,
  },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { at: [-36, 0, 0], w: 360, d: 236 }));
    sc.add("stand", (P) => stand(P));
    sc.add("robot", (P) => robot(P, { x: s.x * 1000, th: s.th, phi: s.phi, lit: true }), { live: true });
    sc.add("ball", (P) => ball(P, s.a), { live: true });
  },
  stills: [{ name: "fig-balance", t: 1.0 }],
  still: 1.0,
  video: { from: 0, to: 6 },
};

