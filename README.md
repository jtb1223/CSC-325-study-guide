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
| 5 | Collect past quizzes and label each one with its chapter         | ✅ Done        |
| 6 | Write a final full review across Modules 8–13                    | ✅ Done        |
| 7 | Turn the final review into narrator scripts for listening        | ✅ Done        |

## What's in the repo

- [`final-review/CSC 325 Final Review.md`](final-review/CSC%20325%20Final%20Review.md): **the final review**. Every quiz
  question with only its correct answer, plus the slide facts behind it. Chapters 8 and 12 come first, in the most detail.
- [`narrator script/`](narrator%20script/): the final review rewritten as plain-text scripts for a text-to-speech
  narrator, one file per chapter (see "Narrator scripts" below)
- [`completed/`](completed/): the cleaned-up lecture notes, one Markdown file per lecture
- [`study-guides/`](study-guides/): one detailed study guide per module (8–13), covering both lectures, with a glossary,
  numbers to memorize, and self-check questions
- [`scripts/`](scripts/): the checking scripts (see the two sections below)
  - `find_missing_text.py`, `find_stripped_underscores.py`, `find_garbled_words.py`: compare a lecture PDF
    with its Markdown conversion
  - `check_guide_coverage.py`: checks that a study guide didn't drop anything from its lecture notes
- [`unknown chapter quizzes.txt`](unknown%20chapter%20quizzes.txt): completed past quizzes, one per chapter,
  each labeled with its chapter at the top (see "Past quizzes" below)
- [`images for chapter 13 review/`](images%20for%20chapter%2013%20review/): the pictures that go with the Chapter 13 quiz
- [`conversion_loss_report.txt`](conversion_loss_report.txt): everything the conversion lost
  or garbled, file by file, and how each item was checked. All of it is now fixed.

## Narrator scripts

The [`narrator script/`](narrator%20script/) folder holds the final review rewritten to be listened to. There is one
plain-text file per chapter. Each file is under 50,000 characters, so no chapter had to be split into parts.

| File | Characters |
| ---- | ---------- |
| [`Chapter 08 - CI-CD, DevSecOps, and Branch Protection.txt`](narrator%20script/Chapter%2008%20-%20CI-CD%2C%20DevSecOps%2C%20and%20Branch%20Protection.txt) | 37,607 |
| [`Chapter 09 - Building AI-Powered Features.txt`](narrator%20script/Chapter%2009%20-%20Building%20AI-Powered%20Features.txt) | 12,989 |
| [`Chapter 10 - Testing AI-Powered Systems.txt`](narrator%20script/Chapter%2010%20-%20Testing%20AI-Powered%20Systems.txt) | 11,877 |
| [`Chapter 11 - Software Security and AI-Specific Risks.txt`](narrator%20script/Chapter%2011%20-%20Software%20Security%20and%20AI-Specific%20Risks.txt) | 11,126 |
| [`Chapter 12 - Cost Estimation and Professional Practice.txt`](narrator%20script/Chapter%2012%20-%20Cost%20Estimation%20and%20Professional%20Practice.txt) | 43,792 |
| [`Chapter 13 - Maintenance, Technical Debt, and Refactoring.txt`](narrator%20script/Chapter%2013%20-%20Maintenance%2C%20Technical%20Debt%2C%20and%20Refactoring.txt) | 21,803 |

**How to use them:**

1. Open [NaturalReader Online](https://www.naturalreaders.com/online/).
2. Open one of the chapter files, select all the text, and copy it.
3. Paste the text into the narrator and press play. The file is the script it reads from.

**What changed for listening.** The content comes from the final review and the lecture notes. Neither of those files
was edited. To make the scripts read well aloud, they were rewritten:

- Tables, Markdown, and code formatting are removed.
- Symbols are spelled out. For example, × becomes "times", ≥ becomes "at least", and √ becomes "the square root of".
- Every image, chart, and table is described in words. This covers the Chapter 13 code listings, bar charts, and the
  scatter plot, and the Chapter 12 function-point, three-point, and risk-register tables.
- Each calculation is read step by step.
- Code is described by what it does, line by line, instead of being read character by character.
- Each question is read in full, then "The answer:", then the slide facts.
- "Select all" questions list each correct statement in turn.
- The corrections marked ⚠ in the final review are announced aloud: Chapter 11 Question 20, Chapter 12 Question 2,
  and Chapter 13 Questions 4 and 5.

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

## Past quizzes

[`unknown chapter quizzes.txt`](unknown%20chapter%20quizzes.txt) holds one completed quiz per chapter,
with each question's options and a worked answer. The quizzes came without chapter names, so each one
was matched to a chapter by its content and labeled with a `CHAPTER` line at the top. Nothing else
in the quiz text was changed. They will be used to decide what the final review focuses on.

| Starts at line | Chapter | Questions | Images |
| -------------- | ------- | --------- | ------ |
| 1    | 10: Testing AI-Powered Systems                         | 20 | None needed |
| 300  | 12: Cost Estimation and Professional Practice          | 20 | 10 needed, none saved |
| 853  | 13: Maintenance, Technical Debt, and Refactoring       | 20 | 12 needed, all in `images for chapter 13 review/` |
| 1249 | 8: CI/CD, DevSecOps, and Branch Protection             | 19 | 8 needed, none saved |
| 1797 | 9: Building AI-Powered Features                        | 19 | None needed |
| 2316 | 11: Software Security and AI-Specific Risks            | 20 | None needed |

Cleanup done: a Chapter 10 quiz that had been pasted twice more was removed, and so was a repeated
copy of Chapter 9's Question 19.

### Missing or unreliable information

- **Chapter 8 quiz: will be ignored.** Question 1 is missing, and 8 questions (6, 8, 10, 12, 16, 17,
  19, 20) depend on images that weren't saved.
- **Chapter 9 quiz: Question 8 is missing.** This can be ignored; the other 19 questions are complete.
- **Chapter 12 quiz: the images weren't saved.** Questions 3, 4, 7, 8, 9, 10, 11, 16, 17 and 20 refer
  to an image. The worked answers describe most of what the images showed, so the questions are
  still usable.
- **Some saved answers disagree with the lectures or hedge.** The answers were written without access to
  the lectures. Where they conflict, the lecture notes in `completed/` are the source of truth:
  - Ch 12 Q1 (leave-one-out): the first attempt gave no answer. The later answer (options 2, 4, 5) is
    correct per Lecture 2.
  - Ch 12 Q2: the answer is right, but the lecture cites Code of Ethics clauses 3.09 and 1.06, not
    "Principles 2 and 3."
  - Ch 12 Q5: the fifth option, about independent inputs, is confirmed by the lecture.
  - Ch 12 Q18: the "authors call it unreliable" detail is confirmed by the lecture.
  - Ch 13 Q4: statement 3 is also correct, so the answer is 1, 2 and 3. The lecture says the one line
    not covered was the default clock call.
  - Ch 11 Q20: the saved answer ("the developers") is wrong. The lecture's "Who controls it" table says the reviews in
    your own store are controlled by **your customers**.
  - Ch 13 Q5 appears twice. The first copy says it can't see the code; the second gives the right
    answer, Line 9.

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

