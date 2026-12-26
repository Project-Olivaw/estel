<a href="https://github.com/Project-Olivaw"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/olivaw-lockup-project-dark.png">
  <img src="docs/brand/olivaw-lockup-project-light.png" alt="Project Olivaw" width="300">
</picture></a>

# E.S.T.E.L.

> **Experimental Self-balancing Two-wheeled Electronic Lifeform.** A two-wheel robot that balances
> on stepper motors, with the control derived on paper before it was written: a PID cascade and an
> LQR on the same robot, and three tilt filters compared on one recording.

![ESTEL with its Lantern shell, rendered from the CAD (not built yet)](docs/manual/img/hero-shell-color.png)

The robot is built twice: first the bare frame ([picture](docs/manual/img/hero.png)), which is brought
up, balanced and measured, then the Lantern shell bolted on top: a faceted white torso with hex-lattice
panes and an orange band, a visor head with two OLED eyes behind ice-blue lens hoods, arms with
pauldrons that are the forward parking stand, a backpack that is the backward one
([design](docs/design/2026-12-redesign-d.md), [print files](hardware/print/PRINT.md), manual chapter F). One value in `hardware/params.toml`
(`[shell] fitted`) says which of the two the gains are computed for.

Part of [Project Olivaw](https://github.com/Project-Olivaw) (roadmap project P1). Formerly Péndulo:
see [Name](#name).

**Status: designed and simulated. Not built yet.** The frame has not been printed, the motors and
drivers have not been bought, and the firmware has been compiled and tested on a computer but has
never run on a board. Every number in this repository is a design value or a simulator prediction,
and every size marked `[measure]` in [`hardware/params.toml`](hardware/params.toml) is a typical
value waiting for a caliper.

## What is here

| Path | What |
| --- | --- |
| [`docs/00-overview.md`](docs/00-overview.md) | Start here. The guide: [parts](docs/01-parts.md), [wiring](docs/02-wiring.md), [flash](docs/03-flash.md), [bring-up](docs/04-bring-up.md), [simulate](docs/05-simulate.md), [tune](docs/06-tune.md), [troubleshooting](docs/07-troubleshooting.md), [voice and eyes](docs/08-voice-and-eyes.md) |
| [`docs/derivations/`](docs/derivations/README.md) | The maths, with worked numbers: [model](docs/derivations/01-model.md), [PID](docs/derivations/02-pid.md), [LQR](docs/derivations/03-lqr.md), [tilt filters](docs/derivations/04-tilt-filters.md), [steps](docs/derivations/05-steps.md), and the [numbers for this robot](docs/derivations/numbers.md) |
| [`docs/manual/`](docs/manual/README.md) | Assembly manual, every step with a picture ([PDF](docs/manual/estel-assembly-manual.pdf)) |
| [`docs/figures/`](docs/figures/figures.mjs) | Three live figures from the model: [the push](docs/manual/img/fig-balance.png), [step pulses](docs/manual/img/fig-steps.png), [the tilt filter](docs/manual/img/fig-tilt.png) |
| [`docs/papers/`](docs/papers/README.md) | What to read next, grouped by question |
| [`hardware/params.toml`](hardware/params.toml) | Every dimension, limit and tuning target: one source of truth |
| [`hardware/bom.md`](hardware/bom.md) | Parts: owned, in transit, to print, to buy |
| [`hardware/cad/`](hardware/cad/CAD_REPORT.md) | The CAD as code (CadQuery), STEP and STL, the mass report |
| [`hardware/print/`](hardware/print/PRINT.md) | Ready OrcaSlicer files, one per bed, in the order to print |
| [`hardware/schematics/`](hardware/schematics/wiring.png) | The wiring diagram, generated |
| [`sim/`](docs/05-simulate.md) | The model, the gain design and the predictions (Python, uv) |
| [`firmware/`](firmware/README.md) | Rust, `no_std`, Embassy: host-tested libraries and the ESP32 binary |
| [`video/`](video/README.md) | The tutorial video as a Remotion project ([storyboard](video/STORYBOARD.md), [shot list](video/SHOTLIST.md)) |
| [`scripts/verify.sh`](scripts/verify.sh) | Everything that can be checked without a robot |

## Print it

Open a file from [`hardware/print/`](hardware/print/PRINT.md) in OrcaSlicer, slice, upload, print. The settings are inside, for a
Creality Ender-3 V3 KE. [PRINT.md](hardware/print/PRINT.md) lists the beds in order, the test piece first. Sliced, not printed yet.

## The robot

| | |
| --- | --- |
| Size | bare frame: about 195 mm wide, 155 mm tall, 1.17 kg; with the shell: 224 mm wide, 244 mm tall, 1.45 kg; 90 mm wheels (from the CAD) |
| Controller | ESP32 DevKit V1 (ESP32-WROOM-32D), control loop at 250 Hz |
| Motors | 2 NEMA 17 steppers on TMC2209 drivers, configured over UART. **To buy** |
| Sensor | GY-6500 (MPU-6500), under the battery tray |
| Power | 3S LiPo (in transit), switch and 5 A fuse (**to buy**), MP1584EN buck for 5 V (owned) |
| Phone | [`olivaw-pilot`](https://github.com/Project-Olivaw/olivaw-pilot) over Bluetooth LE, unchanged |
| Face (optional) | With the Lantern shell: animated eyes on two OLEDs ([olivaw-eyes](https://github.com/Project-Olivaw/olivaw-eyes)) and a droid voice on a buzzer ([olivaw-voice](https://github.com/Project-Olivaw/olivaw-voice)), on the ESP32's second core; firmware features `eyes` and `voice`, off by default ([08](docs/08-voice-and-eyes.md)). Built, never seen or heard |

## What the simulator predicts

From [`numbers.md`](docs/derivations/numbers.md), for estimated masses and a guessed IMU noise.
These are the claims the build will be measured against.

![A push, PID and LQR](docs/images/sim-push.png)

- Both controllers recover from a 0.1 rad lean.
- Both take a push of about 0.33 N s before the motors run out of torque (the bare frame; with the
  shell, heavier and taller, the simulator says about 0.59 N s).
- With an uncorrected gyro bias, only the extended Kalman filter stays under the roadmap's
  0.5 degrees of tilt error while driving; standing still, both Kalman filters do and the
  complementary filter does not.

## Check it

```bash
./scripts/verify.sh
```

Regenerates the gains and checks they are committed, runs the simulator's tests, formats, lints
and tests the firmware, builds the ESP32 binary, rebuilds the CAD with its interference and torque
checks, checks the links in the docs and type-checks the video. Needs uv, Rust, the esp toolchain
(`espup`), pnpm.

## Name

E.S.T.E.L. stands for Experimental Self-balancing Two-wheeled Electronic Lifeform; in running text
it is ESTEL. Estel is Tolkien's Sindarin word for hope or trust, the name Aragorn was given as a
child, and a real Catalan word for star, which matches the stars on the Olivaw badge. The robot was
called Péndulo until December 2026 and this repository was `pendulo`: older links, commits and the
dated design write-ups use that name.

## Licence and credit

You may build it, change it, share it and sell it, under the [CERN Open Hardware Licence v2, permissive](LICENSE). In short, the licence itself decides:

- **Keep the credit.** The [`NOTICE`](NOTICE) stays with copies and with changed versions, and you add a line that says what you changed and when.
- **Products too.** Whoever gets a product made from this must be able to find that notice: on the product's page, in its manual or on the box.

The line to copy:

> Based on E.S.T.E.L. by Juan Manuel Young Hoyos, Project Olivaw: https://github.com/Project-Olivaw/estel

If you post a video or a remix, please put the line where people see it.

## Author

Juan Manuel Young Hoyos · [@Youngermaster](https://github.com/Youngermaster)
