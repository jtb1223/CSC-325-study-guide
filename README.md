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
| 4 | Write a study guide for each module                              | ⏳ Next        |
| 5 | Write a final full review across Modules 8–13                    | ⬜ Not started |

## What's in the repo

- [`completed/`](completed/): the cleaned-up lecture notes, one Markdown file per lecture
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
- Garbled diagram text and broken tables were rebuilt, including the M11 L2 pattern-vs-risk table
  and the M12 L1 charts. A few chart labels that were clipped even in the PDF were reconstructed,
  and those are marked as reconstructed in the notes.
