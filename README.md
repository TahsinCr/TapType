<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="docs/hero.svg" alt="taptype" width="760" />
</p>

<p align="center">
  Minimal, monkeytype-inspired typing test for your terminal.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8%2B-323437?style=flat-square&labelColor=232528&color=e2b714" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/license-MIT-323437?style=flat-square&labelColor=232528&color=45474b" alt="MIT License" />
  <img src="https://img.shields.io/badge/modes-english%20%C2%B7%20code-323437?style=flat-square&labelColor=232528&color=45474b" alt="Modes: english and code" />
  <img src="https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux%20%C2%B7%20Windows-323437?style=flat-square&labelColor=232528&color=45474b" alt="macOS, Linux, Windows" />
</p>

<br />

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype typing view" width="49%" />
  <img src="docs/screenshots/results.png" alt="taptype results and WPM history graph" width="49%" />
</p>
<p align="center">
  <sub>Live typing view with steady amber caret &nbsp;·&nbsp; Results summary &amp; scaled WPM history graph</sub>
</p>

---

## Highlights

- **Monkeytype-accurate engine** — untyped words in muted gray, correct characters in bright white, mistakes in coral red, extra characters in dark red, a non-blinking amber caret, and strict word-level `Backspace` (`Ctrl+Backspace` / `Ctrl+W` clears the active word).
- **2-level mode system** — switch cleanly between `english` (`standard` 200-word flow, `5k` 5,186-word pool) and `code` (`all` across 15 languages, or drill into any individual language).
- **Serika Dark 256-color TUI** — airy line spacing that scales smoothly down to `50×16` terminals using compact badges (`eng·std`, `code·py`, `code·rn`) with zero overflow.
- **NK Cream mechanical switch audio** — real MIT-licensed samples (`assets/sounds/`) with `space`, `backspace`, `enter`, and 5 non-repeating key variants mixed in RAM (`AudioQueue` on macOS, `libpulse-simple` / CLI fallback on Linux, `winsound` on Windows).
- **Zero runtime bloat** — pure Python 3.8+ standard library on macOS and Linux (`windows-curses` installed automatically on Windows).

---

## Modes & Sub-modes

`taptype` organizes vocabularies into **Main Modes** (`english`, `code`) and **Sub-modes**. Both are always shown together in the header and results screen, and each main mode remembers its last active sub-mode when switching back and forth.

| Main Mode | Sub-mode | Narrow | Pool | Description | CLI Flag |
|---|---|---|---:|---|---|
| `english` | `standard` | `eng·std` | 200 | High-frequency English words (default) | `--mode english:standard` |
| `english` | `5k` | `eng·5k` | 5,186 | Expanded lowercase English vocabulary | `--mode english:5k` |
| `code` | `all` | `code·all` | 581 | Core everyday tokens across all 15 languages | `--mode code` |
| `code` | `<lang>` | `code·<id>` | 99–140 | Deep per-language vocabulary (core + extended) | `--mode code:<lang>` |

<details>
<summary><strong>All 15 programming language sub-modes</strong> (pure lowercase ASCII <code>a–z</code>, 99–140 tokens each)</summary>

| Language | Sub-mode ID | Narrow | Core | Extended | Total | CLI Example |
|---|---|---|---:|---:|---:|---|
| Python | `python` | `code·py` | 76 | 63 | 139 | `--mode code:python` |
| JavaScript | `javascript` | `code·js` | 67 | 61 | 128 | `--mode code:javascript` |
| TypeScript | `typescript` | `code·ts` | 50 | 49 | 99 | `--mode code:typescript` |
| C++ | `cpp` | `code·c++` | 64 | 54 | 118 | `--mode code:cpp` |
| C | `c` | `code·c` | 60 | 65 | 125 | `--mode code:c` |
| C# | `csharp` | `code·c#` | 64 | 56 | 120 | `--mode code:csharp` |
| Java | `java` | `code·java` | 65 | 56 | 121 | `--mode code:java` |
| Swift | `swift` | `code·swift` | 73 | 53 | 126 | `--mode code:swift` |
| Kotlin | `kotlin` | `code·kt` | 76 | 58 | 134 | `--mode code:kotlin` |
| React Native | `react_native` | `code·rn` | 52 | 53 | 105 | `--mode code:react_native` |
| HTML | `html` | `code·html` | 62 | 63 | 125 | `--mode code:html` |
| CSS | `css` | `code·css` | 74 | 66 | 140 | `--mode code:css` |
| Go | `go` | `code·go` | 57 | 56 | 113 | `--mode code:go` |
| Rust | `rust` | `code·rs` | 71 | 60 | 131 | `--mode code:rust` |
| SQL | `sql` | `code·sql` | 70 | 69 | 139 | `--mode code:sql` |

> Friendly aliases supported on CLI: `c++` → `cpp`, `c#` → `csharp`, `react-native` → `react_native`, plus legacy mode aliases `normal` → `english:standard` and `english5k` → `english:5k`.

</details>

---

## Quick Start

Requires **Python 3.8+** and a 256-color terminal (`xterm-256color`, iTerm2, Kitty, Alacritty, or Windows Terminal).

### macOS / Linux

```bash
git clone https://github.com/taptype/taptype.git
cd taptype

python3 -m venv venv
source venv/bin/activate
pip install .
python main.py
```

Or via `make`:

