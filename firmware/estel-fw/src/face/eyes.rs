//! The eyes task: olivaw-eyes' `eyes_esp::run` on I2C1, restarted when the displays are
//! exchanged (`eyes swap`).

use core::sync::atomic::{AtomicBool, Ordering};

use embassy_executor::Spawner;
use embassy_futures::select::select;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::signal::Signal;
use esp_hal::Async;
use esp_hal::i2c::master::I2c;
use esp_hal::peripherals::{GPIO18, GPIO19, I2C1};
use estel_face::Face;
use eyes_core::{Expression, Layout};
use eyes_esp::{EyesLink, Setup};

use super::SALT;

/// The robot's side of the eyes: cues and telemetry in, switches and timing out.
pub static EYES: EyesLink = EyesLink::new();
/// True: display 0 (0x3C) shows the viewer's right eye (olivaw-eyes `Layout::swap`). On by
/// default because the wiring table names 0x3C the left eye in the robot's own frame, as the rest
/// of the robot is named, and the robot's left is the viewer's right. Which way round the modules
/// really sit is settled on the bench with `eyes test`; `eyes swap` changes it until the next boot.
pub static SWAP: AtomicBool = AtomicBool::new(true);
/// `eyes test` was typed: show the curious look.
pub static TEST: AtomicBool = AtomicBool::new(false);
/// The eyes task started again; the face must tell it the rest state.
static RESTARTED: AtomicBool = AtomicBool::new(false);
/// Restart the eyes task with the current [`SWAP`].
static RESTART: Signal<CriticalSectionRawMutex, ()> = Signal::new();

/// Sets up the bus on this core and spawns the eyes. A rejected bus is logged and skipped.
pub fn start(spawner: Spawner, i2c1: I2C1<'static>, sda: GPIO18<'static>, scl: GPIO19<'static>) {
    match estel_board::face::eyes_i2c(i2c1, sda, scl) {
        Ok(i2c) => crate::spawn(spawner, "eyes", run(i2c)),
        Err(e) => log::error!("eyes: {e}; running without them"),
    }
}

/// Exchange the displays: the eyes task starts again with the other order.
pub fn swap() -> bool {
    let swapped = !SWAP.load(Ordering::Relaxed);
    SWAP.store(swapped, Ordering::Relaxed);
    RESTART.signal(());
    swapped
}

/// The face task's part, before each reading: the switch, a restart, the bench test.
pub fn before_step(face: &mut Face, now_ms: u32) {
    face.set_eyes_enabled(EYES.enabled());
    if RESTARTED.swap(false, Ordering::Relaxed) {
        face.eyes_restarted();
    }
    if TEST.swap(false, Ordering::Relaxed) {
        face.look(now_ms, Expression::Curious);
    }
}

fn setup(swap: bool) -> Setup {
    Setup {
        layout: Layout { swap, ..Layout::PAIR },
        ..Setup::pair(SALT)
    }
}

#[embassy_executor::task]
async fn run(mut i2c: I2c<'static, Async>) {
    loop {
        RESTART.reset();
        let swap = SWAP.load(Ordering::Relaxed);
        log::info!("eyes: I2C1 on GPIO18/19, 0x3C and 0x3D, swap {swap}");
        // `run` never returns; a restart drops it (an I2C write in flight is reset by esp-hal).
        let _ = select(eyes_esp::run(&mut i2c, setup(swap), &EYES), RESTART.wait()).await;
        RESTARTED.store(true, Ordering::Relaxed);
    }
}
