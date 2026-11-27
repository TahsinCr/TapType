#!/usr/bin/env python3
"""taptype — minimal, monkeytype-inspired terminal typing test."""

from __future__ import annotations

import argparse
import curses
import math
import os
import sys
import time
from typing import List, Optional, Sequence, Tuple

from . import __version__, sound
from .engine import (
    FinalStats,
    MODE_LABELS,
    TypingSession,
    build_lines,
)
from .theme import (
    attr_accent,
    attr_caret,
    attr_caret_line,
    attr_error,
    attr_error_dim,
    attr_main,
    attr_sub,
    attr_sub_dim,
    init_colors,
)
from .words import WORDS

GRAPH_H = 7
GRAPH_W = 52
MIN_TERM_W = 50
MIN_TERM_H = 16

_CLEAR_WORD_KEYS = (23, 127) if sys.platform == "win32" else (23, 8)
_BACKSPACE_KEYS = (
    (curses.KEY_BACKSPACE, 8, 263)
    if sys.platform == "win32"
    else (curses.KEY_BACKSPACE, 127, 263)
)


def _safe_addstr(stdscr: curses.window, y: int, x: int, text: str, attr: int) -> None:
    """Write text to curses window, degrading gracefully on bounds or encoding errors."""
    if y < 0 or x < 0:
        return
    try:
        stdscr.addstr(y, x, text, attr)
    except UnicodeEncodeError:
        try:
            stdscr.addstr(y, x, text.encode("ascii", "replace").decode("ascii"), attr)
        except curses.error:
            pass
    except curses.error:
        pass