```bash
make venv
source venv/bin/activate
python main.py
```

### Windows

<details>
<summary>PowerShell &amp; Command Prompt</summary>

**PowerShell:**

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

**Command Prompt:**

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` automatically installs `windows-curses` on Windows and requires zero external packages on macOS or Linux.

</details>

### CLI Usage

```bash
python main.py                     # 30s, english · standard (default)
python -m taptype                  # run as a Python module
python main.py --mode english:5k   # 5,186-word English pool
python main.py --mode code         # code · all (581 core tokens)
python main.py --mode code:python  # inline mode:submode selector
python main.py -m code -s swift    # separate --mode and --submode flags
python main.py --help              # show options and keybindings
python main.py --version           # print version
```

---

## Controls

| Key | Action |
|---|---|
| `a`–`z` | Start timer on first keystroke and type |
| <kbd>Space</kbd> | Commit current word and advance |
| <kbd>Backspace</kbd> | Delete character in current word |
| <kbd>Ctrl</kbd>+<kbd>Backspace</kbd> / <kbd>Ctrl</kbd>+<kbd>W</kbd> | Clear current word |
| <kbd>Tab</kbd> | Restart test (<kbd>Esc</kbd> resets; <kbd>Enter</kbd> / <kbd>R</kbd> also restart on results) |
| <kbd>1</kbd> / <kbd>2</kbd> | Switch test duration (`30s` / `50s`) |
| <kbd>C</kbd> / <kbd>Shift</kbd>+<kbd>Tab</kbd> | Cycle main mode (`english` ↔ `code`; `c` also works on results) |
| <kbd>←</kbd> / <kbd>→</kbd> / <kbd>S</kbd> | Step sub-mode backward / forward (`s` also works on results) |
| <kbd>M</kbd> | Toggle NK Cream audio (`m` types normally mid-test; works on results) |
| <kbd>Q</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> | Quit (`q` always types as input) |

> **Typing safety:** Single-key shortcuts (`1`, `2`, `C`, `S`, `M`, `Q`) use uppercase or non-word keys and defer to typing whenever a character belongs to the active target word.

### Scoring

- **WPM** — `(correct_chars + correct_spaces) / 5 / minutes`
- **Raw WPM** — `raw_chars / 5 / minutes` *(correct, incorrect, extra, missed, and spaces)*
- **Accuracy** — `correct_chars / total_typed_chars * 100`

---

## Architecture & Extending Modes

```text
taptype/
├── .github/workflows/ci.yml   # Cross-platform CI (Linux, macOS, Windows)
├── assets/sounds/             # NK Cream mechanical switch WAVs + LICENSE
├── docs/
│   ├── hero.svg               # Minimal Serika Dark README hero
│   └── screenshots/           # Typing and results screenshots
├── taptype/
│   ├── __init__.py            # Package version
│   ├── __main__.py            # python -m taptype entry point
│   ├── app.py                 # Curses TUI, CLI, event loop, WPM graph
│   ├── code_words.py          # 15-language core & extended programming pools
│   ├── engine.py              # TypingSession, line wrapping, scoring, mode memory
│   ├── modes.py               # 2-level TypingMode / SubMode registry & parser
│   ├── sound.py               # Polyphonic RAM mixer & platform audio backends
│   ├── theme.py               # Serika Dark 256-color palette & curses pairs
│   └── words.py               # 200 & 5,186 English pools + sequence generator
├── tests/                     # Unit & CLI test suite
├── Makefile                   # venv, dev, test, lint, typecheck, check, clean
├── main.py                    # Entry point (python main.py)
└── pyproject.toml             # Package metadata & tool configuration
```

All modes, header badges, keyboard navigation, and CLI validation read from `MODES` in [`taptype/modes.py`](taptype/modes.py). Adding a new mode or sub-mode only requires appending a `SubMode` or `TypingMode`:

```python
SubMode(
    id="vim",
    label="vim",
    short_label="vim",
    description="Common Vim motions and commands",
    words=("normal", "visual", "buffer", "register", "macro"),
)
```

---

## Development

```bash
make dev                                 # editable install with pytest, ruff, mypy
make test                                # run pytest
python -m unittest discover -s tests -v  # run stdlib unittest suite
make lint                                # run ruff
make typecheck                           # run mypy
make check                               # compile check + pytest
make clean                               # remove caches and build artifacts
```

---

## Troubleshooting

- **No sound** — Press <kbd>M</kbd> to unmute. On Linux, ensure `libpulse` (`paplay` / `pw-play`) or `aplay` is installed.
- **Lowercase `q`, `m`, `c`, or `s` types instead of triggering a shortcut** — By design, lowercase letters go straight into the word; use <kbd>Shift</kbd> (`Q`, `M`, `C`, `S`), <kbd>Shift</kbd>+<kbd>Tab</kbd>, or <kbd>←</kbd> / <kbd>→</kbd>.
- **Muted colors** — Check that `echo $TERM` reports a 256-color terminal (such as `xterm-256color`).
- **Terminal too small** — Resize to at least `50×16`, or press <kbd>Q</kbd> to exit.

---

## Uninstall

```bash
make uninstall
# or:
pip uninstall taptype -y
```

---

## License & Attribution

- **Code** — [MIT License](LICENSE)
- **Audio** — NK Cream mechanical switch recordings in [`assets/sounds/`](assets/sounds/LICENSE) (MIT License)
