//! What the face reads from the core, and how it becomes the kits' telemetry (derivation 06,
//! section 3).

use estel_core::{Battery, EstimatorKind, Mode, Status};
use estel_link::{Flags, Telemetry};
use estel_params as params;

/// One reading of the robot, 50 times a second. Copies only: the face never holds the core.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Snapshot {
    /// Milliseconds since boot.
    pub now_ms: u32,
    /// The state machine.
    pub mode: Mode,
    /// Tilt from the filter that feeds the controller, rad, positive forward.
    pub tilt_rad: f32,
    /// Tilt rate, rad/s.
    pub rate_rad_s: f32,
    /// Commanded speed after the reference shaping, m/s.
    pub speed_ref_m_s: f32,
    /// Half the rim speed difference of the wheels, m/s, positive turning left.
    pub half_difference_m_s: f32,
    /// Pack voltage, mV (0 before the first reading).
    pub battery_mv: u16,
    /// The phone's percentage (a line from the cut-off to full).
    pub battery_pct: u8,
    /// Below the warning voltage.
    pub battery_low: bool,
    /// Below the cut-off voltage.
    pub battery_empty: bool,
    /// A phone is connected.
    pub linked: bool,
}

impl Snapshot {
    /// A robot just switched on: disarmed, upright, nothing known.
    pub const IDLE: Self = Self {
        now_ms: 0,
        mode: Mode::Disarmed,
        tilt_rad: 0.0,
        rate_rad_s: 0.0,
        speed_ref_m_s: 0.0,
        half_difference_m_s: 0.0,
        battery_mv: 0,
        battery_pct: 0,
        battery_low: false,
        battery_empty: false,
        linked: false,
    };

    /// From the core's status and the telemetry frame it sends the phone.
    #[must_use]
    pub fn from_core(now_ms: u32, status: &Status, telemetry: &Telemetry) -> Self {
        let tilt_rad = match status.estimator {
            EstimatorKind::Complementary => status.tilt.complementary,
            EstimatorKind::Kalman => status.tilt.kalman,
            EstimatorKind::Ekf => status.tilt.ekf,
        };
        Self {
            now_ms,
            mode: status.mode,
            tilt_rad,
            rate_rad_s: status.rate_rad_s,
            speed_ref_m_s: status.speed_ref_m_s,
            half_difference_m_s: scale::half_difference_m_s(telemetry.left, telemetry.right),
            battery_mv: status.battery_mv,
            battery_pct: telemetry.battery_pct,
            battery_low: telemetry.flags.contains(Flags::LOW_BATTERY),
            battery_empty: telemetry.flags.contains(Flags::CRITICAL_BATTERY),
            linked: telemetry.flags.contains(Flags::BLE_CONNECTED),
        }
    }

    /// Speed as a share of full stick, per-mille (equation 2).
    #[must_use]
    pub fn speed_permille(&self) -> i16 {
        scale::permille(self.speed_ref_m_s / params::DRIVE_SPEED_M_S)
    }

    /// Turn rate as a share of full stick, per-mille, positive to the robot's left (equation 3).
    #[must_use]
    pub fn turn_permille(&self) -> i16 {
        let yaw_rad_s = 2.0 * self.half_difference_m_s / params::TRACK_M;
        scale::permille(yaw_rad_s / params::DRIVE_YAW_RAD_S)
    }

    /// Tilt in hundredths of a degree, positive leaning forward.
    #[must_use]
    pub fn tilt_cdeg(&self) -> i16 {
        scale::cdeg(self.tilt_rad)
    }

    /// Battery share, per-mille; 1000 when no pack is on the divider.
    #[must_use]
    pub fn battery_permille(&self) -> u16 {
        let mut battery = Battery::UNKNOWN;
        battery.set_mv(self.battery_mv);
        if battery.present() {
            u16::from(self.battery_pct.min(100)) * 10
        } else {
            1000
        }
    }

    /// The voice's telemetry: pitch rises with speed, wobbles with tilt, sags with the battery.
    #[cfg(feature = "voice")]
    #[must_use]
    pub fn voice(&self) -> voice_core::Telemetry {
        voice_core::Telemetry {
            speed_permille: self.speed_permille(),
            tilt_cdeg: self.tilt_cdeg(),
            distance_mm: 0,
            battery_permille: self.battery_permille(),
        }
    }

    /// The eyes' telemetry: the gaze follows the turn and the lean, the eyes squint at speed and
    /// droop with the battery.
    #[cfg(feature = "eyes")]
    #[must_use]
    pub fn eyes(&self) -> eyes_core::Telemetry {
        eyes_core::Telemetry {
            speed_permille: self.speed_permille(),
            turn_permille: self.turn_permille(),
            tilt_cdeg: self.tilt_cdeg(),
            distance_mm: 0,
            bearing_cdeg: 0,
            battery_permille: self.battery_permille(),
        }
    }
}

/// The conversions of derivation 06, section 3.
pub mod scale {
    use estel_params as params;

    /// A share (-1..1, anything outside clamped) in per-mille. Not a number gives 0.
    #[must_use]
    pub fn permille(share: f32) -> i16 {
        if share.is_nan() {
            return 0;
        }
        (share * 1000.0).clamp(-1000.0, 1000.0) as i16
    }

    /// Radians in hundredths of a degree, clamped to what an `i16` holds.
    #[must_use]
    pub fn cdeg(rad: f32) -> i16 {
        if rad.is_nan() {
            return 0;
        }
        let cdeg = rad * 18_000.0 / core::f32::consts::PI;
        // Round half away from zero (`as` alone truncates towards zero).
        let rounded = if cdeg >= 0.0 { cdeg + 0.5 } else { cdeg - 0.5 };
        rounded.clamp(f32::from(i16::MIN), f32::from(i16::MAX)) as i16
    }

    /// The half difference of the wheels, m/s, from the telemetry frame's per-mille of the speed
    /// limit.
    #[must_use]
    pub fn half_difference_m_s(left_permille: i16, right_permille: i16) -> f32 {
        (f32::from(right_permille) - f32::from(left_permille)) / 2.0 * params::MAX_SPEED_M_S / 1000.0
    }
}
