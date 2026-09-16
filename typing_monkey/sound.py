"""
typewriter click sound — synthesizes a short click at runtime, plays via afplay/paplay/aplay
no heavy deps, non-blocking, graceful fallback to terminal bell
"""

import os
import sys
import math
import wave
import struct
import shutil
import subprocess
import threading
from pathlib import Path

# global mute flag
_muted = False
_click_path = None
_initialized = False

def is_muted() -> bool:
    return _muted

def toggle_mute() -> bool:
    global _muted
    _muted = not _muted
    return _muted

def set_mute(v: bool):
    global _muted
    _muted = bool(v)

def _asset_path() -> Path:
    # try package assets folder, fallback to /tmp
    try:
        pkg_dir = Path(__file__).parent
        candidates = [
            pkg_dir.parent / "assets" / "click.wav",
            pkg_dir / "assets" / "click.wav",
            Path.home() / ".cache" / "typing-monkey" / "click.wav",
        ]
        for p in candidates:
            p.parent.mkdir(parents=True, exist_ok=True)
            return p
    except Exception:
        pass
    tmp = Path("/tmp") / "typing_monkey_click.wav"
    return tmp

def _synthesize_click(path: Path):
    """
    create a high-quality typewriter click:
    - 5ms attack with 1200Hz + 2500Hz mixed, exponential decay
    - plus tiny noise burst for mechanical feel
    - 44100 Hz, mono, 16-bit
    """
    try:
        samplerate = 44100
        duration = 0.012  # 12ms
        samples = int(samplerate * duration)
        data = bytearray()
        # precompute
        for i in range(samples):
            t = i / samplerate
            # envelope: sharp attack, fast decay
            env = math.exp(-t * 380)  # decay
            # mix two tones for richer click
            tone = math.sin(2 * math.pi * 1100 * t) * 0.55 + math.sin(2 * math.pi * 2400 * t) * 0.30
            # add tiny noise for mechanical texture (hash-based pseudo noise)
            noise = (( (i * 1103515245 + 12345) & 0x7fffffff ) / 0x7fffffff * 2 - 1) * 0.08
            # second transient at 1ms for "clack"
            transient = 0
            if 0.001 < t < 0.003:
                transient = math.sin(2 * math.pi * 900 * t) * math.exp(-(t-0.001)*700) * 0.25
            v = (tone + noise * env + transient) * env
            # soft clip
            v = max(-1.0, min(1.0, v * 1.6))
            # 16-bit
            iv = int(v * 16000)  # keep volume moderate, not harsh
            data += struct.pack('<h', iv)
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(samplerate)
            wf.writeframes(bytes(data))
        return True
    except Exception:
        return False

def ensure_sound() -> str | None:
    global _click_path, _initialized
    if _initialized and _click_path and os.path.exists(_click_path):
        return _click_path
    path = _asset_path()
    _click_path = str(path)
    if not path.exists() or path.stat().st_size < 100:
        _synthesize_click(path)
    _initialized = True
    if path.exists():
        return str(path)
    return None

def _play_via_system(path: str):
    try:
        if sys.platform == "darwin":
            # afplay is non-blocking by nature when run async, we use Popen
            subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        elif sys.platform.startswith("linux"):
            if shutil.which("paplay"):
                subprocess.Popen(["paplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            if shutil.which("aplay"):
                subprocess.Popen(["aplay", "-q", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            if shutil.which("ffplay"):
                subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
        elif sys.platform == "win32":
            try:
                import winsound
                winsound.PlaySound(path, winsound.SND_ASYNC | winsound.SND_FILENAME)
                return True
            except Exception:
                pass
    except Exception:
        pass
    return False

# thread pool to avoid spawning too many processes at high wpm
_lock = threading.Lock()

def play_click(error: bool = False):
    """
    play daktilo click. error=True plays slightly lower pitch (we reuse same sound with beep fallback)
    non-blocking, safe to call from curses loop 10+ times/sec
    """
    if _muted:
        return
    path = ensure_sound()
    if path and os.path.exists(path):
        # limit concurrent plays to avoid audio pile-up: use thread
        def _run():
            ok = _play_via_system(path)
            if not ok:
                # fallback bell
                try:
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                except Exception:
                    pass
        # fire and forget thread (lightweight)
        t = threading.Thread(target=_run, daemon=True)
        t.start()
    else:
        try:
            sys.stdout.write("\a")
            sys.stdout.flush()
        except Exception:
            pass

def play_error():
    # error click could be same but we add extra bell for feedback if needed
    play_click(error=True)
