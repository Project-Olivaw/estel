//! The face's console commands. The firmware asks `estel_core::cli::parse` first and comes here
//! only for a line it did not know, so a stop is always a stop: none of these starts with `s`.

/// The text added to `help` when the firmware has a face.
pub const HELP: &str = "face: voice on | voice off | eyes on | eyes off | eyes swap | eyes test | face";

/// What a line asks of the face.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Command {
    /// Mute or unmute the voice.
    Voice(bool),
    /// Switch the eyes on or off (off blanks the displays).
    Eyes(bool),
    /// Exchange the two displays: which one is the robot's left (`Layout::swap`).
    EyesSwap,
    /// Show the curious look, which opens one eye wider: the bench check of left and right.
    EyesTest,
    /// Print the face's state and timing.
    Status,
}

/// Parse one line. `None` for anything else.
#[must_use]
pub fn parse(line: &str) -> Option<Command> {
    let mut words = line.split_ascii_whitespace();
    let cmd = match (words.next()?, words.next()) {
        ("voice", Some("on")) => Command::Voice(true),
        ("voice", Some("off")) => Command::Voice(false),
        ("eyes", Some("on")) => Command::Eyes(true),
        ("eyes", Some("off")) => Command::Eyes(false),
        ("eyes", Some("swap")) => Command::EyesSwap,
        ("eyes", Some("test")) => Command::EyesTest,
        ("face", None) => Command::Status,
        _ => return None,
    };
    if words.next().is_some() {
        return None;
    }
    Some(cmd)
}

#[cfg(test)]
mod tests {
    use super::*;

    const LINES: [&str; 7] = [
        "voice on",
        "voice off",
        "eyes on",
        "eyes off",
        "eyes swap",
        "eyes test",
        "face",
    ];

    #[test]
    fn parses_the_commands() {
        assert_eq!(parse("voice off\r"), Some(Command::Voice(false)));
        assert_eq!(parse("  eyes on "), Some(Command::Eyes(true)));
        assert_eq!(parse("eyes swap"), Some(Command::EyesSwap));
        assert_eq!(parse("eyes test"), Some(Command::EyesTest));
        assert_eq!(parse("face"), Some(Command::Status));
        assert_eq!(parse("voice"), None);
        assert_eq!(parse("eyes on now"), None);
        assert_eq!(parse(""), None);
        for line in LINES {
            assert!(parse(line).is_some(), "{line}");
        }
    }

    #[test]
    fn the_core_never_takes_a_face_command_for_its_own_and_a_stop_stays_a_stop() {
        for line in LINES {
            assert_eq!(estel_core::cli::parse(line), None, "{line}");
        }
        for line in ["stop", "s", "status", "STOP"] {
            assert!(estel_core::cli::parse(line).is_some(), "{line}");
            assert_eq!(parse(line), None, "{line}");
        }
    }

    #[test]
    fn the_help_line_names_every_command() {
        for line in LINES {
            assert!(HELP.contains(line), "{line}");
        }
    }
}
