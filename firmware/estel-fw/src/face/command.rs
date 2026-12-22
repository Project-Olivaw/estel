//! The face's console commands (`estel_face::cli`). The console asks the core's parser first, so
//! a stop is always a stop.

use estel_face::cli::{self, Command};

#[cfg(feature = "eyes")]
use super::eyes;
#[cfg(feature = "voice")]
use super::voice;

/// Runs a face command. False if the line is not one.
pub fn command(text: &str) -> bool {
    let Some(cmd) = cli::parse(text) else {
        return false;
    };
    match cmd {
        Command::Voice(on) => voice_switch(on),
        Command::Eyes(on) => eyes_switch(on),
        Command::EyesSwap => eyes_swap(),
        Command::EyesTest => eyes_test(),
        Command::Status => status(),
    }
    true
}

#[cfg(feature = "voice")]
fn voice_switch(on: bool) {
    voice::VOICE.set_enabled(on);
    esp_println::println!("voice {}", if on { "on" } else { "off" });
}

#[cfg(not(feature = "voice"))]
fn voice_switch(_on: bool) {
    esp_println::println!("built without the voice (cargo build --release --features voice)");
}

#[cfg(feature = "eyes")]
fn eyes_switch(on: bool) {
    eyes::EYES.set_enabled(on);
    esp_println::println!("eyes {}", if on { "on" } else { "off" });
}

#[cfg(feature = "eyes")]
fn eyes_swap() {
    let swapped = eyes::swap();
    esp_println::println!(
        "eyes swap {}: 0x3C now shows the viewer's {} eye. `eyes test` opens one eye wider",
        if swapped { "on" } else { "off" },
        if swapped { "right" } else { "left" }
    );
}

#[cfg(feature = "eyes")]
fn eyes_test() {
    eyes::TEST.store(true, core::sync::atomic::Ordering::Relaxed);
    esp_println::println!("eyes: curious look; compare the wider eye with previews/pair-*/curious");
}

#[cfg(not(feature = "eyes"))]
fn eyes_switch(_on: bool) {
    no_eyes();
}

#[cfg(not(feature = "eyes"))]
fn eyes_swap() {
    no_eyes();
}

#[cfg(not(feature = "eyes"))]
fn eyes_test() {
    no_eyes();
}

#[cfg(not(feature = "eyes"))]
fn no_eyes() {
    esp_println::println!("built without the eyes (cargo build --release --features eyes)");
}

/// One line per kit: on or off, and the longest wake-up of its task, which is the most it could
/// delay a task sharing its core (none: they are alone on the second core with the face task).
fn status() {
    #[cfg(feature = "voice")]
    esp_println::println!(
        "voice: {}, playing {}, longest wake-up {} us",
        if voice::VOICE.enabled() { "on" } else { "off" },
        voice::VOICE.busy(),
        voice::VOICE.worst_us()
    );
    #[cfg(feature = "eyes")]
    {
        let present = eyes::EYES.present();
        esp_println::println!(
            "eyes: {}, swap {}, 0x3C {}, 0x3D {}, {} frames, last frame {} us on the bus, longest wake-up {} us",
            if eyes::EYES.enabled() { "on" } else { "off" },
            eyes::SWAP.load(core::sync::atomic::Ordering::Relaxed),
            if present & 1 != 0 { "answers" } else { "absent" },
            if present & 2 != 0 { "answers" } else { "absent" },
            eyes::EYES.frames(),
            eyes::EYES.bus_us(),
            eyes::EYES.worst_us()
        );
    }
}
