// Fig 2: step and direction. Bring-up step 6 on the bench: the ESP32 sends STEP and DIR to one
// TMC2209, the pack feeds VM through the 470 uF capacitor, and the NEMA 17 turns one microstep
// (1.8 / 8 = 0.225 degrees) per STEP pulse. Mark the hub, drive a known number of steps, check the mark.
import { benchPlate } from "../kit/parts/bench.mjs";
import { esp32DevkitV1 } from "../kit/parts/esp32.mjs";
import { capacitor, perfboard } from "../kit/parts/smd.mjs";
import { lipo } from "../kit/parts/power.mjs";
import { nema17 } from "../kit/parts/motors.mjs";
import { leadOf } from "../kit/parts/connectors.mjs";
import { builder } from "../kit/core/part.mjs";
import * as g from "../kit/core/geo.mjs";
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import { ramps } from "../kit/core/time.mjs";
import { tmc2209 } from "./lib/stepstick.mjs";

const MICRO = 8; // params.toml driver.microsteps
const PER_REV = 200 * MICRO; // full steps per revolution x microsteps
const MAX_RATE = 3200; // steps/s the tour reaches: 2 rev/s, 0.57 m/s at the rim of a 90 mm wheel
const ACCEL = (5.0 / 0.045) * (PER_REV / (2 * Math.PI)); // steps/s2 at the 5 m/s2 rim limit

const BOARD = [5, 15, 1.6];
const MOTOR = [78, -30, 0];
const HUB_Z = 66;

function hub(P, angle) {
  const b = builder(P, { at: [MOTOR[0], MOTOR[1], HUB_Z] }, "hub");
  const { F } = b;
  const R = 15;
  b.mat("print-white", () => {
    b.cyl(0, 0, R, 0, 5, { tone: "hi", name: "disc" }, { steps: 72, bevel: 0.5 });
    const t = k.radialTicks(F.at[0], F.at[1], R - 1, 40, 5, F.at[2] + 5, [1.0, 2.2], P);
    b.line(t.minor, { tone: "lo", free: true }).line(t.major, { tone: "mid", free: true });
    b.line(g.circleTop(F, P, 0, 0, R - 1, 5, 72), { tone: "faint" });
  });
  const a = (angle * Math.PI) / 180;
  b.line(g.onTop(F, P, [[Math.cos(a) * 3.5, Math.sin(a) * 3.5], [Math.cos(a) * (R - 1), Math.sin(a) * (R - 1)]], 5.02), { tone: "lit", free: true });
  b.dotsAt([[0, 0, 5]], { size: 1.6, tone: "mid" });
  return b.done();
}

function pointer(P) {
  const b = builder(P, { at: [MOTOR[0] + 15.5, MOTOR[1] - 15.5, 40] }, "pointer");
  b.mat("print-orange", () => {
    b.cyl(0, 0, 1.3, 0, HUB_Z + 5 - 40, { tone: "mid", name: "post" }, { steps: 16 });
    b.box({ x: -4.6, y: 2.2, w: 3.4, d: 1.6, r: 0.2 }, HUB_Z + 5 - 40, 1.2, { tone: "hi", name: "tip" }, { steps: 1 });
    b.box({ x: -1.3, y: -0.8, w: 1.6, d: 4.6, r: 0.2 }, HUB_Z + 5 - 40, 1.2, { tone: "hi", name: "arm" }, { steps: 1 });
  });
  return b.done();
}

