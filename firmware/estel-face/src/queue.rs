//! Cues for the eyes, one at a time.
//!
//! The eyes task picks up one cue per 40 ms frame, and a newer cue replaces one it has not picked
//! up yet. When one reading gives two cues (a rest change and a reaction), the second waits
//! [`CueQueue::SPACING_MS`] so both are seen (derivation 06, section 4).

/// A short first-in, first-out list with a minimum time between releases.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct CueQueue<T: Copy, const N: usize = 4> {
    items: [Option<T>; N],
    len: usize,
    last_ms: Option<u32>,
}

impl<T: Copy, const N: usize> Default for CueQueue<T, N> {
    fn default() -> Self {
        Self::new()
    }
}

impl<T: Copy, const N: usize> CueQueue<T, N> {
    /// Longer than one 40 ms eyes frame, with room for a late one.
    pub const SPACING_MS: u32 = 50;

    /// Empty.
    #[must_use]
    pub const fn new() -> Self {
        Self {
            items: [None; N],
            len: 0,
            last_ms: None,
        }
    }

    /// Adds a cue at the back. A full queue drops its oldest: the newest says the most about now.
    pub fn push(&mut self, item: T) {
        if self.len == N {
            self.items.rotate_left(1);
            self.len -= 1;
        }
        self.items[self.len] = Some(item);
        self.len += 1;
    }

    /// The next cue, if one is waiting and the last release was at least the spacing ago.
    pub fn pop(&mut self, now_ms: u32) -> Option<T> {
        if self.len == 0
            || self
                .last_ms
                .is_some_and(|at| now_ms.wrapping_sub(at) < Self::SPACING_MS)
        {
            return None;
        }
        let item = self.items[0].take();
        self.items.rotate_left(1);
        self.len -= 1;
        self.last_ms = Some(now_ms);
        item
    }

    /// Cues waiting.
    #[must_use]
    pub const fn len(&self) -> usize {
        self.len
    }

    /// Nothing waiting.
    #[must_use]
    pub const fn is_empty(&self) -> bool {
        self.len == 0
    }

    /// Forgets everything waiting (the eyes were switched off).
    pub fn clear(&mut self) {
        self.items = [None; N];
        self.len = 0;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn two_cues_in_one_reading_come_out_one_spacing_apart() {
        let mut q: CueQueue<u8> = CueQueue::new();
        q.push(1);
        q.push(2);
        assert_eq!(q.pop(1_000), Some(1));
        assert_eq!(q.pop(1_020), None);
        assert_eq!(q.pop(1_050), Some(2));
        assert!(q.is_empty());
    }

    #[test]
    fn a_full_queue_drops_the_oldest() {
        let mut q: CueQueue<u8, 2> = CueQueue::new();
        for c in 1..=3 {
            q.push(c);
        }
        assert_eq!(q.len(), 2);
        assert_eq!(q.pop(0), Some(2));
        assert_eq!(q.pop(100), Some(3));
        assert_eq!(q.pop(200), None);
    }

    #[test]
    fn the_clock_may_wrap() {
        let mut q: CueQueue<u8> = CueQueue::new();
        q.push(1);
        q.push(2);
        assert_eq!(q.pop(u32::MAX - 10), Some(1));
        assert_eq!(q.pop(u32::MAX), None);
        assert_eq!(q.pop(40), Some(2));
    }
}