def _draw_header(
    stdscr: curses.window,
    w: int,
    mode_idx: int,
    muted: bool,
) -> None:
    """Render minimalist top brand, mode pills, and sound status."""
    logo = "taptype"
    _safe_addstr(
        stdscr, 1, max(0, (w - len(logo)) // 2), logo, attr_sub_dim() | curses.A_BOLD
    )

    y = 3
    snd = "♪ off" if muted else "♪ on"
    # Total width: " 30s " (5) + " " (1) + " 50s " (5) + "  •  " (5) + "english" (7) + "  •  " (5) + snd (4-5)
    bar_w = sum(len(lbl) + 2 for lbl in MODE_LABELS) + (len(MODE_LABELS) - 1) + 5 + 7 + 5 + len(snd)
    x = max(2, (w - bar_w) // 2)

    for i, label in enumerate(MODE_LABELS):
        txt = f" {label} "
        attr = attr_caret() if i == mode_idx else attr_sub()
        _safe_addstr(stdscr, y, x, txt, attr)
        x += len(txt)
        if i < len(MODE_LABELS) - 1:
            x += 1

    _safe_addstr(stdscr, y, x, "  •  ", attr_sub_dim())
    x += 5
    _safe_addstr(stdscr, y, x, "english", attr_sub())
    x += 7
    _safe_addstr(stdscr, y, x, "  •  ", attr_sub_dim())
    x += 5
    _safe_addstr(stdscr, y, x, snd, attr_sub() if not muted else attr_sub_dim())

    line = "─" * max(0, min(w - 8, 56))
    _safe_addstr(
        stdscr, y + 1, max(0, (w - len(line)) // 2), line, attr_sub_dim() | curses.A_DIM
    )


def _draw_footer(stdscr: curses.window, w: int, h: int) -> None:
    """Render minimal keyboard shortcut hints along the bottom of the screen."""
    y = h - 3
    if y < 6:
        return
    txt = "tab  restart   •   1 / 2  mode   •   M  sound   •   Q  quit"
    if len(txt) > w - 4:
        txt = "tab restart • 1/2 mode • M sound • Q quit"
    _safe_addstr(stdscr, y, max(0, (w - len(txt)) // 2), txt, attr_sub_dim())


def _draw_words(
    stdscr: curses.window,
    session: TypingSession,
    lines: List[List[int]],
    h: int,
    w: int,
    available_w: int,
    time_left: int,
    live_wpm: int,
    live_acc: float,
) -> None:
    """Render live timer/metrics above a spacious 3-line word block with steady caret."""
    start_x = (w - available_w) // 2

    cur_line_idx = 0
    for li, line in enumerate(lines):
        if session.cur_word in line:
            cur_line_idx = li
            break

    visible_lines = 3
    top = max(0, cur_line_idx - 1)
    if top + visible_lines > len(lines):
        top = max(0, len(lines) - visible_lines)

    # Balanced vertical line spacing when terminal height permits
    line_step = 2 if h >= 20 else 1
    block_h = 1 + (visible_lines - 1) * line_step
    base_y = max(7, (h - block_h) // 2)

    timer_y = base_y - 2
    if timer_y >= 5:
        if session.started:
            timer_str = f"{time_left}"
            timer_attr = attr_error() if time_left <= 5 else attr_accent()
            _safe_addstr(stdscr, timer_y, start_x, timer_str, timer_attr)
            meta = f"{live_wpm} wpm  •  {live_acc:.0f}%"
            meta_x = start_x + available_w - len(meta)
            if meta_x > start_x + len(timer_str) + 2:
                _safe_addstr(stdscr, timer_y, meta_x, meta, attr_sub())
        else:
            timer_str = f"{session.duration}"
            _safe_addstr(
                stdscr, timer_y, start_x, timer_str, attr_accent() | curses.A_DIM
            )
            hint = "type to start"
            hint_x = start_x + available_w - len(hint)
            if hint_x > start_x + len(timer_str) + 2:
                _safe_addstr(
                    stdscr, timer_y, hint_x, hint, attr_sub_dim() | curses.A_DIM
                )

    for offset in range(visible_lines):
        li = top + offset
        if li >= len(lines):
            break
        y = base_y + offset * line_step
        if y >= h - 4 or y < 5:
            continue

        line = lines[li]
        x = start_x
        for idx_pos, word_idx in enumerate(line):
            word = session.words[word_idx]
            typed = session.inputs[word_idx] if word_idx < len(session.inputs) else ""
            is_current = word_idx == session.cur_word
            is_past = word_idx < session.cur_word

            for j, ch in enumerate(word):
                if is_current and j == len(typed):
                    attr = attr_caret_line()
                elif j < len(typed) and (is_past or is_current):
                    attr = attr_main() if typed[j] == ch else attr_error()
                elif is_past:
                    attr = attr_error_dim()
                else:
                    attr = attr_sub()

                _safe_addstr(stdscr, y, x, ch, attr)
                x += 1

            if len(typed) > len(word):
                extra_attr = attr_error() if is_current else attr_error_dim()
                for ch in typed[len(word) :]:
                    _safe_addstr(stdscr, y, x, ch, extra_attr)
                    x += 1
                if is_current:
                    _safe_addstr(stdscr, y, x, " ", attr_caret())
            elif is_current and len(typed) == len(word):
                _safe_addstr(stdscr, y, x, " ", attr_caret())

            if idx_pos != len(line) - 1:
                _safe_addstr(stdscr, y, x, " ", attr_sub_dim())
                x += 1


def _draw_graph(
    stdscr: curses.window,
    y0: int,
    x0: int,
    wpm_history: Sequence[int],
    raw_history: Sequence[int],
    width: int,
    height: int,
) -> None:
    """Render a block-character WPM history chart with raw WPM overlay."""
    if not wpm_history or width <= 0 or height <= 0:
        return

    peak = max(
        max(wpm_history),
        max(raw_history) if raw_history else 0,
        20,
    )
    max_wpm = max(30, int(peak * 1.1) + 5)
    n = len(wpm_history)
    blocks = (" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█")

    for col in range(width):
        if n <= width:
            if col >= n:
                continue
            idx = col
        else:
            idx = min(n - 1, int(col / width * n))

        wpm = wpm_history[idx]
        raw = raw_history[idx] if idx < len(raw_history) else 0
        h_int = max(0, min(height, int(wpm / max_wpm * height)))
        h_raw = max(0, min(height, int(raw / max_wpm * height)))

        for row in range(height):
            y = y0 + height - 1 - row
            x = x0 + col
            if row < h_int:
                if row == h_int - 1 and height > 1:
                    rem = (wpm / max_wpm * height) - (h_int - 1) - 0.001
                    b_idx = max(1, min(int(rem * (len(blocks) - 1)), len(blocks) - 1))
                    ch = blocks[b_idx] if rem < 0.95 else "█"
                    _safe_addstr(stdscr, y, x, ch, attr_accent())
                else:
                    _safe_addstr(stdscr, y, x, "█", attr_accent())
            elif row < h_raw:
                _safe_addstr(stdscr, y, x, "░", attr_sub_dim())
            else:
                _safe_addstr(stdscr, y, x, " ", attr_sub_dim())

    dim_sub = attr_sub_dim() | curses.A_DIM
    _safe_addstr(stdscr, y0, max(0, x0 - 5), f"{max_wpm:3d}", dim_sub)
    _safe_addstr(stdscr, y0 + height // 2, max(0, x0 - 5), f"{max_wpm // 2:3d}", dim_sub)
    _safe_addstr(stdscr, y0 + height - 1, max(0, x0 - 5), f"{0:3d}", dim_sub)
    _safe_addstr(stdscr, y0 + height, x0, "0s", dim_sub)
    end_label = f"{n}s"
    _safe_addstr(stdscr, y0 + height, x0 + width - len(end_label), end_label, dim_sub)
    _safe_addstr(stdscr, y0 - 1, x0, "wpm history", dim_sub)


def _draw_result(
    stdscr: curses.window,
    h: int,
    w: int,
    stats: FinalStats,
    wpm_history: Sequence[int],
    raw_history: Sequence[int],
    duration: int,
) -> None:
    """Render the Monkeytype-style end-of-test summary and WPM graph."""
    y = max(6, h // 2 - 9)

    wpm_val = f"{stats.wpm}"
    acc_val = f"{stats.acc:.1f}%"
    hero_w = len("wpm ") + len(wpm_val) + 6 + len("acc ") + len(acc_val)
    hx = max(2, (w - hero_w) // 2)
    _safe_addstr(stdscr, y, hx, "wpm ", attr_sub())
    _safe_addstr(stdscr, y, hx + 4, wpm_val, attr_accent())
    ax = hx + 4 + len(wpm_val) + 6
    _safe_addstr(stdscr, y, ax, "acc ", attr_sub())
    _safe_addstr(stdscr, y, ax + 4, acc_val, attr_accent())
    y += 2

    breakdown = (
        f" ({stats.correct_chars}/{stats.incorrect_chars}/"
        f"{stats.extra_chars}/{stats.missed_chars})"
        if w > 74
        else ""
    )
    meta_parts = [
        ("raw ", attr_sub_dim()),
        (f"{stats.raw}", attr_main()),
        ("   •   chars ", attr_sub_dim()),
        (f"{stats.chars_str}", attr_main()),
        (breakdown, attr_sub_dim() | curses.A_DIM),
        ("   •   time ", attr_sub_dim()),
        (f"{duration}s", attr_main()),
        ("   •   mode ", attr_sub_dim()),
        (f"english {duration}s", attr_sub()),
    ]
    meta_len = sum(len(text) for text, _ in meta_parts)
    if meta_len > w - 4:
        meta_parts = [
            ("raw ", attr_sub_dim()),
            (f"{stats.raw}", attr_main()),
            ("  •  chars ", attr_sub_dim()),
            (f"{stats.chars_str}", attr_main()),
            ("  •  time ", attr_sub_dim()),
            (f"{duration}s", attr_main()),
        ]
        meta_len = sum(len(text) for text, _ in meta_parts)

    mx = max(2, (w - meta_len) // 2)
    for text, attr in meta_parts:
        if text:
            _safe_addstr(stdscr, y, mx, text, attr)
            mx += len(text)
    y += 2

    graph_w = min(GRAPH_W, w - 12)
    gx = max(0, (w - graph_w) // 2)
    gy = y + 1
    if gy + GRAPH_H + 3 < h - 3:
        _draw_graph(stdscr, gy, gx, wpm_history, raw_history, graph_w, GRAPH_H)
        y = gy + GRAPH_H + 2
    else:
        y += 1

    hint = "tab / enter  restart   •   1 / 2  mode   •   Q  quit"
    if len(hint) > w - 4:
        hint = "tab/enter restart • Q quit"
    _safe_addstr(
        stdscr, y + 1, max(0, (w - len(hint)) // 2), hint, attr_sub_dim()
    )
    pool_hint = f"{len(WORDS)} words pool"
    if y + 3 < h - 3:
        _safe_addstr(
            stdscr,
            y + 3,
            max(0, (w - len(pool_hint)) // 2),
            pool_hint,
            attr_sub_dim() | curses.A_DIM,
        )


def _draw_too_small(stdscr: curses.window, h: int, w: int) -> None:
    """Display a resize prompt when the terminal is below minimum dimensions."""
    stdscr.erase()
    msg = f"terminal too small — resize to at least {MIN_TERM_W}x{MIN_TERM_H}"
    _safe_addstr(stdscr, h // 2, max(0, (w - len(msg)) // 2), msg, attr_error())
    _safe_addstr(
        stdscr, h // 2 + 1, max(0, (w - 15) // 2), "press Q to quit", attr_sub_dim()
    )
    try:
        stdscr.refresh()
    except curses.error:
        pass


def _available_width(w: int) -> int:
    available_w = min(76, max(28, w - 10))
    return min(available_w, max(1, w - 4))


def _run_tui(stdscr: curses.window) -> None:
    """Initialize curses/audio and run the main event loop."""
    if hasattr(curses, "set_escdelay"):
        curses.set_escdelay(25)
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    stdscr.nodelay(False)
    stdscr.timeout(-1)
    stdscr.keypad(True)
    init_colors()

    try:
        stdscr.bkgd(" ", attr_sub() | curses.A_NORMAL)
    except curses.error:
        pass

    try:
        sound.ensure_sound()
    except Exception:
        pass

    try:
        _event_loop(stdscr)
    finally:
        sound.shutdown()


def _event_loop(stdscr: curses.window) -> None:
    """Main curses render and input loop."""
    session = TypingSession()
    muted = False
    sound.set_mute(muted)

    needs_redraw = True
    current_timeout = -1

    cached_lines_key: Tuple[int, int] = (-1, -1)
    cached_lines: List[List[int]] = []

    while True:
        now = time.monotonic()
        if session.tick(now):
            needs_redraw = True

        desired_timeout = 100 if (session.started and not session.finished) else -1
        if desired_timeout != current_timeout:
            stdscr.timeout(desired_timeout)
            current_timeout = desired_timeout

        h, w = stdscr.getmaxyx()

        if h < MIN_TERM_H or w < MIN_TERM_W:
            if needs_redraw:
                _draw_too_small(stdscr, h, w)
                needs_redraw = False
            key = stdscr.getch()
            if key in (3, ord("Q")):
                break
            if key == curses.KEY_RESIZE:
                if hasattr(curses, "update_lines_cols"):
                    curses.update_lines_cols()
                needs_redraw = True
            continue

        if needs_redraw:
            stdscr.erase()
            live_wpm, live_acc = session.live_metrics()
            time_left = int(math.ceil(session.remaining)) if session.remaining > 0 else 0
            _draw_header(stdscr, w, session.mode_idx, muted)

            if not session.finished:
                avail_w = _available_width(w)
                cache_key = (session.words_version, avail_w)
                if cache_key != cached_lines_key:
                    cached_lines = build_lines(session.words, avail_w)
                    cached_lines_key = cache_key
                _draw_words(
                    stdscr,
                    session,
                    cached_lines,
                    h,
                    w,
                    avail_w,
                    time_left,
                    live_wpm,
                    live_acc,
                )
            else:
                stats = session.final_stats()
                _draw_result(
                    stdscr,
                    h,
                    w,
                    stats,
                    session.wpm_history,
                    session.raw_history,
                    session.duration,
                )

            _draw_footer(stdscr, w, h)
            try:
                stdscr.refresh()
            except curses.error:
                pass
            needs_redraw = False

        key = stdscr.getch()
        if key == -1:
            continue

        if key == curses.KEY_RESIZE:
            if hasattr(curses, "update_lines_cols"):
                curses.update_lines_cols()
            try:
                stdscr.bkgd(" ", attr_sub() | curses.A_NORMAL)
            except curses.error:
                pass
            needs_redraw = True
            continue

        if key in (3, ord("Q")):
            break

        if key == ord("M"):
            muted = not muted
            sound.set_mute(muted)
            needs_redraw = True
            continue

        if key == ord("1"):
            session.reset(new_mode_idx=0)
            needs_redraw = True
            continue
        if key == ord("2"):
            session.reset(new_mode_idx=1)
            needs_redraw = True
            continue

        if session.finished:
            if key == ord("m"):
                muted = not muted
                sound.set_mute(muted)
                needs_redraw = True
            elif key in (10, 13, curses.KEY_ENTER, 9, 27, ord("r"), ord("R")):
                session.reset()
                needs_redraw = True
            continue

        if key in (9, 27):
            session.reset()
            needs_redraw = True
            continue

        if key in (10, 13, curses.KEY_ENTER):
            continue

        if key in _CLEAR_WORD_KEYS:
            sound.play_click(key="ctrl+backspace")
            if session.clear_word():
                needs_redraw = True
            continue

        if key in _BACKSPACE_KEYS:
            sound.play_click(key="backspace")
            if session.backspace():
                needs_redraw = True
            continue

        if key == 32:
            sound.play_click(key=" ")
            if session.advance_word(now):
                needs_redraw = True
            continue

        if 33 <= key <= 126:
            ch = chr(key)
            accepted, is_correct = session.type_char(ch, now)
            if accepted:
                if is_correct:
                    sound.play_click(key=ch)
                else:
                    sound.play_error(key=ch)
                needs_redraw = True
            else:
                sound.play_error(key=ch)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taptype",
        description="Minimal, monkeytype-inspired terminal typing test (30s / 50s, lowercase English).",
        epilog=(
            "in-app keys: type to start | space next word | backspace delete | "
            "ctrl+backspace clear word | 1/2 mode | Tab restart | M sound | Q quit"
        ),
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for taptype."""
    args_list = list(sys.argv[1:] if argv is None else argv)
    if args_list == ["help"]:
        args_list = ["--help"]
    elif args_list == ["version"]:
        args_list = ["--version"]

    _build_parser().parse_args(args_list)

    os.environ.setdefault("ESCDELAY", "25")
    try:
        curses.wrapper(_run_tui)
        return 0
    except KeyboardInterrupt:
        return 0
    except curses.error as exc:
        sys.stderr.write(f"terminal error: {exc}\n")
        sys.stderr.write("try resizing terminal or running with: python -m taptype\n")
        return 1
    except Exception:
        try:
            curses.endwin()
        except curses.error:
            pass
        raise
    finally:
        sound.shutdown()


if __name__ == "__main__":
    sys.exit(main())
