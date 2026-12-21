// Fig 3: the complementary filter on a tilt rig. The GY-6500 rides an arm hinged about y (the axle's
// direction), 82 mm above the pin, as on the robot. Behind it a fixed dial: two pointers on the rim
// show what the ESP32 computes from the same samples, the filter of docs/derivations/04-tilt-filters.md
// equation (4) (lit) and the gyro integrated alone (mid). The dot is the accelerometer angle (1),
// shaken by vibration and thrown off by the arm's own acceleration (2).
// Numbers from params.toml: tau 0.5 s, gyro bias 0.03 rad/s, so the filter sits tau b = 0.86 deg off.
import { benchPlate } from "../kit/parts/bench.mjs";
import { esp32DevkitV1 } from "../kit/parts/esp32.mjs";
import { leadOf } from "../kit/parts/connectors.mjs";
import { builder } from "../kit/core/part.mjs";
import * as g from "../kit/core/geo.mjs";
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import { ramps } from "../kit/core/time.mjs";

const RAD = Math.PI / 180;
const TAU = 0.5; // s, params.toml [filter] complementary_tau_s
const BIAS = 0.03; // rad/s, params.toml gyro_bias_rad_s
const G0 = 9806.65; // mm/s2
const PIN = [0, 0, 46]; // the hinge, world mm
const IMU_Z = 82; // mm above the pin
const DIAL = { r0: 94, r1: 118, span: 30, y: -13 }; // the rim the pointers run on, degrees each side
const ARM = { half: 7, y: 6 };
const CHEEK = { y0: 8, y1: 12 };
const CHEEK_POLY = [[18, 0], [-18, 0], [-8, PIN[2] - 4], [-4, PIN[2]], [4, PIN[2]], [8, PIN[2] - 4]];
const deg = (a) => a / RAD;
const sgn = (v) => (v >= 0 ? "+" : "-");

/** The arm, the board on it and its four wires, tilted by th about the pin. */
function arm(P, th) {
  const b = builder(P, { at: [0, 0, 0] }, "arm");
  const c = Math.cos(th);
  const s = Math.sin(th);
  // body (bx, bz) about the pin to the bar's cross-section (-dx, dz) about the pin
  const uv = ([bx, bz]) => [-(bx * c + bz * s), -bx * s + bz * c];
  const slab = (poly, y0, y1, style, opt = {}) => b.bar([PIN[0], y0, PIN[2]], [0, 1, 0], poly.map(uv), 0, y1 - y0, style, opt);
  const at = (bx, y, bz) => [PIN[0] + bx * c + bz * s, y, PIN[2] - bx * s + bz * c];
  const rect = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
  const h = ARM.half;
  b.mat("print-white", () => {
    slab([[-h, -9], [h, -9], [h, IMU_Z - 6], [h - 3, IMU_Z - 2], [-h + 3, IMU_Z - 2], [-h, IMU_Z - 6]], -ARM.y, ARM.y, { tone: "hi", name: "arm" });
    slab(rect(-14, 14, IMU_Z - 2, IMU_Z), -9, 9, { tone: "hi", name: "deck" });
    const slot = [[-2.5, 18], [2.5, 18], [2.5, 58], [-2.5, 58], [-2.5, 18]].map(([x, z]) => k.iso(at(x, ARM.y + 0.02, z), P));
    b.line(k.pathOf(slot), { tone: "lo" });
  });
  b.mat("pcb-blue", () => slab(rect(-12.5, 12.5, IMU_Z, IMU_Z + 1.6), -7.5, 7.5, { tone: "mid", name: "gy6500" }));
  const top = IMU_Z + 1.6;
  b.mat("black", () => {
    slab(rect(-1.5, 1.5, top, top + 0.9), -0.5, 2.5, { tone: "mid", name: "mpu6500" });
    slab(rect(-8.5, -5.6, top, top + 1.0), 1.7, 3.3, { tone: "mid", name: "regulator" });
  });
  b.mat("ceramic", () => slab(rect(3.3, 4.3, top, top + 0.5), 4.3, 4.8, { tone: "mid", name: "cap" }));
  b.mat("red", () => slab(rect(8, 9, top, top + 0.5), 4.5, 5.1, { tone: "hi", name: "led" }));
  b.mat("tin", () => b.dotsAt([-1.5, 1.5, 4.5, 7.5].map((x) => at(-11.2, x - 3, top)), { size: 0.7, tone: "hi" }));
  // the four wires down the arm's front face to the pin's height
  ["wire-red", "wire-black", "wire-yellow", "wire-blue"].forEach((m, i) => {
    const x = 2.6 + i * 1.3;
    b.mat(m, () => slab(rect(x, x + 0.9, 6, IMU_Z - 3), ARM.y, ARM.y + 0.9, { tone: "mid", name: `run-${i}` }));
    b.anchor(`wire:${i}`, at(x + 0.45, ARM.y + 0.9, 9 - i * 0.8));
  });
  return b.done();
}

