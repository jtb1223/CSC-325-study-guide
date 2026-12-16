## Testing AI-Powered Systems

When the same input gives a different answer: non-determinism, quality characteristics, and metrics

Run one customer review through the same prompt five times and you can get three different sentiments, and every answer passes validation. Today: why that breaks the testing you know, and how to measure quality anyway.

In this session Where non-determinism comes from Four strategies for testing around it Quality characteristics of AI-based systems How often the model is right: accuracy, precision, and recall

| Same review | 5 runs | 3 different answers |
|-------------|--------|---------------------|
|-------------|--------|---------------------|

Measured, not guessed

CSC325 Software Engineering

Ilknur Aydin, Lorraine Greenwald, Moaath Alrajab

## Where This Fits: Module 9, 10 and 11

Module 9 put a model inside the product. Module 10 asks how to test it. Module 11 asks how someone could attack it.

| Previously · Module 9                                                                                                            | Now · Module 10                                                                                                                                                                                                                   | Next · Module 11                                                         |
|----------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|
| Building AI-Powered Features: LLM Integration & RAG                                                                              | Testing AI-Powered Systems                                                                                                                                                                                                        | Software Security & Secure Coding, incl. AI-Native Risks                 |
| Calling an AI API from Python; prompt design and versioning; RAG; agents and MCP; budgets; fallbacks; prompt- injection preview. | L1 (today): why non-determinism breaks classic tests; quality characteristics; functional performance metrics. L2: writing evals for hallucination, drift and bias; a lightweight eval harness; what matters beyond “tests pass.” | Threat modeling; OWASP Top 10 for LLM Applications; mitigation patterns. |

Carried forward: the Module 9 review-insights feature, prompt v2, its allowlists and fallback path, and the 20-review golden set.

## Today's Learning Goals

Three parts: non-determinism (A), quality characteristics (B), and metrics (C).

| 1 | Explain where non-determinism in an LLM feature comes from, and why “temperature 0” doesn't remove it                        | Part A Part A | Module outcome Write a basic evaluation suite for an                                        |
|---|------------------------------------------------------------------------------------------------------------------------------|---------------|---------------------------------------------------------------------------------------------|
| 2 | Explain the test oracle problem, and why an exact-match assertion fails for generated text                                   |               | LLM-powered feature and articulate quality concerns beyond “tests pass.”                    |
| 3 | Apply four testing strategies: test the deterministic shell, assert properties, measure agreement, use metamorphic relations | Part A        | Goals 4–5 supply the measures for that outcome. Lecture 2 turns them into a runnable suite. |
|   | Name the quality characteristics of AI-based systems and write a measurable quality requirement                              | Part B        |                                                                                             |
| 5 | Compute and interpret accuracy, precision, recall, and F1, and choose the metric that matches the cost of errors             | Part C        |                                                                                             |

## What We Shipped, and the Question We Skipped

Our Module 9 validator guarantees the output's shape. It says nothing about whether the output is right.

Recap example from Module 9: Brightline Electronics (a fictional online store) sends every new customer review to an LLM with prompt v2. The model returns a sentiment (positive, neutral, or negative), 1–3 topics, and a one-line summary for Maya Chen's operations dashboard.

## What we have

• Prompt v2 in a versioned file  
• Output validated against allowlists: sentiment, 1–3 topics, summary ≤ 80 chars  
• Fallback to keyword rules, flagged for human review  
• 20-review golden set with team-agreed labels  
• RAG answers must cite retrieved review IDs

## What we can't yet answer

• “Is the sentiment tag right often enough to put on Maya's dashboard?”  
• “Did prompt v3 actually improve anything, or did we get lucky?”  
• “If we ran yesterday's reviews again, would we get the same tags?”

Validation tells you the output is well-formed. It doesn't tell you it's right.

## Same Review, Five Runs

Identical input, prompt v2, same model. Illustrative runs; the pattern is the one you will measure.

