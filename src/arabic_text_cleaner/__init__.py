"""Arabic text normalization that preserves surrounding Latin text."""

from .cleaner import (
    CleanerConfig,
    clean,
    normalize_alef,
    normalize_presentation_forms,
    normalize_punctuation,
    normalize_whitespace,
    remove_diacritics,
    remove_tatweel,
)

__all__ = [
    "CleanerConfig",
    "clean",
    "normalize_alef",
    "normalize_presentation_forms",
    "normalize_punctuation",
    "normalize_whitespace",
    "remove_diacritics",
    "remove_tatweel",
]
__version__ = "0.1.0"