export default {
  id: "steps",
  fig: "Fig 2",
  title: "One pulse, one microstep",
  hint: "drag to set the step rate",
  caption: "The ESP32 sends a pulse on STEP for every microstep and holds DIR for the direction; EN low lets the driver run. The pack feeds VM, with 470 µF right at the driver. At 8 microsteps a turn is 1 600 pulses, 0.225° each, and the rate may grow by no more than the 5 m/s² the wheels are allowed.",
  keys: [{ mark: "lit", label: "index line on the hub" }, { mark: "mid", label: "STEP yellow, DIR blue, EN white, 3V3 red" }],
  width: 900,
  height: 560,
  camera: { azimuth: 36, pad: 24 },
  model: {
    duration: 9,
    init: () => ({ rate: 0, steps: 0, target: 0 }),
    input: (t) => ({ rate: ramps([[0, 0], [0.5, 1600], [3, 3200], [5, 0], [5.6, -1600], [8, 0]], t, 0.8) }),
    step(s, u, dt) {
      const dv = Math.max(-ACCEL * dt, Math.min(ACCEL * dt, u.rate - s.rate));
      const rate = s.rate + dv;
      return { rate, steps: s.steps + rate * dt, target: u.rate };
    },
    readout: (s) => `${Math.round(Math.abs(s.rate)).toLocaleString("en-US")} steps/s · DIR ${s.rate < -0.5 ? "low" : "high"} · ${Math.round(s.steps).toLocaleString("en-US")} steps = ${(s.steps / PER_REV).toFixed(2)} rev`,
  },
  control: { key: "rate", min: -3200, max: 3200, step: 400, label: "step rate", initial: 1600, describe: (v) => `${v} steps per second` },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { at: [10, -28, 0], w: 200, d: 146 }));
    // nets as solder traces, in hole coordinates: the driver's rows are columns 5 and 10, pins rows 3 to 10
    const traces = [
      [[16, 3], [10, 3]], [[16, 4], [10, 4]], // VM and GND from the pack, through the capacitor's legs at column 13
      ...[5, 6, 7, 8].map((j) => [[17, j], [10, j]]), // the four coil wires
      [[3, 3], [5, 3]], [[3, 9], [5, 9]], [[3, 10], [5, 10]], // EN, STEP, DIR
      [[12, 9], [10, 9]], [[12, 10], [10, 10]], // 3V3 to VDD, GND to GND
    ];
    sc.add("board", (P) => perfboard(P, { at: BOARD, nx: 18, ny: 13, mask: "pcb-green", copper: "tin", traces }));
    const hole = (i, j) => sc.anchor("board", `h:${i},${j}`);
    const mid = (a, c) => a.map((v, n) => (v + c[n]) / 2);
    const drv = mid(hole(5, 3), hole(10, 10));
    sc.add("driver", (P) => tmc2209(P, { at: [drv[0], drv[1], BOARD[2]] }));
    const cap = mid(hole(13, 3), hole(13, 4));
    sc.add("cap", (P) => capacitor(P, { at: [cap[0], cap[1], BOARD[2]], rot: 90, d: 10, h: 13, pitch: 2.54 }));
    sc.add("esp32", (P) => esp32DevkitV1(P, { at: [-62, 16, 10.1], rot: 90 }));
    sc.add("pack", (P) => lipo(P, { cells: 3, l: 105, w: 33, t: 21, at: [-36, -72, 0], rot: 180 }));
    sc.add("motor", (P) => nema17(P, { at: MOTOR, angle: (s.steps * 360) / PER_REV }));
    sc.add("hub", (P) => hub(P, (s.steps * 360) / PER_REV), { live: true });
    sc.add("pointer", (P) => pointer(P));
    const UP = [0, 0, 1];
    const wire = (name, a, na, b, material, opt = {}) => sc.cable(name, leadOf(a, na, b, UP, { lift: 6, out: 6, ...opt }), opt.r ?? 0.5, { material, fillet: opt.fillet ?? 10 });
    const esp = (pin) => sc.anchor("esp32", `pin:${pin}`);
    wire("en", esp("D27"), UP, hole(3, 3), "wire-white", { lift: 4 });
    wire("step", esp("D25"), UP, hole(3, 9), "wire-yellow", { lift: 9, out: [5, 6], rise: false, via: [[-40, 17.6, 22]] });
    wire("dir", esp("D26"), UP, hole(3, 10), "wire-blue", { lift: 14, out: [8, 6], rise: false, via: [[-40, 20.6, 27], [-30, 20, 31]] });
    wire("3v3", esp("3V3"), UP, hole(12, 9), "wire-red", { lift: 18 });
    wire("gnd", esp("GND2"), UP, hole(12, 10), "wire-black", { lift: 21 });
    wire("vm", sc.anchor("pack", "lead+"), [1, 0, 0], hole(16, 3), "wire-red", { r: 0.7, lift: 4, out: [6, 4], rise: false, via: [[17, -40, 10]] });
    wire("vm-gnd", sc.anchor("pack", "lead-"), [1, 0, 0], hole(16, 4), "wire-black", { r: 0.7, lift: 7, out: [10, 4], rise: false, via: [[24, -46, 12]] });
    const socket = sc.anchor("motor", "socket");
    ["wire-black", "wire-green", "wire-red", "wire-blue"].forEach((m, i) => {
      const a = [socket[0] - 1.5, socket[1] - 3.75 + i * 2.5, socket[2]];
      wire(`coil${i}`, a, [-1, 0, 0], hole(17, 5 + i), m, { r: 0.4, lift: 3, out: [3, 3], rise: false });
    });
  },
  stills: [{ name: "fig-steps", t: 2.2 }],
  still: 2.2,
  video: { from: 0, to: 9 },
};