Recap example from Module 9: Brightline Electronics (a fictional online store) sends every new customer review to an LLM with prompt v2. The model returns a sentiment (positive, neutral, or negative), 1–3 topics, and a one-line summary for Maya Chen's operations dashboard.

## Input, sent five times

<review>Great sound, but the ear tips are too small</review>

## What to notice

| Run | sentiment | topics          | summary                                                                              |
|-----|-----------|-----------------|--------------------------------------------------------------------------------------|
| 1   | positive  | quality, sizing | Likes the sound; ear tips run small                                                  |
| 2   | positive  | sizing          | Great sound, ear tips too small                                                      |
| 3   | neutral   | quality, sizing | Mixed: sound good, fit poor                                                          |
| 4   | positive  | sizing, quality | One run isn't a test of this Good audio but small ear tips feature. It's one sample. |

| 5 | negative | sizing | Ear tips don't fit |
|---|----------|--------|--------------------|
|---|----------|--------|--------------------|

• Every row passes the Module 9 validator.  
• Sentiment flips three ways; topic order changes; no two summaries match.

## Where the Variation Comes From

Three sources change answers between calls; two change them between releases.

| Vary between calls |                                                                                                                                 |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------|
| 1                  | Sampling. The model picks the next token from a probability distribution. Temperature tunes how adventurous the pick is.        |
| 2                  | Inference infrastructure. Server load changes how requests are batched, which can change the arithmetic, even at temperature 0. |
| 3                  | Context and history. Everything in the prompt counts: earlier turns, retrieved reviews, and their order.                        |

What this means for testing A test that calls the model once is sampling one answer out of many possible answers.

## Vary between releases

Model updates. Same prompt, new behavior when a model is updated or retired.

4 5 Your own changes. Prompt version, retrieval settings, library upgrades.

Sources 1–3 make a single run unreliable. Sources 4–5 make last month's results stale; Lecture 2 calls that drift.

## “Just Set Temperature to 0” Isn't a Fix

Lower temperature reduces variation. It doesn't give you a deterministic function.

Temperature is a setting that controls how much randomness the model uses when choosing each next word; 0 means “always pick the most likely word,” so in theory the answer should never change.

## Experiment 1: code generation

## 47.56% of HumanEval tasks

|                                                                                                                                                           | Experiment 2: one prompt, 1,000 times                                                                                                                                                                                                 |
|-----------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|                                                                                                                                                           | 80 different answers at temperature 0                                                                                                                                                                                                 |
| Repeated requests never produced the same test outputs. Across 829 problems from 3 benchmarks, temperature 0 reduced the variation but did not remove it. | Prompt “Tell me about Richard Feynman” sent 1,000 times to an open model (Qwen3-235B). Identical for 102 tokens, then split on his birthplace: “Queens, New York” (992×) vs. “New York City” (8×). Cause: how servers batch requests. |

| Ouyang, Zhang, Harman & Wang, ACM TOSEM                                                                              | Thinking Machines Lab, 2025                      |
|----------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|
| Practical note                                                                                                       |                                                  |
| Some newer models no longer expose temperature at all. Module 9 relied on closed output sets and validation instead. | Design every test assuming the output will vary. |

## The Test Oracle Problem

When many outputs are correct, you can't write down one expected value.

Module 6: every test = input + oracle (expected result)

assert late\_fee(4, False) == 1.00 # one right answer

## AI feature, naive test

## Simon Willison (2025)

“LLMs are non-deterministic, so traditional unit tests don't really work.”

summary = analyze(review)["summary"] assert summary == "Likes the sound; ear tips run small" # fails 4 of 5 runs; all 5 were acceptable

## Why it fails

The oracle assumes exactly one acceptable output. For summaries, many wordings are correct, and “correct” is partly a judgment call.

## ISTQB CT-AI syllabus, §4.1

The test oracle problem is “a central challenge” in testing AI-based systems: expected results are hard to define for complex or subjective tasks.

## Two Kinds of Test, Side by Side

