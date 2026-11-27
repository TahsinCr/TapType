"""Core typing session state, statistics, and line-wrapping logic."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Sequence, Tuple

from .words import generate_sequence

MODES: Tuple[int, ...] = (30, 50)
MODE_LABELS: Tuple[str, ...] = ("30s", "50s")

INITIAL_WORDS = 300
REPLENISH_THRESHOLD = 40
REPLENISH_BATCH = 80
MAX_EXTRA_CHARS = 8


@dataclass(frozen=True)
class FinalStats:
    """Aggregated end-of-test typing statistics."""

    wpm: int
    raw: int
    acc: float
    correct_chars: int
    incorrect_chars: int
    extra_chars: int
    missed_chars: int
    correct_spaces: int
    total_spaces: int
    raw_chars: int

    @property
    def chars_str(self) -> str:
        """Return formatted 'correct/total' character count."""
        return f"{self.correct_chars + self.correct_spaces}/{self.raw_chars}"


def _tally_word(
    word: str, typed: str, *, count_missed: bool
) -> Tuple[int, int, int, int]:
    """Return (correct, incorrect, extra, missed) character counts for one word."""
    correct = 0
    incorrect = 0
    extra = 0
    missed = 0

    overlap = min(len(word), len(typed))
    for i in range(overlap):
        if typed[i] == word[i]:
            correct += 1
        else:
            incorrect += 1

    if len(typed) > len(word):
        extra = len(typed) - len(word)
    elif count_missed and len(word) > len(typed):
        missed = len(word) - len(typed)

    return correct, incorrect, extra, missed


def visible_correct_chars(
    words: Sequence[str], inputs: Sequence[str], cur_word: int
) -> int:
    """Count currently visible correct characters (including spaces) for live WPM."""
    correct = 0
    limit = min(cur_word, len(words), len(inputs))
    for i in range(limit):
        w = words[i]
        t = inputs[i]
        for j in range(min(len(w), len(t))):
            if t[j] == w[j]:
                correct += 1
        if t == w:
            correct += 1

    if cur_word < len(words) and cur_word < len(inputs):
        w = words[cur_word]
        t = inputs[cur_word]
        for j in range(min(len(w), len(t))):
            if t[j] == w[j]:
                correct += 1

    return correct


def compute_final_stats(
    words: Sequence[str],
    inputs: Sequence[str],
    cur_word: int,
    elapsed: float,
) -> FinalStats:
    """Compute final WPM, raw WPM, accuracy, and character breakdown."""
    correct_chars = 0
    incorrect_chars = 0
    extra_chars = 0
    missed_chars = 0
    correct_spaces = 0

    completed = min(cur_word, len(words), len(inputs))
    total_spaces = completed

    for i in range(completed):
        w = words[i]
        t = inputs[i]
        if t == w:
            correct_spaces += 1
        c, inc, ext, mis = _tally_word(w, t, count_missed=True)
        correct_chars += c
        incorrect_chars += inc
        extra_chars += ext
        missed_chars += mis

    if cur_word < len(words) and cur_word < len(inputs):
        w = words[cur_word]
        t = inputs[cur_word]
        c, inc, ext, mis = _tally_word(w, t, count_missed=len(t) > 0)
        correct_chars += c
        incorrect_chars += inc
        extra_chars += ext
        missed_chars += mis

    total_typed_chars = correct_chars + incorrect_chars + extra_chars
    raw_chars = (
        correct_chars + incorrect_chars + extra_chars + missed_chars + total_spaces
    )

    if total_typed_chars == 0:
        return FinalStats(
            wpm=0,
            raw=0,
            acc=100.0,
            correct_chars=0,
            incorrect_chars=0,
            extra_chars=0,
            missed_chars=0,
            correct_spaces=0,
            total_spaces=0,
            raw_chars=0,
        )

    mins = max(elapsed, 1.0) / 60.0
    wpm = round((correct_chars + correct_spaces) / 5 / mins)
    raw = round(raw_chars / 5 / mins)
    acc = round(correct_chars / total_typed_chars * 100, 1)

    return FinalStats(
        wpm=wpm,
        raw=raw,
        acc=acc,
        correct_chars=correct_chars,
        incorrect_chars=incorrect_chars,
        extra_chars=extra_chars,
        missed_chars=missed_chars,
        correct_spaces=correct_spaces,
        total_spaces=total_spaces,
        raw_chars=raw_chars,
    )


def build_lines(words: Sequence[str], available_w: int) -> List[List[int]]:
    """Pack word indices into lines that fit within `available_w` columns."""
    lines: List[List[int]] = []
    cur: List[int] = []
    cur_len = 0
    for idx, word in enumerate(words):
        need = len(word) + (1 if cur else 0)
        if cur and cur_len + need > available_w:
            lines.append(cur)
            cur = [idx]
            cur_len = len(word)
        else:
            cur.append(idx)
            cur_len += need
    if cur:
        lines.append(cur)
    return lines


@dataclass
class TypingSession:
    """Mutable state for a single typing test and mode configuration."""

    mode_idx: int = 0
    word_generator: Callable[[int], List[str]] = generate_sequence
    duration: int = field(init=False)
    words: List[str] = field(init=False)
    inputs: List[str] = field(init=False)
    cur_word: int = field(default=0, init=False)
    started: bool = field(default=False, init=False)
    start_time: float = field(default=0.0, init=False)
    elapsed: float = field(default=0.0, init=False)
    remaining: float = field(init=False)
    finished: bool = field(default=False, init=False)
    total_keystrokes: int = field(default=0, init=False)
    correct_keystrokes: int = field(default=0, init=False)
    wpm_history: List[int] = field(default_factory=list, init=False)
    raw_history: List[int] = field(default_factory=list, init=False)
    last_second: int = field(default=-1, init=False)
    words_version: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self.reset(self.mode_idx)

    def reset(self, new_mode_idx: int | None = None) -> None:
        """Reset test state, optionally switching to a new mode index."""
        if new_mode_idx is not None:
            self.mode_idx = new_mode_idx
        self.duration = MODES[self.mode_idx]
        self.words = list(self.word_generator(INITIAL_WORDS))
        self.inputs = [""] * len(self.words)
        self.cur_word = 0
        self.started = False
        self.start_time = 0.0
        self.elapsed = 0.0
        self.remaining = float(self.duration)
        self.finished = False
        self.total_keystrokes = 0
        self.correct_keystrokes = 0
        self.wpm_history = []
        self.raw_history = []
        self.last_second = -1
        self.words_version += 1

    def _start_if_needed(self, now: float) -> None:
        if not self.started:
            self.started = True
            self.start_time = now
            self.elapsed = 0.0
            self.remaining = float(self.duration)
            self.last_second = -1
            self.wpm_history = []
            self.raw_history = []

    def tick(self, now: float) -> bool:
        """Advance timer and record per-second WPM history.

        Returns True if the visible second or finished state changed.
        """
        if not self.started or self.finished:
            self.remaining = float(self.duration) if not self.started else 0.0
            return False

        prev_display_sec = max(0, int(self.remaining + 0.999999))
        self.elapsed = max(0.0, now - self.start_time)
        self.remaining = self.duration - self.elapsed

        just_finished = False
        if self.remaining <= 0:
            self.remaining = 0.0
            self.elapsed = float(self.duration)
            self.finished = True
            just_finished = True

        sec = int(self.elapsed)
        if sec != self.last_second and 0 <= sec <= self.duration:
            self.last_second = sec
            mins = max(self.elapsed, 0.5) / 60.0
            correct_vis = visible_correct_chars(self.words, self.inputs, self.cur_word)
            wpm_now = max(0, int(correct_vis / 5 / mins))
            raw_now = max(0, int(self.total_keystrokes / 5 / mins))
            self.wpm_history.append(wpm_now)
            self.raw_history.append(raw_now)

        new_display_sec = 0 if self.finished else max(0, int(self.remaining + 0.999999))
        return just_finished or new_display_sec != prev_display_sec

    def live_metrics(self) -> Tuple[int, float]:
        """Return (live_wpm, live_accuracy_percent)."""
        if not self.started or self.finished:
            return 0, 100.0
        mins = max(self.elapsed, 0.2) / 60.0
        correct_vis = visible_correct_chars(self.words, self.inputs, self.cur_word)
        live_wpm = int(correct_vis / 5 / mins)
        live_acc = (
            (self.correct_keystrokes / self.total_keystrokes * 100.0)
            if self.total_keystrokes > 0
            else 100.0
        )
        return live_wpm, min(100.0, live_acc)

    def type_char(self, ch: str, now: float) -> Tuple[bool, bool]:
        """Process a typed character. Returns (accepted, is_correct)."""
        if self.finished or self.cur_word >= len(self.words):
            return False, False

        cur = self.inputs[self.cur_word]
        word = self.words[self.cur_word]
        if len(cur) >= len(word) + MAX_EXTRA_CHARS:
            return False, False

        self._start_if_needed(now)
        pos = len(cur)
        self.inputs[self.cur_word] = cur + ch
        self.total_keystrokes += 1

        is_correct = pos < len(word) and ch == word[pos]
        if is_correct:
            self.correct_keystrokes += 1
        return True, is_correct

    def advance_word(self, now: float) -> bool:
        """Advance to the next word on space. Returns True if advanced."""
        if self.finished or self.cur_word >= len(self.words):
            return False

        cur = self.inputs[self.cur_word]
        if cur == "":
            return False

        self._start_if_needed(now)
        self.total_keystrokes += 1
        if cur == self.words[self.cur_word]:
            self.correct_keystrokes += 1

        self.cur_word += 1
        if self.cur_word >= len(self.words) - REPLENISH_THRESHOLD:
            more = list(self.word_generator(REPLENISH_BATCH))
            self.words.extend(more)
            self.inputs.extend([""] * len(more))
            self.words_version += 1
        if self.cur_word >= len(self.inputs):
            self.inputs.append("")
        return True

    def backspace(self) -> bool:
        """Delete the last char of the current word, or step back to an incorrect/incomplete previous word."""
        if self.finished or self.cur_word >= len(self.inputs):
            return False
        cur = self.inputs[self.cur_word]
        if cur:
            self.inputs[self.cur_word] = cur[:-1]
            return True
        if self.cur_word > 0:
            prev_idx = self.cur_word - 1
            if self.inputs[prev_idx] != self.words[prev_idx]:
                self.cur_word = prev_idx
                return True
        return False

    def clear_word(self) -> bool:
        """Clear all characters typed in the current word."""
        if self.finished or self.cur_word >= len(self.inputs):
            return False
        if not self.inputs[self.cur_word]:
            return False
        self.inputs[self.cur_word] = ""
        return True

    def final_stats(self) -> FinalStats:
        """Compute final statistics for the current session."""
        return compute_final_stats(
            self.words, self.inputs, self.cur_word, self.elapsed
        )
