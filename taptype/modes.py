"""Extensible 2-level typing mode and sub-mode registry for taptype."""

from __future__ import annotations

from dataclasses import dataclass

from .code_words import CODE_FULL_WORDS_BY_LANG, CODE_LANGUAGES, CODE_WORDS
from .words import WORDS_200, WORDS_5K


@dataclass(frozen=True)
class SubMode:
    """Selectable vocabulary pool within a main typing mode."""

    id: str
    label: str
    short_label: str
    description: str
    words: tuple[str, ...]


@dataclass(frozen=True)
class TypingMode:
    """Top-level typing mode containing one or more selectable sub-modes."""

    id: str
    label: str
    short_label: str
    description: str
    submodes: tuple[SubMode, ...]
    default_submode_id: str

    @property
    def default_submode(self) -> SubMode:
        """Return the default sub-mode configured for this main mode."""
        for sub in self.submodes:
            if sub.id == self.default_submode_id:
                return sub
        return self.submodes[0]

    @property
    def words(self) -> tuple[str, ...]:
        """Return the default sub-mode's word pool."""
        return self.default_submode.words


_CODE_LANG_META: dict[str, tuple[str, str]] = {
    "python": ("python", "py"),
    "javascript": ("javascript", "js"),
    "typescript": ("typescript", "ts"),
    "cpp": ("c++", "c++"),
    "c": ("c", "c"),
    "csharp": ("c#", "c#"),
    "java": ("java", "java"),
    "swift": ("swift", "swift"),
    "kotlin": ("kotlin", "kt"),
    "react_native": ("react native", "rn"),
    "html": ("html", "html"),
    "css": ("css", "css"),
    "go": ("go", "go"),
    "rust": ("rust", "rs"),
    "sql": ("sql", "sql"),
}

_CODE_SUBMODES: tuple[SubMode, ...] = (
    SubMode(
        id="all",
        label="all",
        short_label="all",
        description="Core everyday tokens across all 15 programming languages",
        words=CODE_WORDS,
    ),
    *(
        SubMode(
            id=lang,
            label=_CODE_LANG_META[lang][0],
            short_label=_CODE_LANG_META[lang][1],
            description=f"Core and extended {_CODE_LANG_META[lang][0]} programming vocabulary",
            words=CODE_FULL_WORDS_BY_LANG[lang],
        )
        for lang in CODE_LANGUAGES
    ),
)

DEFAULT_MODE_ID: str = "english"

MODES: tuple[TypingMode, ...] = (
    TypingMode(
        id="english",
        label="english",
        short_label="eng",
        description="English word pools",
        submodes=(
            SubMode(
                id="standard",
                label="standard",
                short_label="std",
                description="Classic 200 high-frequency English words (Monkeytype standard)",
                words=WORDS_200,
            ),
            SubMode(
                id="5k",
                label="5k",
                short_label="5k",
                description="Expanded 5,000+ lowercase English vocabulary",
                words=WORDS_5K,
            ),
        ),
        default_submode_id="standard",
    ),
    TypingMode(
        id="code",
        label="code",
        short_label="code",
        description="Programming keywords, types, hooks, and commands",
        submodes=_CODE_SUBMODES,
        default_submode_id="all",
    ),
)

_MODES_BY_ID: dict[str, TypingMode] = {mode.id: mode for mode in MODES}
_LEGACY_MODE_ALIASES: dict[str, tuple[str, str]] = {
    "normal": ("english", "standard"),
    "english5k": ("english", "5k"),
}
_SUBMODE_ALIASES: dict[str, dict[str, str]] = {
    "code": {
        "c++": "cpp",
        "c#": "csharp",
        "react-native": "react_native",
        "react native": "react_native",
    },
}


def mode_ids() -> tuple[str, ...]:
    """Return all registered main typing mode IDs in display/cycle order."""
    return tuple(mode.id for mode in MODES)