Unit tests don't disappear; they move to the deterministic code, and model output gets measured instead.

|                 | Deterministic code (Module 6) | LLM-powered feature (today)                 |
|-----------------|-------------------------------|---------------------------------------------|
| Expected result | One exact value               | A property, a range, or a judgment          |
| Runs needed     | One                           | Several, then aggregate                     |
| Pass condition  | Equal to expected             | Above a threshold (e.g., ≥ 90% agree)       |
| A failure means | A defect, at that input       | Maybe a defect, maybe variance: measure     |
| Regression      | Any changed output            | A drop larger than normal run-to-run spread |
| Main artifact   | Test suite                    | Test suite + labeled dataset + metrics      |

Row 4 is the big shift: in Module 6 a failing test proved a defect. Here, only measurement tells defect from variation.

## A Flaky Test Is Not the Same as a Variable Feature

Don't retry until green: write the tolerance into the test instead.

| Flaky test (Module 8)                                 | Variable output                                                 |
|-------------------------------------------------------|-----------------------------------------------------------------|
| The test is wrong: timing, shared state, the network. | The feature behaves differently by design.                      |
| Fix: repair the test so it is deterministic.          | Fix: measure the variation and decide whether it is acceptable. |

Anti-pattern: re-running a failing AI test until it passes, then merging. That hides exactly the variation users will see.

Rule: put the tolerance in the test, e.g., “at least 4 of 5 runs agree,” so a pass means something.

## Testing an LLM Feature in Layers

Cheap exact tests at the bottom; costly, statistical, and human checks toward the top.

5 Human review & monitoring Flagged items, spot checks in production · ongoing

Golden-set evaluation Metrics vs. labeled data · real model, whole dataset · on prompt or model change (Part C) 3 Consistency & metamorphic checks Same input N times; related inputs · real model, repeated (Slides 14–15) 2 Properties on live output Schema, allowed values, length, citations · real model, a few samples (Slide 13)

Higher = costlier per run, runs less often Lower = cheap, fast, run on every push

1 Deterministic shell Validation, fallback, allowlists, budget guard · model mocked, exact asserts, every push (Slide 12)

Practitioners interviewed about LLM-assisted testing stressed “human oversight and careful validation” (Santana et al., 2025).

## Strategy 1: Test the Deterministic Shell Exactly

The model is unpredictable; your code's reaction to it shouldn't be. Fake the model and assert exactly.

Service function and two of its tests (pytest)

def analyze(call\_model, review): try: return {\*\*validate(call\_model(review)), "source": "llm:v2"} except ValueError: # bad JSON is also a ValueError return {"sentiment": "neutral", "source": "fallback", "needs\_review": True} # The model is replaced by a fake, so tests are deterministic. def test\_prose\_instead\_of\_json\_falls\_back(): fake = lambda r: "Sure! The customer seems unhappy." out = analyze(fake, "Box was crushed") assert out["source"] == "fallback" and out["needs\_review"] def test\_value\_outside\_allowed\_set\_falls\_back(): fake = lambda r: '{"sentiment": "furious"}' assert analyze(fake, "Box was crushed")["source"] == "fallback"

## Running it

## \$ pytest -q test\_shell.py 3 passed in 0.01s

## Why this works

analyze takes the model call as a parameter (the Module 9 service layer), so a lambda can return exactly the bad output we want to simulate.

No API key, no cost, milliseconds. Run it in the Module 8 pipeline on every push.

## Strategy 2: Assert Properties, Not Strings

Check what every acceptable answer shares. All five summaries from Slide 5 pass; a broken one doesn't.

## A property check on real model output

def check\_properties(result: dict) -> list[str]: problems = [] if result.get("sentiment") not in ALLOWED\_SENTIMENTS: problems.append("sentiment not in allowed set") topics = result.get("topics", []) if not (1 <= len(topics) <= 3) or not set(topics) <= ALLOWED\_TOPICS: problems.append("topics: 1-3 items from allowed list") if not result.get("summary") or len(result["summary"]) > 80: problems.append("summary empty or over 80 chars") return problems # [] means every property holds

