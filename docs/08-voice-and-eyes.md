# 08 Voice and eyes

The Lantern shell's head frames two 0.96 inch OLEDs; this page is the firmware behind them, and a
droid voice on a passive buzzer. Both come from two kits shared by every Olivaw robot:
[olivaw-eyes](https://github.com/Project-Olivaw/olivaw-eyes) (soft pill eyes that blink, glance and
emote) and [olivaw-voice](https://github.com/Project-Olivaw/olivaw-voice) (chirps and trills per
mood). With them the robot blinks while it balances, looks into its turns, goes dizzy when it falls
and greets the phone.

**Status: built and tested on a computer. Never flashed, never wired, never seen or heard on the
robot.** The decisions are host-tested (`firmware/estel-face`), the firmware compiles with and
without the face, and the default build is the bare robot's, unchanged.

## What to add

| Part | Where | Note |
| --- | --- | --- |
| Two SSD1306 0.96 inch OLED, I2C | The visor, manual step F9 | The right eye's address resistor moved: 0x3D. Left stays 0x3C |
| A passive buzzer: KY-006 module or a bare 12085 (16 ohm) | In the optional `voice_box`, inside the head behind the slot grille on its right side | Passive, not active: an active one plays one fixed tone |
| NPN transistor (2N2222, S8050 or BC337), 1N4148 diode, 33 ohm, 1 kohm, 10 kohm | On the prototype board, near the ESP32 | The buzzer stage of olivaw-voice ([02 Buzzer](https://github.com/Project-Olivaw/olivaw-voice/blob/master/docs/02-buzzer.md)) |

The connections are in [02 Wiring](02-wiring.md). Measure the bare buzzer before wiring it: 10 to
50 ohm across its pins is a magnetic element, which needs the diode; open is a piezo, which wants
1 kohm across it instead.

The Lantern shell has a place for it: the optional `voice_box` (black PLA+, about 8 g) glues inside
the head, behind the five-slot grille on its right side. Its rimmed seat takes a KY-006 module of
about 18.5 x 15 mm `[measure]`, buzzer towards the grille; a bare 12085 has no seat of its own. The
box also has a pocket for the 1 W 8 ohm speaker, which this firmware does not drive yet. It is
outside the mass model: weigh it with its parts before fitting it. Details in the
[bill of materials](../hardware/bom.md).

## Build and flash

Both features are off by default; each works alone.

```bash
. ~/export-esp.sh
cd firmware/estel-fw
cargo build --release --features eyes,voice    # or --features eyes, or --features voice
cargo run --release --features eyes,voice      # flash and open the monitor (03 Flash)
```

The first build fetches the two kits from GitHub, pinned to one commit each in the `Cargo.toml`
files. Besides the usual lines the log should say:

```text
face: running on the second core
eyes: I2C1 on GPIO18/19, 0x3C and 0x3D, swap true
voice: buzzer on GPIO4 (LEDC timer 1, channel 2)
face: Boot
```

(the format the firmware prints, not a recorded log).

With no OLED or no buzzer connected nothing breaks: a display that does not answer is probed again
every 3 s, the buzzer toggles a pin nobody listens to.

## The console

| Command | What it does |
| --- | --- |
| `voice off`, `voice on` | Mute the voice, or not. Until the next boot (the robot keeps no settings) |
| `eyes off`, `eyes on` | Blank the displays, or not |
| `eyes swap` | Exchange the two displays (which one is the robot's left eye) |
| `eyes test` | The curious look, which opens one eye wider: the check for left and right |
| `face` | Each kit: on or off, which displays answer, frames, bus time, the longest wake-up of its task |

None of them starts with `s`, so a mistyped stop is still a stop: the core's commands are read
first and the face only sees a line the core did not know.

## What it reacts to

The face task reads the core 50 times a second and reacts to edges, never to levels. The numbers
(when a push is a push, when it is parked) are derived in
[derivations/06](derivations/06-face-events.md).

| When | Voice (mood) | Eyes |
| --- | --- | --- |
| Boot (motors disabled) | boot | boot, then awake |
| It starts balancing | affirmative | affirmative |
| Stopped by its owner while armed | curious | curious |
| Balancing on the spot | a chatter every 20 to 60 s | blinks, glances, now and then a curious, thinking or happy look; follows the chatter |
| Pushed (tilt rate past 1 rad/s while balancing) | curious | surprised |
| Fall: the tilt cut-out | fall | dizzy (spiral eyes) |
| The other cut-outs (no IMU, speed limit held) | alarmed | alarmed |
| Parked on its arms or backpack (motors off, 45 to 75 degrees, still for 1 s) | nothing | sleepy, asleep after a while |
| Picked up off the stand | nothing | awake |
| Battery under the warning voltage for 2 s | low battery | low battery, then drooping lids |
| A minute of balance since it started | happy | happy |
| Phone connects / disconnects | greeting / negative | greeting / negative |
| Battery under the cut-off for 2 s | shutdown | shutdown, then dark |
| Driving and turning | pitch rises with speed | gaze into the turn, eyes narrow with speed, look down as it leans |

The eyes follow the voice: one event gives one mood in both. When the voice is muted or stays
quiet (a cooldown, something more important playing), the eyes answer the same event alone. The
push is the one place the two differ: the face has a surprised look and the voice answers with its
nearest, a rising curious chirp.

## Why it cannot slow the balance down

All of the robot's other tasks share one executor with the control loop on the first core, and a
task can delay a control period by as long as it runs between two waits. The eyes render a page of
pixels between waits; how long that takes on this chip has not been measured. So:

1. **The face has the second core.** The firmware starts the ESP32's second core with its own
   executor, and the face task, the eyes and the buzzer run there. Their I2C interrupt is bound to
   that core too. The first core runs the same tasks as without the face.
2. **Nothing waits for the face.** The face task posts to two links of atomics and signals and
   never waits for an answer. The control task does not know the face exists.
3. **One short lock.** The face reads the core through the same mutex as the other tasks, once
   every 20 ms, for one copy of the status. The control task can wait for that copy, as it can for
   any other task's.
4. **Its own bus.** The eyes are alone on the second I2C controller (GPIO18, 19); the IMU is alone
   on the first (GPIO21, 22). A slow display cannot delay an IMU read.

`scripts/check_face.py` (run by `scripts/verify.sh`) checks these from the source: the control
task and the core name nothing of the face, the face's tasks are spawned only on the second core,
`main.rs` touches it only to start it, the buses are different, and the face task holds the core's
mutex for one copy without waiting inside it. What the source cannot show is measured on the bench.

## On the bench

Before the robot, the kits' own bench firmware on a bare DevKit: olivaw-eyes'
[05 Bench](https://github.com/Project-Olivaw/olivaw-eyes/blob/master/docs/05-bench.md) prints the
eyes task's longest wake-up every 10 s; olivaw-voice's
[07 Bench](https://github.com/Project-Olivaw/olivaw-voice/blob/master/docs/07-bench.md) prints the
voice task's (`# longest voice wake-up so far`). Then on the robot,
motors unpowered first:

1. Flash with `--features eyes,voice`. The log shows the three lines above; the eyes boot and the
   buzzer chirps.
2. `face`: both displays `answers`, frames counting up.
3. `eyes test`: one eye opens wider. Compare with the kit's preview of the curious look
   (`previews/pair-white/curious.gif` in olivaw-eyes). If the robot shows it on the other side,
   `eyes swap` and test again. Write down which it was: the default (`swap true`) assumes the
   wiring table's "left" (0x3C) is the robot's own left, which is the viewer's right.
4. Disarmed, lay the robot on its hands: sleepy eyes after a second, awake again when it is
   stood up. The fall (dizzy eyes and the fall sound) comes from the tilt cut-out, which happens
   only while balancing: see it at the first balance with the shell, on the tether of
   [04 Bring-up](04-bring-up.md) step 7.
5. `face` again after a few minutes of everything: the eyes task's longest wake-up (and the
   buzzer's). On the second core it delays nothing on the first, but it is the number that says
   whether the eyes could ever share an executor; write it here.
6. With motor power, `log on` while it balances, with and without `eyes off` / `voice off`: the
   standing tilt RMS should not change. That is the end-to-end proof that the face costs the loop
   nothing.

## Size

From `xtensa-esp32-elf-size` on the release builds (flash: everything stored in the image; RAM:
`.data` and `.bss`, of which 16 KiB is the second core's stack):

| Build | Flash | RAM | Main stack left |
| --- | --- | --- | --- |
| default | 397 521 B | 51 720 B | 78 588 B |
| `--features eyes` | 446 629 B (+49 108) | 72 896 B (+21 176) | 57 412 B |
| `--features voice` | 433 237 B (+35 716) | 71 276 B (+19 556) | 59 032 B |
| `--features eyes,voice` | 475 493 B (+77 972) | 75 796 B (+24 076) | 54 504 B |

## What is not here

- **The amplifier path** (olivaw-voice's PAM8403 and speaker, a one-bit stream on I2S0): not
  ported. Its wake-up is estimated at 100 to 300 us `[measure]`, borderline next to a 4 ms control
  period on a shared executor. On the second core that worry goes away, but the I2S DMA set-up
  differs between esp-hal 1.2.2 (the kit's) and 1.1.2 (this robot's) and has to be adapted and
  compiled here (olivaw-voice `docs/06-firmware.md`). Do it after the buzzer works, as a separate
  feature.
- **A stored setting.** The robot keeps nothing in flash; `voice off` and `eyes swap` last until
  the next boot. Once the left/right question is settled, change the default in
  `firmware/estel-fw/src/face/eyes.rs`.
- **The buzzer's pin in `params.toml`.** GPIO4 is a constant in `estel-board` (checked at compile
  time against every pin in `params.toml`), so the default build's generated files did not change.
  It belongs in `[pins]` with the wiring diagram the next time the parameters are regenerated.

## Open points

- Which display is the robot's left: step 3 above.
- The eyes task's longest wake-up and bus time per frame: step 5.
- Whether starting the second core sits well with the Bluetooth stack on the first (esp-rtos
  supports it; this firmware has not run): if BLE misbehaves with the face built in and not
  without, that is the first suspect.
- The second core's stack (16 KiB) is a generous guess; the stack guard catches an overflow.
- Buzzer element (magnetic or piezo), its loudness through the shell, and whether it is audible
  over the steppers' whine.
- olivaw-eyes' `Director::follow` sits behind a feature that points at a sibling checkout and
  cannot be used from a git dependency; `estel-face` does the same through the director's public
  calls (`reaction::follow`, which keeps the eyes' own 300 ms cooldown). When the kit makes that
  feature reachable from git, switch to it.
