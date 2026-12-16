"""Check that a study guide didn't drop anything from its lecture notes.

Usage:
    python scripts/check_guide_coverage.py GUIDE.md LECTURE_NOTES.md [MORE_NOTES.md ...]

For each lecture-notes file, it prints:
  * numbers missing: every number in the notes (e.g. 2,173 or 0.44 or 3.09)
    that does not appear anywhere in the guide
  * words missing: every distinctive word (4+ letters, not a common filler
    word) in the notes that does not appear anywhere in the guide

An empty or near-empty list means the guide covers the notes. Anything left
over must be checked by hand. In practice the leftovers were chart axis
labels (e.g. 0.10, 2,400) and filler ("thank", "york"); anything else was
added to the guide.
"""

import collections
import re
import sys

# Common words that carry no content; ignored when looking for missing words.
STOP_WORDS = set(
    """the a an and or of to in is it for on with that this as are be by not
    your you can from at was what which their they we our has have more one
    two three when if each only than then its but how all any does do no so
    out up who use same were will would should could may most into also every
    about after before other just like make new over such them these those
    time very way while why""".split()
)


def normalize(text):
    """Undo Markdown escapes so `\\_` in the notes matches `_` in the guide."""
    return text.replace("\\_", "_").replace("\\$", "$").replace("\\*", "*")


def read(path):
    with open(path, encoding="utf-8") as f:
        return normalize(f.read())


def check(guide_text, notes_text):
    guide_lower = guide_text.lower()
    guide_tokens = set(re.findall(r"[a-z0-9]+", guide_lower))

    # Numbers: "2,173", "0.44", "7" ... A number counts as present if it
    # appears as written or with its thousands commas removed.
    numbers = sorted(set(re.findall(r"\d[\d,.]*\d|\d", notes_text)))
    missing_numbers = [
        n for n in numbers
        if n not in guide_text and n.replace(",", "") not in guide_text
    ]

    # Words: 4+ characters. A compound like "exceeds_limit" or "cross-check"
    # also counts as present if every part appears in the guide.
    words = collections.Counter(
        re.findall(r"[a-z][a-z0-9_\-]{3,}", notes_text.lower())
    )
    missing_words = sorted(
        w for w in words
        if w not in STOP_WORDS
        and w not in guide_lower
        and not all(p in guide_tokens for p in re.split(r"[_\-]", w) if p)
    )
    return numbers, missing_numbers, missing_words


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    guide = read(sys.argv[1])
    for notes_path in sys.argv[2:]:
        numbers, missing_numbers, missing_words = check(guide, read(notes_path))
        name = notes_path.replace("\\", "/").split("/")[-1]
        print(f"== {name}")
        print(f"  numbers missing ({len(missing_numbers)}/{len(numbers)}):",
              " ".join(missing_numbers))
        print(f"  words missing ({len(missing_words)}):", " ".join(missing_words))


if __name__ == "__main__":
    main()
