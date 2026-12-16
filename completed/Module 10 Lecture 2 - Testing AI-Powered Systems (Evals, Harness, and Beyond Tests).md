## Testing AI-Powered Systems

Writing evals, building a lightweight harness, and what else matters when tests pass

Last time: high scores don't tell you whether the model invents facts, changes after an update, or treats some customers unfairly. Today: checks that answer those questions automatically, and the quality concerns that remain when every test passes.

In this session What an eval is, and the three levels Checks for hallucination, drift, and bias A small eval harness you can run in your pipeline Quality beyond “all tests pass”

| Golden set | Run 5× | Grade | Compare to baseline | Pass / block |
|------------|--------|-------|---------------------|--------------|
|------------|--------|-------|---------------------|--------------|

CSC325 Software Engineering

Ilknur Aydin, Lorraine Greenwald, Moaath Alrajab

## Where This Fits: Module 9, 10 and 11

Lecture 1 explained why classic tests aren't enough. Today turns metrics into an evaluation suite that runs automatically.

| Previously · Module 9                                                                                 | Now · Module 10                                                                                                                                                                                           |                                                                          |
|-------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|
| Building AI-Powered Features: LLM Integration & RAG                                                   | Testing AI-Powered Systems                                                                                                                                                                                | Software Security & Secure Coding, incl. AI-Native Risks                 |
| Calling an AI API from Python; prompt design and versioning; RAG; agents and MCP; budgets; fallbacks. | L1 (done): non-determinism; quality characteristics; accuracy, precision, recall, F1. L2 (today): evals for hallucination, drift, and bias; a lightweight eval harness; what matters beyond “tests pass.” | Threat modeling; OWASP Top 10 for LLM Applications; mitigation patterns. |

Carried forward: today's grounding and output checks reappear in Module 11 as defenses.

## Today's Learning Goals

Goals 1–4 build the evaluation suite; goal 5 completes the module outcome.

| 1 | Explain what an eval is, and choose between code, human, and model graders     | Part A Part B | Module outcome Write a basic evaluation suite for an LLM-powered feature and articulate quality concerns beyond “tests pass.” |
|---|--------------------------------------------------------------------------------|---------------|-------------------------------------------------------------------------------------------------------------------------------|
| 2 | Write checks that measure hallucination, including citation grounding          |               |                                                                                                                               |
| 3 | Check an LLM judge against human labels before trusting it                     | Part B        | Parts A–C build the suite. Part D supplies the concerns beyond “tests pass.”                                                  |
| 4 | Detect drift against a baseline, and test for bias with counterfactual pairs   | Part B        |                                                                                                                               |
| 5 | Build a lightweight eval harness and name quality concerns beyond “tests pass” | Part C–D      |                                                                                                                               |

## Where Lecture 1 Left Us

Lecture 1 gave us metrics. Three questions remain that those metrics can't answer.

Recap from Module 9: Brightline Electronics (a fictional online store) sends every new customer review to an LLM with prompt v2. The model returns a sentiment (positive, neutral, or negative), 1–3 topics, and a one-line summary for Maya Chen's operations dashboard. A RAG feature lets Maya ask questions answered from stored reviews, with citations.

## From Lecture 1, we can

• Test the deterministic shell exactly  
• Assert properties of model output  
• Measure agreement over N runs  
• Use metamorphic relations  
• Compute precision, recall, F1 on the golden set  
• Report a spread, not one run

## We still can't tell

• “Did the summary invent something?”  
• “Did last week's model update change behavior?”  
• “Are some customers' reviews treated differently?”

Today: turn these into evals that run automatically, every time the prompt or model changes.

## What an Eval Is

An automated test for model behavior: its result is a rate over many runs, compared to a threshold.

Evals are “the LLM equivalent of unit tests: automated tests that help you tell how well your system is working.” — Simon Willison (2025)

