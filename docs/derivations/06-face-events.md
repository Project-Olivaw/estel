# 06 Face events: when the robot blinks, emotes and chirps

The optional voice and eyes ([08 Voice and eyes](../08-voice-and-eyes.md)) react to what the robot
does. This page derives the few numbers that decide it: when a push counts as a push, when the robot
is parked on its arms, and how the robot's speed, turn and tilt become the kits' telemetry. The
code is `firmware/estel-face`; its tests assert the worked numbers below
(`firmware/estel-face/tests/worked.rs`). There is no Python twin: the simulator does not model the
face, and nothing here feeds the control loop.

Every threshold is a design value from the model and the simulator. None was measured.

## 1. A push is a jump in tilt rate

A horizontal impulse $P$ (N s) on the body, $h$ above the axle, lasting a few milliseconds. Over so
short a push the wheels have not answered yet (the controller is one period behind, and the motors
set the wheel acceleration, not a torque), so $u = 0$ and equation (13) of
[01 The model](01-model.md) integrated over the push gives the jump in tilt rate:

$$\Delta\dot\theta = \frac{P\,(r + h)}{D_0}, \qquad D_0 = J + 2 m_b l r + M r^2 \tag{1}$$

(the $\cos\theta$ is 1 near upright; $D_0$ is the denominator of equation (8) there).

**Worked, example robot** ([README](README.md)): $M = m_b + m_w + I_w/r^2 = 1.0 + 0.1 +
1.5\text{e-}4/0.045^2 = 1.17407$ kg, so

$$D_0 = 2.0\text{e-}3 + 2(1.0)(0.03)(0.045) + 1.17407(0.045)^2 = 7.0775\text{e-}3 \text{ kg m}^2$$

and the standard push of the simulator ($P = 0.25$ N s at $h = 0.08$ m):

$$\Delta\dot\theta = \frac{0.25 \times 0.125}{7.0775\text{e-}3} = 4.415 \text{ rad/s}$$

**This robot** ([numbers](numbers.md): $J = 2.381\text{e-}3$, $m_b = 1.056$, $l = 0.0268$,
$M = 1.249$, $r = 0.045$): $D_0 = 7.457\text{e-}3$ kg m², and the same push gives 4.19 rad/s. The
simulator, with the controller acting during the 20 ms push, predicts a peak of 3.87 rad/s (LQR) and
4.05 rad/s (PID); the peak scales with $P$ (0.77 rad/s at 0.05 N s).

### What else moves the tilt rate

From the same simulator (EKF, sensor noise, one period of delay):

| Situation | Peak tilt rate, LQR | PID |
| --- | --- | --- |
| Balancing on the spot, 10 s | 0.069 rad/s | 0.062 rad/s |
| Full stick forward (0.5 m/s) and stop | 0.50 rad/s | 0.53 rad/s |
| Standard push, 0.25 N s | 3.87 rad/s | 4.05 rad/s |

### The threshold

$$\dot\theta_{push} = 1.0 \text{ rad/s}$$

Twice the driving peak, fourteen times the standing peak. By (1) the smallest push it catches is

$$P_{min} = \frac{\dot\theta_{push}\, D_0}{r + h} = \frac{1.0 \times 7.0775\text{e-}3}{0.125} = 0.0566 \text{ N s}$$

on the example robot (0.0597 N s on this one): about a quarter of the standard push. The
simulator, where the controller already answers during the push, needs a little more: its peaks are
15.5 rad/s per N s (LQR), so 0.065 N s. A push is
counted once: the detector re-arms when the rate falls below half the threshold, 0.5 rad/s. It runs
only while balancing; a fall is the safety layer's tilt cut-out, a different event.

The face task samples the core every 20 ms (section 4). In the simulator a push of 0.1 N s keeps the rate
above 1 rad/s for 40 ms (LQR) and 32 ms (PID), longer than one sample; at 0.08 N s it is 12 to
20 ms and may fall between two samples. A missed small push costs nothing but a missed "huh?".

