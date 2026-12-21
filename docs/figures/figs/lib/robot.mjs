// Péndulo drawn for the figures: the frame of hardware/params.toml in the body frame, tilted about the
// axle. Every body part is a prism along y (the axle), so it turns with the tilt; the wheels are
// turned parts on the axle. Sizes in mm from params.toml and the CAD (hardware/cad/dims.py).
import * as k from "../../kit/vendor/anatomy/kit/iso-kit.mjs";
import * as G from "../../kit/vendor/anatomy/kit/lathe.mjs";
import { builder } from "../../kit/core/part.mjs";
import * as g from "../../kit/core/geo.mjs";

export const AXLE_Z = 45; // wheel radius: the axle's height above the floor
export const FRAME = { halfDepth: 38, plateIn: 65, plateOut: 70, wheelIn: 73, wheelW: 24, plateLow: -23, plateTop: 107 };
const RAD = Math.PI / 180;

const rect = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
const chamfered = (x0, x1, z0, z1, c) => [[x0 + c, z0], [x1 - c, z0], [x1, z0 + c], [x1, z1 - c], [x1 - c, z1], [x0 + c, z1], [x0, z1 - c], [x0, z0 + c]];

/**
 * opts: { x (axle, world mm), th (tilt, rad, forward positive), phi (wheel angle, rad), lit }.
 * Anchors: `bumper:front`, `bumper:back` (the bumpers' outer faces at mid height), `top`.
 */