Other properties worth asserting  
• A RAG answer cites only retrieved review IDs (Module 9)  
• No email addresses or phone numbers in a summary (Module 11)  
• Summary is in the same language as the review

Tested: a valid result returns []; {"sentiment": "angry", "topics": [], "summary": ""} returns all three problems.

Properties won't prove the tag is right, but they catch broken and unsafe output cheaply.

## Strategy 3: Run It N Times and Measure Agreement

Run the same input several times and measure agreement: the wobble becomes a number.

def consistency(analyze, review, n=5, threshold=0.8): labels = [analyze(review)["sentiment"] for \_ in range(n)] label, count = Counter(labels).most\_common(1)[0] agreement = count / n status = "accept" if agreement >= threshold else "flag\_for\_review" return {"label": label, "agreement": agreement, "status": status}

## Two uses

## Test run (stand-in model)

“Arrived late and the box was crushed” negative · agreement 1.0 · accept

In testing: measure how stable each golden-set item is.

In production: a consensus threshold that routes unstable items to a person.

“Great sound, but the ear tips are too small” positive · agreement 0.6 · flag\_for\_review

## Trade-off

N runs = N× cost and latency. Module 9 budgets apply, so use it where a wrong tag actually matters.

## Strategy 4: Metamorphic Testing

You may not know the right output for one input, but you know how two related outputs must relate.

| Change to the input                       | Required relation                                  | def metamorphic_sentiment(analyze, review, n=5): base = consistency(analyze,                                         |
|-------------------------------------------|----------------------------------------------------|----------------------------------------------------------------------------------------------------------------------|
| Append “Thanks for reading.”              | Sentiment unchanged Sentiment and topics unchanged | review, n)["label"] follow = consistency(analyze, review + " Thanks for reading.", n)["label"] return base == follow |
| Fix typos / change capitalization         |                                                    |                                                                                                                      |
| Swap product name (earbuds → headphones)  | Sentiment unchanged                                |                                                                                                                      |
| Reorder retrieved reviews in a RAG prompt | Same cited IDs, same conclusion                    |                                                                                                                      |
| Add “Arrived two weeks late”              | Topics now include shipping                        | Tested: “Arrived late and the box was crushed” → negative before and after. Relation holds.                          |

## Connects to Module 6 mutation testing

There we changed the code to test the tests. Here we change the input to test the model. ISTQB CT-AI §6.1.5 recommends metamorphic relations where traditional oracles fail.

## “Correct” Is No Longer a Yes/No Question

An AI component is expected to make some errors, so correctness becomes a rate compared to a target.

AI functional correctness (ISO/IEC 25059, via ISTQB CT-AI §2.1.1)

The system is expected to make some errors, so correctness is judged against an acceptable threshold for incorrect results.

| Deterministic                  | AI-based                                                |
|--------------------------------|---------------------------------------------------------|
| “Does late_fee return \$1.00?” | “Is the sentiment tag right often enough for this use?” |
| → yes / no                     | → a rate, compared to an agreed target                  |

Someone has to choose the threshold and write it down, like a non-functional requirement from Module 3.

## Quality Characteristics of AI-Based Systems

ISO/IEC 25059, as summarized in ISTQB CT-AI v2.0. The right-hand column makes each word checkable.

| Characteristic                     | Meaning                                                        | In the review feature                                                 |
|------------------------------------|----------------------------------------------------------------|-----------------------------------------------------------------------|
| AI functional correctness          | Error rate within an acceptable threshold                      | Sentiment right on ≥ X% of labeled reviews                            |
| AI robustness                      | Keeps correctness under invalid, adversarial, or unusual input | Typos, emoji, sarcasm, another language, injection attempts           |
| Functional adaptability            | Adapts to a changing environment after deployment              | New product lines, new slang in reviews                               |
| User controllability               | A person can intervene in time                                 | Maya can override a tag                                               |
| Intervenability                    | An operator can stop or correct it before harm                 | Switch to rule-based fallback with one setting                        |
| Transparency                       | Stakeholders get appropriate information about it              | Each tag shows source: llm:v2 or fallback                             |
| Societal & ethical risk mitigation | Fairness, privacy, accountability                              | Non-native-English reviews not tagged more negative (Lecture 2: bias) |

