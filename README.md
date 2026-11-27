<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

# taptype

Minimal, monkeytype-inspired typing test for your terminal.  
**Lowercase English • 30s / 50s modes • NK Cream mechanical switch audio • Cross-platform**

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype typing view" width="760" />
</p>

<p align="center">
  <img src="docs/screenshots/results.png" alt="taptype results and WPM history graph" width="760" />
</p>

---

## Features

- **Monkeytype-accurate feedback** — untyped words in muted gray, correct characters in bright white, mistakes in coral red, extra characters in dark red, and a steady, non-blinking gold caret.
- **Serika Dark 256-color palette** — warm gold timer, crisp contrast, and airy line spacing that adapts cleanly to compact and large terminals (`50×16` and up).
- **Strict word-level backspace** — `Space` commits the current word and advances; `Backspace` edits only the active word (`Ctrl+Backspace` / `Ctrl+W` clears the active word).
- **5,186-word pool** — curated lowercase English vocabulary with a recent-word anti-repeat window.
- **NK Cream mechanical switch audio** — real recorded NK Cream samples (MIT licensed, `assets/sounds/`) with per-key variants (`space`, `backspace`, `enter`, and 5 key variations with no-immediate-repeat), played from RAM via CoreAudio `AudioQueue` (with automatic idle pause) on macOS, `libpulse-simple` / CLI fallback on Linux, and `winsound` (`SND_MEMORY`) on Windows. Toggle with `M` (`Shift+M`).
- **Live metrics & results graph** — real-time timer, WPM, and accuracy while typing, followed by a `wpm / raw / acc / chars / time` breakdown and scaled `█ / ░` WPM history graph.
- **Zero runtime bloat** — pure Python standard library on macOS and Linux (`windows-curses` installed automatically on Windows).

---

## Installation

### Requirements

- Python 3.8+
- macOS, Linux, or Windows terminal (256-color support recommended, e.g. `xterm-256color`, iTerm2, Kitty, Alacritty, Windows Terminal)

### macOS / Linux

```bash
git clone https://github.com/taptype/taptype.git
cd taptype

python3 -m venv venv
source venv/bin/activate
pip install .
python main.py
```

Or using `make`:

```bash
make venv
source venv/bin/activate
python main.py
```

### Windows (PowerShell)

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

### Windows (Command Prompt)

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` automatically installs `windows-curses` on Windows and requires zero external packages on macOS or Linux.

---

## Usage

```bash
python main.py             # start typing test (30s mode)
python -m taptype          # run as module
python main.py --help      # show CLI help
python main.py --version   # show version
```

### Keybindings

| Key | Action |
|-----|--------|
| `a–z` | Start timer on first keystroke and type |
| `Space` | Commit current word and advance |
| `Backspace` | Delete character in current word |
| `Ctrl+Backspace` / `Ctrl+W` | Clear current word |
| `Tab` | Restart test |
| `Esc` | Reset test |
| `1` | Switch to 30s mode |
| `2` | Switch to 50s mode |
| `M` (`Shift+M`) | Toggle sound (`m` is typed as input; `m`/`M` works on results) |
| `Q` (`Shift+Q`) | Quit (`q` is always typed as input) |
| `Ctrl+C` | Quit |

### Scoring

- **WPM**: `(correct_chars + correct_spaces) / 5 / minutes`
- **Raw WPM**: `total_keystrokes / 5 / minutes`
- **Accuracy**: `correct_chars / total_typed_chars * 100`

---

## Project Structure

```text
taptype/
├── .github/workflows/ci.yml   # Cross-platform CI (Linux, macOS, Windows)
├── docs/screenshots/          # README screenshots
├── assets/sounds/             # NK Cream mechanical switch WAVs + LICENSE
├── main.py                    # Entry point (python main.py)
├── pyproject.toml             # Package metadata, assets, and tool config
├── requirements.txt           # Platform dependency note (windows-curses on win32)
├── Makefile                   # venv, run, test, lint, typecheck, clean, uninstall
├── LICENSE                    # MIT
├── tests/                     # Unit test suite
└── taptype/
    ├── __init__.py            # Package version
    ├── __main__.py            # python -m taptype entry point
    ├── app.py                 # Curses UI, event loop, stats, WPM graph
    ├── engine.py              # Pure typing session state, line wrapping, stats
    ├── words.py               # 5,186-word pool and sequence generator
    ├── sound.py               # Polyphonic RAM mixer + platform audio backends
    └── theme.py               # Serika Dark 256-color palette and curses pairs
```

---

## Development

```bash
make dev                                       # install editable package with pytest, ruff, mypy
make test                                      # run pytest
python -m unittest discover -s tests -v        # run stdlib unittest suite
make lint                                      # run ruff
make typecheck                                 # run mypy
make check                                     # syntax check + pytest
make clean                                     # remove caches and build artifacts
```

---

## Troubleshooting

- **No sound**: Press `M` (`Shift+M`) to unmute. On Linux, ensure `libpulse` (`paplay` / `pw-play`) or `aplay` is available.
- **Typing `q` or `m` doesn't quit/mute**: By design, lowercase `q` and `m` are typed into words; press `Q` (`Shift+Q`) to quit and `M` (`Shift+M`) to toggle sound.
- **Muted colors**: Verify `echo $TERM` reports a 256-color terminal (e.g. `xterm-256color`).
- **Terminal too small**: Resize to at least `50×16`, or press `Q` to exit.

---

## Uninstall

```bash
make uninstall
# or:
pip uninstall taptype -y
```

---

## License & Attribution

- Code: [MIT License](LICENSE)
- Audio samples: NK Cream mechanical switch recordings in [`assets/sounds/`](assets/sounds/LICENSE) (MIT License)
