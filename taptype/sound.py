"""
taptype — typewriter click, low-latency
macOS: AudioToolbox via ctypes (instant, no afplay spawn delay)
linux/win: queued paplay/aplay with single worker, fallback to bell
"""

import os
import sys
import math
import wave
import struct
import shutil
import subprocess
import threading
import queue
from pathlib import Path

_muted = False
_click_path = None
_initialized = False

# macOS AudioToolbox state
_mac_sound_id = None
_mac_inited = False
_mac_lock = threading.Lock()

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
    try:
        pkg_dir = Path(__file__).parent
        candidates = [
            pkg_dir.parent / "assets" / "click.wav",
            pkg_dir / "assets" / "click.wav",
            Path.home() / ".cache" / "taptype" / "click.wav",
        ]
        for p in candidates:
            p.parent.mkdir(parents=True, exist_ok=True)
            return p
    except Exception:
        pass
    return Path("/tmp") / "taptype_click.wav"

def _synthesize_click(path: Path):
    """8ms crisp click — 1400Hz core + 2600Hz overtone, very fast decay, no harsh noise"""
    try:
        sr = 44100
        dur = 0.007  # 7ms crisp
        n = int(sr * dur)
        data = bytearray()
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 520)  # faster decay than before
            # cleaner: single dominant + light overtone
            tone = math.sin(2 * math.pi * 1450 * t) * 0.62 + math.sin(2 * math.pi * 2750 * t) * 0.18
            # very subtle transient at 0.6ms
            trans = 0
            if 0.0005 < t < 0.0018:
                trans = math.sin(2 * math.pi * 1000 * t) * math.exp(-(t-0.0005)*900) * 0.15
            v = (tone + trans) * env
            v = max(-1.0, min(1.0, v * 1.35))
            iv = int(v * 19000)
            data += struct.pack('<h', iv)
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(data))
        return True
    except Exception:
        return False

def ensure_sound() -> str | None:
    global _click_path, _initialized
    if _initialized and _click_path and os.path.exists(_click_path):
        return _click_path
    p = _asset_path()
    _click_path = str(p)
    if not p.exists() or p.stat().st_size < 100:
        _synthesize_click(p)
    _initialized = True
    # also try mac init eagerly
    if sys.platform == "darwin":
        _mac_init(p)
    return str(p) if p.exists() else None

# ---------- macOS low-latency via AudioToolbox ----------

def _mac_init(path: Path) -> bool:
    global _mac_sound_id, _mac_inited
    if _mac_inited:
        return _mac_sound_id is not None
    _mac_inited = True
    if sys.platform != "darwin":
        return False
    try:
        from ctypes import CDLL, c_void_p, c_uint32, c_char_p, c_bool, c_int, byref, POINTER
        from ctypes.util import find_library

        # Load frameworks
        # Use direct paths for reliability on macOS
        try:
            cf = CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
            at = CDLL("/System/Library/Frameworks/AudioToolbox.framework/AudioToolbox")
        except Exception:
            # fallback via find_library
            cf_path = find_library("CoreFoundation")
            at_path = find_library("AudioToolbox")
            if not cf_path or not at_path:
                return False
            cf = CDLL(cf_path)
            at = CDLL(at_path)

        # CFURLCreateFromFileSystemRepresentation
        # CFURLRef CFURLCreateFromFileSystemRepresentation(CFAllocatorRef allocator, const UInt8 *buffer, CFIndex bufLen, Boolean isDirectory)
        cf.CFURLCreateFromFileSystemRepresentation.argtypes = [c_void_p, c_char_p, c_uint32, c_bool]
        cf.CFURLCreateFromFileSystemRepresentation.restype = c_void_p
        # AudioServicesCreateSystemSoundID
        # OSStatus AudioServicesCreateSystemSoundID(CFURLRef inFileURL, SystemSoundID *outSystemSoundID)
        at.AudioServicesCreateSystemSoundID.argtypes = [c_void_p, POINTER(c_uint32)]
        at.AudioServicesCreateSystemSoundID.restype = c_int
        # CFRelease
        cf.CFRelease.argtypes = [c_void_p]
        cf.CFRelease.restype = None

        url = cf.CFURLCreateFromFileSystemRepresentation(None, str(path).encode("utf-8"), len(str(path).encode("utf-8")), False)
        if not url:
            return False
        sid = c_uint32(0)
        status = at.AudioServicesCreateSystemSoundID(url, byref(sid))
        cf.CFRelease(url)
        if status != 0:
            return False
        _mac_sound_id = sid.value
        # cache libs for playback
        _mac_cf = cf
        _mac_at = at
        # store in globals for fast path
        globals()["_mac_cf"] = cf
        globals()["_mac_at"] = at
        return True
    except Exception:
        return False

def _mac_play() -> bool:
    if _muted:
        return True
    if _mac_sound_id is None:
        p = _asset_path()
        if not p.exists():
            _synthesize_click(p)
        if not _mac_init(p):
            return False
    try:
        from ctypes import c_uint32, CDLL
        at = globals().get("_mac_at")
        if at is None:
            at = CDLL("/System/Library/Frameworks/AudioToolbox.framework/AudioToolbox")
        at.AudioServicesPlaySystemSound.argtypes = [c_uint32]
        at.AudioServicesPlaySystemSound.restype = None
        with _mac_lock:
            at.AudioServicesPlaySystemSound(c_uint32(_mac_sound_id))
        return True
    except Exception:
        return False

# ---------- fallback queued player for linux/win ----------

_queue: queue.Queue | None = None
_worker_started = False
_worker_lock = threading.Lock()

def _ensure_worker():
    global _queue, _worker_started
    with _worker_lock:
        if _worker_started:
            return
        _queue = queue.Queue(maxsize=16)
        _worker_started = True
        t = threading.Thread(target=_worker_loop, daemon=True)
        t.start()

def _worker_loop():
    while True:
        try:
            path = _queue.get()
            if path is None:
                break
            ok = _play_via_system_sync(path)
            if not ok:
                try:
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                except Exception:
                    pass
            _queue.task_done()
        except Exception:
            pass

def _play_via_system_sync(path: str) -> bool:
    try:
        if sys.platform.startswith("linux"):
            if shutil.which("paplay"):
                subprocess.run(["paplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                return True
            if shutil.which("aplay"):
                subprocess.run(["aplay", "-q", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                return True
            if shutil.which("ffplay"):
                subprocess.run(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                return True
        elif sys.platform == "win32":
            try:
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME)
                return True
            except Exception:
                pass
        else:
            # mac fallback sync via afplay (should not happen if mac path succeeded)
            subprocess.run(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
            return True
    except Exception:
        pass
    return False

def play_click(error: bool = False):
    if _muted:
        return
    # ensure file exists
    p = ensure_sound()
    if not p or not os.path.exists(p):
        try:
            sys.stdout.write("\a"); sys.stdout.flush()
        except Exception:
            pass
        return
    # macOS fast path — instant, no thread, no spawn
    if sys.platform == "darwin":
        if _mac_play():
            return
        # if mac play failed, fall through to queued
    # fallback queued (linux/win or mac failure)
    _ensure_worker()
    try:
        # non-blocking put, drop if full to avoid lag pile-up (prevents bozuk/gecikmeli)
        _queue.put_nowait(p)
    except queue.Full:
        # drop oldest and push newest to keep responsive
        try:
            _queue.get_nowait()
            _queue.task_done()
        except Exception:
            pass
        try:
            _queue.put_nowait(p)
        except Exception:
            pass

def play_error():
    play_click(error=True)