## The Practitioner's Version: Success Criteria

Vendor evaluation guidance (Anthropic) lists the criteria working teams actually set targets for.

| Task fidelity                              | Consistency                      | Mapping to the standard                  |
|--------------------------------------------|----------------------------------|------------------------------------------|
| Right answer, incl. rare and hard inputs   | Similar inputs → similar outputs | • Task fidelity ≈ functional correctness |
| • Consistency + robustness ≈ AI robustness |                                  |                                          |
| • Privacy ≈ societal & ethical risk        |                                  |                                          |

| Relevance & coherence             | Tone & style                        |
|-----------------------------------|-------------------------------------|
| Answers what was asked, logically | Fits the audience                   |
| Privacy preservation              | Context utilization                 |
| Doesn't leak personal data        | Actually uses the retrieved reviews |

| Latency                        | Price                          | Two vocabularies, one idea. Use the standard's words in documents, the |
|--------------------------------|--------------------------------|------------------------------------------------------------------------|
| Module 9 budget: response time | Module 9 budget: cost per call | practitioner's words in tickets.                                       |

## Write the Quality Target Like a Requirement

Specific · Measurable · Achievable · Relevant (Anthropic evaluation guidance).

## Vendor example

✗ “The model should classify sentiment well.” ✓ “Sentiment F1 ≥ 0.85 on a held-out set of 10,000 diverse posts.” (vendor example)

## Our feature

✗ “Tags should be accurate and consistent.” ✓ “On the 20-review golden set, run 5 times: negative recall ≥ 0.80 in every run; mean F1 ≥ 0.75; ≥ 90% of reviews agree in ≥ 4 of 5 runs; p95 latency ≤ 3 s.”

F1 score: one number from 0 to 1 that combines precision and recall; it is high only when the model finds most negative reviews and raises few false alarms. Full formula on Slide 21.

Turn to a neighbor (30 seconds)

Which number in our version would Maya care about most? Why? ✓

Note “in every run”: that is how non-determinism shows up in a requirement.

## The Confusion Matrix

Task: flag negative reviews for Maya. Golden set: 20 reviews, 6 truly negative. One run of prompt v2.

Recap from Module 9: The golden set is 20 realistic reviews the team labeled by hand, so every prompt version can be scored against the same answers. Here we score one job: does the model flag the negative reviews Maya needs to act on?

| Model: negative | Model: not negative |
|-----------------|---------------------|
|-----------------|---------------------|

|                       | True positive (TP) | False negative (FN) |
|-----------------------|--------------------|---------------------|
| Actually negative (6) | 4                  | 2                   |
|                       | complaints caught  | missed complaints   |

## Watch the vocabulary

The “positive” class is the thing you're looking for. Here that means negative reviews. Say which class you mean every time.

Two unhappy customers Maya never saw. The next three slides are arithmetic on these four numbers. Values computed in Python.

| False positive (FP) | True negative (TN) |
|---------------------|--------------------|
|---------------------|--------------------|

| Actually not negative (14) |             | 13                   |
|----------------------------|-------------|----------------------|
|                            | false alarm | correctly left alone |

## Accuracy, Precision, Recall, F1

Four metrics, four different questions (formulas from ISTQB CT-AI §3.3.1).

| Accuracy | Precision | Recall | F1 |
|----------|-----------|--------|----|
|----------|-----------|--------|----|