/** The cheek in front of the arm, its piece of pin and the knob. */
function cheekFront(P) {
  const b = builder(P, { at: [0, 0, 0] }, "cheek-front");
  b.mat("print-white", () => b.bar([0, CHEEK.y0, 6], [0, 1, 0], CHEEK_POLY, 0, CHEEK.y1 - CHEEK.y0, { tone: "hi", name: "cheek" }));
  b.mat("steel", () => b.turned([0, ARM.y, PIN[2]], [0, 1, 0], [[0, 2.5], [CHEEK.y0 - ARM.y, 2.5]], { tone: "mid", name: "pin" }));
  b.mat("print-orange", () => b.turned([0, CHEEK.y1, PIN[2]], [0, 1, 0], [[0, 6], [2, 6, 1], [5, 5, 1]], { tone: "mid", name: "knob" }));
  return b.done();
}

/** The base, the back cheek, the pin behind the arm and the end stops. */
function rig(P) {
  const b = builder(P, { at: [0, 0, 0] }, "rig");
  const yz = (x0, x1, z0, z1) => [[-x1, z0], [-x0, z0], [-x0, z1], [-x1, z1]];
  b.mat("print-white", () => {
    b.box({ x: -60, y: -30, w: 120, d: 60, r: 4 }, 0, 6, { tone: "mid", name: "base" }, { steps: 4, bevel: 0.6 });
    b.bar([0, -CHEEK.y1, 6], [0, 1, 0], CHEEK_POLY, 0, CHEEK.y1 - CHEEK.y0, { tone: "hi", name: "cheek" });
  });
  b.mat("steel", () => b.dotsAt([[-52, -22, 6], [52, -22, 6], [-52, 22, 6], [52, 22, 6]], { size: 1.3, tone: "mid" }));
  b.mat("print-orange", () => {
    for (const x of [-26, 26]) b.box({ x: x - 4, y: -8, w: 8, d: 16, r: 1 }, 6, 22, { tone: "mid", name: "stop" }, { steps: 2, bevel: 0.4 });
  });
  b.mat("steel", () => {
    b.turned([0, -CHEEK.y0, PIN[2]], [0, 1, 0], [[0, 2.5], [CHEEK.y0 - ARM.y, 2.5]], { tone: "mid", name: "pin" });
    b.turned([0, DIAL.y, PIN[2]], [0, 1, 0], [[0, 2.5], [-CHEEK.y1 - DIAL.y, 2.5]], { tone: "mid", name: "pin" });
  });
  return b.done();
}

/** The dial, fixed on the pin behind the arm, with the two pointers and the accelerometer dot. */
function dial(P, s) {
  const b = builder(P, { at: [0, 0, 0] }, "dial");
  const { r0, r1, span, y } = DIAL;
  const fan = [[0, 0]];
  for (let a = -span; a <= span; a += 2) fan.push([-r1 * Math.sin(a * RAD), r1 * Math.cos(a * RAD)]);
  const face = y + 0.03;
  const on = (r, a) => [PIN[0] + r * Math.sin(a * RAD), face, PIN[2] + r * Math.cos(a * RAD)];
  const seg = (ra, rb, a) => k.pathOf([k.iso(on(ra, a), P), k.iso(on(rb, a), P)]);
  b.mat("print-white", () => {
    b.bar([PIN[0], y - 3, PIN[2]], [0, 1, 0], fan, 0, 3, { tone: "hi", name: "dial" });
    const arc = (r) => k.pathOf(Array.from({ length: span + 1 }, (_, i) => k.iso(on(r, -span + i * 2), P)));
    b.line(arc(r0) + arc(r1 - 2), { tone: "lo" });
    let minor = "";
    let major = "";
    for (let a = -span; a <= span; a += 2) {
      if (a % 10 === 0) major += seg(r1 - 10, r1 - 2, a);
      else minor += seg(r1 - 6, r1 - 2, a);
    }
    b.line(minor, { tone: "mid", free: true }).line(major, { tone: "hi", free: true, width: 1.2 });
  });
  const clamp = (a) => Math.max(-span, Math.min(span, a));
  b.line(seg(r0 - 6, r1 - 1, clamp(deg(s.raw))), { tone: "mid", free: true, width: 1.6 });
  b.line(seg(r0 - 6, r1 - 1, clamp(deg(s.comp))), { tone: "lit", free: true, width: 2 });
  b.mat("print-orange", () => b.dotsAt([on(r0 - 4, clamp(deg(s.acc)))], { size: 2.4, tone: "hi" }));
  return b.done();
}

