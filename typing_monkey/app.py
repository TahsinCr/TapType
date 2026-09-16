#!/usr/bin/env python3
"""
typing monkey — minimal, beautiful monkeytype for the terminal
• only lowercase english words
• gray = untyped, white = correct, red = error, yellow caret
• monkeytype-accurate backspace (no return after space), live wpm, 30s / 50s
• typewriter click, high-quality wpm graph
"""

import curses
import time
import random
import sys
import math
from typing import List, Tuple

from .words import generate_sequence, WORDS
from . import sound
from .theme import init_colors, attr_sub, attr_sub_dim, attr_main, attr_main_bold, attr_error, attr_error_dim, attr_caret, attr_caret_line, attr_accent, attr_success

MODES = [30, 50]
MODE_LABELS = ["30s", "50s"]

# layout constants
MAX_WORDS = 300
REPLENISH_AT = 40  # when cur_word near end, generate more
GRAPH_H = 7
GRAPH_W = 52

# caret blink
BLINK_INTERVAL = 0.53


def _visible_correct_chars(words: List[str], inputs: List[str], cur_word: int) -> int:
    """count currently visible correct characters (for live net wpm)"""
    correct = 0
    # completed words
    for i in range(cur_word):
        w = words[i]
        t = inputs[i]
        # count matching chars up to min len
        for j in range(min(len(w), len(t))):
            if t[j] == w[j]:
                correct += 1
        # if word fully correct, count space as 1 char (except maybe last, but fine)
        if t == w:
            correct += 1
    # current word partial
    if cur_word < len(words):
        w = words[cur_word]
        t = inputs[cur_word]
        for j in range(min(len(w), len(t))):
            if t[j] == w[j]:
                correct += 1
        # not counting space yet
    return correct


def _compute_final_stats(words: List[str], inputs: List[str], cur_word: int, duration: float, elapsed: float):
    """returns dict with wpm, raw, acc, counts"""
    correct_chars = 0
    incorrect_chars = 0
    extra_chars = 0
    missed_chars = 0
    correct_spaces = 0
    total_spaces = 0

    # we consider words up to cur_word inclusive of partial
    # for completed words, total_spaces is number of spaces pressed (cur_word spaces if each completed word had space)
    # but we approximate as max(0, cur_word)  (since each space moves to next word)
    # for final partial word that wasn't spaced, no space counted
    total_spaces = cur_word  # each jump is a space
    # correct spaces only if previous word was correct
    for i in range(cur_word):
        if inputs[i] == words[i]:
            correct_spaces += 1

    for i in range(cur_word):
        w = words[i]
        t = inputs[i]
        # compare up to max
        for j in range(max(len(w), len(t))):
            if j < len(w) and j < len(t):
                if t[j] == w[j]:
                    correct_chars += 1
                else:
                    incorrect_chars += 1
            elif j < len(w) and j >= len(t):
                missed_chars += 1
            elif j >= len(w) and j < len(t):
                extra_chars += 1
    # current partial word
    if cur_word < len(words):
        w = words[cur_word]
        t = inputs[cur_word]
        for j in range(max(len(w), len(t))):
            # for live final, count only typed part + missing if word was attempted partially?
            # if timer ended mid-word, missing chars are missed
            if j < len(w) and j < len(t):
                if t[j] == w[j]:
                    correct_chars += 1
                else:
                    incorrect_chars += 1
            elif j < len(w) and j >= len(t):
                # only count as missed if user started typing this word
                if len(t) > 0:
                    missed_chars += 1
            elif j >= len(w) and j < len(t):
                extra_chars += 1

    # time in minutes
    mins = max(elapsed, 1) / 60.0
    # net wpm uses correct chars + correct spaces
    wpm = round((correct_chars + correct_spaces) / 5 / mins) if mins > 0 else 0
    raw_chars = correct_chars + incorrect_chars + extra_chars + missed_chars + total_spaces
    raw = round(raw_chars / 5 / mins) if mins > 0 else 0
    total_typed_chars = correct_chars + incorrect_chars + extra_chars
    acc = round((correct_chars / total_typed_chars * 100) if total_typed_chars > 0 else 100, 1)
    # if no chars typed, acc 100
    if total_typed_chars == 0:
        acc = 100.0
        wpm = 0
        raw = 0
    # chars string like "412 / 438"
    chars_str = f"{correct_chars + correct_spaces}/{raw_chars}"
    return {
        "wpm": wpm,
        "raw": raw,
        "acc": acc,
        "correct_chars": correct_chars,
        "incorrect_chars": incorrect_chars,
        "extra_chars": extra_chars,
        "missed_chars": missed_chars,
        "correct_spaces": correct_spaces,
        "total_spaces": total_spaces,
        "chars_str": chars_str,
        "raw_chars": raw_chars,
    }


