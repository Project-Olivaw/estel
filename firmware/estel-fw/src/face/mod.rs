//! The Lantern shell's face on the second core: the eyes, the voice and the task that decides
//! what they show. Only with the `eyes` or `voice` feature.
//!
//! Why the second core: every other task shares the first core's executor with the control loop,
//! and a task there can delay a control period by as long as it runs between two awaits. The eyes
//! render a page of pixels between awaits, which has not been measured on this chip. On the second
//! core they cannot delay it at all. What the two cores share is the core's mutex, held by the
//! face task for one copy of the status 50 times a second, as every other task already does, and
//! two links of atomics the control loop never touches.
//!
//! **Compiled, never run.** No face has been seen or heard on the robot.

mod command;
#[cfg(feature = "eyes")]
mod eyes;
#[cfg(feature = "voice")]
mod voice;

use embassy_time::{Duration, Ticker};
use esp_hal::interrupt::software::SoftwareInterrupt;
use esp_hal::system::Stack;
use esp_rtos::embassy::Executor;
use estel_board::face::FaceParts;
use estel_face::{Face, Snapshot};
use estel_params as params;
use static_cell::{ConstStaticCell, StaticCell};

pub use command::command;

use crate::shared::{now_ms, with_core};

/// The habits of this robot: both directors and the eyes' animator.
const SALT: u32 = estel_face::salt(params::BLE_NAME);
/// The face reads the core 50 times a second (derivation 06, section 4).
const PERIOD_MS: u64 = 20;
/// The second core's stack: the executor and whatever a task's poll puts on it (a page of pixels,
/// a phrase being generated). The task futures themselves are static.
const STACK_BYTES: usize = 16 * 1024;

static STACK: ConstStaticCell<Stack<STACK_BYTES>> = ConstStaticCell::new(Stack::new());
static EXECUTOR: StaticCell<Executor> = StaticCell::new();

/// Starts the second core with the face's tasks. Call it last: after the motors are disabled, the
/// IMU runs and the first core's tasks are spawned. If anything here fails the robot runs on
/// without a face.
pub fn start(parts: FaceParts, int1: SoftwareInterrupt<'static, 1>) {
    let Some(stack) = STACK.try_take() else {
        log::error!("face: already started");
        return;
    };
    let FaceParts {
        cpu_ctrl,
        #[cfg(feature = "eyes")]
        i2c1,
        #[cfg(feature = "eyes")]
        sda,
        #[cfg(feature = "eyes")]
        scl,
        #[cfg(feature = "voice")]
        ledc,
        #[cfg(feature = "voice")]
        buzzer,
    } = parts;
    esp_rtos::start_second_core(cpu_ctrl, int1, stack, move || {
        let Some(executor) = EXECUTOR.try_init(Executor::new()) else {
            return;
        };
        executor.run(move |spawner| {
            crate::spawn(spawner, "face", decide());
            // Peripherals are set up here, on this core, so the I2C interrupt is bound to it.
            #[cfg(feature = "eyes")]
            eyes::start(spawner, i2c1, sda, scl);
            #[cfg(feature = "voice")]
            voice::start(spawner, ledc, buzzer);
            log::info!("face: running on the second core");
        });
    });
}

/// 50 times a second: read the core, find the edges, post to the links. Never awaits a kit.
#[embassy_executor::task]
async fn decide() {
    let mut face = Face::new(SALT);
    let mut ticker = Ticker::every(Duration::from_millis(PERIOD_MS));
    loop {
        ticker.next().await;
        let now = now_ms();
        let reading = with_core(|core| Snapshot::from_core(now, &core.status(), &core.telemetry(now, 0)));
        #[cfg(feature = "voice")]
        face.set_voice_enabled(voice::VOICE.enabled());
        #[cfg(feature = "eyes")]
        eyes::before_step(&mut face, now);
        let out = face.step(&reading);
        for h in out.happenings.iter() {
            log::info!("face: {h:?}");
        }
        #[cfg(feature = "voice")]
        {
            voice::VOICE.set_bend(out.voice.live_pitch_permille());
            if let Some(request) = out.say {
                voice::VOICE.say(request);
            }
        }
        #[cfg(feature = "eyes")]
        {
            eyes::EYES.set_telemetry(&out.eyes);
            if let Some(cue) = out.cue {
                eyes::EYES.cue(cue);
            }
        }
    }
}
