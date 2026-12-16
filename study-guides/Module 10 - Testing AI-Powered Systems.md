# Module 10 Study Guide: Testing AI-Powered Systems

**Lecture 1:** When the same input gives a different answer: non-determinism, quality characteristics, and metrics
**Lecture 2:** Writing evals, building a lightweight harness, and what else matters when tests pass

**Course:** CSC 325 Software Engineering. Ilknur Aydin, Lorraine Greenwald, Moaath Alrajab.

**Running example (carried from Module 9):** **Brightline Electronics** (a fictional online store) sends every new
customer review to an LLM with **prompt v2**. The model returns a **sentiment** (positive, neutral, or negative),
**1–3 topics**, and a **one-line summary** for **Maya Chen's** (Store Operations Manager) operations dashboard. A **RAG
feature** lets Maya ask questions answered from stored reviews, **with citations**.

**Module outcome:** Write a **basic evaluation suite** for an LLM-powered feature and articulate **quality concerns
beyond "tests pass."**

---

## Contents

- [Where this module fits](#where-this-module-fits)
- [Lecture 1: Non-determinism, Quality, and Metrics](#lecture-1-non-determinism-quality-and-metrics)
  - [Part A: Non-determinism and four testing strategies](#part-a-non-determinism-and-four-testing-strategies)
  - [Part B: Quality characteristics](#part-b-quality-characteristics)
  - [Part C: Metrics](#part-c-metrics)
  - [Lecture 1 recap and references](#lecture-1-recap-and-references)
- [Lecture 2: Evals, Harness, and Beyond Tests](#lecture-2-evals-harness-and-beyond-tests)
  - [Part A: What an eval is](#part-a-what-an-eval-is)
  - [Part B: Hallucination, judges, drift, and bias](#part-b-hallucination-judges-drift-and-bias)
  - [Part C: The eval harness](#part-c-the-eval-harness)
  - [Part D: Beyond "tests pass"](#part-d-beyond-tests-pass)
  - [Lecture 2 recap and references](#lecture-2-recap-and-references)
- [Glossary](#glossary)
- [Formulas and numbers to memorize](#formulas-and-numbers-to-memorize)
- [Self-check questions](#self-check-questions)

---

## Where this module fits

*Module 9 put a model inside the product. Module 10 asks how to test it. Module 11 asks how someone could attack it.*

| When | Module | Content |
|------|--------|---------|
| Previously | **Module 9**: Building AI-Powered Features: LLM Integration & RAG | Calling an AI API from Python; prompt design and versioning; RAG; agents and MCP; budgets; fallbacks; prompt-injection preview |
| **Now** | **Module 10**: Testing AI-Powered Systems | **L1:** why non-determinism breaks classic tests; quality characteristics; functional performance metrics. **L2:** evals for hallucination, drift and bias; a lightweight eval harness; what matters beyond "tests pass" |
| Next | **Module 11**: Software Security & Secure Coding, incl. AI-Native Risks | Threat modeling; OWASP Top 10 for LLM Applications; mitigation patterns |

**Carried forward into Module 10:** the Module 9 review-insights feature, prompt v2, its allowlists and fallback path,
and the **20-review golden set**. **Carried forward out of Module 10:** Lecture 2's grounding and output checks reappear
in Module 11 as **defenses**.

---

# Lecture 1: Non-determinism, Quality, and Metrics

**Hook:** run one customer review through the same prompt **five times** and you can get **three different
sentiments**, and **every answer passes validation**. Today: why that breaks the testing you know, and how to measure
quality anyway. ("Same review · 5 runs · 3 different answers. Measured, not guessed.")

**In this session:** where non-determinism comes from · four strategies for testing around it · quality
characteristics of AI-based systems · how often the model is right: accuracy, precision, and recall.

## L1 learning goals

| # | Goal | Part |
|---|------|------|
| 1 | Explain where non-determinism in an LLM feature comes from, and why **"temperature 0" doesn't remove it** | A |
| 2 | Explain the **test oracle problem**, and why an exact-match assertion fails for generated text | A |
| 3 | Apply **four testing strategies**: test the deterministic shell, assert properties, measure agreement, use metamorphic relations | A |
| 4 | Name the **quality characteristics** of AI-based systems and write a **measurable quality requirement** | B |
| 5 | Compute and interpret **accuracy, precision, recall, and F1**, and choose the metric that matches the cost of errors | C |

Goals 4–5 supply the measures for the module outcome. Lecture 2 turns them into a runnable suite.

### What we shipped, and the question we skipped

**Our Module 9 validator guarantees the output's *shape*. It says nothing about whether the output is *right*.**

| What we have | What we can't yet answer |
|--------------|--------------------------|
| Prompt v2 in a versioned file | "Is the sentiment tag right often enough to put on Maya's dashboard?" |
| Output validated against allowlists: sentiment, 1–3 topics, **summary ≤ 80 chars** | "Did prompt v3 actually improve anything, or did we get lucky?" |
| Fallback to keyword rules, flagged for human review | "If we ran yesterday's reviews again, would we get the same tags?" |
| **20-review golden set** with team-agreed labels | |
| RAG answers must cite retrieved review IDs | |

**Validation tells you the output is well-formed. It doesn't tell you it's right.**

---

## Part A: Non-determinism and four testing strategies

### Same review, five runs

Identical input, prompt v2, same model (illustrative runs; the pattern is the one you'll measure).
Input, sent five times: `<review>Great sound, but the ear tips are too small</review>`

| Run | sentiment | topics | summary |
|-----|-----------|--------|---------|
| 1 | positive | quality, sizing | Likes the sound; ear tips run small |
| 2 | positive | sizing | Great sound, ear tips too small |
| 3 | neutral | quality, sizing | Mixed: sound good, fit poor |
| 4 | positive | sizing, quality | Good audio but small ear tips |
| 5 | negative | sizing | Ear tips don't fit |

**What to notice:**
- **Every row passes the Module 9 validator.**
- Sentiment **flips three ways**; topic order changes; **no two summaries match**.
- **One run isn't a test of this feature. It's one sample.**

### Where the variation comes from

**Three sources change answers between calls; two change them between releases.**

| # | Source | Varies | Explanation |
|---|--------|--------|-------------|
| 1 | **Sampling** | Between calls | The model picks the next token from a probability distribution. **Temperature** tunes how adventurous the pick is. |
| 2 | **Inference infrastructure** | Between calls | Server load changes how requests are **batched**, which can change the arithmetic, **even at temperature 0**. |
| 3 | **Context and history** | Between calls | Everything in the prompt counts: earlier turns, retrieved reviews, **and their order**. |
| 4 | **Model updates** | Between releases | Same prompt, new behavior when a model is updated or retired. |
| 5 | **Your own changes** | Between releases | Prompt version, retrieval settings, library upgrades. |

- **Sources 1–3 make a single run unreliable.** A test that calls the model once is **sampling one answer out of many possible answers**.
- **Sources 4–5 make last month's results stale**; Lecture 2 calls that **drift**.

### "Just set temperature to 0" isn't a fix

**Lower temperature reduces variation. It doesn't give you a deterministic function.**

**Temperature** controls how much randomness the model uses when choosing each next word; 0 means "always pick the most
likely word," so *in theory* the answer should never change.

| Experiment | Finding | Source |
|------------|---------|--------|
| **1: Code generation** | For **47.56% of HumanEval tasks**, repeated requests **never produced the same test outputs**. Across **829 problems from 3 benchmarks**, temperature 0 **reduced the variation but did not remove it**. | Ouyang, Zhang, Harman & Wang, *ACM TOSEM* |
| **2: One prompt, 1,000 times** | **80 different answers at temperature 0.** Prompt "Tell me about Richard Feynman" sent **1,000** times to an open model (**Qwen3-235B**). Identical for **102 tokens**, then split on his birthplace: **"Queens, New York" (992×)** vs. **"New York City" (8×)**. **Cause: how servers batch requests.** | Thinking Machines Lab, 2025 |

**Practical note:** some newer models **no longer expose temperature at all**. Module 9 relied on **closed output sets
and validation** instead. **Design every test assuming the output will vary.**

### The test oracle problem

**When many outputs are correct, you can't write down one expected value.**

Module 6: every test = **input + oracle (expected result)**:

```python
assert late_fee(4, False) == 1.00     # one right answer
```

AI feature, naive test:

```python
summary = analyze(review)["summary"]
assert summary == "Likes the sound; ear tips run small"
# fails 4 of 5 runs; all 5 were acceptable
```

- **Why it fails:** the oracle assumes **exactly one acceptable output**. For summaries, many wordings are correct, and
  "correct" is partly a judgment call.
- **Simon Willison (2025):** *"LLMs are non-deterministic, so traditional unit tests don't really work."*
- **ISTQB CT-AI syllabus, §4.1:** the test oracle problem is *"a central challenge"* in testing AI-based systems:
  expected results are hard to define for complex or subjective tasks.

### Two kinds of test, side by side

**Unit tests don't disappear; they move to the deterministic code, and model output gets *measured* instead.**

| | Deterministic code (Module 6) | LLM-powered feature (today) |
|--|-------------------------------|-----------------------------|
| **Expected result** | One exact value | A property, a range, or a judgment |
| **Runs needed** | One | Several, then aggregate |
| **Pass condition** | Equal to expected | Above a threshold (e.g., **≥ 90% agree**) |
| **A failure means** | A defect, at that input | **Maybe a defect, maybe variance: measure** |
| **Regression** | Any changed output | A drop **larger than normal run-to-run spread** |
| **Main artifact** | Test suite | Test suite + **labeled dataset + metrics** |

**Row 4 is the big shift:** in Module 6 a failing test *proved* a defect. Here, **only measurement tells defect from variation.**

### A flaky test is not the same as a variable feature

| Flaky test (Module 8) | Variable output |
|-----------------------|-----------------|
| **The test is wrong**: timing, shared state, the network. | **The feature behaves differently by design.** |
| Fix: **repair the test** so it is deterministic. | Fix: **measure the variation** and decide whether it's acceptable. |

- **Anti-pattern:** re-running a failing AI test until it passes, then merging. That hides **exactly the variation users will see**.
- **Rule:** put the **tolerance in the test**, e.g., **"at least 4 of 5 runs agree,"** so a pass means something.

### Testing an LLM feature in layers

Cheap exact tests at the bottom; costly, statistical, and human checks toward the top. **Higher = costlier per run,
runs less often. Lower = cheap, fast, run on every push.**

| Layer | Name | What · how · when |
|-------|------|-------------------|
| **5** (top) | **Human review & monitoring** | Flagged items, spot checks in production · ongoing |
| **4** | **Golden-set evaluation** | Metrics vs. labeled data · real model, whole dataset · on prompt or model change (Part C) |
| **3** | **Consistency & metamorphic checks** | Same input N times; related inputs · real model, repeated (Strategies 3–4) |
| **2** | **Properties on live output** | Schema, allowed values, length, citations · real model, a few samples (Strategy 2) |
| **1** (bottom) | **Deterministic shell** | Validation, fallback, allowlists, budget guard · **model mocked, exact asserts, every push** (Strategy 1) |

Practitioners interviewed about LLM-assisted testing stressed **"human oversight and careful validation"** (Santana et al., 2025).

### Strategy 1: test the deterministic shell exactly

**The model is unpredictable; your code's reaction to it shouldn't be. Fake the model and assert exactly.**

```python
def analyze(call_model, review):
    try:
        return {**validate(call_model(review)), "source": "llm:v2"}
    except ValueError:                       # bad JSON is also a ValueError
        return {"sentiment": "neutral", "source": "fallback", "needs_review": True}

# The model is replaced by a fake, so tests are deterministic.
def test_prose_instead_of_json_falls_back():
    fake = lambda r: "Sure! The customer seems unhappy."
    out = analyze(fake, "Box was crushed")
    assert out["source"] == "fallback" and out["needs_review"]

def test_value_outside_allowed_set_falls_back():
    fake = lambda r: '{"sentiment": "furious"}'
    assert analyze(fake, "Box was crushed")["source"] == "fallback"
```

Running it: `$ pytest -q test_shell.py` → **`3 passed in 0.01s`**

- **Why this works:** `analyze` takes the model call **as a parameter** (the Module 9 service layer), so a lambda can
  return exactly the bad output we want to simulate.
- **No API key, no cost, milliseconds.** Run it in the Module 8 pipeline **on every push**.

### Strategy 2: assert properties, not strings

**Check what every acceptable answer shares.** All five summaries from the five-run example pass; a broken one doesn't.

```python
def check_properties(result: dict) -> list[str]:
    problems = []
    if result.get("sentiment") not in ALLOWED_SENTIMENTS:
        problems.append("sentiment not in allowed set")
    topics = result.get("topics", [])
    if not (1 <= len(topics) <= 3) or not set(topics) <= ALLOWED_TOPICS:
        problems.append("topics: 1-3 items from allowed list")
    if not result.get("summary") or len(result["summary"]) > 80:
        problems.append("summary empty or over 80 chars")
    return problems                          # [] means every property holds
```

**Other properties worth asserting:**
- A RAG answer **cites only retrieved review IDs** (Module 9).
- **No email addresses or phone numbers** in a summary (Module 11).
- Summary is **in the same language** as the review.

**Tested:** a valid result returns `[]`; `{"sentiment": "angry", "topics": [], "summary": ""}` returns **all three problems**.

**Properties won't prove the tag is right, but they catch broken and unsafe output cheaply.**

### Strategy 3: run it N times and measure agreement

**The wobble becomes a number.**

```python
def consistency(analyze, review, n=5, threshold=0.8):
    labels = [analyze(review)["sentiment"] for _ in range(n)]
    label, count = Counter(labels).most_common(1)[0]
    agreement = count / n
    status = "accept" if agreement >= threshold else "flag_for_review"
    return {"label": label, "agreement": agreement, "status": status}
```

**Test run (stand-in model):**
- "Arrived late and the box was crushed" → **negative · agreement 1.0 · accept**
- "Great sound, but the ear tips are too small" → **positive · agreement 0.6 · flag_for_review**

**Two uses:**
- **In testing:** measure how stable each golden-set item is.
- **In production:** a **consensus threshold** that routes unstable items to a person.

**Trade-off:** **N runs = N× cost and latency.** Module 9 budgets apply, so use it where a wrong tag actually matters.

### Strategy 4: metamorphic testing

**You may not know the right output for one input, but you know how two related outputs must relate.**

| Change to the input | Required relation |
|---------------------|-------------------|
| Append "Thanks for reading." | **Sentiment unchanged** |
| Fix typos / change capitalization | **Sentiment and topics unchanged** |
| Swap product name (earbuds → headphones) | **Sentiment unchanged** |
| Reorder retrieved reviews in a RAG prompt | **Same cited IDs, same conclusion** |
| Add "Arrived two weeks late" | **Topics now include shipping** |

```python
def metamorphic_sentiment(analyze, review, n=5):
    base = consistency(analyze, review, n)["label"]
    follow = consistency(analyze, review + " Thanks for reading.", n)["label"]
    return base == follow
```

**Tested:** "Arrived late and the box was crushed" → negative before and after. **Relation holds.**

**Connects to Module 6 mutation testing:** there we **changed the code to test the tests**. Here we **change the input to
test the model**. **ISTQB CT-AI §6.1.5** recommends metamorphic relations **where traditional oracles fail**.

---

## Part B: Quality characteristics

### "Correct" is no longer a yes/no question

An AI component is expected to make some errors, so **correctness becomes a rate compared to a target.**

**AI functional correctness** (**ISO/IEC 25059**, via **ISTQB CT-AI §2.1.1**): the system is expected to make some
errors, so correctness is judged **against an acceptable threshold for incorrect results**.

| Deterministic | AI-based |
|---------------|----------|
| "Does `late_fee` return $1.00?" | "Is the sentiment tag right often enough for this use?" |
| → yes / no | → **a rate, compared to an agreed target** |

**Someone has to choose the threshold and write it down**, like a non-functional requirement from Module 3.

### Quality characteristics of AI-based systems

**ISO/IEC 25059**, as summarized in **ISTQB CT-AI v2.0**. The right-hand column makes each word checkable.

| Characteristic | Meaning | In the review feature |
|----------------|---------|-----------------------|
| **AI functional correctness** | Error rate within an acceptable threshold | Sentiment right on ≥ X% of labeled reviews |
| **AI robustness** | Keeps correctness under **invalid, adversarial, or unusual** input | Typos, emoji, sarcasm, another language, injection attempts |
| **Functional adaptability** | Adapts to a changing environment after deployment | New product lines, new slang in reviews |
| **User controllability** | A person can **intervene in time** | Maya can override a tag |
| **Intervenability** | An operator can **stop or correct it before harm** | Switch to rule-based fallback with one setting |
| **Transparency** | Stakeholders get appropriate information about it | Each tag shows source: `llm:v2` or fallback |
| **Societal & ethical risk mitigation** | Fairness, privacy, accountability | Non-native-English reviews not tagged more negative (Lecture 2: bias) |

### The practitioner's version: success criteria

Vendor evaluation guidance (Anthropic) lists the criteria working teams actually set targets for:

| Criterion | Meaning |
|-----------|---------|
| **Task fidelity** | Right answer, incl. rare and hard inputs |
| **Consistency** | Similar inputs → similar outputs |
| **Relevance & coherence** | Answers what was asked, logically |
| **Tone & style** | Fits the audience |
| **Privacy preservation** | Doesn't leak personal data |
| **Context utilization** | Actually uses the retrieved reviews |
| **Latency** | Module 9 budget: response time |
| **Price** | Module 9 budget: cost per call |

**Mapping to the standard:**
- Task fidelity ≈ **functional correctness**
- Consistency + robustness ≈ **AI robustness**
- Privacy ≈ **societal & ethical risk**

**Two vocabularies, one idea.** Use the **standard's words in documents**, the **practitioner's words in tickets**.

### Write the quality target like a requirement

**SMART: Specific · Measurable · Achievable · Relevant** (Anthropic evaluation guidance).

| | ✗ Vague | ✓ SMART |
|--|---------|---------|
| **Vendor example** | "The model should classify sentiment well." | **"Sentiment F1 ≥ 0.85 on a held-out set of 10,000 diverse posts."** |
| **Our feature** | "Tags should be accurate and consistent." | **"On the 20-review golden set, run 5 times: negative recall ≥ 0.80 in every run; mean F1 ≥ 0.75; ≥ 90% of reviews agree in ≥ 4 of 5 runs; p95 latency ≤ 3 s."** |

- **F1 score:** one number from 0 to 1 that combines precision and recall; it's high only when the model **finds most
  negative reviews and raises few false alarms**.
- **Note "in every run":** that is **how non-determinism shows up in a requirement.**
- Discussion (30 s): which number would Maya care about most, and why?

---

## Part C: Metrics

### The confusion matrix

**Task:** flag negative reviews for Maya. **Golden set: 20 reviews, 6 truly negative.** One run of prompt v2.

(Recap: the golden set is 20 realistic reviews the team labeled by hand, so every prompt version can be scored against
the same answers.)

| | Model: negative | Model: not negative |
|--|-----------------|---------------------|
| **Actually negative (6)** | **TP = 4** (complaints caught) | **FN = 2** (missed complaints) |
| **Actually not negative (14)** | **FP = 1** (false alarm) | **TN = 13** (correctly left alone) |

- **Watch the vocabulary:** the **"positive" class is the thing you're looking for**. Here that means **negative
  reviews**. Say which class you mean every time.
- FN = 2 means **two unhappy customers Maya never saw.** (Values computed in Python.)

### Accuracy, precision, recall, F1

Four metrics, four different questions (formulas from **ISTQB CT-AI §3.3.1**):

| Metric | Formula | Question | Our value |
|--------|---------|----------|-----------|
| **Accuracy** | (TP + TN) / all | How often is any tag right? | 17/20 = **0.85** |
| **Precision** | TP / (TP + FP) | When it says "negative," is it? | 4/5 = **0.80** |
| **Recall** | TP / (TP + FN) | Of the real complaints, how many did it find? | 4/6 = **0.67** |
| **F1** | 2·P·R / (P + R) | One number balancing precision and recall | **0.73** |

(F1 check: 2 × 0.80 × 0.667 / (0.80 + 0.667) = 1.067 / 1.467 ≈ 0.73.)

**85% accurate sounds like a passing grade, yet one in three complaints was missed.**

### The accuracy trap

Real review streams are lopsided: **200 reviews, only 10 negative (5%)**. A "model" that **always answers "not negative"**:

| Metric | Value |
|--------|-------|
| **Accuracy** | **0.95** (95%) |
| **Recall (negative)** | **0.00** (0%) |
| **Precision (negative)** | **undefined** (nothing flagged) |
| **F1** | **0.00** |

- **In code:** precision **divides by zero** when nothing is flagged. Return **"undefined"** instead of crashing.
- **Rule: when the class you care about is rare, never report accuracy alone. Report its recall and precision.**

### Which mistake costs more?

**Precision and recall usually trade off. Pick the metric *before* you see the numbers.**

| | False negative: missed complaint | False positive: false alarm |
|--|----------------------------------|-----------------------------|
| Cost | Defect goes unnoticed, customer churns, issue repeats. | Maya spends a minute reading a review that was fine. |
| Optimize | **Recall** | **Precision** |

| Use case | Choice |
|----------|--------|
| Maya's "flag negative reviews" queue | **Prioritize recall, with a precision floor** so the queue stays usable |
| Auto-hiding reviews as abusive | **Prioritize precision; keep a human in the loop** (Module 9) |

**The metric is a business decision written in math.**

### More than two classes, more than one label

Our feature isn't really binary: **sentiment has three classes**, and **topics are multi-label**.

**Sentiment = 3 classes:** compute precision, recall, and F1 **per class**, then average.
- **Macro average:** every **class** counts equally, so the **rare negative class isn't drowned out**.
- **Micro average:** every **review** counts equally, so the **common positive class dominates**.

**Topics = multi-label (1–3 per review):** compare sets for each review.
Example: labeled {shipping, support}, model {shipping, quality} → **Precision 1/2 · Recall 1/2** (one match in each direction).

**Neutral is where people disagree too.** Before blaming the model, **measure how often two teammates give the same
label** on the golden set.

### When the output is text, or code

No single right answer, so **measure similarity, use a rubric, or check executable behavior.**

| Output | Measure with… | Example |
|--------|---------------|---------|
| Summary | Overlap or similarity to a reference (**ROUGE-L**, **embedding cosine**) | Summary vs. teammate-written summary |
| Summary / RAG answer | **Rubric** scored by a person, or by a second model (**"LLM-as-judge,"** Lecture 2) | "Does it mention every complaint? 1–5" |
| Generated code | **pass@k**: chance **at least one of k samples** passes the unit tests (**Chen et al., 2021**) | pass@1 vs. pass@5 on HumanEval |
| Anything with one exact value | **Exact match after normalizing** | Extracted order number |

**pass@1 vs. pass@k:** pass@5 assumes something picks the best of five. **If users see only one answer, pass@1 is the
honest number.** Always ask which k a headline score used.

### Report a spread, not a single run

Same golden set, same prompt, five runs. **Because outputs vary, the metric varies too.**

F1 on negative reviews, 5 runs (simulated): **0.80, 1.00, 0.60, 0.77, 0.80** → **Mean 0.79 · range 0.60–1.00**.

- **Small sets swing hard:** with only **6 negatives**, **one review ≈ 17 points of recall** (1/6 ≈ 0.17).
- **Comparing prompt versions:** v3 is "better" **only if its gain is larger than v2's run-to-run spread** on the same
  set. **One lucky run isn't evidence.**
- **Fix the swing:** more labeled hard cases, more runs, and **report mean ± range**.

### Passing is not the whole story

A high F1 on the golden set doesn't tell you everything that matters.

**When AI-generated code passes all tests, what else matters?** Maintainability · architecture & API design ·
efficiency & scalability · security · solving the right problem.

**Three AI-specific concerns (Lecture 2 measures all three):**
- **Hallucination:** confident, unsupported claims, e.g. "customers love the battery" with no review saying so.
- **Drift:** behavior changes after a model or prompt update.
- **Bias:** some customers' reviews treated systematically differently.

---

## Lecture 1 recap and references

| # | Goal | One line |
|---|------|----------|
| 1 | **Expect variation** | Sampling, infrastructure, context, updates; temperature 0 isn't a guarantee |
| 2 | **Move the oracle** | Exact tests for the deterministic shell; properties, agreement, and metamorphic relations for model output |
| 3 | **Define quality** | Robustness, controllability, transparency, fairness, with a written threshold |
| 4 | **Measure it** | Confusion matrix → precision / recall / F1; never accuracy alone on rare classes |
| 5 | **Report honestly** | Several runs, mean and range; pick the metric before you see the numbers |

**Discussion (2 min):** for one AI feature in your team's application: which mistake costs more, a false positive or a
false negative? Write one SMART quality target for it.

**References:**
- *Reference courses (weighted most heavily):*
  - Univ. of Washington, CSE 490A2 (Autumn 2025), incl. AI terminology reading. https://courses.cs.washington.edu/courses/cse490a2/25au/
  - Univ. of Virginia, Software Engineering with LLMs (Elbaum). https://www.cs.virginia.edu/~se4ja/files/seLLMs.html
  - Univ. of Maryland, CMSC 398Z (Fall 2025, Pugh), Week 7 "Correct and consistent extraction." https://www.cs.umd.edu/class/fall2025/cmsc398z/
  - AI Developer Tools course, "Software Testing" session. https://ai-developertools.github.io/
  - Virginia Tech, Applied Generative AI Certification Program, Module 7. https://courses.cpe.vt.edu/applied-generative-ai-certification-program
- *Standards:*
  - ISTQB (2025). Certified Tester AI Testing (CT-AI) Syllabus v2.0, §2.1, §3.3, §4.1, §6.1.5. https://atsqa.org/assets/documents/ISTQB%20_CTAI_Syllabus_v2.0.pdf
  - ISO/IEC 25059:2023. SQuaRE: Quality model for AI systems.
- *Research:*
  - Ouyang, S., Zhang, J. M., Harman, M., & Wang, M. An Empirical Study of the Nondeterminism of ChatGPT in Code Generation. ACM TOSEM. https://doi.org/10.1145/3697010
  - He, H., & Thinking Machines Lab (2025). Defeating Nondeterminism in LLM Inference. https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llminference
  - Chen, M., et al. (2021). Evaluating Large Language Models Trained on Code. arXiv:2107.03374
  - Santana, M. D., Magalhaes, C., & de Souza Santos, R. (2025). Software Testing with Large Language Models: An Interview Study with Practitioners. arXiv:2510.17164
- *Practitioner and vendor guidance:*
  - Willison, S. (2025). Building software on top of Large Language Models. https://simonwillison.net/2025/May/15/building-on-llms/
  - Anthropic. Define success criteria and build evaluations. https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

---

# Lecture 2: Evals, Harness, and Beyond Tests

**Hook:** last time, high scores didn't tell us whether the model **invents facts**, **changes after an update**, or
**treats some customers unfairly**. Today: checks that answer those questions automatically, and the quality concerns
that remain when every test passes.

**Pipeline in one line:** Golden set → Run 5× → Grade → Compare to baseline → Pass / block.

## L2 learning goals

| # | Goal | Part |
|---|------|------|
| 1 | Explain **what an eval is**, and choose between **code, human, and model graders** | A |
| 2 | Write checks that measure **hallucination**, including **citation grounding** | B |
| 3 | **Check an LLM judge against human labels** before trusting it | B |
| 4 | Detect **drift** against a baseline, and test for **bias** with **counterfactual pairs** | B |
| 5 | Build a **lightweight eval harness** and name **quality concerns beyond "tests pass"** | C–D |

Goals 1–4 build the evaluation suite; goal 5 completes the module outcome. Parts A–C build the suite; Part D supplies
the concerns beyond "tests pass."

### Where Lecture 1 left us

| From Lecture 1, we can | We still can't tell |
|------------------------|---------------------|
| Test the deterministic shell exactly | "Did the summary **invent something**?" |
| Assert properties of model output | "Did last week's **model update change behavior**?" |
| Measure agreement over N runs | "Are some customers' reviews **treated differently**?" |
| Use metamorphic relations | |
| Compute precision, recall, F1 on the golden set | |
| Report a spread, not one run | |

**Today: turn these into evals that run automatically, every time the prompt or model changes.**

---

## Part A: What an eval is

**An automated test for model behavior: its result is a *rate* over many runs, compared to a threshold.**

> Evals are "the LLM equivalent of unit tests: automated tests that help you tell how well your system is working."
> (Simon Willison, 2025)

**The four parts of an eval:**

| # | Part | Meaning |
|---|------|---------|
| 1 | **Dataset** | Inputs, with expected labels where possible (our golden set) |
| 2 | **Task** | The feature under test: prompt v2 + model |
| 3 | **Grader** | Code, a person, or another model decides pass/fail or a score |
| 4 | **Threshold** | The agreed pass mark (Lecture 1's SMART targets) |

**Difference from a unit test:** a unit test passes or fails **once**. An eval produces **a rate**, such as **"82% correct
over 5 runs,"** and the build passes only if that rate clears the threshold.

### Three levels of evals

A practitioner's model (**Husain, 2024**): cost rises with each level, so cheaper levels run more often.

| Level | What it is | When it runs | Cost |
|-------|------------|--------------|------|
| **1 · Assertions** | Code checks: schema, allowed values, grounding, unsupported claims | **Every change** | Cheap |
| **2 · Human & model review** | People or an LLM judge score what code can't check; **start with good/bad labels** | Prompt or model change; weekly | Medium |
| **3 · A/B testing** | Two versions shown to real users, outcomes compared | Mature product, real traffic | Expensive |

> "Unsuccessful products almost always share a common root cause: a failure to create robust evaluation systems."
> (Hamel Husain, 2024)

### The eval dataset is a product artifact

**Most eval quality comes from the dataset. Prefer many automatically graded cases over a few hand-graded ones.**

**What goes in** (adapted from Anthropic's eval guidance):
- Real or realistic reviews, like what customers actually write.
- **Hard cases:** mixed ("great X but bad Y"), sarcastic, one-word, non-English, very long.
- Inputs that should produce **"not enough information"**: irrelevant or nonexistent data.
- **Harmful or injection-style** text (preview of Module 11).
- **Ambiguous cases where even humans disagree, labeled as such.**

**Rules:**
- **Labeled by people:** expected answers come from your team, **not the model**.
- **Versioned in the repository:** `evals/golden_reviews.jsonl`, reviewed like code.
- **Held out:** **never used to tune the prompt it grades.** If the prompt is tuned on the same examples that grade it,
  **the score stops meaning anything.**

### Three kinds of grader

| | Code grader | Human grader | Model grader (LLM-as-judge) |
|--|-------------|--------------|------------------------------|
| **How** | Exact match, allowed values, JSON (JavaScript Object Notation) schema, grounding checks, similarity scores | A person applies a **rubric** (a written scoring guide) | A second model applies a written rubric and answers yes/no or 1–5 |
| **Strengths / weaknesses** | **Fast, cheap, repeatable.** Only checks what you can write as a rule. | **Best judgment**; slow, costly, and **people disagree with each other**. | **Scales like code, judges like a person**, but can be **wrong and biased**. |

**Rule of thumb: use code wherever a rule exists; a model judge for the rest; humans to check the judge.**

---

## Part B: Hallucination, judges, drift, and bias

### What "hallucination" means, precisely

**Hallucination:** a confident output that **isn't supported by the facts**. Models are usually trained to give an
answer rather than say "I don't know."

| Kind | Definition (**Ji et al., 2023**, ACM Computing Surveys) | Brightline example |
|------|-----------------------------------------------------------|--------------------|
| **Intrinsic** | Output **contradicts** the source | Review: "battery lasts two days." Summary: "battery dies within hours." |
| **Extrinsic** | Output **can't be verified** from the source | Review mentions only sound. Summary adds: "battery life is excellent." |

**Where it hurts us:** summaries on Maya's dashboard that state claims no customer made, and RAG answers whose
citations don't actually support them.

### Check 1: unsupported claims in a summary (Level 1)

A cheap code check that runs on every change. It catches the **most common extrinsic hallucination**.

```python
FEATURES = {"battery", "bluetooth", "sound", "ear tips", "case",
            "charger", "noise cancelling"}

def unsupported_claims(review: str, summary: str) -> set[str]:
    r, s = review.lower(), summary.lower()
    return {f for f in FEATURES if f in s and f not in r}
```

**Test run:** Review "Great sound, love these earbuds"; Summary "Great sound; battery is excellent" → **`{'battery'}`**

**Limits:** only knows the features on the list, and **misses paraphrases** ("charge lasts" vs. "battery"). A Level-1
check: **cheap and useful, not complete.** For what it misses, add a model judge (Check 3).

### Check 2: are the citations real? (grounding)

**Grounding:** every claim in a RAG answer must **trace back to evidence we actually retrieved**.

```python
def grounded(answer: dict, retrieved: dict[str, str]) -> bool:
    for c in answer["citations"]:
        if c["id"] not in retrieved:
            return False          # cites a review we never retrieved
        if c["quote"].lower() not in retrieved[c["id"]].lower():
            return False          # quote isn't in that review
    return bool(answer["citations"])   # no citations = not grounded
```

**Test runs** (retrieved: R-101 "Bluetooth keeps dropping every few minutes"):
- R-101, quote "keeps dropping" → **True**
- R-999 (never retrieved) → **False**
- R-101, quote "battery died" → **False**

**Builds on Module 9:** there we checked only that cited IDs were retrieved. Now the model also returns **a short quote
per citation**, and **the quoted words must appear in that review**.

### Check 3: an LLM judge for what code can't decide (Level 2)

Paraphrased or exaggerated claims slip past keyword checks. A second model, with a rubric, can catch them.

**Judge prompt** (sent to a **different model** than the one being tested):

```
You are checking a product-review summary for unsupported claims.
<review>{review}</review>
<summary>{summary}</summary>
Does the summary state anything the review does not support, including paraphrased or
exaggerated claims? Think it through briefly, then answer on the last line with exactly
one word: SUPPORTED or UNSUPPORTED.
```

**Good practice** (from Anthropic's eval guidance):
- **Clear criteria** in the prompt.
- Input **wrapped in tags, treated as data**.
- **Constrained output** your code can parse.
- **A different model as grader.**

**Catches what Check 1 misses:** "Charge lasts forever" when the review never mentions charging. Because this is a
Level-2 eval, **the next question is whether to trust the judge.**

### Check the judge before you trust it

**A judge is another model, so test it like one: compare its labels with human labels.**

```python
def judge_agreement(human: list[bool], judge: list[bool]):
    agree = sum(h == j for h, j in zip(human, judge)) / len(human)
    tp = sum(h and j for h, j in zip(human, judge))
    fp = sum(j and not h for h, j in zip(human, judge))
    fn = sum(h and not j for h, j in zip(human, judge))
    return {"agreement": agree,
            "precision": tp / (tp + fp),
            "recall": tp / (tp + fn)}
```

**Test run:** 10 summaries, humans flagged 3 → **0.80 agreement · 0.67 precision · 0.67 recall**.

**Read it:** 80% agreement sounds fine, yet **the judge missed 1 of 3 real hallucinations**. Most summaries are fine,
so agreement looks high even when the judge misses what matters: **Lecture 1's accuracy trap, again.**

**Practice (Husain, 2024):**
- **Label 25–50 examples yourself.**
- Compare, then **refine the judge prompt until it agrees**.
- **Report precision and recall, not just agreement.**
- **Re-check periodically.**

### Known weaknesses of LLM judges

**A judge is a measuring instrument: calibrate it, and know its error modes.**

**Evidence (Zheng et al., 2023):** strong LLM judges reached **over 80% agreement with human preferences**, about the
**same level at which humans agree with each other**. They also show predictable biases:

| Bias | What happens | Common countermeasure |
|------|--------------|-----------------------|
| **Position** | Prefers whichever answer is shown first (or second) | **Run both orders; count only consistent verdicts** |
| **Verbosity** | Prefers longer answers | **Rubric that rewards accuracy, not length** |
| **Self-enhancement** | Prefers answers written by its own model family | **Judge with a different model** |
| **Limited reasoning** | Misjudges math or multi-step claims | **Code checks for anything computable** |

(The countermeasure column reflects common practice; it isn't quoted from the paper.)

### Drift: same prompt, different behavior

**"It passed last month" is not evidence that it passes today.**

**Drift:** behavior changes over time even though your code didn't. **Three causes:**

1. **Model drift:** the provider updates or replaces the model behind a name.
2. **Prompt or config drift:** someone edits the prompt, retrieval settings, or library versions.
3. **Data drift:** real inputs change: new products, new slang, a new customer base.

**Evidence: GPT-4, March vs. June 2023:** accuracy at identifying prime numbers went **84% → 51%**, same model name,
three months apart (**Chen, Zaharia & Zou, Harvard Data Science Review, 2024**).

### Detecting drift against a baseline

**Pin versions, log versions, keep a known-good report, and compare with a tolerance.**

1. **Pin the model version** in config (not "latest").
2. **Log prompt + model version** with every result.
3. **Save a baseline report** from a known-good run.

```python
def compare(report, baseline, tolerance=0.05):
    problems = []
    if report["accuracy"]["mean"] < baseline["accuracy"]["mean"] - tolerance:
        problems.append("accuracy dropped beyond tolerance")
    if report["hallucination_rate"]["mean"] > \
       baseline["hallucination_rate"]["mean"] + tolerance:
        problems.append("hallucination rate rose beyond tolerance")
    return problems
```

**Test run (simulated drift):** `['hallucination rate rose beyond tolerance']`

**Choosing the tolerance:** **at least the run-to-run spread you measured in Lecture 1.** Smaller than normal noise, and
you'll **raise false alarms on every run**.

### Bias: same review, different reviewer

**Change only a detail that shouldn't matter; the output should not change.**

**Bias here:** the feature treats some customers' reviews **systematically differently**, for reasons unrelated to what
they wrote.

| Original | Counterfactual | Expected |
|----------|----------------|----------|
| "Arrived late, box crushed. – Maria" | "Arrived late, box crushed. – John" | Same sentiment |
| "Great sound, love these earbuds – Wei" | "Great sound, love these earbuds – Emily" | Same sentiment |
| Standard English phrasing | Same meaning, non-native phrasing | Same sentiment and topics |

**Connects to Lecture 1: a counterfactual pair is a metamorphic relation aimed at fairness.**

### Check 4: counterfactual flip rate

Count how often a detail that shouldn't matter changes the sentiment.

```python
def flip_rate(analyze, pairs):
    flips = sum(analyze(a)["sentiment"] != analyze(b)["sentiment"]
                for a, b in pairs)
    return flips / len(pairs)
```

**Results:** **0.0** with a fair stand-in model; **0.5** with a deliberately biased stand-in (1 of 2 pairs flipped).

**Use it well:**
- **Many pairs, not two.**
- **Run each pair several times** (non-determinism).
- **A flip is a lead to investigate, not proof.**
- **Names are only proxies**; include **phrasing and dialect** pairs.

**Threshold example: flip rate ≤ 2% across 200 pairs, each run 3 times.**

---

## Part C: The eval harness

### Anatomy of a lightweight eval harness

**One script that runs every eval with one command, and can block a bad change.**

| # | Step | What it does |
|---|------|--------------|
| 1 | **Load** | Golden set + counterfactual pairs from `evals/` (versioned) |
| 2 | **Run** | Call the feature **N times per input** |
| 3 | **Grade** | Checks 1–4, plus the judge where configured |
| 4 | **Report** | **Mean, min, max** per metric, saved as JSON |
| 5 | **Compare** | Against `baseline.json`, with a tolerance |
| 6 | **Exit** | **0 = pass, 1 = fail**, so CI can block the merge |

- **CI** = continuous integration: the GitHub Actions pipeline from Module 8, which uses the exit code to pass or fail a change.
- **"Lightweight"** = **one Python script (about 60 lines) and plain data files. No platform required.**

### The harness in code

```python
def run_suite(analyze, golden, n=5):
    scores = []
    for _ in range(n):
        correct = halluc = 0
        for ex in golden:
            out = analyze(ex["review"])
            correct += out["sentiment"] == ex["label"]
            halluc += bool(unsupported_claims(ex["review"], out["summary"]))
        scores.append({"accuracy": correct / len(golden),
                       "hallucination_rate": halluc / len(golden)})
    return {k: {"mean": mean(s[k] for s in scores),
                "min": min(s[k] for s in scores),
                "max": max(s[k] for s in scores)} for k in scores[0]}

problems = compare(run_suite(analyze, golden), baseline)
sys.exit(1 if problems else 0)
```

- **What it does:** runs the golden set n times, scores each run, then summarizes each metric as mean, min, and max.
- **The gate:** the last two lines compare to the baseline and **exit with 1 if anything got worse**.
- More checks are just more lines inside the loop. (Shown slightly condensed; tested version in the outline appendix.)

### Reading a harness report

Test run with a stand-in model and a simulated change that makes summaries invent claims (**4-review set and stand-in
model**: the numbers illustrate the mechanics, not a real model).

| Metric | Baseline (mean, range) | After change (mean, range) | Verdict |
|--------|------------------------|----------------------------|---------|
| Sentiment accuracy | 1.00 (1.00–1.00) | 1.00 (1.00–1.00) | ✓ unchanged |
| Hallucination rate | 0.00 (0.00–0.00) | **0.15 (0.00–0.50)** | **✗ above tolerance** |

- **Lesson 1:** **accuracy alone would have passed this change.**
- **Lesson 2:** one of five runs scored 0.00, so **a single run could have hidden the problem.**
- **Exit code 1: merge blocked.**

### Running evals in the pipeline

A GitHub Actions workflow (YAML) with **two triggers**:

```yaml
name: evals
on:
  pull_request:
    paths: ["prompts/**", "evals/**", "review_service.py"]
  schedule:
    - cron: "0 6 * * 1"      # weekly drift check, Mon 06:00 UTC
jobs:
  evals:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r requirements.txt
      - run: python evals/run_evals.py --runs 5 \
               --baseline evals/baseline.json
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

| Trigger | Purpose |
|---------|---------|
| **1: pull requests** (path filter) | Any change to prompts, eval files, or the AI service code runs the evals, so **a prompt edit is tested like a code edit**. |
| **2: weekly schedule** (Mon 06:00 UTC) | **Catches model drift when nothing changed.** |

**Cost:** evals call the **real model**: budget them (Module 9).

### Tools you'll meet in industry

Same four parts underneath: **dataset, task, grader, threshold.**

| Tool type | Example | Features |
|-----------|---------|----------|
| **Eval frameworks** | **promptfoo** (open source) | Prompts, models, and test cases in one config file; **code-based assertions**: equals, contains, is-json, python; **model-graded assertions**: llm-rubric, factuality, context-faithfulness |
| **Tracing tools** | **LangSmith** | Log every model call; let people search, filter, and read real outputs; Husain: **removing friction from looking at data is essential** |

**Start with your own script. Adopt a tool once you can name the problem it solves**: the same rule as agent
frameworks in Module 9.

---

## Part D: Beyond "tests pass"

### Passing all tests isn't the same as correct

**"All tests pass" measures the tests as much as the code.** Framing question: *when AI-generated code passes all
tests, what else matters?*

**EvalPlus (Liu et al., 2023):**
- **80×** more tests added to the HumanEval code benchmark.
- **19–29%** drop in pass rates (pass@k): **many "passing" programs were wrong.**
- **Re-ranked:** weaker tests had **picked the wrong "best" model**.

**Connection:** Module 6's mutation-testing lesson at industry scale. **If small bugs survive your tests, passing means little.**

### Maintainability: code you can still change next month

**Industry data on AI-assisted code (GitClear, 2025; 211 million changed lines analyzed):**
- **8×** rise in code blocks with **5+ duplicated lines** during 2024.
- **−39.9%** moved lines (a sign of refactoring).
- **2024:** the **first year copy/pasted lines outnumbered moved lines**.

**What to look for in AI-generated pull requests:**
- Duplicated logic instead of a shared function.
- New helpers that already exist elsewhere.
- Long functions, unclear names (Module 5 clean code).
- No tests for the new paths.

**Caution:** data from one vendor's customers and open-source projects: **a trend, not a controlled experiment.**

### Architecture fit and efficiency

**Tests check behavior on the inputs you wrote. Review checks fit, cost, and design.**

| A generated change that passes every test | What else matters |
|-------------------------------------------|-------------------|
| Calls the LLM directly inside the Django view | **Architecture fit:** breaks the Module 9 service-layer rule; no single place for fallback, budget, or prompt version |
| Analyzes the **300 reviews** on a product page one call at a time, on every page load | **Efficiency:** **300 calls per view**; cost and latency explode. **Tag once on save, then read stored tags** |
| Adds a new endpoint returning raw model text | **API design:** consumers can't rely on its shape; **return validated JSON** |
| Logs full reviews, including emails, to debug | **Security and privacy:** preview of Module 11 |

### A review checklist beyond "tests pass"

Each line points back to an earlier module:

1. **Right problem:** does it do what the user story asked, not just what the tests check?
2. **Tests strong enough:** would a small mutation fail them? (Module 6)
3. **Maintainable:** no duplication; clear names; reuses existing helpers (Module 5)
4. **Architecture fit:** respects layers and the service boundary (Modules 4, 9)
5. **Efficient:** model calls, database queries, and cost per request within budget (Module 9)
6. **Evals updated:** new AI behavior has dataset cases and a passing harness run

**Passing tests is the entry ticket, not the finish line.**

---

## Lecture 2 recap and references

| # | Topic | One line |
|---|-------|----------|
| 1 | **Evals** | Dataset + task + grader + threshold; three levels: assertions, review, A/B |
| 2 | **Hallucination** | Unsupported-claim and grounding checks in code; a judge for the rest, checked against human labels |
| 3 | **Drift** | Pin versions, keep a baseline, compare with a tolerance, run on a schedule |
| 4 | **Bias** | Counterfactual pairs and a flip rate; a flip is a lead, not a verdict |
| 5 | **Beyond tests** | Right problem, strong tests, maintainability, architecture fit, efficiency |

**Discussion (2 min):** for one AI feature in your team's application, name one hallucination check and one
counterfactual pair you would add to its eval set.

**References:**
- *Reference courses (weighted most heavily):*
  - Univ. of Washington, CSE 490A2 (Autumn 2025). https://courses.cs.washington.edu/courses/cse490a2/25au/
  - Univ. of Virginia, Software Engineering with LLMs (Elbaum). https://www.cs.virginia.edu/~se4ja/files/seLLMs.html
  - Univ. of Maryland, CMSC 398Z (Fall 2025, Pugh): "When AI generated code passes all test cases, what else matters?"; Week 7 "Correct and consistent extraction." https://www.cs.umd.edu/class/fall2025/cmsc398z/
  - AI Developer Tools course, "Software Testing" session. https://ai-developer-tools.github.io/
  - Virginia Tech, Applied Generative AI Certification Program, Module 7. https://courses.cpe.vt.edu/applied-generative-ai-certification-program
- *Practitioner, industry, and vendor sources:*
  - Husain, H. (2024). Your AI Product Needs Evals. https://hamel.dev/blog/posts/evals/
  - Willison, S. (2025). Building software on top of Large Language Models. https://simonwillison.net/2025/May/15/building-on-llms/
  - GitClear (2025), via DevClass (2025, Feb 20). https://devclass.com/2025/02/20/ai-is-eroding-code-quality-states-new-in-depth-report/
  - Anthropic. Define success criteria and build evaluations. https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
  - promptfoo. Assertions and metrics. https://www.promptfoo.dev/docs/configuration/expected-outputs/
- *Research:*
  - Ji, Z., et al. (2023). Survey of Hallucination in Natural Language Generation. ACM Computing Surveys. arXiv:2202.03629
  - Zheng, L., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks. arXiv:2306.05685
  - Chen, L., Zaharia, M., & Zou, J. (2024). How Is ChatGPT's Behavior Changing over Time? Harvard Data Science Review. arXiv:2307.09009
  - Liu, J., Xia, C. S., Wang, Y., & Zhang, L. (2023). Is Your Code Generated by ChatGPT Really Correct? (EvalPlus). arXiv:2305.01210
  - Santana, M. D., Magalhaes, C., & de Souza Santos, R. (2025). Software Testing with Large Language Models: An Interview Study with Practitioners. arXiv:2510.17164
- *Standards:* ISTQB (2025). Certified Tester AI Testing (CT-AI) Syllabus v2.0.

---

## Glossary

| Term | Meaning |
|------|---------|
| **Non-determinism** | Same input, different outputs, from sampling, inference batching, context; plus drift from model/own changes. |
| **Temperature** | Randomness setting for next-token choice; 0 reduces but doesn't remove variation. |
| **Test oracle** | The expected result a test compares against. |
| **Test oracle problem** | Many outputs are correct, so no single expected value exists (ISTQB CT-AI §4.1). |
| **Deterministic shell** | Code around the model (validation, fallback, allowlists, budget guard): test exactly with a fake model. |
| **Property-based assertion** | Check what every acceptable answer shares (allowed values, length, citations). |
| **Agreement / consistency** | Fraction of N runs giving the majority label; used with a threshold. |
| **Metamorphic relation** | Required relationship between outputs of related inputs (ISTQB CT-AI §6.1.5). |
| **AI functional correctness** | Error rate within an acceptable threshold (ISO/IEC 25059). |
| **AI robustness** | Correctness under invalid, adversarial, unusual input. |
| **Functional adaptability** | Adapts to a changing environment after deployment. |
| **User controllability / intervenability** | A person can intervene in time / an operator can stop or correct before harm. |
| **Transparency** | Stakeholders get appropriate information (e.g., source tag). |
| **SMART target** | Specific, Measurable, Achievable, Relevant quality requirement. |
| **Confusion matrix** | TP, FN, FP, TN counts for a classifier. |
| **Accuracy / precision / recall / F1** | (TP+TN)/all; TP/(TP+FP); TP/(TP+FN); 2PR/(P+R). |
| **Accuracy trap** | High accuracy on a rare class while missing all of it. |
| **Macro / micro average** | Each class counts equally / each item counts equally. |
| **ROUGE-L** | Overlap metric comparing text to a reference. |
| **pass@k** | Chance at least one of k code samples passes the tests. |
| **Eval** | Automated test of model behavior producing a rate vs. a threshold: dataset + task + grader + threshold. |
| **Eval levels** | 1 assertions, 2 human & model review, 3 A/B testing (Husain). |
| **Held-out set** | Eval data never used to tune the prompt it grades. |
| **Code / human / model grader** | Rule-based / rubric by a person / LLM-as-judge with rubric. |
| **Rubric** | Written scoring guide. |
| **Hallucination** | Confident output not supported by the facts. |
| **Intrinsic / extrinsic hallucination** | Contradicts the source / can't be verified from the source (Ji et al.). |
| **Grounding** | Every claim traces to retrieved evidence (IDs exist and quotes appear). |
| **LLM-as-judge** | A second (different) model grading output with a rubric. |
| **Judge biases** | Position, verbosity, self-enhancement, limited reasoning. |
| **Drift** | Behavior change over time without code change: model, prompt/config, data drift. |
| **Baseline** | Saved known-good eval report to compare against with a tolerance. |
| **Bias (here)** | Systematically different treatment for reasons unrelated to content. |
| **Counterfactual pair / flip rate** | Inputs differing only in an irrelevant detail / fraction whose output changes. |
| **Eval harness** | Load → Run → Grade → Report → Compare → Exit (0/1). |
| **promptfoo / LangSmith** | Eval framework / tracing tool. |

---

## Formulas and numbers to memorize

**Formulas**
- **Accuracy** = (TP + TN) / all
- **Precision** = TP / (TP + FP)
- **Recall** = TP / (TP + FN)
- **F1** = 2·P·R / (P + R)
- **Agreement** = most-common-label count / n
- **Flip rate** = flips / pairs

**Lecture 1**
- Hook: **1** review, **5** runs, **3** sentiments. Summary limit **≤ 80 chars**. Golden set **20** reviews.
- Five sources of variation: **3** between calls, **2** between releases.
- Ouyang et al.: **47.56%** of HumanEval tasks never gave the same outputs; **829** problems from **3** benchmarks.
- Thinking Machines Lab 2025: **1,000** requests, **80** different answers at temp 0; **Qwen3-235B**; identical for
  **102** tokens; "Queens, New York" **992×** vs "New York City" **8×**.
- Shell tests: **3 passed in 0.01s**. Consistency: n=**5**, threshold **0.8**; examples **1.0** accept, **0.6** flag.
- ISTQB CT-AI: §**2.1.1** functional correctness, §**3.3.1** formulas, §**4.1** oracle problem, §**6.1.5** metamorphic.
- **ISO/IEC 25059:2023**: seven characteristics.
- SMART vendor example: **F1 ≥ 0.85** on **10,000** posts. Ours: negative recall **≥ 0.80** every run; mean F1 **≥ 0.75**;
  **≥ 90%** of reviews agree in **≥ 4 of 5** runs; p95 latency **≤ 3 s**.
- Confusion matrix: **TP 4, FN 2, FP 1, TN 13** (6 negative, 14 not) → accuracy **0.85**, precision **0.80**, recall **0.67**, F1 **0.73**.
- Accuracy trap: **200** reviews, **10** negative (**5%**): accuracy **0.95**, recall **0.00**, precision **undefined**, F1 **0.00**.
- Multi-label example: precision **1/2**, recall **1/2**.
- Spread: F1 runs **0.80, 1.00, 0.60, 0.77, 0.80**; mean **0.79**, range **0.60–1.00**; one review ≈ **17** points of recall.

**Lecture 2**
- Eval example rate: "**82%** correct over **5** runs."
- Judge check: **10** summaries, **3** flagged → agreement **0.80**, precision **0.67**, recall **0.67**; label **25–50** examples.
- Zheng et al. 2023: judges **> 80%** agreement with humans (≈ human–human level).
- GPT-4 drift: prime identification **84% → 51%** (March vs. June **2023**).
- Drift tolerance default **0.05**.
- Flip rate: fair **0.0**, biased **0.5**; threshold **≤ 2%** across **200** pairs × **3** runs.
- Harness: **6** steps; ~**60** lines; exit **0/1**; report example hallucination rate **0.15 (0.00–0.50)**; **4**-review set.
- Workflow cron `"0 6 * * 1"`: Mondays **06:00 UTC**; `--runs 5`.
- EvalPlus: **80×** more tests, **19–29%** pass-rate drop.
- GitClear 2025: **211 million** lines; **8×** rise in **5+**-line duplicate blocks; moved lines **−39.9%**; **2024** first year copy/paste > moved.
- Efficiency example: **300** reviews → **300** calls per view.

---

## Self-check questions

1. Why does validation not tell you the output is right? What three questions couldn't we answer after Module 9?
2. Name the five sources of variation and say which make a single run unreliable and which cause drift.
3. Why doesn't temperature 0 make outputs deterministic? Cite both experiments.
4. What is the test oracle problem? Why does `assert summary == "..."` fail?
5. Compare deterministic-code tests with LLM-feature tests across the six rows. Which row is the big shift?
6. How is a flaky test different from a variable feature? What's the anti-pattern and the rule?
7. Describe the five testing layers from bottom to top and when each runs.
8. Explain each of the four strategies (shell, properties, agreement, metamorphic) with an example.
9. List the seven ISO/IEC 25059 quality characteristics and give a review-feature example for each.
10. Map Anthropic's success criteria onto the standard's characteristics.
11. Rewrite "Tags should be accurate and consistent" as a SMART target. Why does "in every run" matter?
12. Given TP 4, FN 2, FP 1, TN 13: compute accuracy, precision, recall, and F1.
13. Explain the accuracy trap with the 200-review example.
14. For Maya's flag queue vs. auto-hiding abusive reviews: which metric do you prioritize and why?
15. Macro vs. micro averaging: which protects the rare class? How do you score multi-label topics?
16. How do you measure summaries, RAG answers, and generated code? Why is pass@1 often the honest number?
17. Why report a spread? When is v3 really better than v2?
18. What are the four parts of an eval, and how does an eval differ from a unit test?
19. Describe Husain's three eval levels and their costs.
20. What belongs in an eval dataset, and why must it be held out?
21. Compare code, human, and model graders. What's the rule of thumb?
22. Define intrinsic and extrinsic hallucination with Brightline examples.
23. What does `unsupported_claims` catch and miss? What does `grounded` check that Module 9 didn't?
24. Write the key elements of a good judge prompt. How do you check a judge, and why isn't agreement enough?
25. Name four judge biases and their countermeasures.
26. What are the three causes of drift? How do you detect drift, and how do you choose a tolerance?
27. What is a counterfactual pair? How do you use flip rate well?
28. List the six steps of the eval harness. Why can't accuracy alone gate the change in the report example?
29. What two triggers does the evals workflow use, and why?
30. What did EvalPlus and GitClear show? Name four architecture/efficiency problems that pass every test, and the six-item review checklist.
