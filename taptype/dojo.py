"""Dojo (LEARN) mode: QWERTY finger map, unlocked curriculum, telemetry, and heatmap."""

from __future__ import annotations

from dataclasses import dataclass, field
import random
import statistics
from typing import Dict, List, Optional, Sequence, Tuple

from .words import WORDS_200, WORDS_5K

ERROR_FLASH_DURATION_S: float = 0.18
WARMUP_DURATION_S: float = 60.0
WARMUP_PHASE_SECONDS: float = 15.0
TIMED_DURATION_S: float = 60.0
RUN_MODES: Tuple[str, ...] = ("drill", "timed", "endless")

WARMUP_PHASE_FOCUS_KEYS: Tuple[Tuple[str, ...], ...] = (
    ("f", "j", "d", "k"),
    tuple("asdfghjkl;"),
    tuple("ertuiyopasdfghjklcvbnm"),
    tuple("abcdefghijklmnopqrstuvwxyz"),
)

LEFT_ROWS: Tuple[Tuple[str, ...], ...] = (
    ("q", "w", "e", "r", "t"),
    ("a", "s", "d", "f", "g"),
    ("z", "x", "c", "v", "b"),
)

RIGHT_ROWS: Tuple[Tuple[str, ...], ...] = (
    ("y", "u", "i", "o", "p"),
    ("h", "j", "k", "l", ";"),
    ("n", "m", ",", ".", "/"),
)

FINGER_ORDER: Tuple[str, ...] = (
    "L_PINKY",
    "L_RING",
    "L_MIDDLE",
    "L_INDEX",
    "THUMB",
    "R_INDEX",
    "R_MIDDLE",
    "R_RING",
    "R_PINKY",
)

FINGER_HEIGHTS: Dict[str, int] = {
    "L_PINKY": 2,
    "L_RING": 3,
    "L_MIDDLE": 4,
    "L_INDEX": 3,
    "THUMB": 1,
    "R_INDEX": 3,
    "R_MIDDLE": 4,
    "R_RING": 3,
    "R_PINKY": 2,
}

FINGER_LABELS: Dict[str, str] = {
    "L_PINKY": "left pinky",
    "L_RING": "left ring",
    "L_MIDDLE": "left middle",
    "L_INDEX": "left index",
    "THUMB": "thumb · space",
    "R_INDEX": "right index",
    "R_MIDDLE": "right middle",
    "R_RING": "right ring",
    "R_PINKY": "right pinky",
}

KEY_TO_FINGER: Dict[str, str] = {
    **{ch: "L_PINKY" for ch in "qaz"},
    **{ch: "L_RING" for ch in "wsx"},
    **{ch: "L_MIDDLE" for ch in "edc"},
    **{ch: "L_INDEX" for ch in "rtfgvb"},
    " ": "THUMB",
    **{ch: "R_INDEX" for ch in "yuhjnm"},
    **{ch: "R_MIDDLE" for ch in "ik,"},
    **{ch: "R_RING" for ch in "ol."},
    **{ch: "R_PINKY" for ch in "p;/"},
}

ALLOWED_DRILL_CHARS: frozenset[str] = frozenset("abcdefghijklmnopqrstuvwxyz; ")

_LEFT_SET: frozenset[str] = frozenset(ch for row in LEFT_ROWS for ch in row)
_RIGHT_SET: frozenset[str] = frozenset(ch for row in RIGHT_ROWS for ch in row)
_HOME_SET: frozenset[str] = frozenset("asdfghjkl;")
_TOP_SET: frozenset[str] = frozenset("qwertyuiop")
_BOTTOM_SET: frozenset[str] = frozenset("zxcvbnm")


def key_finger(ch: str) -> Optional[str]:
    """Return the QWERTY finger ID for `ch`, or None if unmapped."""
    if not ch:
        return None
    return KEY_TO_FINGER.get(ch.lower())


def key_hand(ch: str) -> Optional[str]:
    """Return 'left', 'right', 'thumb', or None for `ch`."""
    if not ch:
        return None
    lower = ch.lower()
    if lower == " ":
        return "thumb"
    if lower in _LEFT_SET:
        return "left"
    if lower in _RIGHT_SET:
        return "right"
    return None


def is_alternating_word(word: str) -> bool:
    """Return True if every adjacent letter pair in `word` alternates left <-> right hand."""
    if len(word) < 2:
        return False
    prev_hand = key_hand(word[0])
    if prev_hand not in ("left", "right"):
        return False
    for ch in word[1:]:
        cur_hand = key_hand(ch)
        if cur_hand not in ("left", "right") or cur_hand == prev_hand:
            return False
        prev_hand = cur_hand
    return True


