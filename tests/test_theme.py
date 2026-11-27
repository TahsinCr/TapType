"""Tests for taptype.theme."""

from __future__ import annotations

import curses
import unittest
from unittest.mock import MagicMock, patch

from taptype import theme


class ThemeTests(unittest.TestCase):
    def tearDown(self) -> None:
        theme._initialized = False

    def test_palette_contains_expected_keys(self) -> None:
        expected = {"bg", "sub", "sub_dim", "main", "caret", "error", "error_dim", "accent", "success"}
        self.assertTrue(expected.issubset(theme.PALETTE.keys()))

    def test_init_colors_256_and_basic_fallback(self) -> None:
        mock_curses = MagicMock()
        mock_curses.COLOR_WHITE = curses.COLOR_WHITE
        mock_curses.COLOR_RED = curses.COLOR_RED
        mock_curses.COLOR_YELLOW = curses.COLOR_YELLOW
        mock_curses.COLOR_GREEN = curses.COLOR_GREEN
        mock_curses.COLOR_BLACK = curses.COLOR_BLACK
        mock_curses.error = curses.error
        mock_curses.has_colors.return_value = True
        mock_curses.COLORS = 256

        with patch.object(theme, "curses", mock_curses):
            theme.init_colors(force=True)
            self.assertTrue(theme._initialized)
            self.assertEqual(mock_curses.init_pair.call_count, 10)
            mock_curses.init_pair.assert_any_call(1, theme.PALETTE["sub"], -1)

            mock_curses.init_pair.reset_mock()
            mock_curses.COLORS = 8
            mock_curses.use_default_colors.side_effect = curses.error("no default")
            theme.init_colors(force=True)
            mock_curses.init_pair.assert_any_call(3, curses.COLOR_RED, curses.COLOR_BLACK)

    def test_init_colors_no_colors_available(self) -> None:
        mock_curses = MagicMock()
        mock_curses.error = curses.error
        mock_curses.has_colors.return_value = False

        with patch.object(theme, "curses", mock_curses):
            theme.init_colors(force=True)
            self.assertFalse(theme._initialized)
            mock_curses.start_color.assert_not_called()

    def test_attr_helpers_return_int_when_curses_uninitialized(self) -> None:
        with patch.object(theme.curses, "color_pair", side_effect=curses.error("not init")):
            attrs = [
                theme.attr_sub(),
                theme.attr_sub_dim(),
                theme.attr_main(),
                theme.attr_main_bold(),
                theme.attr_error(),
                theme.attr_error_dim(),
                theme.attr_caret(),
                theme.attr_caret_line(),
                theme.attr_accent(),
                theme.attr_success(),
            ]
            for val in attrs:
                self.assertIsInstance(val, int)
