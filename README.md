# arabic-text-cleaner

Small, dependency-free Python library and command-line tool that normalizes
Arabic text while leaving French and other Latin text in the same string intact.

## Features

- Removes Arabic diacritics (harakat, tanwin, shadda, Quranic marks) and tatweel
- Unifies Alef variants, with three modes
- Converts legacy presentation forms (`ﻻ`, `ﻣﺮﺣﺒﺎ`), common in PDF text, to standard letters
- Unicode normalization (NFC by default; NFD, NFKC and NFKD available)
- Converts punctuation to Latin or Arabic forms
- Normalizes whitespace, keeping or joining lines

## Installation

Requires Python 3.9 or later. From a clone of this repository:

```bash
python -m pip install .
```

## Quick start

```python
from arabic_text_cleaner import CleanerConfig, clean

text = "الطّالِبُ أَحْمَد  étudie à الجـــامعة، n'est-ce pas ؟"

clean(text)
# "الطالب احمد étudie à الجامعة، n'est-ce pas ؟"

clean(text, CleanerConfig(alef="none", punctuation="latin"))
# "الطالب أحمد étudie à الجامعة, n'est-ce pas ?"
```

On the command line:

```bash
echo "أَهْلًا  بِكُم، ça va ?" | arabic-text-cleaner --punctuation latin
# اهلا بكم, ça va ?

arabic-text-cleaner input.txt -o output.txt --alef hamza
```

## Options

| `CleanerConfig` field | Default | Effect |
| --- | --- | --- |
| `unicode_form` | `"NFC"` | Final Unicode form, or `None` |
| `presentation_forms` | `True` | Replace positional glyphs with standard letters |
| `diacritics` | `True` | Remove diacritics |
| `tatweel` | `True` | Remove tatweel |
| `alef` | `"all"` | `all`: أ إ آ ٱ become ا; `hamza`: only أ إ; `none` |
| `punctuation` | `"keep"` | `keep`, `latin` or `arabic` |
| `whitespace` | `True` | Collapse whitespace and trim lines |
| `keep_newlines` | `True` | Keep line breaks |

Each step is also available as a function, such as `remove_diacritics`.
Run `arabic-text-cleaner --help` for the matching command-line flags.

## Testing

```bash
python -m pip install -e ".[test]"
python -m pytest
```

## Known limitations

- Normalization loses information: `alef="all"` merges words that differ only by hamza.
- Alef maqsura (ى), ta marbuta (ة) and digits are left unchanged.
- `punctuation="arabic"` decides from the closest preceding letter or digit, so a
  mark after a French word in an Arabic sentence stays Latin.
- NFKC and NFKD also change Latin text (`x²` becomes `x2`).
- The command line reads and writes UTF-8 only.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