@dataclass(frozen=True)
class DojoStage:
    """Single unlocked stage in the Dojo curriculum."""

    id: str
    slug: str
    title: str
    subtitle: str
    is_warmup: bool
    duration_s: Optional[float]
    target_chars: int
    focus_keys: Tuple[str, ...]
    adaptive: bool = False


DOJO_STAGES: Tuple[DojoStage, ...] = (
    DojoStage(
        id="00",
        slug="warmup",
        title="00 · WARMUP",
        subtitle="60s 4-phase progressive hand warmer",
        is_warmup=True,
        duration_s=WARMUP_DURATION_S,
        target_chars=0,
        focus_keys=tuple("asdfghjkl;"),
    ),
    DojoStage(
        id="01",
        slug="fj",
        title="01 · f j",
        subtitle="index finger home anchors",
        is_warmup=False,
        duration_s=None,
        target_chars=80,
        focus_keys=("f", "j"),
    ),
    DojoStage(
        id="02",
        slug="dk",
        title="02 · d k",
        subtitle="middle finger anchors & rhythm",
        is_warmup=False,
        duration_s=None,
        target_chars=85,
        focus_keys=("d", "k", "f", "j"),
    ),
    DojoStage(
        id="03",
        slug="sl",
        title="03 · s l",
        subtitle="ring finger control",
        is_warmup=False,
        duration_s=None,
        target_chars=90,
        focus_keys=("s", "l", "d", "k", "f", "j"),
    ),
    DojoStage(
        id="04",
        slug="a;",
        title="04 · a ;",
        subtitle="pinky anchors & full home row",
        is_warmup=False,
        duration_s=None,
        target_chars=90,
        focus_keys=("a", ";", "s", "l", "d", "k", "f", "j"),
    ),
    DojoStage(
        id="05",
        slug="gh",
        title="05 · g h",
        subtitle="index inner reach",
        is_warmup=False,
        duration_s=None,
        target_chars=95,
        focus_keys=("g", "h", "f", "j", "a", "s", "d", "k", "l"),
    ),
    DojoStage(
        id="06",
        slug="home_row",
        title="06 · home row",
        subtitle="real English words on home row",
        is_warmup=False,
        duration_s=None,
        target_chars=100,
        focus_keys=tuple("asdfghjkl"),
    ),
    DojoStage(
        id="07",
        slug="left_hand",
        title="07 · left hand",
        subtitle="left hand isolation & strength",
        is_warmup=False,
        duration_s=None,
        target_chars=100,
        focus_keys=tuple("qwertasdfgzxcvb"),
    ),
    DojoStage(
        id="08",
        slug="right_hand",
        title="08 · right hand",
        subtitle="right hand isolation & strength",
        is_warmup=False,
        duration_s=None,
        target_chars=100,
        focus_keys=tuple("yuiophjklnm"),
    ),
    DojoStage(
        id="09",
        slug="top_row",
        title="09 · top row",
        subtitle="top row reaches & home row links",
        is_warmup=False,
        duration_s=None,
        target_chars=110,
        focus_keys=tuple("qwertyuiopasdfghjkl"),
    ),
    DojoStage(
        id="10",
        slug="bottom_row",
        title="10 · bottom row",
        subtitle="bottom row reaches & home row links",
        is_warmup=False,
        duration_s=None,
        target_chars=110,
        focus_keys=tuple("zxcvbnmasdfghjkl"),
    ),
    DojoStage(
        id="11",
        slug="alternation",
        title="11 · alternation",
        subtitle="left <-> right cross-hand flow",
        is_warmup=False,
        duration_s=None,
        target_chars=115,
        focus_keys=tuple("abcdefghijklmnopqrstuvwxyz"),
    ),
    DojoStage(
        id="12",
        slug="full_flow",
        title="12 · full flow",
        subtitle="adaptive full-keyboard fluency",
        is_warmup=False,
        duration_s=None,
        target_chars=120,
        focus_keys=tuple("abcdefghijklmnopqrstuvwxyz"),
        adaptive=True,
    ),
)

_STAGE_BY_ID: Dict[str, DojoStage] = {s.id: s for s in DOJO_STAGES}

_STAGE_ALIASES: Dict[str, str] = {
    "warmup": "00",
    "fj": "01",
    "dk": "02",
    "sl": "03",
    "a;": "04",
    "gh": "05",
    "home": "06",
    "homerow": "06",
    "home_row": "06",
    "left": "07",
    "lefthand": "07",
    "left_hand": "07",
    "right": "08",
    "righthand": "08",
    "right_hand": "08",
    "top": "09",
    "toprow": "09",
    "top_row": "09",
    "bottom": "10",
    "bottomrow": "10",
    "bottom_row": "10",
    "alt": "11",
    "alternation": "11",
    "flow": "12",
    "full": "12",
    "fullflow": "12",
    "full_flow": "12",
}


