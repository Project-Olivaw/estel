# Firmware

Rust, `no_std`, Embassy. Everything that decides something is in a library crate that is tested on
a computer; the two crates that touch hardware only read sensors, play pulses and call
`estel_core::Core`.

**Built for the ESP32. Never flashed.** The host tests pass; no line of this has run on a board.

| Crate | What | Tested on a computer |
| --- | --- | --- |
| `estel-params` | Constants generated from `hardware/params.toml` by `sim` (`uv run estel codegen`). Never edit `generated.rs` | compile-time asserts |
| `olivaw-estimation` | Tilt filters: complementary, Kalman, extended Kalman | worked examples from derivation 04, replay of `fixtures/filters.json` |
| `olivaw-control` | PID, the cascade, state feedback, reference shaping | worked examples from derivations 02 and 03, `fixtures/controllers.json` |
| `olivaw-tmc2209` | TMC2209 UART datagrams, CRC, registers, current setting | worked datagram from derivation 05, `fixtures/tmc2209.json` |
| `estel-stepper` | Wheel speed to step bursts, with no fraction of a step lost | `fixtures/stepper.json` |
| `estel-link` | The `olivaw-pilot` wire format: drive, control, telemetry | byte layouts pinned |
| `estel-imu` | MPU-6500 driver over `embedded-hal-async` I2C, mounting | a mock bus |
| `estel-core` | The state machine, the safety rules, the control tick | `tests/safety.rs` (the contract), `tests/closed_loop.rs` (the control code around a nonlinear model) |
| `estel-sitl` | Host only: the control tick behind stdin and stdout, one JSON line each way, for the simulation in `olivaw-twin` | the simulation's own tests |
| `estel-face` | The shell's face: edges in the robot's state (a push, a fall, parked on the arms, the phone) to olivaw-voice requests and olivaw-eyes cues. Its own workspace: the kits are git dependencies, behind features | `tests/worked.rs` (derivation 06), `tests/events.rs`, `tests/mapping.rs` |
| `estel-board` | Pins, I2C, ADC, RMT step outputs; with `eyes` or `voice`, the face's I2C1 and LEDC buzzer. Not in the workspace: Xtensa only | builds |
| `estel-fw` | The binary: tasks for control, drivers, console, Bluetooth, housekeeping; with `eyes` or `voice`, the face on the second core | builds, with and without the features |

The three `olivaw-*` crates carry nothing specific to this robot and are meant to move to a shared
repository once a second robot needs them.

## Commands

```bash
cargo test                                    # host crates
cargo clippy --all-targets -- -D warnings
cargo fmt --all --check

. ~/export-esp.sh                             # the esp toolchain, from espup
cd estel-fw && cargo build --release          # the ESP32 binary
cargo build --release --features eyes,voice   # with the shell's face (docs/08-voice-and-eyes.md)
cd ../estel-face && cargo test --all-features # the face's decisions
cargo run --release                           # flash and monitor (docs/03-flash.md)
```

## Timing

The control task runs every 4 ms. In one period it starts the step bursts decided in the previous
period (RMT, one memory block per motor), reads the IMU while they play, and decides the next
ones. So the wheels are one period behind the decision; the simulator assumes one period of
delay on top of that, and the gains keep a margin of seven.

With the features `eyes` or `voice` the face runs on the ESP32's second core, with its own
executor; the first core runs the same tasks as without it, and `scripts/check_face.py` checks
that the control task knows nothing of the face ([08 Voice and eyes](../docs/08-voice-and-eyes.md)).

## The safety contract

`estel-core/tests/safety.rs`. Motors are off at boot and in every fault. `stop` works from any
state. Arming is refused without IMU samples, a calibrated gyro, a battery above the cut-off and
both drivers configured. Balancing starts only when the robot is held upright and still. Tilt past
45 degrees, 20 ms without IMU data, or 0.4 s at the speed limit latch the motors off. A lost
phone link stops driving and keeps balancing. Never weaken a test to make a change pass.

## The ESP crate set

`esp-hal` 1.1.2 with `esp-rtos` 0.3.0, `esp-radio` 1.0.0-beta.0 and `trouble-host` 0.6.0: the set
`olivaw-fw` uses. The newer set (`esp-hal` 1.2.2, `esp-radio` beta.1, `trouble-host` 0.7) did not
link Bluetooth on the classic ESP32 when this was written. Move all `esp-*` crates together or not
at all.