## 2. Parked on its arms

With the Lantern shell, the robot rests forward on its hands at 56.8 degrees and back on the
backpack's skid at 53.7 degrees (CAD, [stage D](../design/2026-12-redesign-d.md)). The motors are
off then: either the tilt cut-out stopped them, or it was stopped and leant over by hand.

Parked: not balancing, the tilt between the cut-out (45 degrees, 0.785 rad, `tilt_cutoff_deg`) and
75 degrees (1.309 rad), and still (tilt rate under the engage limit, 0.35 rad/s) for 1 s. The
window is wide because the rest angles are CAD values `[measure]`; 75 degrees leaves room above
both and below lying flat (90). Forward (positive tilt) is on the arms; backward on the backpack.

**Worked:** at 56.8 degrees $\theta = 56.8\,\pi/180 = 0.9913$ rad, inside $[0.785, 1.309]$; at
53.7 degrees back, $-0.9372$ rad, inside by its magnitude. Upright (0.05 rad) and lying flat
(1.571 rad) are outside.

Leaving the window by more than 0.05 rad (about 3 degrees, so the estimator's noise does not
flicker it) is "unparked": somebody picked it up.

## 3. The kits' telemetry

Both kits take shares of a top value in per-mille and angles in hundredths of a degree.

**Speed.** The commanded speed after the reference shaping (`Status::speed_ref_m_s`, smooth, free
of the balancing jitter) over the top driving speed, `drive_speed_m_s` = 0.5 m/s:

$$s = \mathrm{clamp}\!\left(1000\,\frac{v_{ref}}{v_{drive}}, \pm 1000\right) \tag{2}$$

Worked: $v_{ref} = 0.25$ m/s gives 500; full stick, 0.5 m/s, gives 1000 (the eyes squint fully).

**Turn.** The wheels' half speed difference $d$ makes a yaw rate $\dot\psi = 2d / b$ ($b$ the track,
0.17 m), positive to the robot's left (the right wheel faster). Over the top driving yaw rate,
`drive_yaw_rad_s` = 2.0 rad/s:

$$t = \mathrm{clamp}\!\left(1000\,\frac{2d/b}{\dot\psi_{drive}}, \pm 1000\right) \tag{3}$$

The telemetry frame carries the wheels as per-mille of the speed limit (1.2 m/s), so
$d = (R - L)/2 \times 1.2/1000$ m/s. Worked: full stick left, $\dot\psi = 2.0$ rad/s, needs
$d = 2.0 \times 0.17 / 2 = 0.17$ m/s, which the frame shows as $L = -142$, $R = +142$ (rounded from
141.7). Back through (3): $d = 142 \times 1.2/1000 = 0.1704$ m/s, $t = 1000 \times
(2 \times 0.1704/0.17)/2.0 = 1002$, clamped to 1000. The gaze swings fully into the turn.

**Tilt.** $\theta$ in hundredths of a degree, $c = \theta \times 18000/\pi$: 0.10 rad is 573. The
eyes look down as the robot leans into a start.

**Battery.** The phone's percentage (a straight line from the cut-off to full, not a state of
charge) times ten; 1000 when no pack is on the divider (USB alone), so a robot on the bench does
not look tired. Worked: 11 775 mV with the cut-off at 10 500 and full at 13 050 is
$100 \times 1275/2550 = 50$ percent, 500 per-mille.

## 4. Timing

The face reads the core 50 times a second (every 20 ms). The edges it reacts to last longer than
that (a mode change latches; a battery state is held for 2 s before it counts; a park for 1 s), so
50 Hz misses none of them, and it costs the control loop nothing (it runs on the other core: see
[08 Voice and eyes](../08-voice-and-eyes.md)).

The eyes task takes one cue per 40 ms frame, and a newer cue replaces one not picked up yet. When
one reading produces two (a rest change and a reaction), the second is held back 50 ms, longer than
a frame, so the eyes see both.
