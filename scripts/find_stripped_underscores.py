"""Find code identifiers whose underscores were lost in the Markdown conversion.

Usage:
    pdftotext -enc UTF-8 LECTURE.pdf LECTURE.txt
    python scripts/find_stripped_underscores.py LECTURE.txt LECTURE.md

The converter read pairs of underscores as Markdown italics, so names like
`exceeds_limit` came out as `exceedslimit`. This script collects every
identifier containing an underscore from the PDF text and reports:

  * stripped: the identifier is missing from the Markdown, but the same name
    with its underscores removed is there (the italics bug)
  * missing entirely: the identifier doesn't appear in any form

Escaped underscores (`\\_`) in the Markdown count as underscores.
"""

import re
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")

    pdf_text = open(sys.argv[1], encoding="utf-8").read()
    md_text = open(sys.argv[2], encoding="utf-8").read().replace("\\_", "_")

    identifiers = sorted(set(re.findall(r"\b[A-Za-z0-9]*_[A-Za-z0-9_]+\b", pdf_text)))
    missing = [name for name in identifiers if name not in md_text]
    stripped = [name for name in missing if name.replace("_", "") in md_text]
    gone = [name for name in missing if name not in stripped]

    print(f"identifiers with _: {len(identifiers)}, missing: {len(missing)}, "
          f"of which underscore-stripped: {len(stripped)}")
    print("  stripped:", ", ".join(stripped))
    print("  missing entirely:", ", ".join(gone))


if __name__ == "__main__":
    main()
