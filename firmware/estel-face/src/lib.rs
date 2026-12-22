//! # estel-face: when ESTEL blinks, emotes and chirps
//!
//! The optional face of the Lantern shell: the droid voice of `olivaw-voice` on a passive buzzer
//! and the animated eyes of `olivaw-eyes` on two OLEDs. This crate makes every decision about
//! them and owns no hardware:
//!
//! 1. [`Snapshot`] reads what the core already reports (mode, tilt, rate, commanded speed and
//!    turn, battery, link) and turns it into the kits' telemetry (derivation 06, section 3).
//! 2. [`Observer`] finds the edges in a stream of snapshots: boot, engage, a push, a fall, parked
//!    on the arms, low battery, the phone coming and going ([`Happening`]).
//! 3. [`Face`] hands each edge to the voice's director and makes the eyes follow the mood the voice
//!    says, so face and voice agree ([`reaction`] has the table).
//!
//! Features `voice` and `eyes` (both off by default) bring in each kit. Without them only the
//! observer is here. Nothing in this crate can reach the motors: it reads copies of the core's
//! state and returns requests for the two kits' links.
//!
//! **Built and tested on a computer only.** No face has been seen or heard on the robot.
#![no_std]
#![forbid(unsafe_code)]

pub mod cli;
mod happening;
mod observer;
mod queue;
pub mod reaction;
mod snapshot;

#[cfg(any(feature = "voice", feature = "eyes"))]
mod face;

#[cfg(any(feature = "voice", feature = "eyes"))]
pub use face::{Face, Out};
pub use happening::{Happening, Happenings, thresholds};
pub use observer::Observer;
pub use queue::CueQueue;
pub use snapshot::{Snapshot, scale};

/// The seed both directors and the eyes' animator use, so this robot has its own habits: an
/// FNV-1a hash of its Bluetooth name.
#[must_use]
pub const fn salt(name: &str) -> u32 {
    let bytes = name.as_bytes();
    let mut hash: u32 = 0x811c_9dc5;
    let mut i = 0;
    while i < bytes.len() {
        hash ^= bytes[i] as u32;
        hash = hash.wrapping_mul(0x0100_0193);
        i += 1;
    }
    hash
}