def get_stage(spec: str) -> DojoStage:
    """Resolve a stage ID ('00'..'12', '0'..'12') or slug alias to a DojoStage."""
    norm = spec.strip().lower()
    if not norm:
        raise ValueError("Stage specifier cannot be empty.")
    if norm in _STAGE_BY_ID:
        return _STAGE_BY_ID[norm]
    if norm.isdigit():
        padded = f"{int(norm):02d}"
        if padded in _STAGE_BY_ID:
            return _STAGE_BY_ID[padded]
    alias_id = _STAGE_ALIASES.get(norm.replace("-", "_").replace(" ", "_"))
    if alias_id is not None:
        return _STAGE_BY_ID[alias_id]
    valid = ", ".join(f"{s.id} ({s.slug})" for s in DOJO_STAGES)
    raise ValueError(f"Unknown Dojo stage {spec!r}. Valid stages: {valid}")


def step_stage(stage_id: str, delta: int = 1) -> DojoStage:
    """Step forward or backward through all unlocked Dojo stages with wraparound."""
    current = get_stage(stage_id)
    idx = DOJO_STAGES.index(current)
    return DOJO_STAGES[(idx + delta) % len(DOJO_STAGES)]


_WARMUP_PHASE_LABELS: Tuple[str, ...] = (
    "1/4 · anchors (f j d k)",
    "2/4 · home row balance",
    "3/4 · top & bottom reaches",
    "4/4 · full flow",
)


def warmup_phase_for_elapsed(elapsed: float) -> Tuple[int, str]:
    """Return (phase_index 0..3, label) for a given elapsed time in 00 · WARMUP."""
    if elapsed < WARMUP_PHASE_SECONDS:
        idx = 0
    elif elapsed < WARMUP_PHASE_SECONDS * 2:
        idx = 1
    elif elapsed < WARMUP_PHASE_SECONDS * 3:
        idx = 2
    else:
        idx = 3
    return idx, _WARMUP_PHASE_LABELS[idx]


def warmup_focus_keys(phase_idx: int) -> Tuple[str, ...]:
    """Return the active focus keys for warmup phase index (clamped 0..3)."""
    clamped = max(0, min(len(WARMUP_PHASE_FOCUS_KEYS) - 1, phase_idx))
    return WARMUP_PHASE_FOCUS_KEYS[clamped]


def next_run_mode(stage: DojoStage, current_mode: str) -> str:
    """Cycle run mode for `stage`: timed <-> endless for warmup, drill -> timed -> endless for drills."""
    if stage.is_warmup:
        return "endless" if current_mode == "timed" else "timed"
    order = RUN_MODES
    if current_mode not in order:
        return "drill"
    return order[(order.index(current_mode) + 1) % len(order)]


# --- Curated & filtered word pools -------------------------------------------

_CURATED_HOME_ROW: Tuple[str, ...] = (
    "ask", "dad", "sad", "lad", "fad", "had", "has", "add", "all", "fall",
    "flask", "salad", "glass", "flash", "glad", "half", "hall", "flag", "dash",
    "ash", "lash", "gash", "hash", "sash", "slag", "hag", "lag", "jag",
    "sag", "gas", "lass", "gall", "shall", "alfalfa", "gala", "saga",
)

_CURATED_LEFT_HAND: Tuple[str, ...] = (
    "are", "art", "ate", "awe", "bad", "bag", "bar", "bat", "bed", "bee",
    "beg", "bet", "cab", "cad", "car", "cat", "dab", "dad", "ear", "eat",
    "era", "far", "fat", "fed", "fee", "few", "gas", "get", "had", "hat",
    "rad", "rag", "rat", "raw", "red", "sad", "sat", "saw", "sea", "set",
    "tab", "tag", "tar", "tea", "ted", "vet", "wad", "wag", "war", "was",
    "wax", "web", "wed", "wet", "after", "agree", "area", "aware", "badge",
    "based", "beard", "beast", "brace", "bread", "break", "breed", "brief",
    "caged", "cared", "cases", "caste", "catch", "ceased", "craft", "crate",
    "craze", "crest", "dated", "dealt", "draft", "eager", "edged", "erect",
    "extra", "faced", "faded", "farce", "feast", "fever", "fewer", "fiber",
    "gated", "gazed", "grade", "graft", "grate", "grave", "graze", "great",
    "greed", "rated", "react", "saved", "scale", "scare", "serve", "staff",
    "stage", "stare", "start", "state", "steed", "steer", "straw", "sweat",
    "taste", "taxed", "trace", "trade", "treat", "verse", "wages", "waste",
    "water", "weave", "zebra", "zest",
)

