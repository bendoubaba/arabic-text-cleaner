"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from .cleaner import ALEF_MODES, PUNCTUATION_MODES, UNICODE_FORMS, CleanerConfig, clean


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="arabic-text-cleaner",
        description="Normalize Arabic text in a UTF-8 file or from standard input.",
    )
    p.add_argument("input", nargs="?", default="-", help="input file (default: stdin)")
    p.add_argument("-o", "--output", help="output file (default: stdout)")
    p.add_argument("--alef", choices=ALEF_MODES, default="all")
    p.add_argument("--punctuation", choices=PUNCTUATION_MODES, default="keep")
    p.add_argument("--unicode-form", choices=UNICODE_FORMS + ("none",), default="NFC")
    p.add_argument("--keep-diacritics", action="store_true")
    p.add_argument("--keep-tatweel", action="store_true")
    p.add_argument("--keep-presentation-forms", action="store_true")
    p.add_argument("--keep-whitespace", action="store_true")
    p.add_argument("--single-line", action="store_true", help="join all lines")
    p.add_argument("--version", action="version", version=__version__)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = _parser().parse_args(argv)
    config = CleanerConfig(
        unicode_form=None if args.unicode_form == "none" else args.unicode_form,
        presentation_forms=not args.keep_presentation_forms,
        diacritics=not args.keep_diacritics,
        tatweel=not args.keep_tatweel,
        alef=args.alef,
        punctuation=args.punctuation,
        whitespace=not args.keep_whitespace,
        keep_newlines=not args.single_line,
    )
    try:
        if args.input == "-":
            raw = sys.stdin.buffer.read()
        else:
            with open(args.input, "rb") as handle:
                raw = handle.read()
        result = clean(raw.decode("utf-8-sig"), config)
        if not args.keep_whitespace and result:
            result += "\n"
        data = result.encode("utf-8")
        if args.output:
            with open(args.output, "wb") as handle:
                handle.write(data)
        else:
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
    except UnicodeDecodeError as exc:
        print(f"error: input is not valid UTF-8 (byte {exc.start})", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0
