# Changelog

All notable changes to `taptype` are documented in this file.

## [1.1.0] - 2026-12-04

### Added
- **GTA-style opening launcher (`menu`):** Instant `▶ LEARN ◀` / `PRACTICE` selector on launch (`--mode` / `--learn` CLI flags skip the menu for direct entry).
- **`LEARN` Typing Dojo (`taptype/dojo.py`, `taptype/dojo_ui.py`):**
  - **Unlocked curriculum:** `00 · warmup` (60s 4-phase progressive hand warmer) + `01–12` focused drills (`f j`, `d k`, `s l`, `a ;`, `g h`, `home row`, `left hand`, `right hand`, `top row`, `bottom row`, `alternation`, and adaptive `full flow`).
  - **Clean `PRACTICE`-grade typography:** Multi-line word-wrapped text with muted gray untyped chars, bright bold white correct chars, coral red errors, and steady caret.
  - **Borderless split keyboard & progressive key masking (`G`):** Cycle between `masked` (only active drill/warmup-phase keys shown, others as faint `·`), `full`, and `blind` modes, with a single-line finger label (`left index`, `right middle`, `thumb · space`).
  - **3 run modes (`T`):** `drill` (fixed length), `timed` (60s), and `endless` (`∞`).
  - **Post-drill telemetry & keyboard heatmap:** WPM, accuracy, mean key latency (`ms`), rhythm stability (`±ms`), Left/Right hand balance, 3-star rating, and green/yellow/red per-key heatmap.
- **Local progress persistence (`taptype/progress.py`):** Stores per-stage best accuracy, WPM, and star ratings in `~/.config/taptype/progress.json` with graceful in-memory fallback.
- **CLI `--learn [STAGE]` flag:** Jump directly into `warmup`, `01..12`, or stage aliases (`fj`, `home`, `left`, `alt`, `flow`).
- **Showcase SVG visuals (`docs/hero.svg`, `docs/menu-dojo.svg`, `docs/heatmap.svg`)** and updated multilingual docs (`README.md`, `README.tr.md`, `README.ru.md`).
- **Comprehensive tests (`tests/test_dojo.py`, `tests/test_progress.py`):** Full coverage for curriculum, warmup phases, finger mapping, latency/heatmap/balance telemetry, headless layout rendering (`50×16` to `120×36`), CLI flags, and progress persistence.

## [1.0.0] - 2026-11-30

### Added
- Minimal Serika Dark 256-color terminal typing test (`PRACTICE`) with `english` (`standard`, `5k`) and `code` (15 programming languages) modes.
- Polyphonic RAM-mixed NK Cream mechanical switch audio (`AudioQueue`, PulseAudio/CLI, `winsound`).
- Live scaled WPM history graph, zero external runtime dependencies on macOS/Linux, and cross-platform CI.
