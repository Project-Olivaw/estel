//! A robot built with only one of the kits.
#![cfg(any(
    all(feature = "eyes", not(feature = "voice")),
    all(feature = "voice", not(feature = "eyes"))
))]

use estel_core::{Fault, Mode};
use estel_face::{Face, Snapshot, salt};

fn fall(face: &mut Face) -> Vec<estel_face::Out> {
    let mut s = Snapshot::IDLE;
    let mut outs = Vec::new();
    for k in 0..400 {
        s.now_ms = k * 20;
        s.mode = match k {
            0..150 => Mode::Disarmed,
            150..250 => Mode::Balancing,
            _ => Mode::Fault(Fault::Tilt),
        };
        outs.push(face.step(&s));
    }
    outs
}

#[cfg(feature = "eyes")]
#[test]
fn the_eyes_alone_answer_every_event() {
    use eyes_core::Expression;
    let shown: Vec<Expression> = fall(&mut Face::new(salt("ESTEL")))
        .iter()
        .filter_map(|o| o.cue.map(|c| c.expression))
        .collect();
    assert_eq!(
        shown,
        vec![Expression::Boot, Expression::Affirmative, Expression::Dizzy]
    );
}

#[cfg(feature = "voice")]
#[test]
fn the_voice_alone_answers_every_event() {
    use voice_core::Mood;
    let said: Vec<Mood> = fall(&mut Face::new(salt("ESTEL")))
        .iter()
        .filter_map(|o| o.say.as_ref().map(|r| r.mood))
        .collect();
    assert_eq!(said, vec![Mood::Boot, Mood::Affirmative, Mood::Fall]);
}