_CURATED_RIGHT_HAND: Tuple[str, ...] = (
    "him", "hip", "hop", "hum", "ink", "inn", "ion", "joy", "jug", "kin",
    "lip", "lop", "min", "mop", "mum", "nip", "non", "nun", "ohm", "oil",
    "pin", "pip", "pop", "pun", "pup", "you", "yuck", "yuk", "hilly",
    "holly", "hominy", "hook", "hoop", "hull", "hymn", "jolly", "jump",
    "junk", "kill", "kiln", "kilo", "kink", "lily", "limp", "link", "lion",
    "loin", "look", "loom", "loon", "loop", "lull", "lump", "milk", "mill",
    "mink", "monk", "mono", "moon", "mull", "myopic", "noon", "noun", "null",
    "only", "opinion", "pill", "pink", "plop", "ploy", "plum", "plump",
    "poll", "polo", "poly", "pomp", "pony", "pool", "poop", "pulp", "pump",
    "punk", "pupil", "union", "upon", "yolk", "yummy",
)

_CURATED_BOTTOM_ROW: Tuple[str, ...] = (
    "back", "bad", "bag", "ban", "band", "bank", "cab", "call", "calm",
    "came", "can", "cash", "cast", "clam", "clan", "dab", "dam",
    "damp", "scan", "scam", "slab", "slam", "snack", "snag", "zag",
    "jazz", "hack", "half", "hand", "hang", "lack", "lad", "lamb",
    "land", "mad", "man", "mask", "mass", "nab", "nag", "van", "black",
    "blank", "class", "flask", "glass", "small", "smack", "smash",
)


def _dedupe_allowed(words: Sequence[str]) -> Tuple[str, ...]:
    seen: set[str] = set()
    out: List[str] = []
    for w in words:
        if w and w not in seen and all(ch in ALLOWED_DRILL_CHARS and ch != " " for ch in w):
            seen.add(w)
            out.append(w)
    return tuple(out)


_HOME_WORD_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in list(WORDS_5K) + list(_CURATED_HOME_ROW)
        if 2 <= len(w) <= 8 and set(w).issubset(_HOME_SET - {";"})
    ]
)

_LEFT_WORD_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in list(WORDS_5K) + list(_CURATED_LEFT_HAND)
        if 2 <= len(w) <= 8 and set(w).issubset(_LEFT_SET)
    ]
)

_RIGHT_WORD_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in list(WORDS_5K) + list(_CURATED_RIGHT_HAND)
        if 2 <= len(w) <= 8 and set(w).issubset(_RIGHT_SET)
    ]
)

_TOP_HOME_ALLOWED: frozenset[str] = _TOP_SET | (_HOME_SET - {";"})
_TOP_WORD_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in WORDS_5K
        if 3 <= len(w) <= 8
        and set(w).issubset(_TOP_HOME_ALLOWED)
        and sum(1 for ch in w if ch in _TOP_SET) >= 2
    ]
)

_BOTTOM_HOME_ALLOWED: frozenset[str] = _BOTTOM_SET | (_HOME_SET - {";"})
_BOTTOM_WORD_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in list(WORDS_5K) + list(_CURATED_BOTTOM_ROW)
        if 2 <= len(w) <= 8
        and set(w).issubset(_BOTTOM_HOME_ALLOWED)
        and any(ch in _BOTTOM_SET for ch in w)
    ]
)

_ALTERNATING_POOL: Tuple[str, ...] = _dedupe_allowed(
    [w for w in WORDS_5K if 3 <= len(w) <= 9 and is_alternating_word(w)]
)

_FULL_FLOW_POOL: Tuple[str, ...] = _dedupe_allowed(list(WORDS_200) + list(WORDS_5K))

_WARMUP_PHASE2_ALLOWED: frozenset[str] = frozenset(WARMUP_PHASE_FOCUS_KEYS[2])
_WARMUP_PHASE2_POOL: Tuple[str, ...] = _dedupe_allowed(
    [
        w
        for w in WORDS_5K
        if 3 <= len(w) <= 8
        and set(w).issubset(_WARMUP_PHASE2_ALLOWED)
        and any(ch in _TOP_SET or ch in _BOTTOM_SET for ch in w)
    ]
)