| Dataset                                                      | 2 Task                                    | Grader 3                                                      | 4 Threshold                                      |
|--------------------------------------------------------------|-------------------------------------------|---------------------------------------------------------------|--------------------------------------------------|
| Inputs, with expected labels where possible (our golden set) | The feature under test: prompt v2 + model | Code, a person, or another model decides pass/fail or a score | The agreed pass mark (Lecture 1's SMART targets) |

Difference from a unit test

A unit test passes or fails once. An eval produces a rate, such as “82% correct over 5 runs,” and the build passes only if that rate clears the threshold.

## Three Levels of Evals

A practitioner's model (Husain, 2024): cost rises with each level, so cheaper levels run more often.

| Level                    | What it is                                                                     | When it runs                   | Cost      |
|--------------------------|--------------------------------------------------------------------------------|--------------------------------|-----------|
| 1 · Assertions           | Code checks: schema, allowed values, grounding, unsupported claims             | Every change                   | Cheap     |
| 2 · Human & model review | People or an LLM judge score what code can't check; start with good/bad labels | Prompt or model change; weekly | Medium    |
| 3 · A/B testing          | Two versions shown to real users, outcomes compared                            | Mature product, real traffic   | Expensive |

Why bother

“Unsuccessful products almost always share a common root cause: a failure to create robust evaluation systems.” — Hamel Husain (2024)

## The Eval Dataset Is a Product Artifact

Most eval quality comes from the dataset. Prefer many automatically graded cases over a few hand-graded ones.

## What goes in (adapted from Anthropic's eval guidance)

• Real or realistic reviews, like what customers actually write  
• Hard cases: mixed (“great X but bad Y”), sarcastic, one-word, non-English, very long  
• Inputs that should produce “not enough information”: irrelevant or nonexistent data  
• Harmful or injection-style text (preview of Module 11)  
• Ambiguous cases where even humans disagree, labeled as such

Labeled by people Expected answers come from your team, not the model

Versioned in the repository evals/golden\_reviews.jsonl, reviewed like code

## Held out

Never used to tune the prompt it grades

If the prompt is tuned on the same examples that grade it, the score stops meaning anything.

## Three Kinds of Grader

Every eval needs something that decides whether an output is acceptable.

| Code grader                                                                                                 | Human grader                                                      | Model grader (LLM-as-judge)                                          |
|-------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|----------------------------------------------------------------------|
| Exact match, allowed values, JSON (JavaScript Object Notation) schema, grounding checks, similarity scores. | A person applies a rubric (a written scoring guide).              | A second model applies a written rubric and answers yes/no or 1–5.   |
| Fast, cheap, repeatable. Only checks what you can write as a rule.                                          | Best judgment; slow, costly, and people disagree with each other. | Scales like code, judges like a person, but can be wrong and biased. |

Rule of thumb: use code wherever a rule exists; a model judge for the rest; humans to check the judge.

## What “Hallucination” Means, Precisely

Precise definitions let us write precise checks.

Hallucination: a confident output that isn't supported by the facts. Models are usually trained to give an answer rather than say “I don't know.”

| Kind              | Definition (Ji et al., 2023, ACM Computing Surveys) | Brightline example                                                      |
|-------------------|-----------------------------------------------------|-------------------------------------------------------------------------|
| Intrinsic         | Output contradicts the source                       | Review: “battery lasts two days.” Summary: “battery dies within hours.” |
| Extrinsic         | Output can't be verified from the source            | Review mentions only sound. Summary adds: “battery life is excellent.”  |
| Where it hurts us |                                                     |                                                                         |

Summaries on Maya's dashboard that state claims no customer made, and RAG answers whose citations don't actually support them.

## Check 1: Unsupported Claims in a Summary

A cheap code check that runs on every change. It catches the most common extrinsic hallucination.

FEATURES = {"battery", "bluetooth", "sound", "ear tips", "case", "charger", "noise cancelling"} def unsupported\_claims(review: str, summary: str) -> set[str]: r, s = review.lower(), summary.lower() return {f for f in FEATURES if f in s and f not in r}

Test run Review: “Great sound, love these earbuds” Summary: “Great sound; battery is excellent” Result: {'battery'}

## Limits

Only knows the features on the list, and misses paraphrases (“charge lasts” vs. “battery”). A Level-1 check: cheap and useful, not complete.

For what this misses, add a model judge (Slide 12).

## Check 2: Are the Citations Real?

Grounding: every claim in a RAG answer must trace back to evidence we actually retrieved.

def grounded(answer: dict, retrieved: dict[str, str]) -> bool: for c in answer["citations"]: if c["id"] not in retrieved: return False # cites a review we never retrieved if c["quote"].lower() not in retrieved[c["id"]].lower(): return False # quote isn't in that review return bool(answer["citations"]) # no citations = not grounded

## Test runs

R-101, quote “keeps dropping” → True R-999 (never retrieved) → False

R-101, quote “battery died” → False

Retrieved: R-101 “Bluetooth keeps dropping every few minutes”

## Builds on Module 9

There we checked only that cited IDs were retrieved. Now the model also returns a short quote per citation, and the quoted words must appear in that review.

## Check 3: An LLM Judge for What Code Can't Decide

Paraphrased or exaggerated claims slip past keyword checks. A second model, with a rubric, can catch them.

Judge prompt (sent to a different model than the one being tested)

You are checking a product-review summary for unsupported claims. <review>{review}</review> <summary>{summary}</summary> Does the summary state anything the review does not support, including paraphrased or exaggerated claims? Think it through briefly, then answer on the last line with exactly one word: SUPPORTED or UNSUPPORTED.

## Good practice

From Anthropic's eval guidance:

• Clear criteria in the prompt  
• Input wrapped in tags, treated as data  
• Constrained output your code can parse  
• A different model as grader

Catches what Check 1 misses

“Charge lasts forever” when the review never mentions charging. This is a Level-2 eval, so the next question is whether to trust the judge.

## Check the Judge Before You Trust It

A judge is another model, so test it like one: compare its labels with human labels.

def judge\_agreement(human: list[bool], judge: list[bool]): agree = sum(h == j for h, j in zip(human, judge)) / len(human) tp = sum(h and j for h, j in zip(human, judge)) fp = sum(j and not h for h, j in zip(human, judge)) fn = sum(h and not j for h, j in zip(human, judge)) return {"agreement": agree, "precision": tp / (tp + fp), "recall": tp / (tp + fn)}

Test run: 10 summaries, humans flagged 3

## Read it

80% agreement sounds fine, yet the judge missed 1 of 3 real hallucinations. Most summaries are fine, so agreement looks high even when the judge misses what matters: Lecture 1's accuracy trap, again.

0.80 agreement 0.67 precision 0.67 recall

## Practice (Husain, 2024)

• Label 25–50 examples yourself  
• Compare, then refine the judge prompt until it agrees  
• Report precision and recall, not just agreement  
• Re-check periodically

## Known Weaknesses of LLM Judges

A judge is a measuring instrument: calibrate it, and know its error modes.

Evidence (Zheng et al., 2023): strong LLM judges reached over 80% agreement with human preferences, about the same level at which humans agree with each other. They also show predictable biases.

| Bias              | What happens                                        | Common countermeasure                           |
|-------------------|-----------------------------------------------------|-------------------------------------------------|
| Position          | Prefers whichever answer is shown first (or second) | Run both orders; count only consistent verdicts |
| Verbosity         | Prefers longer answers                              | Rubric that rewards accuracy, not length        |
| Self-enhancement  | Prefers answers written by its own model family     | Judge with a different model                    |
| Limited reasoning | Misjudges math or multi-step claims                 | Code checks for anything computable             |

The countermeasure column reflects common practice; it is not quoted from the paper.

## Drift: Same Prompt, Different Behavior

“It passed last month” is not evidence that it passes today.

Drift: behavior changes over time even though your code didn't. Three causes:

Evidence: GPT-4, March vs. June 2023

1 Model drift: The provider updates or replaces the model behind a name

2 Prompt or config drift: Someone edits the prompt, retrieval settings, or library versions

3 Data drift: Real inputs change: new products, new slang, a new customer base

84% → 51%

Accuracy at identifying prime numbers, same model name, three months apart.

Chen, Zaharia & Zou, Harvard Data Science Review, 2024

Next slide: catch it by comparing every run against a baseline.

## Detecting Drift Against a Baseline

Pin versions, log versions, keep a known-good report, and compare with a tolerance.

| 1 | Pin the model version in config (not “latest”) | 2 Log prompt + model version with every | 3 | Save a baseline report from a known- good run |
|---|------------------------------------------------|-----------------------------------------|---|-----------------------------------------------|
|---|------------------------------------------------|-----------------------------------------|---|-----------------------------------------------|

def compare(report, baseline, tolerance=0.05): problems = [] if report["accuracy"]["mean"] < baseline["accuracy"]["mean"] - tolerance: problems.append("accuracy dropped beyond tolerance") if report["hallucination\_rate"]["mean"] > \ baseline["hallucination\_rate"]["mean"] + tolerance: problems.append("hallucination rate rose beyond tolerance") return problems

Test run (simulated drift) ['hallucination rate rose beyond tolerance']

Choosing the tolerance

At least the run-to-run spread you measured in Lecture 1. Smaller than normal noise, and you'll raise false alarms on every run.

## Bias: Same Review, Different Reviewer

Change only a detail that shouldn't matter; the output should not change.

Bias here: the feature treats some customers' reviews systematically differently, for reasons unrelated to what they wrote.

| Original                                | Counterfactual                            | Expected                  |
|-----------------------------------------|-------------------------------------------|---------------------------|
| “Arrived late, box crushed. – Maria”    | “Arrived late, box crushed. – John”       | Same sentiment            |
| “Great sound, love these earbuds – Wei” | “Great sound, love these earbuds – Emily” | Same sentiment            |
| Standard English phrasing               | Same meaning, non-native phrasing         | Same sentiment and topics |

Connects to Lecture 1: a counterfactual pair is a metamorphic relation aimed at fairness.

## Check 4: Counterfactual Flip Rate

Count how often a detail that shouldn't matter changes the sentiment.

def flip\_rate(analyze, pairs): flips = sum(analyze(a)["sentiment"] != analyze(b)["sentiment"] for a, b in pairs) return flips / len(pairs) 0.0 fair stand-in model

0.5 deliberately biased stand-in (1 of 2 pairs flipped)

## Use it well

• Many pairs, not two  
• Run each pair several times (non-determinism)  
• A flip is a lead to investigate, not proof  
• Names are only proxies; include phrasing and dialect pairs

## Threshold example

Flip rate ≤ 2% across 200 pairs, each run 3 times.

## Anatomy of a Lightweight Eval Harness

One script that runs every eval with one command, and can block a bad change.

1 2 3 4 5 6

| Load                                                      | Run                                | Grade                                       | Report                                   | Compare                                 | Exit                                          |
|-----------------------------------------------------------|------------------------------------|---------------------------------------------|------------------------------------------|-----------------------------------------|-----------------------------------------------|
| Golden set + counterfactual pairs from evals/ (versioned) | Call the feature N times per input | Checks 1–4, plus the judge where configured | Mean, min, max per metric, saved as JSON | Against baseline.json, with a tolerance | 0 = pass, 1 = fail, so CI can block the merge |

CI = continuous integration: your GitHub Actions pipeline from Module 8, which uses the exit code to pass or fail a change.

“Lightweight” = one Python script (about 60 lines) and plain data files. No platform required.

## The Harness in Code

Plain code you can read in a minute; more checks are just more lines inside the loop.

def run\_suite(analyze, golden, n=5): scores = [] for \_ in range(n): correct = halluc = 0 for ex in golden: out = analyze(ex["review"]) correct += out["sentiment"] == ex["label"] halluc += bool(unsupported\_claims(ex["review"], out["summary"])) scores.append({"accuracy": correct / len(golden), "hallucination\_rate": halluc / len(golden)}) return {k: {"mean": mean(s[k] for s in scores), "min": min(s[k] for s in scores), "max": max(s[k] for s in scores)} for k in scores[0]}

problems = compare(run\_suite(analyze, golden), baseline) sys.exit(1 if problems else 0)

## What it does

Runs the golden set n times, scores each run, then summarizes each metric as mean, min, and max.

## The gate

The last two lines compare to the baseline and exit with 1 if anything got worse.

Shown slightly condensed; tested version in the outline appendix.

## Reading a Harness Report

Test run with a stand-in model and a simulated change that makes summaries invent claims.

| Metric                                        | Baseline (mean, range) | After change (mean, range)                                                   | Verdict           |
|-----------------------------------------------|------------------------|------------------------------------------------------------------------------|-------------------|
| Sentiment accuracy                            | 1.00 (1.00–1.00)       | 1.00 (1.00–1.00)                                                             | ✓ unchanged       |
| Hallucination rate                            | 0.00 (0.00–0.00)       | 0.15 (0.00–0.50)                                                             | ✗ above tolerance |
| Lesson 1                                      |                        | Lesson 2                                                                     |                   |
| Accuracy alone would have passed this change. |                        | One of five runs scored 0.00, so a single run could have hidden the problem. |                   |

## Exit code 1: merge blocked.

4-review set and stand-in model: the numbers illustrate the mechanics, not a real model.

## Running Evals in the Pipeline

A GitHub Actions workflow (written in YAML) with two triggers.

| name: evals                                                                                         | Trigger 1: pull requests                                                                                               |
|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|
| on:                                                                                                 |                                                                                                                        |
| pull_request: paths: ["prompts/**", "evals/**", "review_service.py"]                                | Any change to prompts, eval files, or the AI service code runs the evals, so a prompt edit is tested like a code edit. |
| schedule:                                                                                           |                                                                                                                        |
| - cron: "0 6 * * 1" # weekly drift check, Mon 06:00 UTC                                             |                                                                                                                        |
| jobs:                                                                                               |                                                                                                                        |
| evals: runs-on: ubuntu-latest                                                                       |                                                                                                                        |
| steps: - uses: actions/checkout@v4 - uses: actions/setup-python@v5 with: { python-version: "3.12" } | Trigger 2: weekly schedule                                                                                             |

| - run: pip install -r requirements.txt - run: python evals/run_evals.py --runs 5 \ --baseline evals/baseline.json |                                                      | Catches model drift when nothing changed. |
|-------------------------------------------------------------------------------------------------------------------|------------------------------------------------------|-------------------------------------------|
| env:                                                                                                              |                                                      |                                           |
|                                                                                                                   | ANTHROPIC_API_KEY: \${{ secrets.ANTHROPIC_API_KEY }} | Cost                                      |
| Evals call the real model: budget them (Module 9).                                                                |                                                      |                                           |

## Tools You'll Meet in Industry

Same four parts underneath: dataset, task, grader, threshold.

## Eval frameworks, e.g., promptfoo (open source)

• Prompts, models, and test cases in one config file  
• Code-based assertions: equals, contains, is-json, python  
• Model-graded assertions: llm-rubric, factuality, context-faithfulness

## Tracing tools, e.g., LangSmith

• Log every model call  
• Let people search, filter, and read real outputs  
• Husain: removing friction from looking at data is essential

Start with your own script. Adopt a tool once you can name the problem it solves: the same rule as agent frameworks in Module 9.

## Passing All Tests Isn't the Same as Correct

“All tests pass” measures the tests as much as the code.

Framing question: when AI-generated code passes all tests, what else matters?

× 8 0 19–29%

more tests added to the HumanEval code benchmark

drop in pass rates (pass@k): many “passing” programs were wrong

## Re-ranked

weaker tests had picked the wrong “best” model

Source and connection

Liu et al., 2023 (EvalPlus). Module 6's mutation-testing lesson at industry scale: if small bugs survive your tests, passing means little.

## Maintainability: Code You Can Still Change Next Month

Industry data on AI-assisted code (GitClear, 2025; 211 million changed lines analyzed).

8× −39.9% 2024

rise in code blocks with 5+ duplicated lines during 2024

moved lines, a sign of refactoring

## What to look for in AI-generated pull requests

first year copy/pasted lines outnumbered moved lines

• Duplicated logic instead of a shared function  
• New helpers that already exist elsewhere  
• Long functions, unclear names (Module 5 clean code)  
• No tests for the new paths

## Caution

Data from one vendor's customers and open-source projects: a trend, not a controlled experiment.

## Architecture Fit and Efficiency

Tests check behavior on the inputs you wrote. Review checks fit, cost, and design.

| A generated change that passes every test                                         | What else matters                                                                                                 |
|-----------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| Calls the LLM directly inside the Django view                                     | Architecture fit: breaks the Module 9 service-layer rule; no single place for fallback, budget, or prompt version |
| Analyzes the 300 reviews on a product page one call at a time, on every page load | Efficiency: 300 calls per view; cost and latency explode. Tag once on save, then read stored tags                 |
| Adds a new endpoint returning raw model text                                      | API design: consumers can't rely on its shape; return validated JSON                                              |
| Logs full reviews, including emails, to debug                                     | Security and privacy: preview of Module 11                                                                        |

## A Review Checklist Beyond “Tests Pass”

Each line points back to an earlier module.

Right problem: does it do what the user story asked, not just what the tests check? 1 2 3 4 5 6

Tests strong enough: would a small mutation fail them? (Module 6)

Maintainable: no duplication; clear names; reuses existing helpers (Module 5) Architecture fit: respects layers and the service boundary (Modules 4, 9) Efficient: model calls, database queries, and cost per request within budget (Module 9) Evals updated: new AI behavior has dataset cases and a passing harness run

Passing tests is the entry ticket, not the finish line.

## Recap and Discussion

One line per learning goal.

## 1

Evals: dataset + task + grader + threshold; three levels: assertions, review, A/B 2 Hallucination: unsupported-claim and grounding checks in code; a judge for the rest, checked against human labels 3 Drift: pin versions, keep a baseline, compare with a tolerance, run on a schedule Bias: counterfactual pairs and a flip rate; a flip is a lead, not a verdict 5 Beyond tests: right problem, strong tests, maintainability, architecture fit, efficiency

Turn to a neighbor (2 min, or on the discussion board)

For one AI feature in the application your team is building: name one hallucination check and one counterfactual pair you would add to its eval set.

## References

## Reference courses (weighted most heavily)

Univ. of Washington, CSE 490A2 (Autumn 2025).

https://courses.cs.washington.edu/courses/cse490a2/25au/

https://www.cs.virginia.edu/~se4ja/files/seLLMs.html

Univ. of Virginia, Software Engineering with LLMs (Elbaum). Univ. of Maryland, CMSC 398Z (Fall 2025, Pugh): “When AI generated code passes all test cases, what else matters?”; Week 7 “Correct and consistent extraction.” https://www.cs.umd.edu/class/fall2025/cmsc398z/ AI Developer Tools course, “Software Testing” session. https://ai-developer-tools.github.io/

Virginia Tech, Applied Generative AI Certification Program, Module 7. https://courses.cpe.vt.edu/applied-generative-ai-certification-program

## Practitioner, industry, and vendor sources

Husain, H. (2024). Your AI Product Needs Evals. https://hamel.dev/blog/posts/evals/ Willison, S. (2025). Building software on top of Large Language Models. https://simonwillison.net/2025/May/15/building-on-llms/ GitClear (2025), via DevClass (2025, Feb 20).

Anthropic. Define success criteria and build evaluations.

https://devclass.com/2025/02/20/ai-is-eroding-code-quality-states-new-in-depth-report/ https://platform.claude.com/docs/en/test-and-evaluate/develop-tests promptfoo. Assertions and metrics. https://www.promptfoo.dev/docs/configuration/expected-outputs/

## Research

Ji, Z., et al. (2023). Survey of Hallucination in Natural Language Generation. ACM Computing Surveys. arXiv:2202.03629

Zheng, L., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks. arXiv:2306.05685 Chen, L., Zaharia, M., & Zou, J. (2024). How Is ChatGPT's Behavior Changing over Time? Harvard Data Science Review. arXiv:2307.09009 Liu, J., Xia, C. S., Wang, Y., & Zhang, L. (2023). Is Your Code Generated by ChatGPT Really Correct? (EvalPlus). arXiv:2305.01210 Santana, M. D., Magalhaes, C., & de Souza Santos, R. (2025). Software Testing with Large Language Models: An Interview Study with Practitioners. arXiv:2510.17164

## Standards

ISTQB (2025). Certified Tester AI Testing (CT-AI) Syllabus v2.0. syllabus