export function robot(P, opts = {}) {
  const { x = 0, th = 0, phi = 0, lit = false } = opts;
  const b = builder(P, { at: [0, 0, 0] }, opts.name ?? "robot");
  const c = Math.cos(th);
  const s = Math.sin(th);
  const W = ([bx, bz]) => [x + bx * c + bz * s, AXLE_Z - bx * s + bz * c];
  const at = (bx, y, bz) => { const [wx, wz] = W([bx, bz]); return [wx, y, wz]; };
  // A body-frame polygon (bx, bz) as a prism from y0 to y1; the bar's cross-section is (-dx, dz).
  const slab = (poly, y0, y1, style, opt = {}) => {
    const pts = poly.map((q) => { const [wx, wz] = W(q); return [-(wx - x), wz - AXLE_Z]; });
    return b.bar([x, y0, AXLE_Z], [0, 1, 0], pts, 0, y1 - y0, style, opt);
  };
  const F = FRAME;
  const wheel = (side) => {
    const sg = side === "L" ? 1 : -1;
    const y0 = sg * F.wheelIn;
    const dir = [0, sg, 0];
    // the motor's shaft between the plate and the hub: what holds the wheel to the body
    b.mat("steel", () => b.turned([x, sg * F.plateOut, AXLE_Z], dir, [[0, 2.5], [F.wheelIn - F.plateOut, 2.5]], { tone: "mid", name: `shaft-${side}` }));
    b.mat("rubber", () => b.turned([x, y0, AXLE_Z], dir, [[2, 41], [2, 43.6], [3.2, 45, 1], [20.8, 45, 1], [22, 43.6], [22, 41]], { tone: "mid", name: `tyre-${side}` }));
    b.mat("print-black", () => {
      const A = b.turned([x, y0, AXLE_Z], dir, [[0, 42.5], [1.6, 42.5], [1.6, 41], [22.4, 41], [22.4, 40], [22.5, 11], [26, 11, 1], [26.5, 10]], { tone: "mid", name: `wheel-${side}` });
      if (side !== "L") return;
      const face = 22.5;
      const holes = [0, 1, 2, 3, 4].map((i) => {
        const a = phi + (i * 2 * Math.PI) / 5;
        const H = G.frameAlong(G.pointOf(A, face, 26, a), dir);
        return G.circleOf(H, 0.02, 7.5, P, 36);
      }).join("");
      b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${holes}"/>`).line(holes, { tone: "lo" });
      const hub = G.circleOf(A, 26.5, 1.25, P, 20);
      b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${hub}"/>`);
    });
  };
  const plate = (side) => {
    const sg = side === "L" ? 1 : -1;
    const [y0, y1] = side === "L" ? [F.plateIn, F.plateOut] : [-F.plateOut, -F.plateIn];
    b.mat("print-white", () => slab(chamfered(-F.halfDepth, F.halfDepth, F.plateLow, F.plateTop, 5), y0, y1, { tone: "hi", name: `plate-${side}` }));
    if (side !== "L") return;
    const yf = sg * F.plateOut + 0.02;
    const slot = [];
    for (let i = 0; i <= 24; i++) slot.push(at(12 + 8 * Math.cos(-Math.PI / 2 + (i * Math.PI) / 24), yf, 82 + 8 * Math.sin(-Math.PI / 2 + (i * Math.PI) / 24)));
    for (let i = 0; i <= 24; i++) slot.push(at(-12 + 8 * Math.cos(Math.PI / 2 + (i * Math.PI) / 24), yf, 82 + 8 * Math.sin(Math.PI / 2 + (i * Math.PI) / 24)));
    const d = k.pathOf(slot.map((q) => k.iso(q, P)), true);
    b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${d}"/>`).line(d, { tone: "lo" });
    const screws = [[-32, 23], [32, 23], [-32, 66], [32, 66], [-32, 101], [32, 101], [-15.5, -15.5], [15.5, -15.5], [-15.5, 15.5], [15.5, 15.5]];
    b.mat("steel", () => b.dotsAt(screws.map(([bx, bz]) => at(bx, yf, bz)), { size: 1.5, tone: "mid" }));
  };
  const inner = F.plateIn;
  const motor = (side) => {
    const [y0, y1] = side === "L" ? [25, inner] : [-inner, -25];
    b.mat("black-alu", () => slab(chamfered(-21.15, 21.15, -21.15, 21.15, 4.6), y0, y1, { tone: "mid", name: `motor-${side}` }));
  };
  wheel("R");
  plate("R");
  motor("R");
  motor("L");
  b.mat("print-white", () => slab(rect(-F.halfDepth, F.halfDepth, 26, 29), -inner, inner, { tone: "mid", name: "tray" }));
  b.mat("black", () => slab(rect(-16.5, 16.5, 29, 50), -52.5, 52.5, { tone: "mid", name: "battery" }));
  b.mat("print-white", () => slab(rect(-F.halfDepth, F.halfDepth, 60, 63), -inner, inner, { tone: "mid", name: "deck" }));
  for (const yr of [-40, 40]) b.mat("print-white", () => slab(rect(-30, 30, 63, 67), yr - 1.2, yr + 1.2, { tone: "mid", name: "rib" }));
  b.mat("pcb-green", () => slab(rect(-35, 35, 67, 68.6), -45, 45, { tone: "mid", name: "board" }));
  // modules on female headers: the ESP32 at the back, the two drivers at the front
  for (const [x0, x1, y0, y1, top, mask] of [[-33.5, -5, -8, 43.5, 1.6, "pcb-black"], [14, 29.3, 12, 32.4, 1.6, "pcb-black"], [14, 29.3, -32.4, -12, 1.6, "pcb-black"]]) {
    for (const hx of [x0 + 1.25, x1 - 1.25]) b.mat("black", () => slab(rect(hx - 1.25, hx + 1.25, 68.6, 77.1), y0 + 4, y1 - 4, { tone: "lo", name: "header" }));
    b.mat(mask, () => slab(rect(x0, x1, 77.1, 77.1 + top), y0, y1, { tone: "mid", name: "module" }));
  }
  b.mat("tin", () => slab(rect(-30, -9, 78.7, 81.8), 13, 31, { tone: "hi", name: "can" }));
  for (const [y0, y1] of [[17, 27], [-27, -17]]) b.mat("steel", () => slab(rect(17, 26.3, 78.7, 86.7), y0, y1, { tone: "hi", name: "sink" }));
  b.mat("print-orange", () => slab(rect(-F.halfDepth, F.halfDepth, 101, 107), -inner, inner, { tone: "hi", lit, name: "top" }));
  b.mat("black", () => slab(rect(-2.5, 10.5, 107, 109), -10, 10, { tone: "mid", name: "switch" }));
  for (const sg of [-1, 1]) b.mat("rubber", () => slab(rect(sg > 0 ? 29 : -42, sg > 0 ? 42 : -29, 107, 113), -F.plateOut, F.plateOut, { tone: "mid", name: sg > 0 ? "bumper-front" : "bumper-back" }));
  plate("L");
  wheel("L");
  b.anchor("bumper:back", at(-42, 0, 110)).anchor("bumper:front", at(42, 0, 110)).anchor("top", at(0, 0, 113));
  return b.done();
}

export const deg = (rad) => rad / RAD;
