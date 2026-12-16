"""Find garbled words in a Markdown conversion: words that never appear in the PDF.

Usage:
    pdftotext -enc UTF-8 LECTURE.pdf LECTURE.txt
    python scripts/find_garbled_words.py LECTURE.txt LECTURE.md

When the converter reads text from a diagram or a clipped label, it often
produces fragments such as "Ranng tem s te jo" or "nalyst capability". Those
fragments are not real words in the lecture, so they never occur in the PDF
text. This script prints every Markdown line that contains a word (2+
letters) not found anywhere in the PDF, with the odd words in brackets.

Expect some harmless hits too, such as text that was deliberately added or
reconstructed during the fixes.
"""

import re
import sys


def letters_only_words(text):
    return re.findall(r"[A-Za-z]+", text)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")

    pdf_text = open(sys.argv[1], encoding="utf-8").read()
    md_text = open(sys.argv[2], encoding="utf-8").read()

    pdf_vocab = {w.lower() for w in letters_only_words(pdf_text)}
    for line in md_text.split("\n"):
        odd = [w for w in letters_only_words(line)
               if len(w) > 1 and w.lower() not in pdf_vocab]
        if odd:
            print(f"  [{', '.join(odd)}]  {line.strip()[:200]}")


if __name__ == "__main__":
    main()
