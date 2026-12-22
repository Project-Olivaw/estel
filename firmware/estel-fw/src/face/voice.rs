//! The voice task: the kit's buzzer player on GPIO4 (LEDC timer 1, channel 2).

use embassy_executor::Spawner;
use esp_hal::peripherals::{GPIO4, LEDC};
use estel_board::voice::{LedcBuzzer, VoiceLink, buzzer};
use voice_buzzer::Profile;

/// The robot's side of the voice: requests in, switch and timing out.
pub static VOICE: VoiceLink = VoiceLink::new();

/// Sets up the LEDC on this core and spawns the buzzer. A refused LEDC is logged and skipped.
pub fn start(spawner: Spawner, ledc: LEDC<'static>, pin: GPIO4<'static>) {
    match buzzer(ledc, pin) {
        Ok(out) => {
            log::info!("voice: buzzer on GPIO4 (LEDC timer 1, channel 2)");
            crate::spawn(spawner, "voice", run(out));
        }
        Err(e) => log::error!("voice: LEDC refused the buzzer ({e:?}); running without it"),
    }
}

/// Sleeps until a phrase is posted, then a few register writes per 4 ms step.
#[embassy_executor::task]
async fn run(out: LedcBuzzer) {
    estel_board::voice::buzzer::run(out, &VOICE, Profile::DEFAULT).await;
}
