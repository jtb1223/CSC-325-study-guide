# Module 13 Study Guide: Software Maintenance, Technical Debt, and Refactoring

**Lectures 1 and 2 (one combined deck):** Measuring debt, changing legacy code safely, and keeping AI-assisted changes honest

**Course:** CSC 325 Software Engineering, Computer Systems Department, Farmingdale State College (SUNY).
Developed by Ilknur Aydin, Moaath Alrajab, and Lorraine Greenwald.

**Running example:** **RoomBook**, a campus study-room booking service. Python back end; **one legacy rules function**.
**Every result executed in a real git repository.**

---

## Contents

- [Big picture](#big-picture)
- [Part 1: Debt](#part-1-debt)
- [Part 2: Measuring debt](#part-2-measuring-debt)
- [Part 3: Legacy code and refactoring](#part-3-legacy-code-and-refactoring)
- [Part 4: AI-assisted refactoring and regressions](#part-4-ai-assisted-refactoring-and-regressions)
- [Modernizing without stopping](#modernizing-a-legacy-system-without-stopping-it)
- [Check your understanding (with worked answers)](#check-your-understanding)
- [Takeaways and sources](#key-takeaways-and-sources)
- [Glossary](#glossary)
- [Numbers to memorize](#numbers-to-memorize)
- [Self-check questions](#self-check-questions)

---

## Big picture

**The question behind this lecture:** Most of a system's life happens **after its first release**. How do we **find the
code that has become expensive to change**, and how do we **change it without breaking what already works**, with or
without an AI assistant?

Four parts. **The first two build the tools; the last two use them on real code.**

| Part | Topic |
|------|-------|
| 1 · Debt | Why software decays, what technical debt is, and where it comes from |
| 2 · Measuring | Complexity metrics, remediation ratios, and hotspots from version history |
| 3 · Refactoring | Reading legacy code, seams, characterization tests, and small verified steps |
| 4 · AI and regressions | What AI refactoring does well, how it fails, and how to catch it |

By the end you should be able to:
- **Classify maintenance work** and explain **technical debt with principal and interest**.
- **Measure debt** with **cyclomatic complexity, maintainability index, remediation ratios, and churn-based hotspots**,
  and state **each one's blind spots**.
- **Put legacy code under test** with a **seam** and **characterization tests**, then **refactor in small, verified steps**.
- **Review an AI-proposed refactoring** and find **AI-introduced regressions that a green test run can hide**.
- **Judge the strength of a test suite with mutation testing, not coverage alone.**

**Learning outcome:** Refactor code safely using a **test suite as a safety net**, with and without AI assistance, and
**identify AI-introduced regressions**.

**Connections:** RoomBook is the same Django service as M8 (CI/CD and branch protection gate the changes) and M12 (the
estimate). The "model proposes, tools verify, human decides" pattern echoes M9–M11 and M12 L2.

---

## Part 1: Debt

### Software keeps changing after release: maintenance and evolution

**Maintenance is not only bug fixing. Most of it is adapting and extending a working system.**

| Category | Why the change happens | RoomBook example |
|----------|------------------------|------------------|
| **Corrective** | A **fault has been discovered** in use | Fix a reported double booking |
| **Adaptive** | The **environment changed** | Move to the campus's new sign-in provider |
| **Perfective** | Improve **performance or maintainability** | Speed up search; restructure code |
| **Preventive** | Fix a **latent fault before it fails** | Fix a time-zone bug found in review |
| **Additive** | **Add capability** after delivery | Add waitlists for full rooms |

Categories of **ISO/IEC/IEEE 14764** as presented in the **SWEBOK Guide v4**; **older texts list only the first four**.

**Lehman's laws of evolution** (observed in long-lived systems that model real-world activity):
- **Continuing change:** a system used in the real world **must keep being adapted, or it becomes progressively less
  satisfactory**.
- **Increasing complexity:** as it evolves, **its complexity grows unless work is done to maintain or reduce it**.

**Implication: decay is the default, not an accident.** Each change made under pressure adds a little complexity, and
**nothing removes it unless someone decides to**. That **deliberate, budgeted work of reducing complexity** is the
subject of this lecture.

### Technical debt: a metaphor with principal and interest

*The metaphor is useful because it turns a vague complaint into a decision with numbers.*

| | Definition |
|--|-----------|
| **Is** | **Design or implementation shortcuts that help in the short term but make future changes more costly or impossible.** Its cost falls on **internal qualities, chiefly maintainability**. |
| **Principal** | The **effort to remove the shortcut** |
| **Interest** | The **extra effort every later change pays while it remains** |
| **Is not** | A **user-visible defect**, or a **feature not yet built** |

**Worked example (Fowler):** a feature takes **4 days** in clean code and **6 with the cruft**; cleaning up costs **5 days**.

Cumulative days for k similar features:

| k (features) | 1 | 2 | 3 | 4 | 5 |
|--------------|---|---|---|---|---|
| Keep the cruft (6 days each) | 6 | 12 | **18** | 24 | 30 |
| Clean up first (5 days, then 4 each) | 9 | 13 | **17** | 21 | 25 |

**Repaying pays off from the 3rd similar feature: 17 days versus 18.**

- **Consequence: interest is paid only when the code is changed.** Debt in code nobody touches **may never be worth repaying**.
- **Origin:** **Ward Cunningham's** experience report; the definition above is the **Dagstuhl seminar consensus**.

### Where debt comes from: intent, judgment, and kind

*Fowler's quadrant asks **how** the debt was taken on. The type asks **where** it lives.*

**Fowler's technical debt quadrant:**

| | **Reckless** | **Prudent** |
|--|-------------|-------------|
| **Deliberate** | "We don't have time for tests or design." | "Ship the term-start release now, **record the shortcut, repay it in the following release**." |
| **Inadvertent** | "What's a seam?" Debt taken on **without knowing better**. | "**Now we know how we should have built it.**" **Learning creates debt even for good teams.** |

**Kinds of debt:**

| Kind of debt | RoomBook example |
|--------------|------------------|
| **Code** | Magic numbers and cryptic names in the booking rules |
| **Design** | All rules in one function with a flag argument |
| **Test** | No automated tests on the booking rules at all |
| **Documentation** | Nobody wrote down why bookings may not end at 23:00 |
| **Build / dependency** | A pinned framework version past end of support |
| **Defect** | A known bug deferred: multi-day bookings slip through |

- **Why classify?** **Prudent, deliberate debt is a business tool, as long as it is recorded and repaid.** **Reckless
  debt is a process or skill problem**, and repaying it **without fixing the cause just refills it**.
- A **systematic mapping study (Li, Avgeriou and Liang)** identified **ten kinds of debt**; **six common ones** are shown.

---

## Part 2: Measuring debt

### Complexity metrics, executed

**radon** run on the legacy RoomBook rules function. **Two metrics, two different verdicts.**

| Metric | What it counts | Legacy check() | Reading |
|--------|----------------|----------------|---------|
| **Cyclomatic complexity** | **Decisions + 1**: each if, loop, and boolean operator | **20** | **Rank C**; above the **limit of 10 (NIST SP 500-235)** |
| **Maintainability index** | Size, Halstead volume, complexity, comments, **scaled 0–100** | **47.9** | **Rank A**: radon calls **anything above 19 fine** |
| **Source lines** | Non-blank, non-comment lines | **25** | All in one function |

**Formula:** **MI = 100/171 × (171 − 5.2·ln V − 0.23·G − 16.2·ln L + comment term)**,
with **V = 501.6** (Halstead volume), **G = 20** (cyclomatic complexity), **L = 25** (lines).

Points deducted from 171 (legacy check):

| Term | Points |
|------|--------|
| Complexity: 0.23·G | **4.6** |
| Volume: 5.2·ln V | **32.3** |
| Size: 16.2·ln L | **52.1** |

(Check: 0.23 × 20 = 4.6; 5.2 × ln 501.6 ≈ 5.2 × 6.218 = 32.3; 16.2 × ln 25 ≈ 16.2 × 3.219 = 52.1.
171 − 89.0 = 82.0; × 100/171 ≈ 47.9.)

- **Why they disagree:** complexity carries **only 5.2% of the index's deductions** (4.6 / 89.0). To fall from **rank A
  to B on complexity alone**, this function would need a complexity of **about 235**.

### Turning findings into a debt figure, and the assumption hidden inside

*How a widely used static-analysis tool converts issues into a maintainability grade.*

- **debt = Σ remediation estimate of each issue**
- **dev cost = minutes per line × lines of code**
- **debt ratio = debt ÷ dev cost**

| Grade | A | B | C | D | E |
|-------|---|---|---|---|---|
| Debt ratio | ≤ 5% | 6–10% | 11–20% | 21–50% | > 50% |

**SonarQube** default maintainability grid; **default cost to develop one line: 30 minutes**.

| Same component, same issues | 30 min per line | 15 min per line |
|-----------------------------|-----------------|-----------------|
| Lines of code | 2,400 | 2,400 |
| Remediation estimate | 35 hours | 35 hours |
| Debt ratio | **2.9%** | **5.8%** |
| Grade | **A** | **B** |

(Check: 2,400 × 30 min = 1,200 h; 35/1,200 = 2.9%. At 15 min: 600 h; 35/600 = 5.8%.)

- **Principal only:** each issue adds minutes, **whether or not that code ever changes**.
- **The grade moved; the code did not.** Only the per-line assumption changed; **its origin is undocumented**.
- **Use the figure for trends inside one codebase, not as a verdict.** Remediation estimates are **per-rule guesses**, and
  the ratio measures **principal only: it cannot see interest**, because it does not know how often each file changes.
- **Goodhart's law:** once a number becomes a target, **teams optimize the number**.

### Hotspots: where debt actually charges interest

**Real data: psf/requests at release v2.32.3. Interest is paid where complex code keeps changing.**

Scatter plot: each point is one source file. **x-axis: commits that touched the file (churn)**; **y-axis: total cyclomatic
complexity**. Labeled files: **models.py** (far top right), **utils.py**, **sessions.py**, **cookies.py**, **adapters.py**.

- **The hotspot: models.py.** **816 commits** and **total complexity 214**. Its **worst function scores 21**. **Hotspot
  score 1.00; the next file 0.30.**
- **Read it honestly:** the **top three files hold 59.2% of commits, but also 50.5% of the code**. **It is the product of
  churn and complexity that singles out one file.**

How each point was computed:

```bash
git log --follow --format=%H -- FILE | wc -l   # commits (churn)
radon cc -s -t FILE                             # total cyclomatic complexity
```

### Managing debt, and what happens when nobody does

*Debt is managed like any other risk: **make it visible, price it, and repay it on purpose**.*

**Practices that work:**
1. **Make it visible.** Record each debt item as a **backlog item: location, symptom, estimated interest, owner**.
2. **Prioritize by interest.** **Repay in hotspots first**; code nobody changes can wait.
3. **Repay continuously.** **Leave each file a little cleaner than you found it**, and **reserve explicit capacity in
   every release cycle**.
4. **Delete what is dead.** Unused code and retired flags look harmless; **they are loaded traps**.
5. **Retest what you touch**, including **old paths you believe are unused**.

**Case: Knight Capital (SEC order):**
- A trading feature called **Power Peg** had been **unused for years**, but its code was **never removed**.
- An earlier change **moved its fill-counting logic**, and Power Peg **was not retested**.
- A new feature **reused Power Peg's activation flag**. The deployment **missed one of eight servers**, where the flag
  **woke the old code**.
- To fill **212 customer orders**, it sent **millions of orders** and got **over 4 million executions in about 45
  minutes**. **Loss: over $460 million.**
- **Lesson: dead code and a reused flag are debt whose interest came due at once.**

---

## Part 3: Legacy code and refactoring

### Legacy code: understand it before you change it

**Feathers' working definition: legacy code is simply code without tests.**

**~58%** of professional developers' time goes to **program comprehension** (**78 developers, 3,148 hours**; **seniors
spend less**).

**How people comprehend code (classic models):**

| Model | How it works |
|-------|--------------|
| **Top-down** | Form a **hypothesis** about what the code is for, then **confirm it in the code** |
| **Bottom-up** | Read statements and **group them into meaningful chunks** |
| **As-needed** | Experienced maintainers **mix both**, reading only what the change requires and **switching strategy when stuck** |

| Technique | What it gives you |
|-----------|-------------------|
| **Run it, then read its tests** (if any) | **Observed behavior before theory** |
| `git log -L :check:booking/policy.py` | The **history of one function**, change by change |
| **Trace one request end to end** | **Real call paths and data**, not imagined ones |
| **Scratch refactoring** | **Refactor freely to understand, then throw the changes away** |
| **Ask an AI to explain the code** | A **fast first hypothesis, to be checked, never trusted** |

### Refactoring: smells point to named, behavior-preserving changes

**Fowler's definition:** a change to **internal structure** that makes code **easier to understand and cheaper to modify**,
**without changing observable behavior**.

| Code smell | Typical refactoring (Fowler's catalog) | Where it appears in RoomBook |
|------------|----------------------------------------|------------------------------|
| **Mysterious name** | Rename Variable, Change Function Declaration | `u, s, e, ex, n` |
| **Magic literals** | Replace Magic Literal | `2, 4, 7, 22, 3, "ERR5"` |
| **Duplicated code** | Extract Function, Consolidate Conditional Expression | Two duration checks; status test twice |
| **Long function** | Extract Function, Decompose Conditional | All six rules in one body |
| **Flag argument** | Remove Flag Argument | `flag=False` bypasses a limit |
| **Hand-written loop** | Replace Loop with Pipeline | Counting upcoming bookings |

- **The two hats:** **while refactoring, never change behavior. While changing behavior, do not restructure.** Switch hats
  deliberately, and **commit separately**.
- **Why named refactorings matter:** each has **known mechanics and preconditions**, so **IDE engines can apply many of
  them automatically and safely**.

### The legacy code, read closely

`booking/policy.py` as found: **one function, no tests, cyclomatic complexity 20.**

```python
 4  def check(u, room, s, e, ex, flag=False):
 5      now = datetime.now()
 6      if s < now:
 7          return "ERR1"
 8      if (e - s).seconds / 3600 > 2 and u["type"] != "grad":
 9          return "ERR2"
10      if (e - s).seconds / 3600 > 4:
11          return "ERR2"
12      if s.hour < 7 or e.hour > 22:
13          return "ERR3"
14      if s.weekday() >= 5 and u["type"] == "undergrad":
15          return "ERR4"
16      for b in ex:
17          if b["room"] == room and b["status"] != "cancelled":
18              if s < b["end"] and b["start"] < e:
19                  return "ERR5"
20      n = 0
21      for b in ex:
22          if b["user"] == u["id"] and b["status"] != "cancelled":
23              if b["start"] > now:
24                  n = n + 1
25      if n >= 3 and not flag:
26          return "ERR6"
27      return "OK"
```

| Line(s) | Problem |
|---------|---------|
| **4** | **Cryptic parameter names**; a **flag argument that bypasses a rule** |
| **5** | **Hidden dependency on the system clock**: results change with time, so it **cannot be tested reliably** |
| **8–11** | **Two duration checks with magic numbers.** **`.seconds` ignores whole days: a 26-hour booking reads as 2 hours.** |
| **12** | **Rejects any booking ending at 23:00, although the building closes at 23:00. Bug or rule? Nobody knows.** |
| **16–24** | **Two loops repeat the same status test**; result codes are **bare strings** |

**The six rules / result codes:** ERR1 in the past · ERR2 too long (2 h undergrad, 4 h grad) · ERR3 outside hours
(07:00–22:xx) · ERR4 undergrad on weekend · ERR5 room conflict · ERR6 3+ upcoming bookings (unless flag).

### Get it under test: open a seam, then pin current behavior

**A seam is a place where you can change behavior without editing that place (Feathers).** Here, **the clock**.

```python
# booking/policy.py: the seam is one optional parameter; old callers are unaffected
def check(u, room, s, e, ex, flag=False, now=None):
    if now is None:
        now = datetime.now()

# tests/test_policy_characterization.py: one of 15
def test_multi_day_booking_slips_through():
    # Surprising: .seconds ignores whole days, so 26 hours reads as 2.
    assert check(UG, "L1", at(MON, 8), at(MON + timedelta(1), 10), [], now=NOW) == "OK"
```

| Feathers' legacy code change algorithm | Result, executed |
|----------------------------------------|------------------|
| 1. **Identify change points** | **15 tests, all passing on the legacy code** |
| 2. **Find test points** | **Coverage: lines 25/26, branches 25/26** |
| 3. **Break dependencies (seams)** | **The one missed line is the default clock call itself** |
| 4. **Write tests** | |
| 5. **Make changes and refactor** | **Pinned quirks: 23:00 end, 26-hour booking, rule order** |

**Characterization, not correction:** a characterization test **records what the code does, not what it should do**.
**Surprises are written down and raised with the product owner, not fixed in passing.**

### Refactor in small, verified steps: the actual commit log

**Each commit is one named refactoring; the full suite runs after every one.**

| Commit | Step | Tests | CC of check() | MI |
|--------|------|-------|---------------|-----|
| 7e115b3 | Legacy booking policy, as found (no tests) | none | 20 | 47.9 |
| 080f118 | **Introduce a seam**: inject the clock through an optional parameter | none | 21 | 47.3 |
| c79113f | **Add characterization tests** that pin current behavior | 15 pass | 21 | 47.3 |
| 0dd2d23 | **Rename Variable**: intention-revealing names | 15 pass | 21 | 47.3 |
| e372c77 | **Replace Magic Literal**: named limits and result codes | 15 pass | 21 | 56.1 |
| d2469d7 | **Extract Function and Consolidate Conditional Expression** | 15 pass | 18 | 61.5 |
| 902c2d3 | **Replace Loop with Pipeline** | 15 pass | 18 | 63.1 |
| b25864a | **Extract Function: one named function per business rule** | 15 pass | 11 | 59.5 |

(The seam adds one decision, `if now is None`, so CC goes 20 → 21.)

- **Extra check: equivalence on generated inputs.** Legacy and final versions return **identical results on all 6,048
  generated cases**.
- **Read the MI column critically:** MI **rose, then fell slightly in the last step**, because **more named functions mean
  more lines**. **Judgment, not one metric, decides.**

### Before and after: what changed, and what deliberately did not

`booking/policy.py`, final `check()`:

```python
def check(user, room, start, end, bookings, override_limit=False, now=None):
    if now is None:
        now = datetime.now()
    if start < now:
        return IN_PAST
    if _hours(start, end) > _limit(user):
        return TOO_LONG
    if _outside_hours(start, end):
        return CLOSED
    if _weekend_blocked(user, start):
        return WEEKEND
    active = [b for b in bookings if _active(b)]
    if _conflict(room, start, end, active):
        return CONFLICT
    if (_upcoming(user, active, now) >= MAX_UPCOMING
            and not override_limit):
        return LIMIT
    return OK
```

| Measure | Legacy | Refactored |
|---------|--------|------------|
| Cyclomatic complexity of check() | 20 | **11** |
| Total complexity, all functions | 20 | **28** |
| Functions | 1 | **9** |
| Maintainability index | 47.9 | **59.5** |
| Source lines | 25 | **43** |
| Automated tests | 0 | **15** |
| Observable behavior | | **identical** |

- **Complexity was moved and named.** **Six business rules are essential complexity**; `check()` now **reads like the policy**.
- **The two quirks are still there, on purpose.** Fixing the **23:00 rule** or the **26-hour booking** **changes behavior**:
  a **separate commit, with its own test and review**.

---

## Part 4: AI-assisted refactoring and regressions

### Where AI genuinely helps

*Evidence from **peer-reviewed studies and industrial reports**, not vendor claims.*

| Finding | Evidence |
|---------|----------|
| **Good at the how, weak at the where** | Across **180 real refactorings**, ChatGPT's proposed solutions **matched or beat human experts in 63.6% of 176 cases**. **Unprompted, it found only 28 of 180 opportunities**; **naming the refactoring type and narrowing the search raised this from 15.6% to 86.7%** (**Liu et al.**). |
| **Better with deterministic tools** | **EM-Assist** lets the model **propose Extract Method candidates**, **filters them with static analysis**, and **lets the IDE apply them**: it recovered **53.4%** of real developer refactorings versus **39.4%** for the best static-only tool (**Pomian et al.**). |
| **Mechanical change at scale** | **Repetitive edits across hundreds of files**, such as type or API migrations, where **build and tests can verify each change automatically** |
| **Comprehension and drafting** | **Explaining unfamiliar code, proposing names, and drafting characterization tests**, as **hypotheses for a human to check against real behavior** |

**Pattern: the model proposes; tools that can be checked (refactoring engines, compilers, tests) apply and verify; a human decides.**

### How AI refactorings go wrong: six failure modes

*Each is documented in research or industrial reports; **several can pass a test suite**.*

| Failure mode | Evidence |
|--------------|----------|
| **Silent behavior change** | **13 of 176 ChatGPT** and **9 of 137 Gemini** refactorings **changed functionality or broke syntax** (Liu et al.) |
| **Plausible but invalid suggestions** | **76.3%** of LLM Extract Method suggestions were **hallucinations: invalid or useless** (Pomian et al.) |
| **Edits beyond the request** | **Reformat-only, comment-only, and irrelevant changes** at industrial scale (Google migration study) |
| **Non-determinism** | The same prompt yields **different results on different runs**; outputs must be **checked every time** |
| **Changing the test to fit the code** | A failing test is "fixed" by **editing its expectation**, which **removes the evidence** |
| **Debt amplification** | Across **211 million changed lines**, **moved (refactored) code fell from 24.8% to 9.5%** while **copy-pasted code overtook it** (**GitClear; correlational**) |

**Mitigation reported to work:** **detect what the model did, then re-apply it with a tested refactoring engine.** That
approach **re-applied 94.3% of model refactorings and avoided every buggy one** (Liu et al.).

### Demonstration: an AI-style cleanup that looks better

*Illustrative: **constructed to reproduce two reported failure categories**; not captured from a particular model.*
**Same task as before: refactor check() without changing behavior. Reviewer's question: which lines change an answer?**

Proposed replacement for `booking/policy.py`:

```python
 4  def check(user, room, start, end, bookings, flag=False, now=None):
 5      now = now or datetime.now()
 6      limit = 4 if user["type"] == "grad" else 2
 7      if start < now:
 8          return "ERR1"
 9      if end - start > timedelta(hours=limit):
10          return "ERR2"
11      if start.hour < 7 or end.hour > 22:
12          return "ERR3"
13      if start.weekday() >= 5 and user["type"] == "undergrad":
14          return "ERR4"
15      active = [b for b in bookings if b["status"] == "confirmed"]
16      if any(b["room"] == room and start < b["end"] and b["start"] < end
17             for b in active):
18          return "ERR5"
19      upcoming = sum(1 for b in active
20                     if b["user"] == user["id"] and b["start"] > now)
21      if upcoming >= 3 and not flag:
22          return "ERR6"
23      return "OK"
```

| Annotation | Explanation |
|------------|-------------|
| **Line 9: a hidden fix** | Comparing **full durations** is "cleaner", and it **changes the answer for bookings that span days**: **a behavior change inside a refactoring** |
| **Line 15: an over-narrow condition** | **"Not cancelled" became "confirmed"**, **assuming those are the only two statuses** |
| **Why it looks better** | **21 source lines instead of 25; MI 51.5 instead of 47.9** |

### Did the safety net catch it? Three executed runs

The characterization suite from earlier, run against the AI-style version.

| Run | Result |
|-----|--------|
| **Run 1 · original suite** | **14 pass, 1 fail: the multi-day booking test. The hidden fix is caught.** |
| **The tempting move** | **Edit the failing test to expect ERR2**: "the old behavior was a bug anyway." **Code and test now change together.** |
| **Run 2 · edited suite** | **15 pass, 0 fail. Line coverage 19/19 and branch coverage 12/12: 100%. Looks done.** |
| **Run 3 · data-derived test** | **Statuses in the real database: confirmed, pending, cancelled.** New test: **1 fail, got 'OK', expected 'ERR5': a double booking.** |
| **Control** | The same data-derived test against the **hand-refactored** code: **16 pass, 0 fail**. |

**Three lessons:**
1. **A green run with 100% coverage shows the tests ran, not that behavior was preserved.**
2. **Tests protect only the input classes they contain.**
3. **A test edited in the same change as the code is no longer evidence.**

### Measuring the net itself: mutation testing

**Seed small faults (mutants) into the code. A good suite fails, killing each mutant.**

**Mutation score (mutants killed out of 88):** characterization suite **90.9%** → + targeted tests **100.0%**.

| Surviving mutant (before) | What it revealed |
|---------------------------|------------------|
| `3600 → 3601` in both duration checks | **No test 1 second over a limit** |
| `hour < 7 → hour <= 7`, or `< 8` | **No booking starting at 07:00** |
| `end.hour > 22 → >= 22` | **No booking ending at 22:30** |
| `b["start"] < e → <= e` | **Touching bookings tested on one side only** |
| `b["start"] > now → >= now` | **No booking starting exactly now** |
| `now = datetime.now() → None` | **Default clock path never run** |

- **Before: 80 of 88 killed, 8 survived.** (80/88 = 90.9%.)
- **After 7 boundary tests and the data test: 88 of 88.**
- **Limit:** **no surviving mutant pointed to the missing 'pending' status.** Mutation testing **finds weak assertions at
  existing boundaries, not input classes nobody thought of.**
- Background: **coverage is not strongly correlated with test suite effectiveness** (Inozemtseva & Holmes, ICSE 2014).

### A protocol for safe refactoring, with and without AI

*The same discipline in both columns; **AI adds specific checks, it never removes one**.*

| Step | Without AI | With AI, add |
|------|------------|--------------|
| 1 · **Pin behavior** | Characterization tests **from the code and from real production data** | AI may draft tests; **a human checks every expectation** |
| 2 · **Test the tests** | **Coverage to find unrun code; mutation score to find weak assertions** | Same; **never let the model judge its own tests** |
| 3 · **Small steps** | **One named refactoring per commit; full suite after each** | **Prompt names the refactoring, the scope, and "no behavior or test changes"** |
| 4 · **Separate hats** | **Behavior changes in their own commit, with their own test** | **Reject any AI change that edits code and tests together** |
| 5 · **Review the diff** | **Read every changed condition, constant, and rule order** | **Prefer IDE engines to apply what the model proposed** |
| 6 · **Gate** | **Continuous-integration checks must pass before merge** | **Record AI assistance as the team's policy requires** |

**Red flags in any refactoring diff: a changed comparison, a narrowed condition, reordered guards, or an edited test expectation.**

---

## Modernizing a legacy system without stopping it

*Replace a running system **piece by piece, behind a stable interface**.*

**Strangler fig (Fowler):** the new system **grows around the old one until the old one can be removed**.

| Phase | Facade / routing layer sends traffic to… |
|-------|------------------------------------------|
| **1 · Intercept** | **Legacy.** All traffic still goes to the legacy code. |
| **2 · Grow** | **New rules + Legacy.** Booking checks go to the new service; the rest stays. |
| **3 · Retire** | **New rules.** Legacy receives no traffic and is removed. |

| Technique | How it works |
|-----------|--------------|
| **Branch by abstraction** | **Put an interface in front of the old code inside the codebase**, build the new implementation behind it, **switch, then delete the old one**. |
| **Parallel change** (expand / migrate / contract) | **Expand:** support old and new forms. **Migrate** callers. **Contract:** remove the old form. **Each phase ships and can be rolled back.** |
| ✗ **The big-bang rewrite** | **Discards the knowledge buried in the old code**, such as the quirks the characterization tests found, and **delivers nothing until the end**. |

### Case study: an LLM-assisted code migration at Google

**Peer-reviewed industrial report:** changing **integer identifiers from 32 to 64 bits across a monorepo**.

**Pipeline:** Find references → Classify → **LLM edits** → Validate → **Human review**.

**Validation ladder:** the model answered; **not whitespace-only**; **parses and differs**; **a second model call judges
necessity**; **builds**; **existing tests pass**. **Then code owners approve.**

| 595 submitted code changes | Count |
|----------------------------|-------|
| **LLM only** | **214** |
| **LLM, then human edits** | **229** |
| **Human only** | **152** |

(214 + 229 + 152 = 595; (214 + 229)/595 = 74.45%.)

**Results and caveats:**
- **39 migrations, 3 developers, 12 months**; **74.45% of changes** and **69.46% of edits** generated by the model.
- **The 50% time saving is the developers' own estimate, not a measurement**; there was **no controlled comparison**.
- **An earlier manual migration of one identifier took about two years.**
- **What made it safe:** **builds and existing regression tests checked every change**; **pre-existing test failures blocked
  automation**; the **two largest migrations rolled out slowly**.

---

## Check your understanding

*Work individually, then compare with a neighbor. Each problem has a precise answer.* (Worked answers are study aids, not
from the slides.)

**1 · Pay or carry?** A feature takes **3 days** in clean code and **5 with the cruft**. Cleaning up costs **7 days**. From which
upcoming feature does cleaning up first become cheaper? Show the cumulative totals.
> Cruft: 5, 10, 15, 20, 25. Clean: 10, 13, 16, 19, 22. At k = 3 keeping the cruft is still cheaper (15 vs 16);
> **cleaning up is cheaper from the 4th feature** (19 vs 20).

**2 · Kill the mutant.** `check()` contains `if hours > 2`. The tests use **1 hour and 3 hours**. Which mutant of this line
survives, and what single test kills it?
> **`hours >= 2`** survives (1 and 3 give the same results). **A test at exactly 2 hours** (expect allowed) kills it.

**3 · Refactoring or not?** Classify each: (a) rename `n` to `upcoming`; (b) replace `.seconds` with `total_seconds()`;
(c) move the past-start check after the length check; (d) extract `_overlaps()`.
> (a) **Refactoring.** (b) **Not**: changes behavior for multi-day bookings. (c) **Not**: rule order changes which code is
> returned when both fail. (d) **Refactoring.**

**4 · Review the pull request.** An AI change rewrites `status != "cancelled"` as `status == "confirmed"`. All tests pass with
100% coverage. Name two checks you would make before approving it.
> **Check real data for other statuses** (e.g. "pending") and add a data-derived test; **run mutation testing / review the
> diff for narrowed conditions**; confirm no tests were edited in the same change.

---

## Key takeaways and sources

- **Decay is the default.** Complexity grows unless someone works to reduce it.
- **Debt has principal and interest; repay where code keeps changing (hotspots).**
- **Every metric has a blind spot.** Use several, and read their assumptions.
- **Legacy code is code without tests:** open a seam, pin behavior, then refactor in small verified steps.
- **Green tests are not proof.** Tests guard only the inputs they contain; **mutation testing and real data close gaps**.
- **With AI: the model proposes, tools verify, humans decide; never accept code and test edits together.**

**Sources:**
- Lehman, M. M. Programs, life cycles, and laws of software evolution. Proc. IEEE 68(9), 1980.
- ISO/IEC/IEEE 14764:2022; IEEE Computer Society, SWEBOK Guide v4.0, 2024.
- Avgeriou, P., Kruchten, P., Ozkaya, I., Seaman, C. Managing technical debt (Dagstuhl Seminar 16162), 2016.
- Fowler, M. Refactoring, 2nd ed., 2018; TechnicalDebt and TechnicalDebtQuadrant, martinfowler.com.
- Feathers, M. Working Effectively with Legacy Code. Prentice Hall, 2004.
- Watson, A. H., McCabe, T. J. Structured Testing. NIST SP 500-235, 1996.
- Xia, X., et al. Measuring program comprehension. IEEE TSE 44(10), 2018.
- U.S. SEC. In the Matter of Knight Capital Americas LLC, Release 34-70694, 2013.
- Inozemtseva, L., Holmes, R. Coverage is not strongly correlated with test suite effectiveness. ICSE 2014.
- Liu, B., et al. Potential of LLMs in automated software refactoring. Automated Software Engineering, 2025.
- Pomian, D., et al. EM-Assist: safe automated Extract Method refactoring with LLMs. FSE Companion 2024.
- Ziftci, C., Nikolov, S., et al. Migrating code at scale with LLMs at Google. FSE 2025.
- GitClear. AI Copilot Code Quality report, 2025.
- Data: psf/requests v2.32.3; tools radon, coverage.py, mutmut.

---

## Glossary

| Term | Meaning |
|------|---------|
| **Corrective / adaptive / perfective / preventive / additive** | ISO/IEC/IEEE 14764 maintenance categories (older texts: first four). |
| **Lehman's laws** | Continuing change; increasing complexity. |
| **Technical debt** | Shortcuts that help now but make future change costlier; falls on maintainability. |
| **Principal / interest** | Effort to remove the shortcut / extra effort each later change pays. |
| **Technical debt quadrant** | Deliberate vs inadvertent × prudent vs reckless (Fowler). |
| **Cyclomatic complexity** | Decisions + 1; NIST SP 500-235 limit 10. |
| **Maintainability index (MI)** | 0–100 score from volume, complexity, lines, comments; dominated by size. |
| **Halstead volume (V)** | Size measure from operators/operands. |
| **radon** | Python tool computing CC and MI. |
| **Debt ratio** | Remediation estimate ÷ (minutes per line × LOC); SonarQube grades A–E. |
| **Goodhart's law** | A measure that becomes a target stops being a good measure. |
| **Churn** | How often a file changes (commits touching it). |
| **Hotspot** | File with high churn × high complexity, where debt charges interest. |
| **Legacy code** | Code without tests (Feathers). |
| **Program comprehension** | Understanding code: top-down, bottom-up, as-needed. |
| **Scratch refactoring** | Refactor to understand, then discard. |
| **Refactoring** | Behavior-preserving change to internal structure (Fowler). |
| **Code smell** | Symptom pointing to a named refactoring. |
| **Two hats** | Never refactor and change behavior in the same step/commit. |
| **Seam** | Place to change behavior without editing that place (e.g., injected clock). |
| **Characterization test** | Test recording what code does, not what it should do. |
| **Legacy code change algorithm** | Identify change points, find test points, break dependencies, write tests, change and refactor. |
| **Essential complexity** | Complexity inherent to the business rules. |
| **EM-Assist** | LLM proposes Extract Method; static analysis filters; IDE applies. |
| **Hallucinated refactoring** | Invalid or useless suggestion. |
| **Debt amplification** | AI-era drop in moved code and rise of copy-paste (GitClear). |
| **Mutation testing / mutant / mutation score** | Seed small faults; good tests kill them; % killed. |
| **mutmut** | Python mutation-testing tool. |
| **Strangler fig** | New system grows around old behind a facade until old is removed. |
| **Branch by abstraction** | Interface in front of old code inside the codebase; switch; delete old. |
| **Parallel change** | Expand, migrate, contract. |
| **Big-bang rewrite** | Anti-pattern: discards knowledge, delivers nothing until the end. |
| **Validation ladder** | Google's automated checks before code-owner review. |
| **Knight Capital** | 2012 loss over $460M from dead Power Peg code and a reused flag. |

---

## Numbers to memorize

- **5** maintenance categories (ISO/IEC/IEEE **14764**; SWEBOK v**4**); older texts **4**.
- Fowler debt example: **4** clean / **6** cruft / **5** cleanup → pays off at **3rd** feature (**17 vs 18**).
- **10** kinds of debt (Li, Avgeriou, Liang); **6** shown.
- Legacy check(): CC **20** (rank **C**, limit **10**), MI **47.9** (rank **A**, >**19** fine), **25** lines.
- MI: V **501.6**, deductions **4.6 / 32.3 / 52.1**; complexity = **5.2%** of deductions; would need CC ≈ **235** to drop to B.
- SonarQube: grades **≤5% / 6–10% / 11–20% / 21–50% / >50%**; **30** min/line default; **2,400** LOC, **35** h → **2.9% (A)** vs **5.8% (B)** at 15 min.
- requests v**2.32.3**: models.py **816** commits, complexity **214**, worst function **21**, score **1.00** vs next **0.30**;
  top 3 files **59.2%** of commits, **50.5%** of code.
- Knight Capital: **1 of 8** servers; **212** orders → **4 million+** executions in **~45 min**; loss **>$460 million**; SEC Release **34-70694**.
- Comprehension **~58%** of time (**78** devs, **3,148** h).
- Characterization: **15** tests; coverage **25/26** lines and branches.
- Commit log: CC **20 → 21 → 18 → 11**; MI **47.9 → 47.3 → 56.1 → 61.5 → 63.1 → 59.5**; **6,048** equivalent cases.
- Before/after: CC **20 → 11**; total **20 → 28**; functions **1 → 9**; MI **47.9 → 59.5**; lines **25 → 43**; tests **0 → 15**.
- Liu et al.: **180** refactorings; **63.6%** of **176** matched/beat experts; unprompted **28/180**; **15.6% → 86.7%**;
  **13/176** ChatGPT and **9/137** Gemini broke behavior/syntax; re-apply **94.3%**.
- Pomian (EM-Assist): **53.4%** vs **39.4%**; **76.3%** hallucinations.
- GitClear: **211 million** lines; moved code **24.8% → 9.5%**.
- AI-style demo: **21** lines vs **25**; MI **51.5** vs **47.9**; bad lines **9** and **15**.
- Runs: **14/1** → edited **15/0** with **19/19** lines, **12/12** branches (100%) → data test **1 fail**; control **16 pass**.
- Mutation: **88** mutants; **80** killed (**90.9%**), **8** survived → **7** boundary tests + data test → **88/88 (100%)**.
- Google migration: **32 → 64** bits; **595** changes (**214 / 229 / 152**); **39** migrations, **3** devs, **12** months;
  **74.45%** changes, **69.46%** edits; **50%** saving (self-estimate); manual migration ~**two years**.

---

## Self-check questions

1. Name the five maintenance categories with a RoomBook example of each. Which is the one most people think of?
2. State Lehman's two laws given here. What's the implication?
3. Define technical debt, principal, and interest. What is debt *not*?
4. Work Fowler's example. Why might debt in untouched code never be worth repaying?
5. Draw Fowler's quadrant. Why does classifying debt matter?
6. Name six kinds of debt with RoomBook examples.
7. Why does legacy check() get rank C on cyclomatic complexity but rank A on MI?
8. How does SonarQube compute a debt ratio? Why did the grade change without the code changing? What can't the ratio see?
9. What is a hotspot? Why is models.py the hotspot rather than just "the top three files"?
10. List the five debt-management practices. Explain the Knight Capital case and its lesson.
11. What is Feathers' definition of legacy code? How much time goes to comprehension?
12. Compare top-down, bottom-up, and as-needed comprehension. Name five comprehension techniques.
13. Define refactoring. Match six smells to refactorings. What are "the two hats"?
14. Identify the problems in the legacy check() by line. Why does a 26-hour booking pass?
15. What is a seam, and what seam was added? Why are characterization tests "not correction"?
16. List Feathers' legacy-code change algorithm and the executed results.
17. Walk through the commit log. Why did CC rise by 1 at the seam and MI fall at the last step?
18. Compare legacy vs refactored measures. Why were the two quirks kept?
19. Where does AI refactoring genuinely help? What does "good at the how, weak at the where" mean?
20. List the six AI-refactoring failure modes with evidence. What mitigation worked?
21. Find the two behavior-changing lines in the AI-style cleanup. Why does it "look better"?
22. Describe the three runs. What are the three lessons?
23. Explain mutation testing. What did surviving mutants reveal, and what's its limit?
24. Give the six-step safe-refactoring protocol with the AI additions. What are the red flags in a diff?
25. Compare strangler fig, branch by abstraction, and parallel change. Why avoid a big-bang rewrite?
26. Summarize the Google migration: pipeline, validation ladder, results, caveats, and what made it safe.
