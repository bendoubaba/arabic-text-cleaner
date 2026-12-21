"""Run with: python examples/basic_usage.py"""

from arabic_text_cleaner import CleanerConfig, clean

text = "الطّالِبُ أَحْمَد  étudie à الجـــامعة، n'est-ce pas ؟"

print(clean(text))
print(clean(text, CleanerConfig(alef="none", punctuation="latin")))
