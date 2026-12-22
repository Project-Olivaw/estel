//! The observer: each happening once, at its edge, and only then.

use estel_core::{Fault, Mode};
use estel_face::thresholds::{BATTERY_HOLD_MS, HAPPY_AFTER_MS};
use estel_face::{Happening, Happenings, Observer, Snapshot};

const STEP_MS: u32 = 20;

/// A robot that drives the observer at 50 Hz and keeps every happening it saw, with its time.
struct Robot {
    o: Observer,
    s: Snapshot,
    seen: Vec<(u32, Happening)>,
}

impl Robot {
    fn new() -> Self {
        Self {
            o: Observer::new(),
            s: Snapshot::IDLE,
            seen: Vec::new(),
        }
    }

    fn run(&mut self, ms: u32, change: impl Fn(&mut Snapshot)) -> Vec<Happening> {
        let mut out = Vec::new();
        for _ in 0..ms / STEP_MS {
            change(&mut self.s);
            let h: Happenings = self.o.observe(&self.s);
            for x in h.iter() {
                self.seen.push((self.s.now_ms, x));
                out.push(x);
            }
            self.s.now_ms += STEP_MS;
        }
        out
    }
}

#[test]
fn boot_comes_once_with_the_first_reading() {
    let mut r = Robot::new();
    assert_eq!(r.run(2_000, |_| {}), vec![Happening::Boot]);
    assert_eq!(r.seen[0].0, 0);
}

#[test]
fn engage_stop_and_a_minute_of_balance() {
    let mut r = Robot::new();
    r.run(100, |_| {});
    assert!(r.run(100, |s| s.mode = Mode::Standby).is_empty());
    assert_eq!(r.run(100, |s| s.mode = Mode::Balancing), vec![Happening::Engaged]);
    assert_eq!(r.run(HAPPY_AFTER_MS, |_| {}), vec![Happening::Happy]);
    assert!(r.run(60_000, |_| {}).is_empty(), "happy once per engage");
    assert_eq!(r.run(100, |s| s.mode = Mode::Disarmed), vec![Happening::Stopped]);
    // Arming again and engaging makes it happy again a minute later.
    r.run(100, |s| s.mode = Mode::Standby);
    assert_eq!(r.run(100, |s| s.mode = Mode::Balancing), vec![Happening::Engaged]);
    assert_eq!(r.run(HAPPY_AFTER_MS, |_| {}), vec![Happening::Happy]);
}

#[test]
fn a_push_counts_once_and_only_while_balancing() {
    let mut r = Robot::new();
    r.run(100, |s| s.mode = Mode::Balancing);
    assert!(
        r.run(1_000, |s| s.rate_rad_s = 0.6).is_empty(),
        "driving rates are not pushes"
    );
    assert_eq!(r.run(200, |s| s.rate_rad_s = -2.5), vec![Happening::Pushed]);
    assert!(
        r.run(200, |s| s.rate_rad_s = 0.7).is_empty(),
        "above the re-arm level"
    );
    r.run(40, |s| s.rate_rad_s = 0.1);
    assert_eq!(r.run(40, |s| s.rate_rad_s = 1.2), vec![Happening::Pushed]);
    // Disarmed, the same rate is somebody handling the robot, not a push.
    r.run(40, |s| {
        s.rate_rad_s = 0.0;
        s.mode = Mode::Disarmed;
    });
    assert!(r.run(200, |s| s.rate_rad_s = 3.0).is_empty());
}

#[test]
fn a_fall_is_the_tilt_cut_out_and_then_it_parks_on_its_arms() {
    let mut r = Robot::new();
    r.run(100, |s| s.mode = Mode::Balancing);
    let fall = r.run(20, |s| {
        s.mode = Mode::Fault(Fault::Tilt);
        s.tilt_rad = 0.80;
        s.rate_rad_s = 4.0;
    });
    assert_eq!(fall, vec![Happening::Fell]);
    // It lands on its hands at 56.8 degrees and lies still.
    let rest = r.run(1_500, |s| {
        s.tilt_rad = 0.9913;
        s.rate_rad_s = 0.0;
    });
    assert_eq!(rest, vec![Happening::Parked { forward: true }]);
    assert!(r.run(5_000, |_| {}).is_empty(), "parked once");
    // Picked up and stood upright.
    assert_eq!(r.run(100, |s| s.tilt_rad = 0.1), vec![Happening::Unparked]);
}

#[test]
fn the_other_cut_outs_are_alarms() {
    for fault in [Fault::ImuLost, Fault::Saturated] {
        let mut r = Robot::new();
        r.run(100, |s| s.mode = Mode::Balancing);
        assert_eq!(
            r.run(100, |s| s.mode = Mode::Fault(fault)),
            vec![Happening::CutOut]
        );
    }
}

#[test]
fn a_moving_body_on_the_stand_is_not_parked_yet() {
    let mut r = Robot::new();
    r.run(20, |_| {});
    // Rocking on the hands: rate above the still limit.
    assert!(
        r.run(3_000, |s| {
            s.tilt_rad = 1.0;
            s.rate_rad_s = if (s.now_ms / 100).is_multiple_of(2) {
                0.5
            } else {
                -0.5
            };
        })
        .is_empty()
    );
    assert_eq!(
        r.run(1_100, |s| s.rate_rad_s = 0.0),
        vec![Happening::Parked { forward: true }]
    );
}

#[test]
fn the_battery_must_stay_low_before_it_counts() {
    let mut r = Robot::new();
    r.run(20, |_| {});
    // A sag under load that recovers is nothing.
    assert!(r.run(BATTERY_HOLD_MS / 2, |s| s.battery_low = true).is_empty());
    assert!(r.run(100, |s| s.battery_low = false).is_empty());
    assert_eq!(
        r.run(BATTERY_HOLD_MS + 100, |s| s.battery_low = true),
        vec![Happening::LowBattery]
    );
    assert!(r.run(30_000, |_| {}).is_empty(), "once while it stays low");
    assert_eq!(
        r.run(BATTERY_HOLD_MS + 100, |s| s.battery_empty = true),
        vec![Happening::Shutdown]
    );
}

#[test]
fn the_phone_comes_and_goes() {
    let mut r = Robot::new();
    r.run(20, |_| {});
    assert_eq!(r.run(100, |s| s.linked = true), vec![Happening::Connected]);
    assert_eq!(r.run(100, |s| s.linked = false), vec![Happening::Disconnected]);
}

#[test]
fn two_edges_in_one_reading_come_most_important_first() {
    let mut r = Robot::new();
    r.run(100, |s| s.mode = Mode::Balancing);
    let both = r.run(20, |s| {
        s.mode = Mode::Fault(Fault::Tilt);
        s.linked = true;
    });
    assert_eq!(both, vec![Happening::Fell, Happening::Connected]);
}

#[test]
fn a_full_list_keeps_the_most_important() {
    let mut h = Happenings::default();
    for x in [
        Happening::Unparked,
        Happening::Happy,
        Happening::Connected,
        Happening::Stopped,
        Happening::Disconnected,
        Happening::Engaged,
        Happening::Pushed,
        Happening::LowBattery,
        Happening::Fell,
    ] {
        h.push(x);
    }
    let v: Vec<_> = h.iter().collect();
    assert_eq!(v.len(), Happenings::CAPACITY);
    assert_eq!(v[0], Happening::Fell);
    assert!(!h.contains(Happening::Unparked));
    assert!(v.windows(2).all(|w| w[0].rank() > w[1].rank()));
}
