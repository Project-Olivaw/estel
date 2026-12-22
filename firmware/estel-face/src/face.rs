//! The two directors behind one call: a reading in, a voice request and an eye cue out.

use crate::{Happening, Happenings, Observer, Snapshot};

#[cfg(feature = "eyes")]
use estel_core::Mode;

#[cfg(feature = "eyes")]
use crate::CueQueue;
#[cfg(feature = "voice")]
use crate::reaction::voice_event;
#[cfg(feature = "eyes")]
use crate::reaction::{EyesAction, eyes_action};
#[cfg(all(feature = "voice", feature = "eyes"))]
use crate::reaction::{follow, follows_voice};

/// While balancing the robot is busy, not bored: the eyes get sleepy only after ten minutes on
/// the spot and never fall asleep (asleep needs half an hour). Disarmed, the kit's own times.
#[cfg(feature = "eyes")]
const BALANCING_IDLE_MS: (u32, u32) = (600_000, 1_800_000);
/// The eyes kit's defaults (olivaw-eyes `Director::new`).
#[cfg(feature = "eyes")]
const RESTING_IDLE_MS: (u32, u32) = (45_000, 150_000);

/// What to post to the kits' links after one reading.
#[derive(Debug, Clone, PartialEq)]
pub struct Out {
    /// The edges of this reading, most important first (for a log).
    pub happenings: Happenings,
    /// A phrase for `VoiceLink::say`.
    #[cfg(feature = "voice")]
    pub say: Option<voice_core::Request>,
    /// For `VoiceLink::set_bend` (`live_pitch_permille`).
    #[cfg(feature = "voice")]
    pub voice: voice_core::Telemetry,
    /// A cue for `EyesLink::cue`.
    #[cfg(feature = "eyes")]
    pub cue: Option<eyes_core::Cue>,
    /// For `EyesLink::set_telemetry`.
    #[cfg(feature = "eyes")]
    pub eyes: eyes_core::Telemetry,
}

/// The face's state: the observer, the directors, the cues waiting for the eyes.
#[derive(Debug, Clone)]
pub struct Face {
    observer: Observer,
    shut_down: bool,
    #[cfg(feature = "voice")]
    voice: voice_core::Director,
    #[cfg(feature = "eyes")]
    eyes: eyes_core::Director,
    #[cfg(feature = "eyes")]
    cues: CueQueue<eyes_core::Cue>,
    #[cfg(feature = "eyes")]
    balancing: bool,
    #[cfg(feature = "eyes")]
    salt: u32,
}

impl Face {
    /// Both on. `salt` gives this robot its habits ([`crate::salt`]); the eyes task's animator
    /// takes the same one.
    #[must_use]
    pub fn new(salt: u32) -> Self {
        Self {
            observer: Observer::new(),
            shut_down: false,
            #[cfg(feature = "voice")]
            voice: voice_core::Director::new(salt),
            #[cfg(feature = "eyes")]
            eyes: eyes_core::Director::new(salt),
            #[cfg(feature = "eyes")]
            cues: CueQueue::new(),
            #[cfg(feature = "eyes")]
            balancing: false,
            #[cfg(feature = "eyes")]
            salt,
        }
    }

    /// The runtime "voice present" switch.
    #[cfg(feature = "voice")]
    pub fn set_voice_enabled(&mut self, on: bool) {
        if on != self.voice.enabled() {
            self.voice.set_enabled(on);
        }
    }

    /// The runtime "eyes present" switch. Off forgets the cues waiting.
    #[cfg(feature = "eyes")]
    pub fn set_eyes_enabled(&mut self, on: bool) {
        if on != self.eyes.enabled() {
            self.eyes.set_enabled(on);
            self.cues.clear();
        }
    }

    /// Asks the eyes for an expression now (the console's bench test). Same rules as an event.
    #[cfg(feature = "eyes")]
    pub fn look(&mut self, now_ms: u32, e: eyes_core::Expression) {
        if let Some(cue) = self.eyes.show(now_ms, e) {
            self.cues.push(cue);
        }
    }

    /// The eyes task started again (the displays were exchanged): its animator starts dark, so
    /// tell it the rest state the director is in.
    #[cfg(feature = "eyes")]
    pub fn eyes_restarted(&mut self) {
        self.cues.clear();
        self.cues.push(eyes_core::Cue {
            expression: self.eyes.rest(),
            seed: self.salt,
        });
    }

    /// One reading of the core.
    pub fn step(&mut self, s: &Snapshot) -> Out {
        let now = s.now_ms;
        let happenings = self.observer.observe(s);
        #[cfg(feature = "voice")]
        let vt = s.voice();
        #[cfg(feature = "voice")]
        let mut say: Option<voice_core::Request> = None;
        #[cfg(feature = "eyes")]
        let et = s.eyes();
        #[cfg(feature = "eyes")]
        self.idle_times(s.mode == Mode::Balancing);

        for h in happenings.iter() {
            self.shut_down |= h == Happening::Shutdown;
            #[cfg(feature = "voice")]
            let said = if say.is_none() {
                voice_event(h).and_then(|e| self.voice.on_event(now, e, &vt))
            } else {
                None
            };
            #[cfg(feature = "eyes")]
            {
                #[cfg(feature = "voice")]
                let cue = match &said {
                    Some(req) if follows_voice(h) => follow(&mut self.eyes, now, req.mood),
                    _ => self.eyes_alone(now, h),
                };
                #[cfg(not(feature = "voice"))]
                let cue = self.eyes_alone(now, h);
                if let Some(cue) = cue {
                    self.cues.push(cue);
                }
            }
            #[cfg(feature = "voice")]
            if said.is_some() {
                say = said;
            }
        }

        // Idle: chatter while awake and not resting on a stand; the eyes' rest and quirks.
        #[cfg(feature = "voice")]
        {
            self.voice.set_chatter(!self.shut_down && !self.observer.parked());
            if say.is_none()
                && let Some(req) = self.voice.poll(now, &vt)
            {
                #[cfg(feature = "eyes")]
                if let Some(cue) = follow(&mut self.eyes, now, req.mood) {
                    self.cues.push(cue);
                }
                say = Some(req);
            }
        }
        #[cfg(feature = "eyes")]
        if let Some(cue) = self.eyes.poll(now, &et) {
            self.cues.push(cue);
        }

        Out {
            happenings,
            #[cfg(feature = "voice")]
            say,
            #[cfg(feature = "voice")]
            voice: vt,
            #[cfg(feature = "eyes")]
            cue: self.cues.pop(now),
            #[cfg(feature = "eyes")]
            eyes: et,
        }
    }

    /// The eyes answering a happening by themselves.
    #[cfg(feature = "eyes")]
    fn eyes_alone(&mut self, now_ms: u32, h: Happening) -> Option<eyes_core::Cue> {
        match eyes_action(h) {
            EyesAction::Event(e) => self.eyes.on_event(now_ms, e),
            EyesAction::Rest(e) => self.eyes.show(now_ms, e),
        }
    }

    #[cfg(feature = "eyes")]
    fn idle_times(&mut self, balancing: bool) {
        if balancing != self.balancing {
            self.balancing = balancing;
            let (sleepy, sleep) = if balancing {
                BALANCING_IDLE_MS
            } else {
                RESTING_IDLE_MS
            };
            self.eyes.set_idle_times(sleepy, sleep);
        }
    }
}