export default {
  id: "tilt",
  fig: "Fig 3",
  title: "Gyro for the fast, gravity for the slow",
  hint: "drag to tip the arm",
  caption: "The gyro alone drifts away at its 0.03 rad/s bias; the accelerometer angle (the dot) never drifts but jumps with vibration and with the arm's own acceleration. The complementary filter, τ = 0.5 s, follows the arm and sits τb = 0.86° off it, which is why the robot also runs a Kalman filter that estimates the bias.",
  keys: [{ mark: "lit", label: "complementary filter" }, { mark: "mid", label: "gyro integrated alone" }, { mark: "lo", label: "orange dot: accelerometer" }],
  width: 900,
  height: 560,
  camera: { azimuth: 48, pad: 22 },
  model: {
    duration: 9,
    init: () => ({ th: 0, w: 0, raw: 0, comp: 0, acc: 0, t: 0 }),
    input: (t) => ({ tilt: ramps([[0, 0], [1, 0], [1.6, 14], [3.4, 14], [4.2, -12], [6, -12], [6.6, 0]], t, 0.5) }), // degrees
    step(s, u, dt) {
      const wn = 9;
      const al = wn * wn * (u.tilt * RAD - s.th) - 2 * wn * s.w;
      const w = s.w + al * dt;
      const th = s.th + w * dt;
      const t = s.t + dt;
      const gyro = w + BIAS;
      // the accelerometer in the arm's frame: gravity, the tangential acceleration at the board, vibration
      const ax = -G0 * Math.sin(th) + IMU_Z * al;
      const az = G0 * Math.cos(th) + IMU_Z * w * w;
      const shake = (Math.sin(2 * Math.PI * 17 * t) * 0.6 + Math.sin(2 * Math.PI * 29 * t + 1) * 0.4) * 1.2 * RAD;
      const acc = Math.atan2(-ax, az) + shake;
      const a = TAU / (TAU + dt);
      return { th, w, t, acc, raw: s.raw + gyro * dt, comp: a * (s.comp + gyro * dt) + (1 - a) * acc };
    },
    readout: (s) => `arm ${sgn(s.th)}${Math.abs(deg(s.th)).toFixed(1)}° · filter ${sgn(s.comp)}${Math.abs(deg(s.comp)).toFixed(1)}° · gyro alone ${sgn(s.raw)}${Math.abs(deg(s.raw)).toFixed(1)}°`,
  },
  control: { key: "tilt", min: -20, max: 20, step: 2, label: "arm tilt", initial: 10, describe: (v) => `${v} degrees` },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { at: [-14, 18, 0], w: 210, d: 130 }));
    sc.add("rig", (P) => rig(P));
    sc.add("dial", (P) => dial(P, s), { live: true });
    sc.add("arm", (P) => arm(P, s.th), { live: true });
    sc.add("cheek-front", (P) => cheekFront(P));
    sc.add("esp32", (P) => esp32DevkitV1(P, { at: [-62, 52, 10.1], rot: 0 }));
    const pins = ["3V3", "GND2", "D22", "D21"];
    ["wire-red", "wire-black", "wire-yellow", "wire-blue"].forEach((m, i) => {
      const a = sc.anchor("arm", `wire:${i}`);
      sc.cable(`imu${i}`, leadOf(a, [0, 1, 0], sc.anchor("esp32", `pin:${pins[i]}`), [0, 0, 1], { out: [6 + i * 3, 4], lift: 6 + i * 4 }), 0.4, { material: m, live: true, fillet: 10 });
    });
  },
  stills: [{ name: "fig-tilt", t: 5.6 }],
  still: 5.6,
  video: { from: 0, to: 9 },
};
