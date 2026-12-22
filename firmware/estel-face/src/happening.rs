//! What the face reacts to, and the numbers that decide when (derivation 06).

/// The numbers of derivation 06.
pub mod thresholds {
    use estel_params as params;

    /// A push: the tilt rate jumps past this while balancing, rad/s (section 1).
    pub const PUSH_RATE_RAD_S: f32 = 1.0;
    /// The push detector re-arms below this, rad/s.
    pub const PUSH_REARM_RAD_S: f32 = PUSH_RATE_RAD_S / 2.0;
    /// Parked: tilt at least the cut-out, rad (section 2).
    pub const PARK_MIN_RAD: f32 = params::TILT_CUTOFF_RAD;
    /// Parked: tilt at most 75 degrees, rad.
    pub const PARK_MAX_RAD: f32 = 1.309;
    /// Leaving the parking window by this much is "picked up", rad.
    pub const PARK_MARGIN_RAD: f32 = 0.05;
    /// Still: the tilt rate under the engage limit, rad/s.
    pub const STILL_RATE_RAD_S: f32 = params::ENGAGE_RATE_RAD_S;
    /// Parked for this long before it counts, ms.
    pub const PARK_HOLD_MS: u32 = 1_000;
    /// A battery state held this long before it counts, ms.
    pub const BATTERY_HOLD_MS: u32 = 2_000;
    /// Balancing this long since it engaged makes it happy (once per engage), ms.
    pub const HAPPY_AFTER_MS: u32 = 60_000;

    /// Equation (1): the jump in tilt rate from an impulse `impulse_n_s` at `height_m` above the
    /// axle, before the wheels answer. `d0_kg_m2` is $J + 2 m_b l r + M r^2$.
    #[must_use]
    pub fn push_rate_jump_rad_s(impulse_n_s: f32, height_m: f32, wheel_radius_m: f32, d0_kg_m2: f32) -> f32 {
        impulse_n_s * (wheel_radius_m + height_m) / d0_kg_m2
    }

    /// The smallest impulse at `height_m` whose jump reaches [`PUSH_RATE_RAD_S`], N s.
    #[must_use]
    pub fn smallest_push_n_s(height_m: f32, wheel_radius_m: f32, d0_kg_m2: f32) -> f32 {
        PUSH_RATE_RAD_S * d0_kg_m2 / (wheel_radius_m + height_m)
    }
}

/// Something the face reacts to.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Happening {
    /// The firmware is up, motors disabled (the first reading).
    Boot,
    /// It started balancing (standby to balancing).
    Engaged,
    /// Stopped by its owner (button, console, phone) while armed.
    Stopped,
    /// A push while balancing (tilt rate spike).
    Pushed,
    /// The safety layer cut the motors for tilt beyond the limit: it fell.
    Fell,
    /// The safety layer cut the motors for another reason: no IMU, or the speed limit held.
    CutOut,
    /// Resting still on a stand with the motors off: `forward` on the arms, else the backpack.
    Parked {
        /// On the arms (leaning forward).
        forward: bool,
    },
    /// Picked up off the stand.
    Unparked,
    /// The pack stayed below the warning voltage.
    LowBattery,
    /// The pack stayed below the cut-off voltage: the robot will not run again until charged.
    Shutdown,
    /// A minute of balancing since it engaged.
    Happy,
    /// A phone connected.
    Connected,
    /// The phone went away.
    Disconnected,
}

impl Happening {
    /// Which of two edges in the same reading matters more (higher first). Follows the kits'
    /// priorities: a fall above a fault above a shutdown above everything else.
    #[must_use]
    pub const fn rank(self) -> u8 {
        match self {
            Self::Fell => 12,
            Self::CutOut => 11,
            Self::Shutdown => 10,
            Self::Boot => 9,
            Self::LowBattery => 8,
            Self::Pushed => 7,
            Self::Engaged => 6,
            Self::Disconnected => 5,
            Self::Stopped => 4,
            Self::Connected => 3,
            Self::Happy => 2,
            Self::Parked { .. } => 1,
            Self::Unparked => 0,
        }
    }
}

/// The edges of one reading, most important first. At most [`Happenings::CAPACITY`].
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct Happenings {
    items: [Option<Happening>; Self::CAPACITY],
}

impl Happenings {
    /// More than any one reading can produce (boot, a mode edge, a park edge, a battery edge,
    /// a link edge, a push or happy).
    pub const CAPACITY: usize = 8;

    /// Adds an edge, keeping the order by rank. A full list drops the least important.
    pub fn push(&mut self, h: Happening) {
        let mut carry = Some(h);
        for slot in &mut self.items {
            match (*slot, carry) {
                (None, _) => {
                    *slot = carry;
                    return;
                }
                (Some(current), Some(new)) if new.rank() > current.rank() => {
                    *slot = Some(new);
                    carry = Some(current);
                }
                _ => {}
            }
        }
    }

    /// The edges, most important first.
    pub fn iter(&self) -> impl Iterator<Item = Happening> + '_ {
        self.items.iter().map_while(|h| *h)
    }

    /// No edge in this reading.
    #[must_use]
    pub fn is_empty(&self) -> bool {
        self.items[0].is_none()
    }

    /// Whether `h` is among them.
    #[must_use]
    pub fn contains(&self, h: Happening) -> bool {
        self.iter().any(|x| x == h)
    }
}
