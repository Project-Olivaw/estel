//! Face and voice together: the same mood for the same happening, and the runtime switches.
#![cfg(all(feature = "voice", feature = "eyes"))]

use estel_core::{Fault, Mode};
use estel_face::reaction::{EyesAction, expression_of, eyes_action, follows_voice, voice_event};
use estel_face::{Face, Happening, Out, Snapshot, salt};
use eyes_core::Expression;
use voice_core::Mood;

const ALL: [Happening; 14] = [
    Happening::Boot,
    Happening::Engaged,
    Happening::Stopped,
    Happening::Pushed,
    Happening::Fell,
    Happening::CutOut,
    Happening::Parked { forward: true },
    Happening::Parked { forward: false },
    Happening::Unparked,
    Happening::LowBattery,
    Happening::Shutdown,
    Happening::Happy,
    Happening::Connected,
    Happening::Disconnected,
];

#[test]
fn every_voice_mood_has_the_expression_with_the_same_index() {
    for m in Mood::ALL {
        assert_eq!(expression_of(m).index(), m.index(), "{m:?}");
    }
}

#[test]
fn the_voice_and_the_eyes_answer_every_happening_with_the_same_mood() {
    for h in ALL {
        let EyesAction::Event(eyes) = eyes_action(h) else {
            assert!(
                voice_event(h).is_none(),
                "{h:?}: a rest change is the eyes' alone"
            );
            continue;
        };
        match voice_event(h) {
            Some(v) if follows_voice(h) => {
                assert_eq!(expression_of(v.mood()), eyes.expression(), "{h:?}");
            }
            Some(v) => {
                // The push: Surprised on the face, the curious chirp in the voice.
                assert_eq!(
                    (h, v.mood(), eyes.expression()),
                    (Happening::Pushed, Mood::Curious, Expression::Surprised)
                );
            }
            None => assert_eq!(h, Happening::Unparked),
        }
    }
}

/// Drives a face at 50 Hz and keeps what it said and showed.
struct Rig {
    face: Face,
    s: Snapshot,
    said: Vec<Mood>,
    shown: Vec<Expression>,
}

impl Rig {
    fn new() -> Self {
        Self {
            face: Face::new(salt("ESTEL")),
            s: Snapshot::IDLE,
            said: Vec::new(),
            shown: Vec::new(),
        }
    }

    fn run(&mut self, ms: u32, change: impl Fn(&mut Snapshot)) -> Out {
        let mut last = None;
        for _ in 0..ms / 20 {
            change(&mut self.s);
            let out = self.face.step(&self.s);
            if let Some(req) = &out.say {
                self.said.push(req.mood);
            }
            if let Some(cue) = out.cue {
                self.shown.push(cue.expression);
            }
            last = Some(out);
            self.s.now_ms += 20;
        }
        last.unwrap_or_else(|| self.face.step(&self.s))
    }

    fn clear(&mut self) {
        self.said.clear();
        self.shown.clear();
    }
}

#[test]
fn boot_engage_and_a_fall_sound_and_look_the_same() {
    let mut r = Rig::new();
    r.run(200, |_| {});
    assert_eq!(r.said, vec![Mood::Boot]);
    assert_eq!(r.shown, vec![Expression::Boot]);
    r.run(3_000, |_| {});
    r.clear();
    r.run(200, |s| s.mode = Mode::Standby);
    r.run(200, |s| s.mode = Mode::Balancing);
    assert_eq!(r.said, vec![Mood::Affirmative]);
    assert_eq!(r.shown, vec![Expression::Affirmative]);
    r.run(3_000, |_| {});
    r.clear();
    r.run(200, |s| {
        s.mode = Mode::Fault(Fault::Tilt);
        s.tilt_rad = 0.9;
    });
    assert_eq!(r.said, vec![Mood::Fall]);
    assert_eq!(r.shown, vec![Expression::Dizzy]);
    // Lying still on its hands: drowsy eyes, a quiet voice.
    r.clear();
    r.run(3_000, |s| s.rate_rad_s = 0.0);
    assert!(r.said.is_empty());
    assert_eq!(r.shown, vec![Expression::Sleepy]);
}