| (TP + TN) / all | TP / (TP + FP) | TP / (TP + FN) | 2·P·R / (P + R) |
|-----------------|----------------|----------------|-----------------|
|-----------------|----------------|----------------|-----------------|

17/20 = 0.85 4/5 = 0.80 4/6 = 0.67 0.73

How often is any tag right? When it says “negative,” is it? Of the real complaints, how many did it find? One number balancing precision and recall

85% accurate sounds like a passing grade, yet one in three complaints was missed.

## The Accuracy Trap

Real review streams are lopsided: 200 reviews, only 10 negative (5%). A “model” that always answers “not negative”:

95% 0%

accuracy

recall on negative reviews

| Metric               | Value                       |
|----------------------|-----------------------------|
| Accuracy             | 0.95                        |
| Recall (negative)    | 0.00                        |
| Precision (negative) | undefined (nothing flagged) |
| F1                   | 0.00                        |

In code

Precision divides by zero when nothing is flagged. Return “undefined” instead of crashing.

Rule: when the class you care about is rare, never report accuracy alone. Report its recall and precision.

## Which Mistake Costs More?

Precision and recall usually trade off. Pick the metric before you see the numbers.

| False negative: missed complaint                       | False positive: false alarm                                         |
|--------------------------------------------------------|---------------------------------------------------------------------|
| Defect goes unnoticed, customer churns, issue repeats. | Maya spends a minute reading a review that was fine.                |
| Optimize recall                                        | Optimize precision                                                  |
| Maya's “flag negative reviews” queue                   | Prioritize recall, with a precision floor so the queue stays usable |
| Auto-hiding reviews as abusive                         | Prioritize precision; keep a human in the loop (Module 9)           |

The metric is a business decision written in math.

## More Than Two Classes, More Than One Label

Our feature isn't really binary: sentiment has three classes, and topics are multi-label.

| Sentiment = 3 classes                                                                    | Topics = multi-label (1–3 per review)                    |         |
|------------------------------------------------------------------------------------------|----------------------------------------------------------|---------|
| Compute precision, recall, and F1 per class, then average.                               | Compare sets for each review:                            |         |
| Macro average: every class counts equally, so the rare negative class isn't drowned out. | Labeled shipping                                         | support |
|                                                                                          | Model shipping                                           | quality |
| Micro average: every review counts equally, so the common positive class dominates.      | Precision 1/2 · Recall 1/2 (one match in each direction) |         |

Neutral is where people disagree too

Before blaming the model, measure how often two teammates give the same label on the golden set.

## When the Output Is Text, or Code

No single right answer, so measure similarity, use a rubric, or check executable behavior. Lecture 2 goes deeper.

| Output                        | Measure with…                                                                      | Example                                |
|-------------------------------|------------------------------------------------------------------------------------|----------------------------------------|
| Summary                       | Overlap or similarity to a reference (ROUGE-L, embedding cosine)                   | Summary vs. teammate-written summary   |
| Summary / RAG answer          | Rubric scored by a person, or by a second model (“LLM-as-judge,” Lecture 2)        | “Does it mention every complaint? 1–5” |
| Generated code                | pass@k: chance at least one of k samples passes the unit tests (Chen et al., 2021) | pass@1 vs. pass@5 on HumanEval         |
| Anything with one exact value | Exact match after normalizing                                                      | Extracted order number                 |

## pass@1 vs. pass@k

pass@5 assumes something picks the best of five. If users see only one answer, pass@1 is the honest number. Always ask which k a headline score used.

## Report a Spread, Not a Single Run

Same golden set, same prompt, five runs. Because outputs vary, the metric varies too.

|       | F1 on negative reviews, 5 runs (simulated) |      |      |      |
|-------|--------------------------------------------|------|------|------|
| 1.0   |                                            | 1.00 |      |      |
| 0.8 - | 0.80                                       | 0.80 |      | 0.77 |
| 0.6   |                                            |      | 0.60 |      |
| 0.4   |                                            |      |      |      |
| 0.2   |                                            |      |      |      |

