"""Tests for taptype.words."""

from __future__ import annotations

import random
import unittest

from taptype.words import WORD_COUNT, WORDS, _clean_words, generate_sequence


class WordsTests(unittest.TestCase):
    def test_words_are_lowercase_ascii_and_unique(self) -> None:
        self.assertGreaterEqual(WORD_COUNT, 3000)
        self.assertEqual(WORD_COUNT, len(WORDS))
        self.assertEqual(len(WORDS), len(set(WORDS)))
        for word in WORDS:
            self.assertTrue(word.isascii() and word.isalpha() and word.islower(), word)

    def test_clean_words_normalizes_filters_and_dedupes(self) -> None:
        raw = [" Hello ", "WORLD", "hello", "123", "a-b", "café", "", "  ", "test"]
        self.assertEqual(_clean_words(raw), ["hello", "world", "test"])

    def test_generate_sequence_validation_and_empty(self) -> None:
        self.assertEqual(generate_sequence(0), [])
        with self.assertRaises(ValueError):
            generate_sequence(-1)

    def test_generate_sequence_deterministic_without_mutating_global_rng(self) -> None:
        random.seed(999)
        expected_global = random.random()

        random.seed(999)
        seq1 = generate_sequence(50, seed=42)
        seq2 = generate_sequence(50, seed=42)
        actual_global = random.random()

        self.assertEqual(seq1, seq2)
        self.assertEqual(len(seq1), 50)
        self.assertEqual(actual_global, expected_global)

    def test_generate_sequence_larger_than_pool_avoids_immediate_repeats(self) -> None:
        n = WORD_COUNT + 150
        seq = generate_sequence(n, seed=7)
        self.assertEqual(len(seq), n)
        for i in range(1, len(seq)):
            self.assertNotEqual(seq[i], seq[i - 1])
