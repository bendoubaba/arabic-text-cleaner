"""Normalization steps and the pipeline that combines them."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Optional

# Harakat, tanwin, shadda, sukun, dagger alef, Quranic annotation marks and the
# extended marks. Hamza/madda above and below (U+0653-U+0655) are left out:
# they are part of a letter's spelling, not vocalization.
_DIACRITICS = re.compile(
    "[\u0610-\u061a\u064b-\u0652\u0656-\u065f\u0670"
    "\u06d6-\u06dc\u06df-\u06e4\u06e7\u06e8\u06ea-\u06ed"
    "\u08d3-\u08e1\u08e3-\u08ff]"
)
_TATWEEL = "\u0640"
_ALEF_HAMZA = str.maketrans({"\u0623": "\u0627", "\u0625": "\u0627"})
_ALEF_ALL = str.maketrans(
    {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627", "\u0671": "\u0627"}
)
_TO_LATIN = str.maketrans(
    {"\u060c": ",", "\u061b": ";", "\u061f": "?", "\u066a": "%", "\u06d4": "."}
)
_TO_ARABIC = {",": "\u060c", ";": "\u061b", "?": "\u061f"}
_PRESENTATION = re.compile("[\ufb50-\ufdff\ufe70-\ufefc]+")
_HORIZONTAL_SPACE = re.compile(r"[^\S\n]+")

ALEF_MODES = ("none", "hamza", "all")
PUNCTUATION_MODES = ("keep", "latin", "arabic")
UNICODE_FORMS = ("NFC", "NFD", "NFKC", "NFKD")


def remove_diacritics(text: str) -> str:
    """Remove Arabic vocalization marks. Latin accents are never touched."""
    return _DIACRITICS.sub("", text)


def remove_tatweel(text: str) -> str:
    """Remove the elongation character (kashida)."""
    return text.replace(_TATWEEL, "")


def normalize_alef(text: str, mode: str = "all") -> str:
    """Unify Alef variants.

    ``hamza`` maps only the hamza forms to bare Alef; ``all`` also maps Alef
    madda and Alef wasla; ``none`` returns the text unchanged.
    """
    _check("alef", mode, ALEF_MODES)
    if mode == "none":
        return text
    return text.translate(_ALEF_HAMZA if mode == "hamza" else _ALEF_ALL)


def normalize_presentation_forms(text: str) -> str:
    """Replace legacy positional glyphs and ligatures with standard letters.

    Such characters are common in text extracted from PDF files.
    """
    return _PRESENTATION.sub(lambda m: unicodedata.normalize("NFKC", m.group()), text)


def _is_arabic_letter(char: str) -> bool:
    return char.isalpha() and unicodedata.name(char, "").startswith("ARABIC")


def normalize_punctuation(text: str, mode: str = "latin") -> str:
    """Convert punctuation between Arabic and Latin forms.

    ``latin`` converts every Arabic mark. ``arabic`` converts a comma,
    semicolon or question mark only when the closest letter or digit before it
    is an Arabic letter, so ``3,14`` and French sentences stay as they are.
    """
    _check("punctuation", mode, PUNCTUATION_MODES)
    if mode == "keep":
        return text
    if mode == "latin":
        return text.translate(_TO_LATIN)
    out = []
    after_arabic = False
    for char in text:
        if char.isalnum():
            after_arabic = _is_arabic_letter(char)
        out.append(_TO_ARABIC.get(char, char) if after_arabic else char)
    return "".join(out)


def normalize_whitespace(text: str, keep_newlines: bool = True) -> str:
    """Collapse runs of whitespace and trim each line.

    With ``keep_newlines`` line breaks survive and runs of blank lines become
    one blank line; otherwise the result is a single line.
    """
    if not keep_newlines:
        return " ".join(text.split())
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_HORIZONTAL_SPACE.sub(" ", line).strip() for line in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n")


@dataclass(frozen=True)
class CleanerConfig:
    """Options for :func:`clean`. Invalid values raise ``ValueError``."""

    unicode_form: Optional[str] = "NFC"
    presentation_forms: bool = True
    diacritics: bool = True
    tatweel: bool = True
    alef: str = "all"
    punctuation: str = "keep"
    whitespace: bool = True
    keep_newlines: bool = True

    def __post_init__(self) -> None:
        if self.unicode_form is not None:
            _check("unicode_form", self.unicode_form, UNICODE_FORMS)
        _check("alef", self.alef, ALEF_MODES)
        _check("punctuation", self.punctuation, PUNCTUATION_MODES)


def clean(text: str, config: Optional[CleanerConfig] = None) -> str:
    """Apply the configured steps to ``text`` and return the result."""
    if not isinstance(text, str):
        raise TypeError(f"text must be str, not {type(text).__name__}")
    config = config or CleanerConfig()
    if config.presentation_forms:
        text = normalize_presentation_forms(text)
    # Compose first so that Alef + combining hamza is seen as one letter.
    text = unicodedata.normalize("NFC", text) if config.unicode_form else text
    if config.diacritics:
        text = remove_diacritics(text)
    if config.tatweel:
        text = remove_tatweel(text)
    if config.unicode_form:
        # Removing marks can leave a letter next to a combining hamza.
        text = unicodedata.normalize("NFC", text)
    text = normalize_alef(text, config.alef)
    text = normalize_punctuation(text, config.punctuation)
    if config.unicode_form:
        text = unicodedata.normalize(config.unicode_form, text)
    if config.whitespace:
        text = normalize_whitespace(text, config.keep_newlines)
    return text


def _check(name: str, value: str, allowed: tuple) -> None:
    if value not in allowed:
        raise ValueError(f"{name} must be one of {', '.join(allowed)}; got {value!r}")
