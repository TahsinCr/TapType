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
    "finger_pinky": 176,
    "finger_ring": 110,
    "finger_middle": 114,
    "finger_index": 220,
    "finger_thumb": 80,
    "hand_left": 117,
    "hand_right": 215,
    "heat_good": 114,
    "heat_slow": 220,
    "heat_bad": 203,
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
    (11, PALETTE["finger_pinky"], -1),
    (12, PALETTE["finger_ring"], -1),
    (13, PALETTE["finger_middle"], -1),
    (14, PALETTE["finger_index"], -1),
    (15, PALETTE["finger_thumb"], -1),
    (16, PALETTE["hand_left"], -1),
    (17, PALETTE["hand_right"], -1),
    (18, PALETTE["heat_good"], -1),
    (19, PALETTE["heat_slow"], -1),
    (20, PALETTE["heat_bad"], -1),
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
    (11, curses.COLOR_MAGENTA, -1),
    (12, curses.COLOR_BLUE, -1),
    (13, curses.COLOR_GREEN, -1),
    (14, curses.COLOR_YELLOW, -1),
    (15, curses.COLOR_CYAN, -1),
    (16, curses.COLOR_CYAN, -1),
    (17, curses.COLOR_YELLOW, -1),
    (18, curses.COLOR_GREEN, -1),
    (19, curses.COLOR_YELLOW, -1),
    (20, curses.COLOR_RED, -1),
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


_FINGER_PAIR_MAP: dict[str, int] = {
    "pinky": 11,
    "ring": 12,
    "middle": 13,
    "index": 14,
    "thumb": 15,
}


def _finger_pair_id(finger: str) -> int:
    """Map a finger identifier (e.g. 'L_INDEX', 'pinky', 'THUMB') to its color pair ID."""
    norm = finger.strip().upper()
    if norm.startswith("L_") or norm.startswith("R_"):
        norm = norm[2:]
    return _FINGER_PAIR_MAP.get(norm.lower(), 5)


def attr_finger_key(finger: str, *, active: bool = False, lookahead: bool = False) -> int:
    """Attribute for a keyboard key colored by its assigned finger zone."""
    pid = _finger_pair_id(finger)
    if active:
        return _color_pair(pid) | curses.A_BOLD | curses.A_REVERSE
    if lookahead:
        return _color_pair(pid) | curses.A_DIM
    return attr_sub()


def attr_finger_block(finger: str, *, active: bool = False, lookahead: bool = False) -> int:
    """Attribute for a finger silhouette block in the equalizer display."""
    pid = _finger_pair_id(finger)
    if active:
        return _color_pair(pid) | curses.A_BOLD
    if lookahead:
        return _color_pair(pid) | curses.A_DIM
    return attr_sub_dim()


def attr_hand(hand: str) -> int:
    """Attribute for left/right hand balance indicators."""
    norm = hand.strip().lower()
    if norm == "left":
        return _color_pair(16) | curses.A_BOLD
    if norm == "right":
        return _color_pair(17) | curses.A_BOLD
    return attr_sub()


def attr_heatmap(level: str, *, reverse: bool = True) -> int:
    """Attribute for post-drill keyboard heatmap ('good', 'slow', 'bad')."""
    pair_map = {"good": 18, "slow": 19, "bad": 20}
    pid = pair_map.get(level.strip().lower())
    if pid is None:
        return attr_sub_dim()
    attr = _color_pair(pid) | curses.A_BOLD
    if reverse:
        attr |= curses.A_REVERSE
    return attr


def attr_error_flash() -> int:
    """High-contrast red flash attribute for wrong key presses."""
    return _color_pair(3) | curses.A_BOLD | curses.A_REVERSE
