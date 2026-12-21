import subprocess
import sys
import unicodedata

import pytest

from arabic_text_cleaner import (
    CleanerConfig,
    clean,
    normalize_alef,
    normalize_punctuation,
    normalize_whitespace,
    remove_diacritics,
    remove_tatweel,
)


def test_diacritics():
    assert remove_diacritics("مُحَمَّدٌ") == "محمد"
    assert remove_diacritics("هٰذا") == "هذا"


def test_tatweel():
    assert remove_tatweel("مـــرحبا") == "مرحبا"


@pytest.mark.parametrize(
    "mode, expected",
    [("none", "أإآٱا"), ("hamza", "ااآٱا"), ("all", "ااااا")],
)
def test_alef_modes(mode, expected):
    assert normalize_alef("أإآٱا", mode) == expected


def test_combining_hamza_is_kept_or_unified_not_dropped():
    decomposed = unicodedata.normalize("NFD", "أحمد مؤمن")
    assert clean(decomposed, CleanerConfig(alef="none")) == "أحمد مؤمن"
    assert clean(decomposed) == "احمد مؤمن"


def test_hamza_after_vowel_mark():
    assert clean("ا\u064e\u0654") == "ا"
    assert clean("ا\u064e\u0654", CleanerConfig(alef="none")) == "أ"


def test_french_accents_survive_in_every_form():
    text = "Élève à l'école, ça coûte 3,14 €"
    assert clean(text) == text
    assert clean(unicodedata.normalize("NFD", text)) == text


def test_mixed_text():
    assert clean("الطّالِبُ étudie à جامعة  غليزان") == "الطالب étudie à جامعة غليزان"


def test_presentation_forms_only_affect_arabic():
    assert clean("ﻻ ﻣﺮﺣﺒﺎ x² ﬁn") == "لا مرحبا x² ﬁn"


def test_nfkc_is_opt_in():
    assert clean("x²", CleanerConfig(unicode_form="NFKC")) == "x2"


def test_punctuation_to_latin():
    assert normalize_punctuation("نعم، لا؛ لماذا؟ ٥٠٪") == "نعم, لا; لماذا? ٥٠%"


def test_punctuation_to_arabic_is_context_aware():
    text = "نعم, لماذا? Oui, 3,14 ça va?"
    assert normalize_punctuation(text, "arabic") == "نعم، لماذا؟ Oui, 3,14 ça va?"


def test_whitespace():
    assert normalize_whitespace(" a\u00a0\t b \r\n\r\n\r\n\r\nc ") == "a b\n\nc"
    assert normalize_whitespace(" a \n b ", keep_newlines=False) == "a b"


@pytest.mark.parametrize("text", ["", "   ", "\n\n"])
def test_blank_input(text):
    assert clean(text) == ""


def test_idempotent():
    once = clean("إِنَّ  الـلُّغَةَ، ﻻ à")
    assert clean(once) == once


@pytest.mark.parametrize(
    "kwargs", [{"alef": "x"}, {"punctuation": "x"}, {"unicode_form": "x"}]
)
def test_invalid_config(kwargs):
    with pytest.raises(ValueError):
        CleanerConfig(**kwargs)


def test_non_string():
    with pytest.raises(TypeError):
        clean(None)


def run(*args, data=b""):
    return subprocess.run(
        [sys.executable, "-m", "arabic_text_cleaner", *args],
        input=data,
        capture_output=True,
    )


def test_cli_stdin():
    result = run("--alef", "hamza", data="أَهْلًا".encode())
    assert result.returncode == 0
    assert result.stdout.decode() == "اهلا\n"


def test_cli_files(tmp_path):
    source, target = tmp_path / "in.txt", tmp_path / "out.txt"
    source.write_bytes("مـرحبا؟".encode("utf-8-sig"))
    assert run(str(source), "-o", str(target), "--punctuation", "latin").returncode == 0
    assert target.read_bytes().decode() == "مرحبا?\n"


def test_cli_errors(tmp_path):
    assert run(str(tmp_path / "missing.txt")).returncode == 2
    result = run(data=b"\xc7\xe1")
    assert result.returncode == 2 and b"not valid UTF-8" in result.stderr