| 0.0 |       |       |       |       |       | Fix the swing                                                |
|-----|-------|-------|-------|-------|-------|--------------------------------------------------------------|
|     | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | More labeled hard cases, more runs, and report mean ± range. |

## Small sets swing hard

With only 6 negatives, one review ≈ 17 points of recall.

## Comparing prompt versions

v3 is “better” only if its gain is larger than v2's run-torun spread on the same set. One lucky run isn't evidence.

Mean 0.79 · range 0.60–1.00 Simulated, for illustration.

## Passing Is Not the Whole Story

A high F1 on the golden set doesn't tell you everything that matters.

| When AI-generated code passes all tests, what else matters? | Hallucination                                                                        |
|-------------------------------------------------------------|--------------------------------------------------------------------------------------|
| • Maintainability                                           | Confident, unsupported claims: “customers love the battery” with no review saying so |
| • Architecture & API design                                 |                                                                                      |
| • Efficiency & scalability                                  | Drift                                                                                |
| • Security                                                  | Behavior changes after a model or prompt update                                      |
| • Solving the right problem                                 |                                                                                      |

Bias Some customers' reviews treated systematically differently

Lecture 2: turn today's checks and metrics into an evaluation suite and a lightweight harness that measures all three.

## Recap and Discussion

One line per learning goal.

1

Expect variation: sampling, infrastructure, context, updates; temperature 0 isn't a guarantee

3 Define quality: robustness, controllability, transparency, fairness, with a written threshold

Move the oracle: exact tests for the deterministic shell; properties, agreement, and metamorphic relations for model output Measure it: confusion matrix → precision / recall / F1; never accuracy alone on rare classes

5 Report honestly: several runs, mean and range; pick the metric before you see the numbers

Turn to a neighbor (2 min, or on the discussion board)

For one AI feature in the application your team is building: which mistake costs more, a false positive or a false negative? Write one SMART quality target for it.

## References

## Reference courses (weighted most heavily)

Univ. of Washington, CSE 490A2 (Autumn 2025), incl. AI terminology reading. https://courses.cs.washington.edu/courses/cse490a2/25au/

Univ. of Virginia, Software Engineering with LLMs (Elbaum).

https://www.cs.virginia.edu/~se4ja/files/seLLMs.html

Univ. of Maryland, CMSC 398Z (Fall 2025, Pugh), Week 7 “Correct and consistent extraction.” https://www.cs.umd.edu/class/fall2025/cmsc398z/ AI Developer Tools course, “Software Testing” session. https://ai-developertools.github.io/

Virginia Tech, Applied Generative AI Certification Program, Module 7. https://courses.cpe.vt.edu/applied-generative-ai-certification-program

## Standards

ISTQB (2025). Certified Tester AI Testing (CT-AI) Syllabus v2.0, §2.1, §3.3, §4.1, §6.1.5. https://atsqa.org/assets/documents/ISTQB%20\_CTAI\_Syllabus\_v2.0.pdf ISO/IEC 25059:2023. SQuaRE — Quality model for AI systems.

## Research

Ouyang, S., Zhang, J. M., Harman, M., & Wang, M. An Empirical Study of the Nondeterminism of ChatGPT in Code Generation. ACM TOSEM.

https://doi.org/10.1145/3697010

He, H., & Thinking Machines Lab (2025). Defeating Nondeterminism in LLM Inference. https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llminference

Chen, M., et al. (2021). Evaluating Large Language Models Trained on Code.

arXiv:2107.03374

Santana, M. D., Magalhaes, C., & de Souza Santos, R. (2025). Software Testing with Large Language Models: An Interview Study with Practitioners. arXiv:2510.17164

## Practitioner and vendor guidance

Willison, S. (2025). Building software on top of Large Language Models.

https://simonwillison.net/2025/May/15/building-on-llms/

Anthropic. Define success criteria and build evaluations.

https://platform.claude.com/docs/en/test-and-evaluate/develop-tests