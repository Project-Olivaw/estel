//! Edges in the robot's state: each reading of the core compared with the one before.
//!
//! Events are edges, never levels: "fell" once when the cut-out happens, not every reading while
//! the robot lies on its arms. The thresholds are derived in `docs/derivations/06-face-events.md`.

use estel_core::{Fault, Mode};
use estel_params as params;

use crate::Snapshot;
use crate::happening::{Happening, Happenings, thresholds};

use thresholds::{
    BATTERY_HOLD_MS, HAPPY_AFTER_MS, PARK_HOLD_MS, PARK_MARGIN_RAD, PARK_MAX_RAD, PARK_MIN_RAD,
    PUSH_RATE_RAD_S, PUSH_REARM_RAD_S, STILL_RATE_RAD_S,
};

/// Remembers the last reading and the timers of the held states.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Observer {
    last: Option<Snapshot>,
    engaged_at_ms: Option<u32>,
    happy_done: bool,
    push_armed: bool,
    park_since_ms: Option<u32>,
    parked: bool,
    low: Latch,
    empty: Latch,
}

impl Default for Observer {
    fn default() -> Self {
        Self::new()
    }
}

/// True once `since` has been held for `hold_ms`.
fn held(since: Option<u32>, now_ms: u32, hold_ms: u32) -> bool {
    since.is_some_and(|at| now_ms.wrapping_sub(at) >= hold_ms)
}

impl Observer {
    /// Nothing seen yet: the first reading is the boot.
    #[must_use]
    pub const fn new() -> Self {
        Self {
            last: None,
            engaged_at_ms: None,
            happy_done: false,
            push_armed: true,
            park_since_ms: None,
            parked: false,
            low: Latch::new(),
            empty: Latch::new(),
        }
    }

    /// Whether the robot is resting on a stand now.
    #[must_use]
    pub const fn parked(&self) -> bool {
        self.parked
    }

    /// The edges between the last reading and this one.
    pub fn observe(&mut self, s: &Snapshot) -> Happenings {
        let mut out = Happenings::default();
        let now = s.now_ms;
        let Some(last) = self.last.replace(*s) else {
            out.push(Happening::Boot);
            self.held_states(s, &mut out);
            return out;
        };
        self.mode_edges(last.mode, s, &mut out);
        if s.mode == Mode::Balancing {
            let rate = s.rate_rad_s.abs();
            if self.push_armed && rate >= PUSH_RATE_RAD_S {
                self.push_armed = false;
                out.push(Happening::Pushed);
            } else if rate < PUSH_REARM_RAD_S {
                self.push_armed = true;
            }
            if !self.happy_done && held(self.engaged_at_ms, now, HAPPY_AFTER_MS) {
                self.happy_done = true;
                out.push(Happening::Happy);
            }
        }
        if s.linked != last.linked {
            out.push(if s.linked {
                Happening::Connected
            } else {
                Happening::Disconnected
            });
        }
        self.held_states(s, &mut out);
        out
    }

    fn mode_edges(&mut self, before: Mode, s: &Snapshot, out: &mut Happenings) {
        if before == s.mode {
            return;
        }
        match s.mode {
            Mode::Balancing => {
                self.engaged_at_ms = Some(s.now_ms);
                self.happy_done = false;
                self.push_armed = true;
                out.push(Happening::Engaged);
            }
            Mode::Fault(Fault::Tilt) => out.push(Happening::Fell),
            Mode::Fault(_) => out.push(Happening::CutOut),
            Mode::Disarmed if matches!(before, Mode::Standby | Mode::Balancing) => {
                out.push(Happening::Stopped);
            }
            Mode::Disarmed | Mode::Standby => {}
        }
        if s.mode != Mode::Balancing {
            self.engaged_at_ms = None;
        }
    }

    /// States that count only once held: parked, low battery, empty battery.
    fn held_states(&mut self, s: &Snapshot, out: &mut Happenings) {
        let now = s.now_ms;
        let tilt = s.tilt_rad.abs();
        let in_window = s.mode != Mode::Balancing
            && (PARK_MIN_RAD..=PARK_MAX_RAD).contains(&tilt)
            && s.rate_rad_s.abs() < STILL_RATE_RAD_S;
        let left_window = s.mode == Mode::Balancing
            || tilt < PARK_MIN_RAD - PARK_MARGIN_RAD
            || tilt > PARK_MAX_RAD + PARK_MARGIN_RAD;
        if self.parked {
            if left_window {
                self.parked = false;
                self.park_since_ms = None;
                out.push(Happening::Unparked);
            }
        } else if in_window {
            let since = *self.park_since_ms.get_or_insert(now);
            if now.wrapping_sub(since) >= PARK_HOLD_MS {
                self.parked = true;
                out.push(Happening::Parked {
                    forward: s.tilt_rad > 0.0,
                });
            }
        } else {
            self.park_since_ms = None;
        }

        if self.low.update(s.battery_low, now) {
            out.push(Happening::LowBattery);
        }
        if self.empty.update(s.battery_empty, now) {
            out.push(Happening::Shutdown);
        }
    }
}

/// A level held for [`BATTERY_HOLD_MS`] gives one edge; it can fire again only after the level
/// has gone away (a new pack, or a sag that recovered) and come back.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Latch {
    since_ms: Option<u32>,
    said: bool,
}

impl Latch {
    const fn new() -> Self {
        Self {
            since_ms: None,
            said: false,
        }
    }

    fn update(&mut self, level: bool, now_ms: u32) -> bool {
        if !level {
            *self = Self::new();
            return false;
        }
        let at = *self.since_ms.get_or_insert(now_ms);
        if !self.said && now_ms.wrapping_sub(at) >= BATTERY_HOLD_MS {
            self.said = true;
            return true;
        }
        false
    }
}

// The parking window must sit above the cut-out and below lying flat.
const _: () = assert!(PARK_MIN_RAD < PARK_MAX_RAD && PARK_MAX_RAD < core::f32::consts::FRAC_PI_2);
const _: () = assert!(PUSH_RATE_RAD_S > params::ENGAGE_RATE_RAD_S);