def get_mode(mode_id: str) -> TypingMode:
    """Look up a registered main typing mode by ``mode_id``.

    Raises ``ValueError`` if ``mode_id`` is not registered.
    """
    key = mode_id.strip().lower()
    if key not in _MODES_BY_ID:
        available = ", ".join(mode_ids())
        raise ValueError(f"Unknown typing mode {mode_id!r}. Available modes: {available}")
    return _MODES_BY_ID[key]


def next_mode(mode_id: str) -> TypingMode:
    """Return the next main typing mode after ``mode_id``, wrapping around."""
    current = get_mode(mode_id)
    idx = MODES.index(current)
    return MODES[(idx + 1) % len(MODES)]


def submode_ids(mode_id: str) -> tuple[str, ...]:
    """Return all registered sub-mode IDs for ``mode_id`` in cycle order."""
    mode = get_mode(mode_id)
    return tuple(sub.id for sub in mode.submodes)


def get_submode(mode_id: str, submode_id: str | None = None) -> SubMode:
    """Look up a sub-mode within ``mode_id`` (defaults to the mode's default sub-mode).

    Raises ``ValueError`` if ``mode_id`` or ``submode_id`` is invalid.
    """
    mode = get_mode(mode_id)
    if submode_id is None:
        return mode.default_submode

    key = submode_id.strip().lower()
    aliases = _SUBMODE_ALIASES.get(mode.id, {})
    key = aliases.get(key, key)
    for sub in mode.submodes:
        if sub.id == key:
            return sub
    available = ", ".join(sub.id for sub in mode.submodes)
    raise ValueError(
        f"Unknown sub-mode {submode_id!r} for mode {mode.id!r}. "
        f"Available sub-modes: {available}"
    )


def step_submode(mode_id: str, submode_id: str, delta: int = 1) -> SubMode:
    """Step forward or backward among sub-modes of ``mode_id``, wrapping around."""
    mode = get_mode(mode_id)
    current = get_submode(mode.id, submode_id)
    idx = mode.submodes.index(current)
    return mode.submodes[(idx + delta) % len(mode.submodes)]


def parse_mode_spec(
    mode_arg: str, submode_arg: str | None = None
) -> tuple[TypingMode, SubMode]:
    """Parse CLI/user mode specs such as ``english``, ``code:python``, or legacy aliases.

    Supports ``--mode code --submode python``, ``code:python``, ``english:5k``,
    and legacy aliases ``normal`` -> ``english:standard`` and ``english5k`` -> ``english:5k``.
    Raises ``ValueError`` on invalid or conflicting specifications.
    """
    raw_mode = mode_arg.strip().lower()
    inline_submode: str | None = None
    if ":" in raw_mode:
        mode_part, sub_part = raw_mode.split(":", 1)
        if not mode_part or not sub_part:
            raise ValueError(f"Invalid mode specification {mode_arg!r}")
        raw_mode = mode_part.strip()
        inline_submode = sub_part.strip()

    if raw_mode in _LEGACY_MODE_ALIASES:
        canonical_mode, alias_submode = _LEGACY_MODE_ALIASES[raw_mode]
        mode = get_mode(canonical_mode)
        if inline_submode is not None:
            raise ValueError(
                f"Legacy mode alias {raw_mode!r} cannot be combined with ':{inline_submode}'"
            )
        target_submode = submode_arg if submode_arg is not None else alias_submode
        return mode, get_submode(mode.id, target_submode)

    mode = get_mode(raw_mode)
    if inline_submode is not None and submode_arg is not None:
        sub_from_inline = get_submode(mode.id, inline_submode)
        sub_from_arg = get_submode(mode.id, submode_arg)
        if sub_from_inline.id != sub_from_arg.id:
            raise ValueError(
                f"Conflicting sub-modes {inline_submode!r} and {submode_arg!r} "
                f"for mode {mode.id!r}"
            )
        return mode, sub_from_arg

    chosen_sub = inline_submode if inline_submode is not None else submode_arg
    return mode, get_submode(mode.id, chosen_sub)
