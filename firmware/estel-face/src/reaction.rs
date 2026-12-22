//! The table: which voice event and which eye reaction answer each [`Happening`].
//!
//! | Happening | Voice event (mood) | Eyes |
//! | --- | --- | --- |
//! | `Boot` | `Boot` (Boot) | follow: Boot, then awake |
//! | `Engaged` | `Armed` (Affirmative) | follow: Affirmative |
//! | `Stopped` | `Disarmed` (Curious) | follow: Curious |
//! | `Pushed` | `Curious` (Curious) | `Bumped`: Surprised (the voice has no surprised mood) |
//! | `Fell` | `Fall` (Fall) | follow: Dizzy |
//! | `CutOut` | `Alarm` (Alarmed) | follow: Alarmed |
//! | `Parked` | nothing | rest: Sleepy (asleep later, by the eyes' own clock) |
//! | `Unparked` | nothing | `Wake`: awake |
//! | `LowBattery` | `LowBattery` (LowBattery) | follow: LowBattery, then drooping lids |
//! | `Shutdown` | `Shutdown` (Shutdown) | follow: Shutdown, then dark |
//! | `Happy` | `Happy` (Happy) | follow: Happy |
//! | `Connected` | `Connected` (Greeting) | follow: Greeting |
//! | `Disconnected` | `Disconnected` (Negative) | follow: Negative |
//!
//! "Follow" means the eyes show the expression of the mood the voice is saying (olivaw-eyes'
//! `Director::follow`). When the voice is off, missing, or stays quiet (cooldown, something more
//! important playing), the eyes answer the same event on their own: the two kits' event tables
//! give the same expression either way.

use crate::Happening;

/// The voice's event for a happening; `None` keeps the voice quiet.
#[cfg(feature = "voice")]
#[must_use]
pub const fn voice_event(h: Happening) -> Option<voice_core::Event> {
    use voice_core::Event as V;
    Some(match h {
        Happening::Boot => V::Boot,
        Happening::Engaged => V::Armed,
        Happening::Stopped => V::Disarmed,
        Happening::Pushed => V::Curious,
        Happening::Fell => V::Fall,
        Happening::CutOut => V::Alarm,
        Happening::LowBattery => V::LowBattery,
        Happening::Shutdown => V::Shutdown,
        Happening::Happy => V::Happy,
        Happening::Connected => V::Connected,
        Happening::Disconnected => V::Disconnected,
        Happening::Parked { .. } | Happening::Unparked => return None,
    })
}

/// What the eyes do on their own.
#[cfg(feature = "eyes")]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum EyesAction {
    /// Answer an event (priorities and cooldowns apply).
    Event(eyes_core::Event),
    /// Change the rest state the eyes return to.
    Rest(eyes_core::Expression),
}

/// The eyes' own answer to a happening.
#[cfg(feature = "eyes")]
#[must_use]
pub const fn eyes_action(h: Happening) -> EyesAction {
    use eyes_core::Event as E;
    EyesAction::Event(match h {
        Happening::Boot => E::Boot,
        Happening::Engaged => E::Armed,
        Happening::Stopped => E::Disarmed,
        Happening::Pushed => E::Bumped,
        Happening::Fell => E::Fall,
        Happening::CutOut => E::Alarm,
        Happening::LowBattery => E::LowBattery,
        Happening::Shutdown => E::Shutdown,
        Happening::Happy => E::Happy,
        Happening::Connected => E::Connected,
        Happening::Disconnected => E::Disconnected,
        Happening::Unparked => E::Wake,
        Happening::Parked { .. } => return EyesAction::Rest(eyes_core::Expression::Sleepy),
    })
}

/// Whether the eyes follow the voice's mood for this happening. Only a push does not: the face
/// has a surprised look and the voice answers with its nearest, a rising curious chirp.
#[must_use]
pub const fn follows_voice(h: Happening) -> bool {
    !matches!(h, Happening::Pushed)
}

/// The expression of a voice mood: the same index in both kits (olivaw-eyes' `From<Mood>`).
#[cfg(all(feature = "voice", feature = "eyes"))]
#[must_use]
pub const fn expression_of(mood: voice_core::Mood) -> eyes_core::Expression {
    use eyes_core::Expression as X;
    use voice_core::Mood as M;
    match mood {
        M::Happy => X::Happy,
        M::Curious => X::Curious,
        M::Affirmative => X::Affirmative,
        M::Negative => X::Negative,
        M::Alarmed => X::Alarmed,
        M::Thinking => X::Thinking,
        M::Greeting => X::Greeting,
        M::Boot => X::Boot,
        M::Shutdown => X::Shutdown,
        M::LowBattery => X::LowBattery,
        M::Fall => X::Dizzy,
        M::Obstacle => X::Focus,
        M::Chatter => X::Chatter,
    }
}

/// The eyes show the mood the voice is saying, unless something more important is showing.
///
/// olivaw-eyes has this as `Director::follow` behind its `voice` feature, but that feature points
/// at a sibling checkout of olivaw-voice and cannot be reached through a git dependency. This is
/// the same rule through the director's public calls; the one difference is that `show` also
/// keeps the eyes' own cooldown and refuses an expression of equal priority, where `follow`
/// skips both. The cooldowns are the voice's own (the same table), so the face can lag the voice
/// only when the eyes already showed that expression in the last 300 ms.
#[cfg(all(feature = "voice", feature = "eyes"))]
pub fn follow(eyes: &mut eyes_core::Director, now_ms: u32, mood: voice_core::Mood) -> Option<eyes_core::Cue> {
    let e = expression_of(mood);
    if !eyes.enabled()
        || eyes
            .playing(now_ms)
            .is_some_and(|current| e.priority() < current.priority())
    {
        return None;
    }
    match mood {
        voice_core::Mood::Boot => eyes.on_event(now_ms, eyes_core::Event::Boot),
        voice_core::Mood::Shutdown => eyes.on_event(now_ms, eyes_core::Event::Shutdown),
        _ => eyes.show(now_ms, e),
    }
}