#[test]
fn a_push_is_a_surprised_look_and_a_curious_chirp() {
    let mut r = Rig::new();
    r.run(3_000, |s| s.mode = Mode::Balancing);
    r.clear();
    r.run(100, |s| s.rate_rad_s = 2.0);
    assert_eq!(r.said, vec![Mood::Curious]);
    assert_eq!(r.shown, vec![Expression::Surprised]);
}

#[test]
fn a_muted_voice_leaves_the_eyes_answering_alone() {
    let mut r = Rig::new();
    r.face.set_voice_enabled(false);
    r.run(3_000, |_| {});
    r.run(3_000, |s| s.mode = Mode::Balancing);
    assert!(r.said.is_empty());
    assert_eq!(r.shown, vec![Expression::Boot, Expression::Affirmative]);
    r.clear();
    r.run(200, |s| s.mode = Mode::Fault(Fault::Saturated));
    assert!(r.said.is_empty());
    assert_eq!(r.shown, vec![Expression::Alarmed]);
}

#[test]
fn eyes_off_show_nothing_and_the_voice_still_speaks() {
    let mut r = Rig::new();
    r.face.set_eyes_enabled(false);
    r.run(3_000, |_| {});
    r.run(3_000, |s| s.linked = true);
    assert!(r.shown.is_empty());
    assert_eq!(r.said, vec![Mood::Boot, Mood::Greeting]);
}

#[test]
fn the_gaze_follows_the_turn_and_the_voice_rises_with_speed() {
    let mut r = Rig::new();
    let out = r.run(200, |s| {
        s.mode = Mode::Balancing;
        s.speed_ref_m_s = 0.25;
        s.half_difference_m_s = -0.085;
    });
    assert_eq!(out.eyes.speed_permille, 500);
    assert_eq!(out.eyes.turn_permille, -500);
    assert_eq!(out.voice.speed_permille, 500);
    assert_eq!(out.voice.live_pitch_permille(), 1125);
}

#[test]
fn a_quiet_robot_chatters_now_and_then_but_not_on_its_stand() {
    let mut r = Rig::new();
    r.run(5 * 60_000, |s| s.mode = Mode::Balancing);
    let chatter = r.said.iter().filter(|m| **m == Mood::Chatter).count();
    assert!((3..=15).contains(&chatter), "{chatter} in five minutes");
    let chatter_looks = r.shown.iter().filter(|e| **e == Expression::Chatter).count();
    assert!(chatter_looks >= 1, "the eyes follow the chatter");
    assert!(
        !r.shown.contains(&Expression::Sleep),
        "never asleep while balancing"
    );

    let mut r = Rig::new();
    r.run(5 * 60_000, |s| {
        s.mode = Mode::Fault(Fault::Tilt);
        s.tilt_rad = 1.0;
    });
    assert!(!r.said.contains(&Mood::Chatter), "parked robots do not chatter");
}

#[test]
fn shutdown_darkens_the_eyes_and_silences_the_chatter() {
    let mut r = Rig::new();
    r.run(3_000, |s| s.battery_empty = true);
    assert_eq!(r.said, vec![Mood::Boot, Mood::Shutdown]);
    assert_eq!(r.shown, vec![Expression::Boot, Expression::Shutdown]);
    r.clear();
    r.run(5 * 60_000, |_| {});
    assert!(r.said.is_empty() && r.shown.is_empty());
}

#[test]
fn the_bench_test_shows_the_curious_look() {
    let mut r = Rig::new();
    r.run(3_000, |_| {});
    r.clear();
    r.face.look(r.s.now_ms, Expression::Curious);
    r.run(100, |_| {});
    assert_eq!(r.shown, vec![Expression::Curious]);
}

#[test]
fn a_restarted_eyes_task_gets_the_rest_state_back_before_the_bench_test() {
    let mut r = Rig::new();
    r.run(5_000, |_| {});
    r.clear();
    r.face.eyes_restarted();
    r.face.look(r.s.now_ms, Expression::Curious);
    r.run(200, |_| {});
    assert_eq!(r.shown, vec![Expression::Neutral, Expression::Curious]);
}
