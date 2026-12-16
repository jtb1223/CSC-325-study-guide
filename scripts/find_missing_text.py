"""Find passages in a lecture PDF that are missing from its Markdown conversion.

Usage:
    pdftotext -enc UTF-8 LECTURE.pdf LECTURE.txt
    python scripts/find_missing_text.py LECTURE.txt LECTURE.md

How it works: both files are split into lowercase words. Every run of 4
consecutive words in the PDF text that also appears somewhere in the
Markdown is marked "covered". Whatever stays uncovered is a passage the
conversion may have lost, scrambled, or garbled, and is printed with the
original PDF wording so you can find it.

Slide footers ("CSC 325 ...", "Slide 12") and bare page numbers are ignored.
Short uncovered runs whose words all exist in the Markdown in roughly the
same order are skipped, because they are usually just text that moved
(e.g. a table cell read in a different order), not lost text.
"""

import re
import sys
import unicodedata

N = 4                   # length of the word runs that must match
MIN_WORDS = 4           # ignore uncovered runs shorter than this
BIGRAM_THRESHOLD = 0.6  # below this share of matching word pairs, report it
ALWAYS_REPORT = 12      # always report uncovered runs this long or longer


def words(text):
    text = unicodedata.normalize("NFKC", text).lower()
    return re.findall(r"[a-z0-9]+", text)


def is_footer(line):
    s = line.strip()
    return bool(
        re.match(r"^CSC 325", s)
        or re.match(r"^(Slide|Page)\s*\d+", s, re.I)
        or re.fullmatch(r"\d{1,3}", s)
    )


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    pdf_path, md_path = sys.argv[1], sys.argv[2]

    md_words = words(open(md_path, encoding="utf-8").read())
    md_vocab = set(md_words)
    md_runs = {tuple(md_words[i:i + N]) for i in range(len(md_words) - N + 1)}
    md_pairs = {tuple(md_words[i:i + 2]) for i in range(len(md_words) - 1)}

    pdf_text = open(pdf_path, encoding="utf-8", errors="replace").read()
    lines = [l for l in pdf_text.split("\n") if not is_footer(l)]

    # (word, line number) for every word in the PDF text
    pdf_words = [(w, ln) for ln, line in enumerate(lines) for w in words(line)]

    covered = [False] * len(pdf_words)
    for i in range(len(pdf_words) - N + 1):
        if tuple(w for w, _ in pdf_words[i:i + N]) in md_runs:
            for j in range(i, i + N):
                covered[j] = True

    i = 0
    while i < len(pdf_words):
        if covered[i]:
            i += 1
            continue
        j = i
        while j < len(pdf_words) and not covered[j]:
            j += 1

        run = [w for w, _ in pdf_words[i:j]]
        real_words = [w for w in run if not w.isdigit()]
        if len(real_words) >= MIN_WORDS:
            absent = sorted({w for w in real_words if w not in md_vocab})
            pairs = [tuple(run[k:k + 2]) for k in range(len(run) - 1)]
            pair_share = sum(p in md_pairs for p in pairs) / max(1, len(pairs))
            if absent or pair_share < BIGRAM_THRESHOLD or len(real_words) >= ALWAYS_REPORT:
                first, last = pdf_words[i][1], pdf_words[j - 1][1]
                original = " ".join(l.strip() for l in lines[first:last + 1])
                print(f"--- ({len(real_words)} words; words absent from MD: "
                      f"{', '.join(absent) or 'none'})")
                print("    " + original[:600])
        i = j


if __name__ == "__main__":
    main()
