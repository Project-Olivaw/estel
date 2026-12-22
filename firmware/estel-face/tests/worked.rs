//! The worked numbers of `docs/derivations/06-face-events.md`.

use estel_core::{Fault, Mode};
use estel_face::thresholds::{
    PARK_MAX_RAD, PARK_MIN_RAD, PUSH_RATE_RAD_S, PUSH_REARM_RAD_S, push_rate_jump_rad_s, smallest_push_n_s,
};
use estel_face::{Happening, Observer, Snapshot, scale};

fn close(a: f32, b: f32, tol: f32) -> bool {
    (a - b).abs() <= tol
}

/// $D_0 = J + 2 m_b l r + M r^2$ with $M = m_b + m_w + I_w / r^2$.
fn d0(j: f32, m_b: f32, l: f32, m_w: f32, i_w: f32, r: f32) -> f32 {
    let m = m_b + m_w + i_w / (r * r);
    j + 2.0 * m_b * l * r + m * r * r
}

#[test]
fn section_1_the_standard_push_and_the_smallest_one_caught() {
    // Example robot of the derivations' README.
    let d0_example = d0(2.0e-3, 1.0, 0.03, 0.1, 1.5e-4, 0.045);
    assert!(close(d0_example, 7.0775e-3, 1e-7), "{d0_example}");
    let jump = push_rate_jump_rad_s(0.25, 0.08, 0.045, d0_example);
    assert!(close(jump, 4.415, 1e-3), "{jump}");
    let smallest = smallest_push_n_s(0.08, 0.045, d0_example);
    assert!(close(smallest, 0.0566, 1e-4), "{smallest}");

    // This robot (numbers.md): the mass of everything along x is given as M directly.
    let d0_robot = 2.381e-3 + 2.0 * 1.056 * 0.0268 * 0.045 + 1.249 * 0.045 * 0.045;
    assert!(close(d0_robot, 7.457e-3, 1e-6), "{d0_robot}");
    assert!(close(
        push_rate_jump_rad_s(0.25, 0.08, 0.045, d0_robot),
        4.19,
        0.01
    ));
    assert!(close(smallest_push_n_s(0.08, 0.045, d0_robot), 0.0597, 1e-4));

    assert_eq!(PUSH_RATE_RAD_S, 1.0);
    assert_eq!(PUSH_REARM_RAD_S, 0.5);
}

fn reading(now_ms: u32, mode: Mode, tilt_rad: f32) -> Snapshot {
    Snapshot {
        now_ms,
        mode,
        tilt_rad,
        ..Snapshot::IDLE
    }
}

/// Feeds 1.2 s of still readings at `tilt_rad` after a boot and says whether it parked.
fn parks_at(tilt_rad: f32) -> Option<Happening> {
    let mut o = Observer::new();
    let mode = Mode::Fault(Fault::Tilt);
    let mut found = None;
    for k in 0..=60 {
        let h = o.observe(&reading(k * 20, mode, tilt_rad));
        if let Some(p) = h.iter().find(|h| matches!(h, Happening::Parked { .. })) {
            found = Some(p);
        }
    }
    found
}

#[test]
fn section_2_the_parking_window() {
    let forward = 56.8_f32.to_radians();
    let back = -53.7_f32.to_radians();
    assert!(close(forward, 0.9913, 1e-4) && close(back, -0.9372, 1e-4));
    assert!(close(PARK_MIN_RAD, 0.785, 1e-6) && close(PARK_MAX_RAD, 75.0_f32.to_radians(), 1e-4));
    assert_eq!(parks_at(forward), Some(Happening::Parked { forward: true }));
    assert_eq!(parks_at(back), Some(Happening::Parked { forward: false }));
    assert_eq!(parks_at(0.05), None);
    assert_eq!(parks_at(core::f32::consts::FRAC_PI_2), None);
}

#[test]
fn section_3_speed_turn_tilt_and_battery() {
    let mut s = Snapshot::IDLE;
    s.speed_ref_m_s = 0.25;
    assert_eq!(s.speed_permille(), 500);
    s.speed_ref_m_s = 0.5;
    assert_eq!(s.speed_permille(), 1000);
    s.speed_ref_m_s = -2.0;
    assert_eq!(s.speed_permille(), -1000);

    // Full stick left: the frame shows the wheels at -142 and +142 per-mille of 1.2 m/s.
    let d = scale::half_difference_m_s(-142, 142);
    assert!(close(d, 0.1704, 1e-5), "{d}");
    s.half_difference_m_s = d;
    assert_eq!(s.turn_permille(), 1000); // 1002 before the clamp
    s.half_difference_m_s = 0.085; // 1.0 rad/s, half the full-stick yaw rate
    assert_eq!(s.turn_permille(), 500);
    s.half_difference_m_s = -0.085;
    assert_eq!(s.turn_permille(), -500);

    s.tilt_rad = 0.10;
    assert_eq!(s.tilt_cdeg(), 573);
    s.tilt_rad = -0.10;
    assert_eq!(s.tilt_cdeg(), -573);

    s.battery_mv = 11_775;
    s.battery_pct = 50;
    assert_eq!(s.battery_permille(), 500);
    s.battery_mv = 0; // USB alone: no pack on the divider
    assert_eq!(s.battery_permille(), 1000);
}

#[test]
fn the_snapshot_reads_the_cores_own_reports() {
    let core = estel_core::Core::new(estel_core::ControllerKind::Lqr, estel_core::EstimatorKind::Ekf);
    let s = Snapshot::from_core(1_000, &core.status(), &core.telemetry(1_000, 0));
    assert_eq!(s.mode, Mode::Disarmed);
    assert_eq!(s.now_ms, 1_000);
    assert!(!s.linked && !s.battery_low && !s.battery_empty);
    assert_eq!(s.speed_permille(), 0);
    assert_eq!(s.turn_permille(), 0);
    assert_eq!(s.battery_permille(), 1000);
}
