//! The droid voice on a passive buzzer (olivaw-voice), only with the `voice` feature.
//!
//! The kit's esp-hal back end (`voice-esp`) is pinned to esp-hal 1.2.2, which cannot be linked
//! next to this robot's 1.1.2, so its buzzer and link files are copied here as the kit's
//! `docs/06-firmware.md` says. The amplifier (PCM) path is not here: its chunk is estimated at
//! 100 to 300 us `[measure]`, borderline beside a 4 ms control period, and the buzzer is the
//! path to bring up first.

// The copies keep the kit's lints (it allows `must_use_candidate`), so they stay diffable.
#[allow(clippy::must_use_candidate)]
pub mod buzzer;
// Its `volume()` feeds the amplifier path, which is not here.
#[allow(dead_code, clippy::must_use_candidate)]
pub mod link;

use esp_hal::ledc::{LSGlobalClkSource, Ledc, LowSpeed, channel, timer};
use esp_hal::peripherals::{GPIO4, LEDC};
use static_cell::StaticCell;

pub use buzzer::{Error, LedcBuzzer};
pub use link::VoiceLink;

static LEDC_CELL: StaticCell<Ledc<'static>> = StaticCell::new();
static TIMER: StaticCell<timer::Timer<'static, LowSpeed>> = StaticCell::new();

/// The buzzer on GPIO4: LEDC timer 1 (its own: the frequency changes at every step) and
/// channel 2, silent. Timer 0 and channels 0 and 1 stay free.
///
/// # Errors
///
/// [`Error`] if the LEDC refuses the setup, or if this was already called.
pub fn buzzer(ledc: LEDC<'static>, pin: GPIO4<'static>) -> Result<LedcBuzzer, Error> {
    let mut ledc = Ledc::new(ledc);
    ledc.set_global_slow_clock(LSGlobalClkSource::APBClk);
    let ledc: &'static Ledc<'static> = LEDC_CELL.try_init(ledc).ok_or(Error::Timer)?;
    let timer = TIMER
        .try_init(ledc.timer::<LowSpeed>(timer::Number::Timer1))
        .ok_or(Error::Timer)?;
    LedcBuzzer::new(ledc, timer, timer::Number::Timer1, channel::Number::Channel2, pin)
}
