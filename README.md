# CSC 325 Study Guide (Modules 8–13)

A study guide for CSC 325 Software Engineering, built from the lecture PDFs for Modules 8–13.
The PDFs are converted to Markdown with [marker](https://github.com/datalab-to/marker). Claude
then checks the conversion against the PDFs, fixes it, and builds the study material.

## Progress

| # | Step                                                             | Status         |
| - | ---------------------------------------------------------------- | -------------- |
| 1 | Gather lecture PDFs and convert them to Markdown                 | ✅ Done        |
| 2 | Check the conversion against the PDFs for lost or broken content | ✅ Done        |
| 3 | Fix everything the check found                                   | ✅ Done        |
| 4 | Write a study guide for each module                              | ✅ Done        |
| 5 | Write a final full review across Modules 8–13                    | ⏳ Next        |

## What's in the repo

- [`completed/`](completed/): the cleaned-up lecture notes, one Markdown file per lecture
- [`study-guides/`](study-guides/): one detailed study guide per module (8–13), covering both lectures, with a glossary,
  numbers to memorize, and self-check questions
- [`scripts/`](scripts/): the checking scripts (see the two sections below)
  - `find_missing_text.py`, `find_stripped_underscores.py`, `find_garbled_words.py`: compare a lecture PDF
    with its Markdown conversion
  - `check_guide_coverage.py`: checks that a study guide didn't drop anything from its lecture notes
- [`conversion_loss_report.txt`](conversion_loss_report.txt): everything the conversion lost
  or garbled, file by file, and how each item was checked. All of it is now fixed.

## Lectures covered

| Module | Lecture | Topic                                                                    |
| ------ | ------- | ------------------------------------------------------------------------ |
| 8      | 1       | Integrate Early, Deliver Safely: CI/CD with GitHub Actions               |
| 8      | 2       | Guarding the Pipeline: DevSecOps, Branch Protection, and AI in CI/CD     |
| 9      | 1       | Building AI-Powered Features: Adding an LLM to Your Application          |
| 9      | 2       | Building AI-Powered Features: RAG, Agents & MCP, Safe Fallbacks          |
| 10     | 1       | Testing AI-Powered Systems: Non-determinism, Quality, and Metrics        |
| 10     | 2       | Testing AI-Powered Systems: Evals, Harness, and Beyond Tests             |
| 11     | 1       | Designing Software That Expects an Attacker                              |
| 11     | 2       | Fixing One Thing, and Proving It: Security Risks Specific to AI Features |
| 12     | 1       | Software Cost Estimation and Contract Bidding                            |
| 12     | 2       | AI-Assisted Estimation and Professional Practice                         |
| 13     | 1–2     | Software Maintenance, Technical Debt, and Refactoring                    |

## Notes on the conversion fixes

- Underscores in code had been read as italics (`exceeds_limit` became `exceedslimit`). They are restored.
- Dropped callouts, quotes, and code annotations were put back from the PDFs.
- Garbled diagram text and broken tables were rebuilt, including the M11 L2 pattern-vs-risk table,
  the M12 L1 charts (including the winner's-curse chart), and the M12 L2 story-points chart.
  A few chart labels that were clipped even in the PDF were reconstructed, and those are marked
  as reconstructed in the notes.

## Checking the conversion against the PDFs

Steps 2 and 3 used three scripts. Each compares a lecture PDF with its Markdown file and
reports a different kind of problem. They need the PDF as plain text first, which
`pdftotext` (from [Poppler](https://poppler.freedesktop.org/)) produces:

```bash
pdftotext -enc UTF-8 "LECTURE.pdf" "LECTURE.txt"
```

Then run each script with the text file first and the Markdown file second:

```bash
python scripts/find_missing_text.py         "LECTURE.txt" "completed/LECTURE.md"
python scripts/find_stripped_underscores.py "LECTURE.txt" "completed/LECTURE.md"
python scripts/find_garbled_words.py        "LECTURE.txt" "completed/LECTURE.md"
```

| Script | What it finds | How |
| ------ | ------------- | --- |
| `find_missing_text.py` | Passages that are in the PDF but missing or scrambled in the Markdown | Marks every run of 4 PDF words that also appears in the Markdown, then prints what's left, quoted from the PDF |
| `find_stripped_underscores.py` | Code names whose underscores were eaten (`exceeds_limit` → `exceedslimit`) | Lists every `name_with_underscores` in the PDF that's missing from the Markdown but present with its underscores removed |
| `find_garbled_words.py` | Junk fragments from diagrams and clipped labels (`Ranng tem s te jo`) | Prints every Markdown line containing a word that never appears in the PDF |

How we used them:

1. Ran all three on each of the 11 lectures.
2. Checked every hit against the PDF by hand. Many hits from `find_missing_text.py` were only
   text that moved, such as a table read in a different order, not lost text.
3. Recorded every real loss in [`conversion_loss_report.txt`](conversion_loss_report.txt).
4. Fixed them in `completed/`, then ran the scripts again. After the fixes, no stripped
   underscores were left, and the only "garbled" words were the deliberately reconstructed labels.

The fixes themselves were one-time edits to the files in `completed/`, so those scripts aren't
included here. The report lists what each fix was.

## Checking the study guides for missing content

The study guides restructure the lecture notes, so we checked each one against its source with
[`scripts/check_guide_coverage.py`](scripts/check_guide_coverage.py). It lists every number and
every distinctive word (4+ letters, not a filler word) that appears in the lecture notes but
nowhere in the guide.

Run it from the repo root with the guide first, then that module's lecture notes:

```bash
python scripts/check_guide_coverage.py \
  "study-guides/Module 12 - Cost Estimation and Professional Practice.md" \
  "completed/Module 12 Lecture 1 - Software Cost Estimation and Contract Bidding.md" \
  "completed/Module 12 Lecture 2 - AI-Assisted Estimation and Professional Practice.md"
```

Example output:

```text
== Module 12 Lecture 1 - Software Cost Estimation and Contract Bidding.md
  numbers missing (15/244): 1,700 1,800 1.13 108 2,100 2,200 ...
  words missing (8): applied bars conversion garbled gold last thank york
```

How we used it:

1. After writing each guide, run the script on it.
2. Look up every item it reports in the lecture notes. If it's real content, add it to the guide
   and run the script again.
3. A guide is done when the only items left are things that don't need to be in a study guide:
   chart axis labels (like `0.10` or `2,400` on a graph scale) and filler words (like "thank you"
   or "New York").

All six guides passed this check. One limit: the script checks that numbers and words appear
somewhere in the guide, not that they're in the right place or still mean the same thing. So
we also reviewed the guides by hand, and re-read some chart values from the original PDFs.

