"""Monkeytype-inspired dark color palette and curses attribute helpers."""

from __future__ import annotations

import curses

# 256-color palette indices approximating Monkeytype's Serika Dark theme:
# bg: #323437, sub: #646669, main: #f5f5f5, caret/accent: #e2b714, error: #ca4754
PALETTE: dict[str, int] = {
    "bg": 236,
    "sub": 242,
    "sub_dim": 240,
    "main": 255,
    "caret": 220,
    "error": 203,
    "error_dim": 167,
    "accent": 220,
    "success": 108,
}

_PAIR_SPECS_256: tuple[tuple[int, int, int], ...] = (
    (1, PALETTE["sub"], -1),
    (2, PALETTE["main"], -1),
    (3, PALETTE["error"], -1),
    (4, PALETTE["caret"], -1),
    (5, PALETTE["accent"], -1),
    (6, PALETTE["sub_dim"], -1),
    (7, PALETTE["success"], -1),
    (8, PALETTE["error_dim"], -1),
    (9, PALETTE["sub"], -1),
    (10, PALETTE["main"], PALETTE["bg"]),
)

_PAIR_SPECS_BASIC: tuple[tuple[int, int, int], ...] = (
    (1, curses.COLOR_WHITE, -1),
    (2, curses.COLOR_WHITE, -1),
    (3, curses.COLOR_RED, -1),
    (4, curses.COLOR_YELLOW, -1),
    (5, curses.COLOR_YELLOW, -1),
    (6, curses.COLOR_WHITE, -1),
    (7, curses.COLOR_GREEN, -1),
    (8, curses.COLOR_RED, -1),
    (9, curses.COLOR_WHITE, -1),
    (10, curses.COLOR_WHITE, curses.COLOR_BLACK),
)

_initialized = False


def init_colors(force: bool = False) -> None:
    """Initialize curses color pairs, falling back to basic 8-color mode if needed."""
    global _initialized
    if _initialized and not force:
        return

    try:
        if not curses.has_colors():
            return
        curses.start_color()
        default_bg = -1
        try:
            curses.use_default_colors()
        except curses.error:
            default_bg = curses.COLOR_BLACK

        specs = _PAIR_SPECS_256 if getattr(curses, "COLORS", 0) >= 256 else _PAIR_SPECS_BASIC
        for pair_id, fg, bg in specs:
            curses.init_pair(pair_id, fg, default_bg if bg == -1 else bg)
        _initialized = True
    except (curses.error, ValueError):
        pass


def _color_pair(pair_id: int) -> int:
    """Return a curses color pair attribute, or 0 if curses colors are unavailable."""
    try:
        return curses.color_pair(pair_id)
    except curses.error:
        return 0


def attr_sub() -> int:
    """Muted gray attribute for untyped text."""
    return _color_pair(1)


def attr_sub_dim() -> int:
    """Dimmer muted attribute for dividers and secondary hints."""
    return _color_pair(6) | curses.A_DIM


def attr_main() -> int:
    """Primary attribute for correctly typed characters."""
    return _color_pair(2)


def attr_main_bold() -> int:
    """Bold primary attribute for emphasis and headline numbers."""
    return _color_pair(2) | curses.A_BOLD


def attr_error() -> int:
    """Error attribute for mistyped or extra characters."""
    return _color_pair(3) | curses.A_BOLD


def attr_error_dim() -> int:
    """Dimmer error attribute for missed or past extra characters."""
    return _color_pair(8)


def attr_caret() -> int:
    """Block caret attribute."""
    return _color_pair(4) | curses.A_BOLD | curses.A_REVERSE


def attr_caret_line() -> int:
    """High-contrast steady highlight attribute for active character position."""
    return _color_pair(4) | curses.A_BOLD | curses.A_REVERSE


def attr_accent() -> int:
    """Accent attribute for active mode, timers, and graph bars."""
    return _color_pair(5) | curses.A_BOLD


def attr_success() -> int:
    """Success attribute for high accuracy stats."""
    return _color_pair(7) | curses.A_BOLD


def attr_mode_badge(is_default: bool) -> int:
    """Highlight attribute for the active typing mode pill in the header."""
    if is_default:
        return _color_pair(10) | curses.A_BOLD
    return _color_pair(7) | curses.A_BOLD | curses.A_REVERSE
