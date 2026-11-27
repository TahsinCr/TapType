"""Tests for taptype.engine."""

from __future__ import annotations

import unittest

from taptype.engine import (
    INITIAL_WORDS,
    MAX_EXTRA_CHARS,
    MODES,
    REPLENISH_BATCH,
    REPLENISH_THRESHOLD,
    TypingSession,
    build_lines,
    compute_final_stats,
    visible_correct_chars,
)


def _fixed_words(n: int) -> list[str]:
    base = ["the", "quick", "brown", "fox", "jumps"]
    return [base[i % len(base)] for i in range(n)]


class EngineTests(unittest.TestCase):
    def test_session_init_and_reset(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        self.assertEqual(session.mode_idx, 0)
        self.assertEqual(session.duration, MODES[0])
        self.assertEqual(len(session.words), INITIAL_WORDS)
        self.assertEqual(len(session.inputs), INITIAL_WORDS)
        self.assertFalse(session.started)
        self.assertFalse(session.finished)

        session.type_char("t", now=10.0)
        self.assertTrue(session.started)
        session.reset(new_mode_idx=1)
        self.assertEqual(session.mode_idx, 1)
        self.assertEqual(session.duration, MODES[1])
        self.assertFalse(session.started)
        self.assertEqual(session.cur_word, 0)
        self.assertEqual(session.total_keystrokes, 0)

    def test_type_char_backspace_and_clear_word(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        self.assertFalse(session.backspace())
        self.assertFalse(session.clear_word())

        self.assertEqual(session.type_char("t", now=1.0), (True, True))
        self.assertEqual(session.type_char("x", now=1.1), (True, False))
        self.assertEqual(session.inputs[0], "tx")
        self.assertEqual(session.total_keystrokes, 2)
        self.assertEqual(session.correct_keystrokes, 1)

        self.assertTrue(session.backspace())
        self.assertEqual(session.inputs[0], "t")
        self.assertTrue(session.clear_word())
        self.assertEqual(session.inputs[0], "")
        self.assertFalse(session.backspace())

    def test_backspace_crosses_word_only_on_error_or_incomplete(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        # Word 0 ("the") typed correctly -> locked
        for ch in "the":
            session.type_char(ch, now=1.0)
        self.assertTrue(session.advance_word(now=1.1))
        self.assertFalse(session.backspace())
        self.assertEqual(session.cur_word, 1)

        # Word 1 ("quick") typed with error -> backspace returns to word 1
        for ch in "qux":
            session.type_char(ch, now=1.2)
        self.assertTrue(session.advance_word(now=1.3))
        self.assertEqual(session.cur_word, 2)
        self.assertTrue(session.backspace())
        self.assertEqual(session.cur_word, 1)
        self.assertEqual(session.inputs[1], "qux")

    def test_max_extra_chars_cap(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        word_len = len(session.words[0])  # "the" -> 3
        for i in range(word_len + MAX_EXTRA_CHARS):
            accepted, _ = session.type_char("a", now=1.0 + i * 0.01)
            self.assertTrue(accepted)
        self.assertEqual(session.type_char("a", now=2.0), (False, False))

    def test_advance_word_and_replenish(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        # Cannot advance on empty current word
        self.assertFalse(session.advance_word(now=1.0))

        for ch in "the":
            session.type_char(ch, now=1.0)
        self.assertTrue(session.advance_word(now=1.2))
        self.assertEqual(session.cur_word, 1)
        self.assertEqual(session.correct_keystrokes, 4)  # 3 chars + 1 space

        # Advance until replenish threshold triggers
        initial_version = session.words_version
        target = INITIAL_WORDS - REPLENISH_THRESHOLD
        while session.cur_word < target:
            session.type_char("a", now=2.0)
            session.advance_word(now=2.1)

        self.assertEqual(len(session.words), INITIAL_WORDS + REPLENISH_BATCH)
        self.assertEqual(len(session.inputs), len(session.words))
        self.assertGreater(session.words_version, initial_version)

    def test_tick_records_history_and_finishes(self) -> None:
        session = TypingSession(word_generator=_fixed_words)
        for ch in "the":
            session.type_char(ch, now=100.0)

        self.assertTrue(session.tick(101.0))
        self.assertEqual(len(session.wpm_history), 1)
        self.assertEqual(len(session.raw_history), 1)
        self.assertFalse(session.finished)

        self.assertTrue(session.tick(100.0 + session.duration))
        self.assertTrue(session.finished)
        self.assertEqual(session.remaining, 0.0)
        self.assertFalse(session.tick(200.0))
        self.assertEqual(session.type_char("q", now=200.0), (False, False))

    def test_compute_final_stats_empty_and_mixed(self) -> None:
        empty = compute_final_stats(["the", "quick"], ["", ""], cur_word=0, elapsed=10.0)
        self.assertEqual(empty.wpm, 0)
        self.assertEqual(empty.raw, 0)
        self.assertEqual(empty.acc, 100.0)
        self.assertEqual(empty.chars_str, "0/0")

        # Word 0: "the" -> "the" (3 correct + 1 correct space)
        # Word 1: "quick" -> "quxckz" (4 correct, 1 incorrect, 1 extra, 0 missed, 0 correct space)
        # Word 2 (partial): "brown" -> "br" (2 correct, 3 missed)
        stats = compute_final_stats(
            ["the", "quick", "brown"],
            ["the", "quxckz", "br"],
            cur_word=2,
            elapsed=60.0,
        )
        self.assertEqual(stats.correct_chars, 9)
        self.assertEqual(stats.incorrect_chars, 1)
        self.assertEqual(stats.extra_chars, 1)
        self.assertEqual(stats.missed_chars, 3)
        self.assertEqual(stats.correct_spaces, 1)
        self.assertEqual(stats.total_spaces, 2)
        self.assertEqual(stats.raw_chars, 16)
        self.assertEqual(stats.wpm, 2)  # (9 + 1) / 5 / 1.0 = 2
        self.assertEqual(stats.raw, 3)  # round(16 / 5 / 1.0) = 3
        self.assertEqual(stats.acc, 81.8)  # round(9 / 11 * 100, 1)
        self.assertEqual(stats.chars_str, "10/16")

    def test_visible_correct_chars(self) -> None:
        self.assertEqual(
            visible_correct_chars(["the", "quick", "fox"], ["the", "qux", "f"], cur_word=2),
            7,  # "the" (3+1) + "qu" (2, no space since not exact) + "f" (1) = 7
        )

    def test_build_lines_wrapping(self) -> None:
        words = ["alpha", "beta", "gamma", "superlongword"]
        lines = build_lines(words, available_w=10)
        # "alpha beta" = 5 + 1 + 4 = 10 -> fits on line 0
        # "gamma" = 5 -> line 1
        # "superlongword" = 13 (> 10) -> own line 2
        self.assertEqual(lines, [[0, 1], [2], [3]])
