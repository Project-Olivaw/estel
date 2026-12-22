//! The Lantern shell's face: the peripherals of the eyes and the voice, handed over raw.
//!
//! Only with the `eyes` or `voice` feature. The parts are configured on the second core (the
//! firmware's `face` module), so the I2C interrupt of the eyes is bound there and never
//! preempts the control loop on the first core.

use esp_hal::peripherals::CPU_CTRL;
#[cfg(feature = "voice")]
use esp_hal::peripherals::{GPIO4, LEDC};
#[cfg(feature = "eyes")]
use esp_hal::peripherals::{GPIO18, GPIO19, I2C1};
#[cfg(feature = "eyes")]
use esp_hal::{
    Async,
    i2c::master::{Config, I2c, SoftwareTimeout},
    time::{Duration, Rate},
};
use estel_params as params;

#[cfg(feature = "eyes")]
use crate::board::BoardError;

/// The buzzer's GPIO (olivaw-voice `docs/integration/estel.md`): free, no strapping role, not
/// input-only. Not in `params.toml` yet: adding it there changes the generated files of every
/// build, with or without the voice.
pub const PIN_BUZZER: u8 = 4;

/// The eyes' bus clock. The SSD1306 is rated for 400 kHz.
#[cfg(feature = "eyes")]
pub const FACE_I2C_HZ: u32 = 400_000;

// The face's pins must not collide with the robot's (hardware/params.toml).
const ROBOT_PINS: [u8; 13] = [
    params::PIN_I2C_SDA,
    params::PIN_I2C_SCL,
    params::PIN_STEP_LEFT,
    params::PIN_DIR_LEFT,
    params::PIN_STEP_RIGHT,
    params::PIN_DIR_RIGHT,
    params::PIN_ENABLE,
    params::PIN_TMC_UART_TX,
    params::PIN_TMC_UART_RX,
    params::PIN_BATTERY_ADC,
    params::PIN_LED,
    params::PIN_BUTTON,
    3, // UART0 RX, the console
];

const fn collides(pin: u8) -> bool {
    let mut i = 0;
    while i < ROBOT_PINS.len() {
        if ROBOT_PINS[i] == pin {
            return true;
        }
        i += 1;
    }
    false
}

const _: () = assert!(params::PIN_FACE_SDA == 18 && params::PIN_FACE_SCL == 19);
const _: () = assert!(!collides(params::PIN_FACE_SDA) && !collides(params::PIN_FACE_SCL));
const _: () = assert!(!collides(PIN_BUZZER));
// Strapping pins (0, 2, 5, 12, 15) and input-only pins (34 to 39) are no place for a buzzer.
const _: () = assert!(!matches!(PIN_BUZZER, 0 | 2 | 5 | 12 | 15 | 34..=39));
const _: () = assert!(PIN_BUZZER != params::PIN_FACE_SDA && PIN_BUZZER != params::PIN_FACE_SCL);

/// The face's peripherals, untouched.
pub struct FaceParts {
    /// The second core, which runs the face.
    pub cpu_ctrl: CPU_CTRL<'static>,
    /// The second I2C controller: the eyes alone on it.
    #[cfg(feature = "eyes")]
    pub i2c1: I2C1<'static>,
    /// Eyes SDA.
    #[cfg(feature = "eyes")]
    pub sda: GPIO18<'static>,
    /// Eyes SCL.
    #[cfg(feature = "eyes")]
    pub scl: GPIO19<'static>,
    /// The LED PWM controller: the buzzer takes timer 1 and channel 2.
    #[cfg(feature = "voice")]
    pub ledc: LEDC<'static>,
    /// The buzzer stage's input.
    #[cfg(feature = "voice")]
    pub buzzer: GPIO4<'static>,
}

/// The eyes' bus: I2C1 on GPIO18 and GPIO19 at 400 kHz. Call it on the core that will run the
/// eyes: the interrupt is bound to the calling core.
///
/// # Errors
///
/// [`BoardError::I2c`] if the configuration is rejected.
#[cfg(feature = "eyes")]
pub fn eyes_i2c(
    i2c1: I2C1<'static>,
    sda: GPIO18<'static>,
    scl: GPIO19<'static>,
) -> Result<I2c<'static, Async>, BoardError> {
    let config = Config::default()
        .with_frequency(Rate::from_hz(FACE_I2C_HZ))
        // A full page is about 3 ms of bus; a missing display or a loose wire gives up after 10.
        .with_software_timeout(SoftwareTimeout::Transaction(Duration::from_millis(10)));
    Ok(I2c::new(i2c1, config)
        .map_err(|_| BoardError::I2c)?
        .with_sda(sda)
        .with_scl(scl)
        .into_async())
}