def _build_lines(words: List[str], available_w: int) -> List[List[int]]:
    """pack words into lines respecting width (including single space)"""
    lines: List[List[int]] = []
    cur: List[int] = []
    cur_len = 0
    for idx, w in enumerate(words):
        need = len(w) + (1 if cur else 0)
        if cur and cur_len + need > available_w:
            lines.append(cur)
            cur = [idx]
            cur_len = len(w)
        else:
            cur.append(idx)
            cur_len += need
    if cur:
        lines.append(cur)
    return lines


def _draw_header(stdscr, w: int, h: int, mode_idx: int, time_left: int, live_wpm: int, live_acc: float, muted: bool, started: bool, finished: bool):
    """top area: logo + mode selector + live stats"""
    # logo centered
    logo = "typing monkey"
    try:
        stdscr.addstr(1, max(0, (w - len(logo)) // 2), logo, attr_sub_dim() | curses.A_BOLD)
    except curses.error:
        pass

    # mode selector line at y=3
    y = 3
    # build mode string: "  30s   50s  •  english  •  ♪ on "
    # highlight selected
    x_start = max(2, (w - 36) // 2)
    try:
        # modes
        for i, label in enumerate(MODE_LABELS):
            attr = attr_accent() if i == mode_idx else attr_sub()
            if i == mode_idx:
                # add brackets style
                txt = f" {label} "
                # draw with reverse for selected
                stdscr.addstr(y, x_start, txt, attr_caret())
            else:
                txt = f" {label} "
                stdscr.addstr(y, x_start, txt, attr)
            x_start += len(label) + 3
        # separator
        stdscr.addstr(y, x_start, " • ", attr_sub_dim())
        x_start += 3
        stdscr.addstr(y, x_start, "english", attr_sub())
        x_start += 8
        stdscr.addstr(y, x_start, " • ", attr_sub_dim())
        x_start += 3
        snd = "♪ off" if muted else "♪ on"
        stdscr.addstr(y, x_start, snd, attr_sub_dim())
        # hint for toggle
        # live stats on right side if started
        if started and not finished:
            stats = f"{time_left}s  •  {live_wpm} wpm  •  {live_acc:.0f}%"
            # place at same y but right aligned if space
            rx = w - len(stats) - 4
            if rx > x_start + 6:
                stdscr.addstr(y, rx, stats, attr_accent() if time_left < 6 else attr_sub())
    except curses.error:
        pass

    # thin line under header
    try:
        line = "─" * min(w - 8, 60)
        stdscr.addstr(y + 1, (w - len(line)) // 2, line, attr_sub_dim())
    except curses.error:
        pass


def _draw_footer(stdscr, w: int, h: int, mode_idx: int, finished: bool):
    y = h - 3
    if y < 6:
        return
    if finished:
        hints = [
            ("tab", "restart"),
            ("enter", "restart"),
            ("1/2", "mode"),
            ("q", "quit"),
        ]
    else:
        hints = [
            ("tab + enter", "restart"),
            ("ctrl + backspace", "clear word"),
            ("1", "30s"),
            ("2", "50s"),
            ("m", "sound"),
            ("esc", "reset"),
        ]
    # center
    txt = "  ".join(f"{k} — {v}" for k, v in hints)
    # truncate if too long
    if len(txt) > w - 4:
        txt = "tab·enter restart • esc reset • q quit"
    try:
        stdscr.addstr(y, max(0, (w - len(txt)) // 2), txt, attr_sub_dim())
    except curses.error:
        pass
    # bottom brand dim
    try:
        br = "minimal • lowercase only • terminal • monkeytype-inspired"
        if len(br) < w - 4 and y + 1 < h - 1:
            stdscr.addstr(y + 1, max(0, (w - len(br)) // 2), br, attr_sub_dim() | curses.A_DIM)
    except curses.error:
        pass


def _draw_words(stdscr, words: List[str], inputs: List[str], cur_word: int, h: int, w: int, blink_on: bool, started: bool):
    available_w = min(78, max(28, w - 8))
    # clamp to even
    if available_w > w - 4:
        available_w = w - 4
    start_x = (w - available_w) // 2
    # build lines
    lines = _build_lines(words, available_w)
    # find line index of current word
    cur_line_idx = 0
    for li, line in enumerate(lines):
        if cur_word in line:
            cur_line_idx = li
            break
    # decide top line to show — keep current line roughly in middle (line 1 of 3)
    visible_lines = 3
    top = max(0, cur_line_idx - 1)
    # if near end, show last lines
    if top + visible_lines > len(lines):
        top = max(0, len(lines) - visible_lines)
    # center vertically: words area at h//2 -1
    base_y = h // 2 - 1
    if h < 20:
        base_y = 7
    # if finished or small, adjust
    # draw up to visible_lines
    caret_y = None
    caret_x = None

    for offset in range(visible_lines):
        li = top + offset
        if li >= len(lines):
            break
        line = lines[li]
        y = base_y + offset
        if y >= h - 4 or y < 5:
            continue
        x = start_x
        for idx_pos, word_idx in enumerate(line):
            word = words[word_idx]
            typed = inputs[word_idx] if word_idx < len(inputs) else ""
            is_current = (word_idx == cur_word)
            is_past = (word_idx < cur_word)
            # draw word characters
            for j, ch in enumerate(word):
                attr = attr_sub()  # default untyped
                if is_past:
                    if j < len(typed):
                        if typed[j] == ch:
                            attr = attr_main()
                        else:
                            attr = attr_error()
                    else:
                        # missed char
                        attr = attr_error_dim()
                elif is_current:
                    if j < len(typed):
                        if typed[j] == ch:
                            attr = attr_main()
                        else:
                            attr = attr_error()
                    else:
                        attr = attr_sub()
                else:
                    attr = attr_sub()
                # caret handling: if this is the caret position (current word, j == len(typed) and blink)
                is_caret_pos = is_current and j == len(typed) and len(typed) <= len(word)
                # we need to know caret coords
                if is_caret_pos:
                    caret_y = y
                    caret_x = x
                    if blink_on:
                        # underline caret
                        try:
                            stdscr.addstr(y, x, ch, attr_caret_line())
                        except curses.error:
                            pass
                        x += 1
                        continue
                # extra: if past word incorrect, underline? we already colored
                try:
                    # dim past incorrect extra? not needed
                    stdscr.addstr(y, x, ch, attr)
                except curses.error:
                    pass
                x += 1
            # extra chars beyond word length
            if len(typed) > len(word):
                for k in range(len(word), len(typed)):
                    ch = typed[k]
                    # extra chars always error
                    attr = attr_error_dim() if not is_current else attr_error()
                    # caret after extra?
                    # caret position when extra: caret is after last typed char, not inside word
                    try:
                        stdscr.addstr(y, x, ch, attr)
                    except curses.error:
                        pass
                    x += 1
                # caret after extra chars if current
                if is_current and len(typed) > len(word):
                    caret_y = y
                    caret_x = x
                    if blink_on:
                        try:
                            stdscr.addstr(y, x, " ", attr_caret())
                        except curses.error:
                            pass
                    # no x increment needed for caret space? keep for next
            else:
                # if current word and caret at end of word (after last char but before space)
                if is_current and len(typed) == len(word):
                    # caret at space position before next word
                    caret_y = y
                    caret_x = x
                    if blink_on:
                        try:
                            stdscr.addstr(y, x, " ", attr_caret())
                        except curses.error:
                            pass
                elif is_current and len(typed) < len(word) and len(typed) == 0 and False:
                    # handled above
                    pass

            # space between words
            if idx_pos != len(line) - 1:
                # space char; for past incorrect word, space is not special, just dim
                # but if past word was incorrect, we could mark space as error underline — skip for minimal
                try:
                    stdscr.addstr(y, x, " ", attr_sub_dim())
                except curses.error:
                    pass
                # if caret is at space? Actually caret only within word or at end, not on space (space jumps)
                # but if cur_word is this word and typed length equals word length and we are about to space, caret was set above
                x += 1
            else:
                # end of line
                pass

        # if line is empty? nothing

    # fallback caret if not set (e.g., cur_word at line break)
    if caret_y is None or caret_x is None:
        # compute approximate
        pass
    else:
        # ensure caret visible even when blink off: show dim?
        if not blink_on and caret_y is not None:
            # show faint caret as underline dim
            try:
                # don't overwrite if we already drew caret with blink_on; just draw faint
                # we already handled blink_on case, so off case we draw subtle
                stdscr.addstr(caret_y, caret_x, " ", attr_sub_dim() | curses.A_UNDERLINE)
            except curses.error:
                pass

    # if not started, show idle hint centered above words
    if not started and h > 10:
        hint = "type to start •  focus  •  breathe"
        # only if enough space
        try:
            stdscr.addstr(base_y - 2, max(0, (w - len(hint)) // 2), hint, attr_sub_dim() | curses.A_DIM)
        except curses.error:
            pass


def _draw_graph(stdscr, y0: int, x0: int, wpm_history: List[int], raw_history: List[int], width: int, height: int):
    """high-quality wpm graph using block characters ▁▂▃▄▅▆▇█, with raw faint"""
    if not wpm_history:
        return
    # normalize
    max_wpm = max(max(wpm_history) if wpm_history else 0, max(raw_history) if raw_history else 0, 20)
    # add headroom 10%
    max_wpm = int(max_wpm * 1.1) + 5
    if max_wpm < 10:
        max_wpm = 30
    # width is number of points to show (maybe history length)
    # we will stretch history to width if needed
    n = len(wpm_history)
    # step
    # draw axes
    blocks = [" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    # for each column x, map to history index
    # if history shorter than width, replicate
    # if longer, sample
    for col in range(width):
        # index in history
        if n <= width:
            # center? use direct
            if col < n:
                idx = col
            else:
                continue
        else:
            # sample down: map col to history segment
            idx = int(col / width * n)
            if idx >= n:
                idx = n - 1
        wpm = wpm_history[idx] if idx < len(wpm_history) else 0
        raw = raw_history[idx] if idx < len(raw_history) else 0
        # heights 0..height-1
        h_wpm = int(wpm / max_wpm * (height - 1) * 8)  # 8 levels per row via blocks?
        # simpler: integer rows
        h_int = int(wpm / max_wpm * height)
        if h_int > height:
            h_int = height
        if h_int < 0:
            h_int = 0
        # raw height
        h_raw = int(raw / max_wpm * height)

        for row in range(height):
            y = y0 + height - 1 - row
            x = x0 + col
            if y < 0 or x < 0:
                continue
            try:
                if row < h_int:
                    # filled
                    # use full block for lower rows, variant for top?
                    # for polished, use █ for filled, and for topmost partial use block variants
                    # compute remainder for top row
                    if row == h_int - 1 and height > 1:
                        # use block level remainder
                        rem = (wpm / max_wpm * height) - (h_int - 1) - 0.001
                        # map 0-1 to block index
                        b_idx = int(rem * (len(blocks) - 1))
                        b_idx = max(1, min(b_idx, len(blocks) - 1))
                        ch = blocks[b_idx] if rem < 0.95 else "█"
                        stdscr.addstr(y, x, ch, attr_accent())
                    else:
                        stdscr.addstr(y, x, "█", attr_accent())
                elif row < h_raw:
                    # raw faint (dim)
                    stdscr.addstr(y, x, "░", attr_sub_dim())
                else:
                    stdscr.addstr(y, x, " ", attr_sub_dim())
            except curses.error:
                pass
    # y labels
    try:
        # max at top left
        stdscr.addstr(y0, max(0, x0 - 5), f"{max_wpm:3d}", attr_sub_dim() | curses.A_DIM)
        mid = max_wpm // 2
        stdscr.addstr(y0 + height // 2, max(0, x0 - 5), f"{mid:3d}", attr_sub_dim() | curses.A_DIM)
        stdscr.addstr(y0 + height - 1, max(0, x0 - 5), f"{0:3d}", attr_sub_dim() | curses.A_DIM)
        # x labels
        stdscr.addstr(y0 + height, x0, "0s", attr_sub_dim() | curses.A_DIM)
        end_label = f"{len(wpm_history)}s"
        stdscr.addstr(y0 + height, x0 + width - len(end_label), end_label, attr_sub_dim() | curses.A_DIM)
        # title
        stdscr.addstr(y0 - 1, x0, "wpm history", attr_sub_dim() | curses.A_DIM)
    except curses.error:
        pass


def _draw_result(stdscr, h: int, w: int, stats: dict, wpm_history: List[int], raw_history: List[int], duration: int):
    # clear central area
    # result layout centered
    # Title
    y = h // 2 - 10
    if y < 4:
        y = 4
    try:
        stdscr.addstr(y, (w - 9) // 2, " finished", attr_sub_dim() | curses.A_DIM)
        y += 1
        # big wpm
        wpm_str = f"{stats['wpm']}"
        # center big
        txt = f"wpm  {wpm_str}"
        # make wpm large bold
        stdscr.addstr(y, (w - len(txt)) // 2 - 2, "wpm", attr_sub())
        stdscr.addstr(y, (w - len(txt)) // 2 + 4, wpm_str, attr_main_bold() | curses.A_BOLD)
        # raw smaller next to it
        raw_txt = f"  raw {stats['raw']}"
        stdscr.addstr(y, (w - len(txt)) // 2 + 4 + len(wpm_str) + 2, raw_txt, attr_sub_dim())
        y += 2

        # second row: acc, chars, time
        acc = stats['acc']
        # acc color: green if >90 else yellow else red? use accent
        acc_attr = attr_success() if acc >= 96 else attr_accent() if acc >= 90 else attr_error()
        # layout: acc   correct/incorrect/extra/missed   time
        # we'll make 3 columns centered
        col1 = f"acc {acc:.1f}%"
        col2 = f"chars {stats['chars_str']}"
        # breakdown
        breakdown = f"({stats['correct_chars']}/{stats['incorrect_chars']}/{stats['extra_chars']}/{stats['missed_chars']})"
        # correct/incorrect/extra/missed
        col3 = f"time {duration}s"
        # center them
        total_len = len(col1) + 4 + len(col2) + 2 + len(col3)
        cx = (w - total_len) // 2
        if cx < 2:
            cx = 2
        stdscr.addstr(y, cx, "acc", attr_sub())
        stdscr.addstr(y, cx + 4, f"{acc:.1f}%", acc_attr)
        cx += len(col1) + 4
        stdscr.addstr(y, cx, col2, attr_sub())
        # breakdown small
        if w > 70:
            stdscr.addstr(y, cx + len(col2) + 1, breakdown, attr_sub_dim() | curses.A_DIM)
        cx += len(col2) + len(breakdown) + 3 if w > 70 else len(col2) + 4
        stdscr.addstr(y, cx, col3, attr_sub_dim())
        y += 2

        # graph
        graph_w = min(GRAPH_W, w - 12)
        graph_h = GRAPH_H
        gx = (w - graph_w) // 2
        gy = y + 1
        if gy + graph_h + 2 < h - 3:
            _draw_graph(stdscr, gy, gx, wpm_history, raw_history, graph_w, graph_h)
            y = gy + graph_h + 2
        else:
            y += 1

        # hint
        hint = "press  tab / enter  to restart  •  1/2 to change mode  •  q to quit"
        if len(hint) > w - 4:
            hint = "tab/enter restart • q quit"
        stdscr.addstr(y + 1, (w - len(hint)) // 2, hint, attr_accent() | curses.A_DIM)
        # extra small: mode
        mode_hint = f"mode: {duration}s  •  english  •  {len(WORDS)} words pool"
        stdscr.addstr(y + 3, (w - len(mode_hint)) // 2, mode_hint, attr_sub_dim() | curses.A_DIM)

    except curses.error:
        pass


def _inner(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(False)
    # use timeout for blink + timer
    stdscr.timeout(30)
    stdscr.keypad(True)
    # allow colors
    init_colors()
    # ensure sound pre-generated
    try:
        sound.ensure_sound()
    except Exception:
        pass

    # state
    mode_idx = 0  # 0 -> 30s, 1 ->50s
    duration = MODES[mode_idx]
    words = generate_sequence(MAX_WORDS)
    inputs: List[str] = [""] * len(words)
    cur_word = 0

    started = False
    start_time = 0.0
    elapsed = 0.0
    remaining = duration
    finished = False

    total_keystrokes = 0
    correct_keystrokes = 0

    wpm_history: List[int] = []
    raw_history: List[int] = []
    last_second = -1

    muted = False
    # sync with sound module
    sound.set_mute(muted)

    last_blink = time.time()
    blink_on = True

    # for tab+enter detection (monkeytype uses tab then enter quickly)
    last_tab_time = 0

    # initial draw
    # helper to reset
    def reset(new_mode_idx=None):
        nonlocal mode_idx, duration, words, inputs, cur_word, started, start_time, elapsed, remaining, finished, total_keystrokes, correct_keystrokes, wpm_history, raw_history, last_second, muted
        if new_mode_idx is not None:
            mode_idx = new_mode_idx
            duration = MODES[mode_idx]
        words = generate_sequence(MAX_WORDS)
        inputs = [""] * len(words)
        cur_word = 0
        started = False
        start_time = 0.0
        elapsed = 0.0
        remaining = duration
        finished = False
        total_keystrokes = 0
        correct_keystrokes = 0
        wpm_history = []
        raw_history = []
        last_second = -1

    # track previous terminal size to handle resize
    while True:
        now = time.time()
        # blink toggle
        if now - last_blink > BLINK_INTERVAL:
            blink_on = not blink_on
            last_blink = now

        # update timer if started and not finished
        if started and not finished:
            elapsed = now - start_time
            remaining = duration - elapsed
            if remaining <= 0:
                remaining = 0
                finished = True
                elapsed = duration
                # finalize stats for graph final point
                # ensure last second recorded
            # record per second history
            sec = int(elapsed)
            if sec != last_second and sec >= 0 and sec < duration + 1:
                last_second = sec
                mins = max(elapsed, 0.5) / 60.0
                # visible correct includes current
                correct_vis = _visible_correct_chars(words, inputs, cur_word)
                wpm_now = int((correct_vis) / 5 / mins) if mins > 0 else 0
                raw_now = int((total_keystrokes) / 5 / mins) if mins > 0 else 0
                # clamp
                wpm_history.append(max(0, wpm_now))
                raw_history.append(max(0, raw_now))

        else:
            # not started, remaining is full
            remaining = duration

        # live wpm/acc for header
        if started and not finished:
            mins = max(elapsed, 0.2) / 60.0
            correct_vis = _visible_correct_chars(words, inputs, cur_word)
            live_wpm = int(correct_vis / 5 / mins) if mins > 0 else 0
            live_acc = (correct_keystrokes / total_keystrokes * 100) if total_keystrokes > 0 else 100.0
            # clamp
            if live_acc > 100:
                live_acc = 100
        else:
            live_wpm = 0
            live_acc = 100.0

        h, w = stdscr.getmaxyx()

        # handle tiny terminal
        if h < 16 or w < 50:
            stdscr.erase()
            msg = "terminal too small — resize to at least 50x16"
            try:
                stdscr.addstr(h // 2, max(0, (w - len(msg)) // 2), msg, attr_error())
                stdscr.addstr(h // 2 + 1, max(0, (w - 18) // 2), "press q to quit", attr_sub_dim())
                stdscr.refresh()
            except curses.error:
                pass
            # still handle input to quit
            key = stdscr.getch()
            if key in (ord('q'), ord('Q'), 27):
                # esc may be resize, but q quits
                if key in (ord('q'), ord('Q')):
                    break
            continue

        # DRAW
        stdscr.erase()
        # optional: set bg via bkgd
        try:
            stdscr.bkgd(' ', attr_sub() | curses.A_NORMAL)
        except curses.error:
            pass

        _draw_header(stdscr, w, h, mode_idx, int(math.ceil(remaining)) if remaining > 0 else 0, live_wpm, live_acc, muted, started, finished)

        if not finished:
            _draw_words(stdscr, words, inputs, cur_word, h, w, blink_on, started)
        else:
            # compute final stats
            stats = _compute_final_stats(words, inputs, cur_word, duration, elapsed)
            _draw_result(stdscr, h, w, stats, wpm_history, raw_history, duration)

        _draw_footer(stdscr, w, h, mode_idx, finished)

        # refresh
        try:
            stdscr.refresh()
        except curses.error:
            pass

        # INPUT
        key = stdscr.getch()
        if key == -1:
            # no input, loop for timer/blink
            continue

        # handle resize
        if key == curses.KEY_RESIZE:
            curses.update_lines_cols()
            continue

        # global quit: ctrl+c (3), q when finished? but also q anytime? make q quit only when finished or ctrl+q? let's make q quit always if not typing? but user might type q as word char.
        # We only treat q as quit if finished or if no typing started and pressing q alone? Simpler: ctrl+c always quits, q quits when finished.
        # But allow esc+q? We'll implement: if finished and key in (ord('q'), ord('Q')): break
        # Also ctrl+c (3) always break

        if key == 3:  # ctrl+c
            break

        if finished:
            if key in (ord('q'), ord('Q')):
                break
            if key in (10, 13, curses.KEY_ENTER, 9, ord('r'), ord('R')):
                # tab, enter, r => restart same mode
                reset()
                continue
            if key == ord('1'):
                reset(new_mode_idx=0)
                continue
            if key == ord('2'):
                reset(new_mode_idx=1)
                continue
            if key == 27:  # esc
                reset()
                continue
            if key in (ord('m'), ord('M')):
                muted = not muted
                sound.set_mute(muted)
                continue
            # ignore other keys when finished
            continue

        # not finished: handle in-test controls

        # mode switch via 1/2 only when not started (idle) — allow anytime but resets
        if key == ord('1') and not started:
            reset(new_mode_idx=0)
            continue
        if key == ord('2') and not started:
            reset(new_mode_idx=1)
            continue
        # also allow switching mid-typing? we reset
        if key == ord('1') and started:
            reset(new_mode_idx=0)
            continue
        if key == ord('2') and started:
            reset(new_mode_idx=1)
            continue

        # sound toggle
        if key in (ord('m'), ord('M')):
            muted = not muted
            sound.set_mute(muted)
            continue

        # esc => reset (monkeytype esc resets)
        if key == 27:
            # esc alone: reset
            # need to drain potential escape sequence? curses already.
            reset()
            continue

        # tab => restart (monkeytype tab+enter, we treat tab alone as restart if not typing or as hint)
        if key == 9:  # tab
            # mark time for tab+enter, but also immediate restart?
            # monkeytype requires tab+enter, but we implement tab alone restarts when not typing, and when typing we wait for enter shortly after tab?
            # simplify: tab restarts
            last_tab_time = now
            reset()
            continue

        # ctrl+backspace / ctrl+w => clear current word
        if key in (23, 8):  # ctrl+w, ctrl+h
            if not finished and cur_word < len(inputs):
                inputs[cur_word] = ""
                # sound?
                sound.play_click()
            continue

        # backspace handling (various codes)
        if key in (curses.KEY_BACKSPACE, 127, 8, 263):
            if cur_word < len(inputs):
                cur = inputs[cur_word]
                if len(cur) > 0:
                    inputs[cur_word] = cur[:-1]
                    sound.play_click()
                else:
                    # at start of word, monkeytype does NOT go back to previous word (strict)
                    # do nothing, maybe beep? but we keep strict per spec
                    pass
            continue

        # enter => restart (like monkeytype tab+enter) — treat enter as restart when idle or finished, but when typing enter is ignored (no newline)
        # we already handle finished; when typing, enter should be ignored unless previous was tab quickly
        if key in (10, 13, curses.KEY_ENTER):
            # if last tab was within 1 sec, treat as restart
            if now - last_tab_time < 1.0:
                reset()
                continue
            # also if not started, enter restarts? ignore
            continue

        # only handle printable ascii when not finished
        # space
        if key == 32:  # space
            if cur_word >= len(words):
                continue
            cur = inputs[cur_word]
            if cur == "" and not started:
                # ignore leading space before any typing
                continue
            # if not started, start timer on first space? but cur== "" would be ignored, so start only when word non-empty
            if cur == "":
                # ignore double space
                continue
            if not started:
                started = True
                start_time = now
                elapsed = 0
                remaining = duration
                last_second = -1
                wpm_history = []
                raw_history = []
            # count space as keystroke
            total_keystrokes += 1
            # decide if space was correct: word correct?
            # correct_spaces incremented later in stats; for live accuracy, if word correct then space correct
            if cur == words[cur_word]:
                correct_keystrokes += 1
            # move to next word
            cur_word += 1
            # ensure buffers
            if cur_word >= len(words) - REPLENISH_AT:
                more = generate_sequence(80)
                words.extend(more)
                inputs.extend([""] * len(more))
            # ensure inputs size
            if cur_word >= len(inputs):
                inputs.append("")
            sound.play_click()
            # if we have consumed all words for time mode? no limit, just continue until timer
            continue

        # printable chars: a-z only? But we accept any lowercase a-z, ignore others? spec says only lowercase letters will appear, but user might type wrong case?
        # we accept 32-126 printable, but filter to allow only? We'll accept a-z and handle others as errors? Simpler accept any single char string
        # curses returns int; decode
        if 32 <= key <= 126:
            ch = chr(key)
            # only allow lowercase a-z? But monkeytype lower only, we should ignore uppercase? User spec says only lowercase words appear, but typing uppercase would be considered error? We'll allow any char but convert? No, keep as is; if user types uppercase, it will be error vs lowercase word, which is correct behavior (case sensitive)
            # filter: if not a-z and not ' etc, still allow? For minimal, only a-z words, but we allow typing any char to show error
            # Actually we should only accept a-z? But better to accept any printable to show error handling.
            # We'll accept a-z only? Let's accept a-z and maybe hyphen? but words are only a-z, so other keys would be always error, but we still handle.
            # We'll handle all printable 97-122 (a-z) plus maybe others? Simpler handle a-z only for typing, ignore other printable like punctuation? But user could mistype punctuation? Since words have no punctuation, pressing punctuation should be error extra? We'll allow.
            # Let's only handle 33-126 but actually for minimal we restrict to a-z and space/backspace — ignore other punctuation keys? But spec says "sadece kucuk harflerin oldugu" so we should ignore if user presses uppercase or punctuation? No, show as error.

            # If word input already too long ( > word len + 7 ), ignore additional to prevent overflow
            if cur_word >= len(words):
                continue
            cur = inputs[cur_word]
            word = words[cur_word]
            # allow up to word len + 7 extra chars max
            if len(cur) >= len(word) + 8:
                # ignore, maybe error sound
                sound.play_error()
                continue
            if not started:
                started = True
                start_time = now
                elapsed = 0
                remaining = duration
                last_second = -1
                wpm_history = []
                raw_history = []
            # append
            inputs[cur_word] = cur + ch
            total_keystrokes += 1
            # check correctness for accuracy
            pos = len(cur)  # position before appending
            expected = word[pos] if pos < len(word) else None
            if expected is not None and ch == expected:
                correct_keystrokes += 1
                sound.play_click()
            else:
                # error char or extra
                sound.play_error()
            # no next word handling
            # replenish check not needed here (typed grows)
            continue

        # ignore other keys
        # also handle 'r' quick restart when not finished? Make r restart? but qwerty word contains r, so we can't use single r as restart when typing. Only when finished or with ctrl? So ignore.

        # loop


def _print_help():
    help_text = """typing monkey — terminal monkeytype

usage:
  typing-monkey           start (30s mode)
  typing-monkey --help    show this help
  typing-monkey --version show version
  python -m typing_monkey [--help|--version]

keys inside:
  type to start • space next word • backspace delete
  ctrl+backspace clear word • 1 → 30s • 2 → 50s
  tab/enter restart • esc reset • m sound • ctrl+c quit

modes: 30s  50s  •  language: english (lowercase only)
sound: daktilo click via afplay/paplay/aplay • toggle with m
docs: cat README.md
"""
    sys.stdout.write(help_text)

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help", "help"):
        _print_help()
        return
    if len(sys.argv) > 1 and sys.argv[1] in ("-v", "--version", "version"):
        from . import __version__
        sys.stdout.write(f"typing-monkey {__version__}\n")
        return
    try:
        curses.wrapper(_inner)
    except KeyboardInterrupt:
        pass
    except curses.error as e:
        # fallback message if terminal issue
        sys.stderr.write(f"terminal error: {e}\n")
        sys.stderr.write("try resizing terminal or running with: python -m typing_monkey\n")
    except Exception as e:
        # ensure terminal restored
        try:
            curses.endwin()
        except:
            pass
        raise


if __name__ == "__main__":
    main()
