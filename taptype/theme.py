"""
theme — monkeytype-inspired dark palette for curses
subtle, not harsh; uses 256 colors + truecolor when allowed
"""

import curses

# color indices for 256 palette
# monkeytype palette (hex -> ~256 index approximation):
# bg: #323437 ~ 236 ( 50,52,55 )
# sub: #646669 ~ 243 (100,102,105)
# main: #d1d0c5 ~ 252 (209,208,197)
# caret: #e2b714 ~ 220 (226,183,20)
# error: #ca4754 ~ 167 (202,71,84)
# error_extra: darker red
# accent: #e2b714

PALETTE = {
    "bg": 236,
    "sub": 242,
    "sub_dim": 239,
    "main": 252,
    "caret": 220,
    "error": 167,
    "error_dim": 124,
    "accent": 220,
    "success": 108,
}

_initialized = False

def init_colors():
    global _initialized
    if _initialized:
        return
    _initialized = True
    try:
        curses.start_color()
        curses.use_default_colors()
        # try to use 256 colors; curses may default to 8, but init_pair still works
        # pairs:
        # 1 sub (untyped) on bg
        # 2 main (correct) on bg
        # 3 error on bg
        # 4 caret (yellow) + bold/underline
        # 5 accent (yellow) on bg
        # 6 sub_dim
        # 7 success (greenish) for stats
        # 8 error_extra
        # 9 header muted
        try:
            curses.init_pair(1, PALETTE["sub"], -1)
            curses.init_pair(2, PALETTE["main"], -1)
            curses.init_pair(3, PALETTE["error"], -1)
            curses.init_pair(4, PALETTE["caret"], -1)
            curses.init_pair(5, PALETTE["accent"], -1)
            curses.init_pair(6, PALETTE["sub_dim"], -1)
            curses.init_pair(7, PALETTE["success"], -1)
            curses.init_pair(8, PALETTE["error_dim"], -1)
            curses.init_pair(9, PALETTE["sub"], -1)
            curses.init_pair(10, PALETTE["main"], PALETTE["bg"])
        except Exception:
            # fallback to basic colors
            try:
                curses.init_pair(1, curses.COLOR_WHITE - curses.COLOR_BLACK if False else 7, -1)
            except:
                pass
    except Exception:
        pass

def attr_sub():
    return curses.color_pair(1) | curses.A_DIM

def attr_sub_dim():
    return curses.color_pair(6) | curses.A_DIM

def attr_main():
    return curses.color_pair(2)

def attr_main_bold():
    return curses.color_pair(2) | curses.A_BOLD

def attr_error():
    return curses.color_pair(3) | curses.A_BOLD

def attr_error_dim():
    return curses.color_pair(8)

def attr_caret():
    return curses.color_pair(4) | curses.A_BOLD | curses.A_REVERSE

def attr_caret_line():
    return curses.color_pair(4) | curses.A_UNDERLINE | curses.A_BOLD

def attr_accent():
    return curses.color_pair(5) | curses.A_BOLD

def attr_success():
    return curses.color_pair(7) | curses.A_BOLD