_STAGE_PATTERN_POOLS: Dict[str, Tuple[str, ...]] = {
    "01": ("fj", "jf", "ff", "jj", "fjj", "jff", "fjf", "jfj", "ffjj", "jjff"),
    "02": ("dk", "kd", "fj", "jf", "df", "jk", "fk", "jd", "fdk", "jfk", "dkf", "kfd"),
    "03": ("sl", "ls", "dk", "fj", "sdf", "jkl", "lks", "dls", "fsl", "jls", "sldk"),
    "04": (
        "a;", ";a", "as", "l;", "a;s", "sl;", "fj;", "dk;", "ask", "all",
        "sad", "lad", "fall", "a;l;", "asdf", "jkl;",
    ),
    "05": (
        "gh", "hg", "fg", "jh", "fgh", "jhg", "gash", "glad", "half", "hall",
        "flag", "dash", "hash", "flash", "glass", "hag", "lag", "jag",
    ),
}


def _generate_tokens_to_length(
    pool: Sequence[str],
    min_chars: int,
    rng: random.Random,
    weights: Optional[Sequence[float]] = None,
) -> str:
    """Build a space-separated string of at least `min_chars` characters from `pool`."""
    if not pool:
        return "fj jf " * max(1, min_chars // 6)
    tokens: List[str] = []
    total = 0
    prev = ""
    while total < min_chars:
        if weights is not None:
            word = rng.choices(pool, weights=weights, k=1)[0]
        else:
            word = rng.choice(pool)
        if len(pool) > 1 and word == prev:
            continue
        tokens.append(word)
        total += len(word) + (1 if len(tokens) > 1 else 0)
        prev = word
    return " ".join(tokens)


def generate_stage_text(
    stage_id: str,
    min_chars: int,
    rng: random.Random,
    *,
    warmup_phase: int = 0,
    weak_keys: Optional[frozenset[str]] = None,
) -> str:
    """Generate clean lowercase drill text for `stage_id`."""
    sid = get_stage(stage_id).id
    if sid == "00":
        if warmup_phase == 0:
            pool: Sequence[str] = _STAGE_PATTERN_POOLS["02"]
        elif warmup_phase == 1:
            pool = _STAGE_PATTERN_POOLS["04"]
        elif warmup_phase == 2:
            pool = _WARMUP_PHASE2_POOL or _TOP_WORD_POOL
        else:
            pool = WORDS_200
        return _generate_tokens_to_length(pool, min_chars, rng)

    if sid in _STAGE_PATTERN_POOLS:
        return _generate_tokens_to_length(_STAGE_PATTERN_POOLS[sid], min_chars, rng)
    if sid == "06":
        return _generate_tokens_to_length(_HOME_WORD_POOL, min_chars, rng)
    if sid == "07":
        return _generate_tokens_to_length(_LEFT_WORD_POOL, min_chars, rng)
    if sid == "08":
        return _generate_tokens_to_length(_RIGHT_WORD_POOL, min_chars, rng)
    if sid == "09":
        return _generate_tokens_to_length(_TOP_WORD_POOL, min_chars, rng)
    if sid == "10":
        return _generate_tokens_to_length(_BOTTOM_WORD_POOL, min_chars, rng)
    if sid == "11":
        return _generate_tokens_to_length(_ALTERNATING_POOL, min_chars, rng)

    # 12 · full flow (supports adaptive weighting toward weak keys)
    pool = _FULL_FLOW_POOL
    if weak_keys:
        weights = [4.0 if any(ch in weak_keys for ch in word) else 1.0 for word in pool]
        return _generate_tokens_to_length(pool, min_chars, rng, weights=weights)
    return _generate_tokens_to_length(pool, min_chars, rng)


# --- Telemetry, Heatmap & Session State --------------------------------------


@dataclass
class KeyStats:
    """Per-key accuracy and latency accumulator within a Dojo session."""

    hits: int = 0
    misses: int = 0
    latencies_ms: List[float] = field(default_factory=list)

    @property
    def attempts(self) -> int:
        return self.hits + self.misses

    @property
    def error_rate(self) -> float:
        total = self.attempts
        return (self.misses / total) if total > 0 else 0.0

    @property
    def avg_latency_ms(self) -> float:
        if not self.latencies_ms:
            return 0.0
        return sum(self.latencies_ms) / len(self.latencies_ms)


@dataclass(frozen=True)
class DojoResult:
    """Final telemetry snapshot for a completed Dojo drill or warmup."""

    stage_id: str
    stage_title: str
    accuracy: float
    wpm: int
    avg_latency_ms: float
    cadence_jitter_ms: float
    left_pct: float
    right_pct: float
    stars: int
    correct_keystrokes: int
    error_keystrokes: int
    elapsed: float
    heatmap: Dict[str, str]
    per_key: Dict[str, Tuple[int, int, float]]


def compute_stars(accuracy: float, wpm: int, correct_keystrokes: int) -> int:
    """Compute 0..3 star rating from accuracy and WPM."""
    if correct_keystrokes <= 0:
        return 0
    if accuracy >= 96.0 and wpm >= 30:
        return 3
    if accuracy >= 90.0 and wpm >= 18:
        return 2
    return 1


@dataclass
class DojoSession:
    """Character-level zero-latency typing drill session."""

    stage_id: str = "00"
    seed: Optional[int] = None
    run_mode: Optional[str] = None
    stage: DojoStage = field(init=False)
    text: str = field(default="", init=False)
    pos: int = field(default=0, init=False)
    history_errors: List[bool] = field(default_factory=list, init=False)
    started: bool = field(default=False, init=False)
    finished: bool = field(default=False, init=False)
    start_time: float = field(default=0.0, init=False)
    elapsed: float = field(default=0.0, init=False)
    remaining: float = field(default=0.0, init=False)
    last_key_time: Optional[float] = field(default=None, init=False)
    total_keystrokes: int = field(default=0, init=False)
    correct_keystrokes: int = field(default=0, init=False)
    error_keystrokes: int = field(default=0, init=False)
    left_hits: int = field(default=0, init=False)
    right_hits: int = field(default=0, init=False)
    all_latencies_ms: List[float] = field(default_factory=list, init=False)
    key_stats: Dict[str, KeyStats] = field(default_factory=dict, init=False)
    last_error_key: Optional[str] = field(default=None, init=False)
    error_flash_until: float = field(default=0.0, init=False)
    warmup_phase: int = field(default=0, init=False)
    _current_pos_had_error: bool = field(default=False, init=False, repr=False)
    _rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.reset(self.stage_id, seed=self.seed, run_mode=self.run_mode)

    def reset(
        self,
        new_stage_id: Optional[str] = None,
        seed: Optional[int] = None,
        run_mode: Optional[str] = None,
    ) -> None:
        """Reset session state, optionally switching to `new_stage_id` or `run_mode`."""
        if new_stage_id is not None:
            self.stage_id = get_stage(new_stage_id).id
        self.stage = get_stage(self.stage_id)
        if seed is not None:
            self.seed = seed
        self._rng = random.Random(self.seed)

        if run_mode is not None:
            resolved_mode = run_mode
        elif new_stage_id is not None:
            resolved_mode = "timed" if self.stage.is_warmup else "drill"
        elif self.run_mode in RUN_MODES:
            resolved_mode = self.run_mode
        else:
            resolved_mode = "timed" if self.stage.is_warmup else "drill"

        if resolved_mode not in RUN_MODES:
            resolved_mode = "timed" if self.stage.is_warmup else "drill"
        if self.stage.is_warmup and resolved_mode == "drill":
            resolved_mode = "timed"
        self.run_mode = resolved_mode

        self.pos = 0
        self.history_errors = []
        self.started = False
        self.finished = False
        self.start_time = 0.0
        self.elapsed = 0.0
        self.remaining = TIMED_DURATION_S if self.run_mode == "timed" else 0.0
        self.last_key_time = None
        self.total_keystrokes = 0
        self.correct_keystrokes = 0
        self.error_keystrokes = 0
        self.left_hits = 0
        self.right_hits = 0
        self.all_latencies_ms = []
        self.key_stats = {}
        self.last_error_key = None
        self.error_flash_until = 0.0
        self.warmup_phase = 0
        self._current_pos_had_error = False

        if self.stage.is_warmup:
            self.text = generate_stage_text("00", 120, self._rng, warmup_phase=0)
        elif self.run_mode in ("timed", "endless"):
            self.text = generate_stage_text(self.stage.id, 120, self._rng)
        elif self.stage.adaptive:
            self.text = generate_stage_text(self.stage.id, 45, self._rng)
        else:
            self.text = generate_stage_text(self.stage.id, self.stage.target_chars, self._rng)

    @property
    def active_focus_keys(self) -> Tuple[str, ...]:
        """Return the keys that should be visible in masked guide mode."""
        if self.stage.is_warmup:
            return warmup_focus_keys(self.warmup_phase)
        return self.stage.focus_keys

    @property
    def current_char(self) -> Optional[str]:
        """Target character at the active cursor position, or None if finished."""
        if self.finished or self.pos >= len(self.text):
            return None
        return self.text[self.pos]

    @property
    def next_char(self) -> Optional[str]:
        """Lookahead character immediately after the active character."""
        if self.finished or self.pos + 1 >= len(self.text):
            return None
        return self.text[self.pos + 1]

    @property
    def current_finger(self) -> Optional[str]:
        """Finger ID assigned to `current_char`."""
        ch = self.current_char
        return key_finger(ch) if ch is not None else None

    @property
    def next_finger(self) -> Optional[str]:
        """Finger ID assigned to `next_char`."""
        ch = self.next_char
        return key_finger(ch) if ch is not None else None

    @property
    def progress_ratio(self) -> float:
        """Completion ratio in [0.0, 1.0]."""
        if self.finished:
            return 1.0
        if self.run_mode == "timed":
            return min(1.0, max(0.0, self.elapsed / TIMED_DURATION_S))
        if self.run_mode == "endless":
            return 0.0
        denom = max(1, len(self.text))
        return min(1.0, max(0.0, self.pos / denom))

    def start(self, now: float) -> None:
        """Explicitly start the session clock (idempotent)."""
        if not self.started and not self.finished:
            self.started = True
            self.start_time = now
            self.elapsed = 0.0
            if self.run_mode == "timed":
                self.remaining = TIMED_DURATION_S

    def finish_now(self, now: float) -> bool:
        """Finish an active session immediately (used to view results in endless mode)."""
        if not self.started or self.finished:
            return False
        self.elapsed = max(0.1, now - self.start_time)
        self.finished = True
        self.last_error_key = None
        self.error_flash_until = 0.0
        return True

    def _weak_keys(self) -> frozenset[str]:
        """Return keys showing high error rate or slow average latency so far."""
        if not self.all_latencies_ms:
            median = 200.0
        else:
            median = statistics.median(self.all_latencies_ms)
        threshold = max(200.0, median * 1.2)
        weak: set[str] = set()
        for ch, st in self.key_stats.items():
            if ch == " ":
                continue
            if st.misses > 0 or (st.latencies_ms and st.avg_latency_ms > threshold):
                weak.add(ch)
        return frozenset(weak)

    def _maybe_replenish(self) -> None:
        """Top up text buffer for timed, endless, warmup, or adaptive full-flow stages."""
        if self.run_mode in ("timed", "endless") or self.stage.is_warmup:
            if len(self.text) - self.pos < 50:
                weak = self._weak_keys() if self.stage.adaptive else None
                more = generate_stage_text(
                    self.stage.id,
                    80,
                    self._rng,
                    warmup_phase=self.warmup_phase,
                    weak_keys=weak,
                )
                self.text = f"{self.text} {more}"
        elif self.stage.adaptive:
            if len(self.text) < self.stage.target_chars and len(self.text) - self.pos < 25:
                need = min(40, self.stage.target_chars - len(self.text))
                more = generate_stage_text(
                    self.stage.id, max(12, need), self._rng, weak_keys=self._weak_keys()
                )
                self.text = f"{self.text} {more}"

    def type_char(self, ch: str, now: float) -> Tuple[bool, bool]:
        """Process a single character press. Returns (accepted, is_correct)."""
        target = self.current_char
        if self.finished or target is None or not ch or len(ch) != 1:
            return False, False

        self.start(now)
        self.total_keystrokes += 1
        stats = self.key_stats.setdefault(target, KeyStats())

        if ch == target:
            if self.last_key_time is not None:
                delta_ms = max(15.0, min(2000.0, (now - self.last_key_time) * 1000.0))
                self.all_latencies_ms.append(delta_ms)
                stats.latencies_ms.append(delta_ms)
            self.last_key_time = now
            stats.hits += 1
            self.correct_keystrokes += 1

            hand = key_hand(target)
            if hand == "left":
                self.left_hits += 1
            elif hand == "right":
                self.right_hits += 1

            self.last_error_key = None
            self.error_flash_until = 0.0
            self.history_errors.append(self._current_pos_had_error)
            self._current_pos_had_error = False
            self.pos += 1
            self._maybe_replenish()

            if self.run_mode == "drill" and self.pos >= len(self.text):
                self.elapsed = max(0.1, now - self.start_time)
                self.finished = True
            return True, True

        self.error_keystrokes += 1
        stats.misses += 1
        self._current_pos_had_error = True
        self.last_error_key = ch.lower()
        self.error_flash_until = now + ERROR_FLASH_DURATION_S
        return True, False

    def tick(self, now: float) -> bool:
        """Advance clock, warmup phase transitions, and error-flash expiry."""
        changed = False
        if self.error_flash_until > 0.0 and now >= self.error_flash_until:
            self.error_flash_until = 0.0
            self.last_error_key = None
            changed = True

        if not self.started or self.finished:
            return changed

        prev_elapsed_sec = int(self.elapsed)
        self.elapsed = max(0.0, now - self.start_time)

        if self.stage.is_warmup:
            new_phase, _ = warmup_phase_for_elapsed(self.elapsed)
            if new_phase != self.warmup_phase:
                self.warmup_phase = new_phase
                # Splice new phase text right after the current/next word boundary.
                cut = self.text.find(" ", self.pos)
                if cut == -1 or cut - self.pos > 12:
                    cut = min(len(self.text), self.pos + 8)
                prefix = self.text[:cut].rstrip()
                tail = generate_stage_text("00", 100, self._rng, warmup_phase=new_phase)
                self.text = f"{prefix} {tail}" if prefix else tail
                changed = True

        if self.run_mode == "endless":
            if int(self.elapsed) != prev_elapsed_sec:
                changed = True
            return changed

        if self.run_mode != "timed":
            return changed

        prev_sec = max(0, int(self.remaining + 0.999999))
        self.remaining = max(0.0, TIMED_DURATION_S - self.elapsed)
        new_sec = max(0, int(self.remaining + 0.999999))
        if new_sec != prev_sec:
            changed = True

        if self.remaining <= 0.0:
            self.elapsed = TIMED_DURATION_S
            self.remaining = 0.0
            self.finished = True
            changed = True

        return changed

    def live_metrics(self) -> Tuple[float, int, float, float, float, float]:
        """Return (accuracy_pct, wpm, avg_latency_ms, cadence_jitter_ms, left_pct, right_pct)."""
        acc = (
            (self.correct_keystrokes / self.total_keystrokes * 100.0)
            if self.total_keystrokes > 0
            else 100.0
        )
        if self.started and self.correct_keystrokes > 0:
            mins = max(self.elapsed, 0.25) / 60.0
            wpm = max(0, round(self.correct_keystrokes / 5.0 / mins))
        else:
            wpm = 0

        if self.all_latencies_ms:
            avg_lat = sum(self.all_latencies_ms) / len(self.all_latencies_ms)
            jitter = (
                statistics.pstdev(self.all_latencies_ms)
                if len(self.all_latencies_ms) >= 2
                else 0.0
            )
        else:
            avg_lat = 0.0
            jitter = 0.0

        lr_total = self.left_hits + self.right_hits
        if lr_total > 0:
            left_pct = self.left_hits / lr_total * 100.0
            right_pct = 100.0 - left_pct
        else:
            left_pct = 50.0
            right_pct = 50.0

        return round(acc, 1), wpm, round(avg_lat, 1), round(jitter, 1), round(left_pct, 1), round(right_pct, 1)

    def compute_heatmap(self) -> Dict[str, str]:
        """Classify each practiced key as 'good', 'slow', or 'bad'."""
        median_ms = statistics.median(self.all_latencies_ms) if self.all_latencies_ms else 200.0
        slow_threshold = max(220.0, median_ms * 1.25)
        heatmap: Dict[str, str] = {}
        for ch, st in self.key_stats.items():
            if ch == " " or st.attempts == 0:
                continue
            if st.error_rate > 0.15 or (st.misses >= 2 and st.error_rate > 0.10):
                heatmap[ch] = "bad"
            elif st.latencies_ms and st.avg_latency_ms > slow_threshold:
                heatmap[ch] = "slow"
            else:
                heatmap[ch] = "good"
        return heatmap

    def final_result(self) -> DojoResult:
        """Build an immutable `DojoResult` snapshot for the current session."""
        acc, wpm, avg_lat, jitter, left_pct, right_pct = self.live_metrics()
        stars = compute_stars(acc, wpm, self.correct_keystrokes)
        per_key: Dict[str, Tuple[int, int, float]] = {
            ch: (st.hits, st.misses, round(st.avg_latency_ms, 1))
            for ch, st in self.key_stats.items()
            if ch != " " and st.attempts > 0
        }
        return DojoResult(
            stage_id=self.stage.id,
            stage_title=self.stage.title,
            accuracy=acc,
            wpm=wpm,
            avg_latency_ms=avg_lat,
            cadence_jitter_ms=jitter,
            left_pct=left_pct,
            right_pct=right_pct,
            stars=stars,
            correct_keystrokes=self.correct_keystrokes,
            error_keystrokes=self.error_keystrokes,
            elapsed=round(self.elapsed, 2),
            heatmap=self.compute_heatmap(),
            per_key=per_key,
        )
