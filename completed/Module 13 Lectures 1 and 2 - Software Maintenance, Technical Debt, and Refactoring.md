## Software Maintenance, Technical Debt, and Refactoring

## Measuring debt, changing legacy code safely, and keeping AI-assisted changes honest

## The question behind this lecture

Most of a system’s life happens after its first release. How do we find the code that has become expensive to change, and how do we change it without breaking what already works, with or without an AI assistant?

## Running example

CSC 325 Software Engineering

Computer Systems Department

Farmingdale State College · State University of New York

RoomBook: a campus study-room booking service Python back end; one legacy rules function Every result executed in a real git repository

Developed by Ilknur Aydin, Moaath Alrajab, Lorraine Greenwald | Computer Systems Department, Farmingdale State College

## What you will be able to do after this lecture

Four parts. The first two build the tools; the last two use them on real code.

| Part 1 · Debt                                                         | Part 2 · Measuring                                                         | Part 3 · Refactoring                                                          | Part 4 · AI and regressions                                       |
|-----------------------------------------------------------------------|----------------------------------------------------------------------------|-------------------------------------------------------------------------------|-------------------------------------------------------------------|
| Why software decays, what technical debt is, and where it comes from. | Complexity metrics, remediation ratios, and hotspots from version history. | Reading legacy code, seams, characterization tests, and small verified steps. | What AI refactoring does well, how it fails, and how to catch it. |

By the end you should be able to:

• Classify maintenance work and explain technical debt with principal and interest  
• Measure debt with cyclomatic complexity, maintainability index, remediation ratios, and churn-based hotspots, and state each one’s blind spots  
• Put legacy code under test with a seam and characterization tests, then refactor in small, verified steps  
• Review an AI-proposed refactoring and find AI-introduced regressions that a green test run can hide  
• Judge the strength of a test suite with mutation testing, not coverage alone

Learning outcome: Refactor code safely using a test suite as a safety net, with and without AI assistance, and identify AI-introduced regressions.

## Software keeps changing after release: maintenance and evolution

Maintenance is not only bug fixing. Most of it is adapting and extending a working system.

| Category   | Why the change happens                 | RoomBook example                          | Lehman’s laws of evolution                                                                                                 |
|------------|----------------------------------------|-------------------------------------------|----------------------------------------------------------------------------------------------------------------------------|
| Corrective | A fault has been discovered in use     | Fix a reported double booking             | Continuing change. A system used in the real world must keep being adapted, or it becomes progressively less satisfactory. |
| Adaptive   | The environment changed                | Move to the campus’s new sign-in provider |                                                                                                                            |
| Perfective | Improve performance or maintainability | Speed up search; restructure code         | Increasing complexity. As it evolves, its complexity grows unless work is done to                                          |
| Preventive | Fix a latent fault before it fails     | Fix a time-zone bug found in review       | maintain or reduce it. Observed in long-lived systems that model                                                           |
| Additive   | Add capability after delivery          | Add waitlists for full rooms              | real-world activity.                                                                                                       |

Categories of ISO/IEC/IEEE 14764 as presented in the SWEBOK Guide v4; older texts list only the first four.

Implication. Decay is the default, not an accident. Each change made under pressure adds a little complexity, and nothing removes it unless someone decides to.

That deliberate, budgeted work of reducing complexity is the subject of this lecture.

## Technical debt: a metaphor with principal and interest

The metaphor is useful because it turns a vague complaint into a decision with numbers.

## What technical debt is, and is not

Is: design or implementation shortcuts that help in the short term but make future changes more costly or impossible. Its cost falls on internal qualities, chiefly maintainability. Principal: the effort to remove the shortcut. Interest: the extra effort every later change pays while it remains. Is not: a user-visible defect, or a feature not yet built.

| 30 |
|----|
| 0  |

Worked example (Fowler): a feature takes 4 days in clean code and 6 with the cruft; cleaning up costs 5 days.

Repaying pays off from the 3rd similar feature: 17 days versus 18.

Cumulative days for k similar features

|                              | 4                                    | 5 |
|------------------------------|--------------------------------------|---|
| Keep the cruft (6 days each) | Clean up first (5 days, then 4 each) |   |

Consequence: interest is paid only when the code is changed. Debt in code nobody touches may never be worth repaying. Origin: Ward Cunningham’s experience report; the definition above is the Dagstuhl seminar consensus.

## Where debt comes from: intent, judgment, and kind

Fowler’s quadrant asks how the debt was taken on. The type asks where it lives.

| Deliberate · Prudent                                                                       | Deliberate · Reckless                                  | Kind of debt              | RoomBook example                                                                                     |
|--------------------------------------------------------------------------------------------|--------------------------------------------------------|---------------------------|------------------------------------------------------------------------------------------------------|
| “Ship the term-start release now, record the shortcut, repay it in the following release.” | “We don’t have time for tests or design.”              | Code                      | Magic numbers and cryptic names in the booking rules                                                 |
|                                                                                            |                                                        | Design                    | All rules in one function with a flag argument                                                       |
|                                                                                            |                                                        | Test                      | No automated tests on the booking rules at all                                                       |
| Inadvertent · Prudent                                                                      | Inadvertent · Reckless                                 | Documentation             | Nobody wrote down why bookings may not end at 23:00                                                  |
| “Now we know how we should have built it.” Learning creates debt even for good teams.      | “What’s a seam?” Debt taken on without knowing better. | Build / dependency Defect | A pinned framework version past end of support A known bug deferred: multi-day bookings slip through |

Why classify? Prudent, deliberate debt is a business tool, as long as it is recorded and repaid. Reckless debt is a process or skill problem, and repaying it without fixing the cause just refills it.

A systematic mapping study (Li, Avgeriou and Liang) identified ten kinds of debt; six common ones are shown.

## Measuring debt in code: complexity metrics, executed

radon run on the legacy RoomBook rules function. Two metrics, two different verdicts.

| Metric                | What it counts                                            | Legacy check() | Reading                                          |
|-----------------------|-----------------------------------------------------------|----------------|--------------------------------------------------|
| Cyclomatic complexity | Decisions + 1: each if, loop, and boolean operator        | 20             | Rank C; above the limit of 10 (NIST SP 500- 235) |
| Maintainability index | Size, Halstead volume, complexity, comments, scaled 0–100 | 47.9           | Rank A: radon calls anything above 19 fine       |
| Source lines          | Non-blank, non-comment lines                              | 25             | All in one function                              |

MI = 100/171 × (171 − 5.2·ln V − 0.23·G

16.2·ln L + comment term)

V = 501.6 (Halstead volume) G = 20 L = 25

Why they disagree: complexity carries only 5.2% of the index’s deductions. To fall from rank A to B on complexity alone, this function would need a complexity of about 235.

Points deducted from 171 (legacy check)

| Complexity: 0.23·G 4.6 |     |      |           |      |           |
|------------------------|-----|------|-----------|------|-----------|
| Volume: 5.2·ln V       |     |      |           | 32.3 |           |
| Size: 16.2·ln L        |     |      |           |      | 52.1      |
|                        | 0.0 | 10.0 | 20.0 30.0 | 40.0 | 50.0 60.0 |

## Turning findings into a debt figure, and the assumption hidden inside

How a widely used static-analysis tool converts issues into a maintainability grade.

debt = Σ remediation estimate of each issue dev cost = minutes per line × lines of code debt ratio = debt ÷ dev cost

| Grade      | A    | B     | C      | D      | E     |
|------------|------|-------|--------|--------|-------|
| Debt ratio | ≤ 5% | 6–10% | 11–20% | 21–50% | > 50% |

| Same component, same issues | 30 min per line | 15 min per line |
|-----------------------------|-----------------|-----------------|
| Lines of code               | 2,400           | 2,400           |
| Remediation estimate        | 35 hours        | 35 hours        |
| Debt ratio                  | 2.9%            | 5.8%            |
| Grade                       | A               | B               |

SonarQube default maintainability grid; default cost to develop one line: 30 minutes.

Principal only

Each issue adds minutes, whether or not that code ever changes.

The grade moved; the code did not

Only the per-line assumption changed; its origin is undocumented.

Use the figure for trends inside one codebase, not as a verdict. Remediation estimates are per-rule guesses, and the ratio measures principal only: it cannot see interest, because it does not know how often each file changes.

Once a number becomes a target, teams optimize the number (Goodhart’s law).

## Hotspots: where debt actually charges interest

Real data: psf/requests at release v2.32.3. Interest is paid where complex code keeps changing.

|                               |     |             | Each point is one source file |             |     |     |     |           | The hotspot: models.py                                                                                      |
|-------------------------------|-----|-------------|-------------------------------|-------------|-----|-----|-----|-----------|-------------------------------------------------------------------------------------------------------------|
|                               |     |             | utils.py                      |             |     |     |     | models.py | 816 commits and total complexity 214. Its worst function scores 21. Hotspot score 1.00; the next file 0.30. |
|                               | 200 |             |                               |             |     |     |     |           |                                                                                                             |
| Total cyclomatic complexity   | 150 |             |                               |             |     |     |     |           |                                                                                                             |
|                               |     | cookies.py  |                               | sessions.py |     |     |     |           |                                                                                                             |
|                               | 100 |             |                               |             |     |     |     |           |                                                                                                             |
|                               |     | adapters.py |                               |             |     |     |     |           |                                                                                                             |
|                               |     | •           |                               |             |     |     |     |           |                                                                                                             |
|                               |     | 100         | 200                           | 300 400 500 | 600 | 700 | 800 | 900       |                                                                                                             |
| Commits that touched the file |     |             |                               |             |     |     |     |           |                                                                                                             |

**Read it honestly:** The top three files hold 59.2% of commits, but also 50.5% of the code. It is the product of churn and complexity that singles out one file.

How each point was computed:

```bash
git log --follow --format=%H -- FILE | wc -l   # commits (churn)
radon cc -s -t FILE                             # total cyclomatic complexity
```

## Managing debt, and what happens when nobody does

Debt is managed like any other risk: make it visible, price it, and repay it on purpose.

| Practices that work                                                                                                           | Case: Knight Capital (SEC order)                                                                                                |
|-------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|
| Make it visible. Record each debt item as a backlog item: location, symptom, estimated interest, owner.                       | A trading feature called Power Peg had been unused for years, but its code was never removed.                                   |
| Prioritize by interest. Repay in hotspots first; code nobody changes can wait.                                                | An earlier change moved its fill-counting logic, and Power Peg was not retested.                                                |
| Repay continuously. Leave each file a little cleaner than you found it, and reserve explicit capacity in every release cycle. | A new feature reused Power Peg’s activation flag. The deployment missed one of eight servers, where the flag woke the old code. |
| Delete what is dead. Unused code and retired flags look harmless; they are loaded traps.                                      | To fill 212 customer orders, it sent millions of orders and got                                                                 |
| Retest what you touch, including old paths you believe are unused.                                                            | over 4 million executions in about 45 minutes. Loss: over \$460 million.                                                        |
|                                                                                                                               | Lesson: dead code and a reused flag are debt whose interest came due at once.                                                   |

## Legacy code: understand it before you change it

Feathers’ working definition: legacy code is simply code without tests.

## ~58%

## How people comprehend code (classic models)

of professional developers’ time goes to program comprehension (78 developers, 3,148 hours; seniors spend less)

Top-down: form a hypothesis about what the code is for, then confirm it in the code.

Bottom-up: read statements and group them into meaningful chunks.

As-needed: experienced maintainers mix both, reading only what the change requires and switching strategy when stuck.

| Technique                            | What it gives you                                          |
|--------------------------------------|------------------------------------------------------------|
| Run it, then read its tests (if any) | Observed behavior before theory                            |
| git log -L :check:booking/policy.py  | The history of one function, change by change              |
| Trace one request end to end         | Real call paths and data, not imagined ones                |
| Scratch refactoring                  | Refactor freely to understand, then throw the changes away |
| Ask an AI to explain the code        | A fast first hypothesis, to be checked, never trusted      |

## Refactoring: smells point to named, behavior-preserving changes

Fowler: a change to internal structure that makes code easier to understand and cheaper to modify, without changing observable behavior.

| Code smell                                                                                                                              | Typical refactoring (Fowler’s catalog)               | Where it appears in RoomBook                                                                                |
|-----------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| Mysterious name                                                                                                                         | Rename Variable, Change Function Declaration         | u, s, e, ex, n                                                                                              |
| Magic literals                                                                                                                          | Replace Magic Literal                                | 2, 4, 7, 22, 3, "ERR5"                                                                                      |
| Duplicated code                                                                                                                         | Extract Function, Consolidate Conditional Expression | Two duration checks; status test twice                                                                      |
| Long function                                                                                                                           | Extract Function, Decompose Conditional              | All six rules in one body                                                                                   |
| Flag argument                                                                                                                           | Remove Flag Argument                                 | flag=False bypasses a limit                                                                                 |
| Hand-written loop                                                                                                                       | Replace Loop with Pipeline                           | Counting upcoming bookings                                                                                  |
| The two hats                                                                                                                            |                                                      | Why named refactorings matter                                                                               |
| While refactoring, never change behavior. While changing behavior, do not restructure. Switch hats deliberately, and commit separately. |                                                      | Each has known mechanics and preconditions, so IDE engines can apply many of them automatically and safely. |

## The legacy code, read closely

booking/policy.py as found: one function, no tests, cyclomatic complexity 20.

|                      | booking/policy.py (lines 4–27) |                                                                                      | 4     | Cryptic parameter names; a flag argument that bypasses a rule.                                    |
|----------------------|--------------------------------|--------------------------------------------------------------------------------------|-------|---------------------------------------------------------------------------------------------------|
| 4                    | def                            | check(u, room, s, e, ex, flag=False):                                                |       |                                                                                                   |
| now = datetime.now() |                                |                                                                                      |       |                                                                                                   |
| 6                    |                                | if s < now:                                                                          |       |                                                                                                   |
|                      |                                | return "ERR1" if (e - s).seconds / 3600 > 2 and u["type"] != "grad": 5 return "ERR2" |       | Hidden dependency on the system clock: results change with time, so it cannot be tested reliably. |
| 10                   |                                | if (e - s).seconds / 3600 > 4:                                                       |       |                                                                                                   |
| 11                   |                                | return "ERR2"                                                                        |       |                                                                                                   |
| 12                   |                                | if s.hour < 7 or e.hour > 22:                                                        |       |                                                                                                   |
| 13                   |                                | return "ERR3"                                                                        | 8–11  | Two duration checks with magic numbers.                                                           |
| 14                   |                                | if s.weekday() >= 5 and u["type"] == "undergrad":                                    |       | .seconds ignores whole days: a 26-hour booking                                                    |
| 15                   |                                | return "ERR4"                                                                        |       | reads as 2 hours.                                                                                 |
| 16                   |                                | for b in ex:                                                                         |       |                                                                                                   |
| 17                   |                                | if b["room"] == room and b["status"] != "cancelled":                                 |       |                                                                                                   |
| 18                   |                                | if s < b["end"] and b["start"] < e:                                                  |       | Rejects any booking ending at 23:00, although the                                                 |
| 19                   |                                | return "ERR5"                                                                        | 12    | building closes at 23:00. Bug or rule? Nobody                                                     |
| 20                   |                                | n = 0                                                                                |       | knows.                                                                                            |
| 21                   |                                | for b in ex:                                                                         |       |                                                                                                   |
| 22                   |                                | if b["user"] == u["id"] and b["status"] != "cancelled":                              |       |                                                                                                   |
| 23                   |                                | if b["start"] > now:                                                                 |       |                                                                                                   |
| 24                   |                                | n = n + 1                                                                            | 16–24 | Two loops repeat the same status test; result                                                     |
| 25                   |                                | if n >= 3 and not flag:                                                              |       | codes are bare strings.                                                                           |
| 26                   |                                | return "ERR6"                                                                        |       |                                                                                                   |
| 27                   |                                | return "OK"                                                                          |       |                                                                                                   |

## Get it under test: open a seam, then pin current behavior

A seam is a place where you can change behavior without editing that place (Feathers). Here, the clock.

# booking/policy.py: the seam is one optional parameter; old callers are unaffected def check(u, room, s, e, ex, flag=False, now=None): if now is None: now = datetime.now() # tests/test\_policy\_characterization.py: one of 15 def test\_multi\_day\_booking\_slips\_through(): # Surprising: .seconds ignores whole days, so 26 hours reads as 2. assert check(UG, "L1", at(MON, 8), at(MON + timedelta(1), 10), [], now=NOW) == "OK"

| Legacy code change algorithm  | Result, executed                                       |
|-------------------------------|--------------------------------------------------------|
| 1. Identify change points     | 15 tests, all passing on the legacy code.              |
| 2. Find test points           | Coverage: lines 25/26, branches 25/26.                 |
| 3. Break dependencies (seams) | The one missed line is the default clock call itself.  |
| 4. Write tests                |                                                        |
| 5. Make changes and refactor  | Pinned quirks: 23:00 end, 26-hour booking, rule order. |

**Characterization, not correction:** A characterization test records what the code does, not what it should do. Surprises are written down and raised with the product owner, not fixed in passing.

## Refactor in small, verified steps: the actual commit log

Each commit is one named refactoring; the full suite runs after every one.

| Commit  | Step                                                             | Tests   | CC of check() | MI   |
|---------|------------------------------------------------------------------|---------|---------------|------|
| 7e115b3 | Legacy booking policy, as found (no tests)                       | none    | 20            | 47.9 |
| 080f118 | Introduce a seam: inject the clock through an optional parameter | none    | 21            | 47.3 |
| c79113f | Add characterization tests that pin current behavior             | 15 pass | 21            | 47.3 |
| 0dd2d23 | Rename Variable: intention-revealing names                       | 15 pass | 21            | 47.3 |
| e372c77 | Replace Magic Literal: named limits and result codes             | 15 pass | 21            | 56.1 |
| d2469d7 | Extract Function and Consolidate Conditional Expression          | 15 pass | 18            | 61.5 |
| 902c2d3 | Replace Loop with Pipeline                                       | 15 pass | 18            | 63.1 |
| b25864a | Extract Function: one named function per business rule           | 15 pass | 11            | 59.5 |

Extra check: equivalence on generated inputs

Legacy and final versions return identical results on all 6,048 generated cases.

Read the MI column critically

MI rose, then fell slightly in the last step, because more named functions mean more lines. Judgment, not one metric, decides.

## Before and after: what changed, and what deliberately did not

booking/policy.py, final check()

def check(user, room, start, end, bookings, override\_limit=False, now=None): if now is None: now = datetime.now() if start < now: return IN\_PAST if \_hours(start, end) > \_limit(user): return TOO\_LONG if \_outside\_hours(start, end): return CLOSED if \_weekend\_blocked(user, start): return WEEKEND active = [b for b in bookings if \_active(b)] if \_conflict(room, start, end, active): return CONFLICT if (\_upcoming(user, active, now) >= MAX\_UPCOMING and not override\_limit): return LIMIT return OK

| Measure                          | Legacy | Refactored |
|----------------------------------|--------|------------|
| Cyclomatic complexity of check() | 20     | 11         |
| Total complexity, all functions  | 20     | 28         |
| Functions                        | 1      | 9          |
| Maintainability index            | 47.9   | 59.5       |
| Source lines                     | 25     | 43         |
| Automated tests                  | 0      | 15         |
| Observable behavior              |        | identical  |

Complexity was moved and named Six business rules are essential complexity; check() now reads like the policy.

The two quirks are still there, on purpose. Fixing the 23:00 rule or the 26-hour booking changes behavior: a separate commit, with its own test and review.

## AI-assisted refactoring: where it genuinely helps

Evidence from peer-reviewed studies and industrial reports, not vendor claims.

## Good at the how, weak at the where

Across 180 real refactorings, ChatGPT’s proposed solutions matched or beat human experts in 63.6% of 176 cases.

Unprompted, it found only 28 of 180 opportunities; naming the refactoring type and narrowing the search raised this from 15.6% to 86.7% (Liu et al.).

## Better with deterministic tools

EM-Assist lets the model propose Extract Method candidates, filters them with static analysis, and lets the IDE apply them: it recovered 53.4% of real developer refactorings versus 39.4% for the best static-only tool (Pomian et al.).

## Mechanical change at scale Comprehension and drafting

Repetitive edits across hundreds of files, such as type or API migrations, where build and tests can verify each change automatically. Explaining unfamiliar code, proposing names, and drafting characterization tests, as hypotheses for a human to check against real behavior.

Pattern: the model proposes; tools that can be checked (refactoring engines, compilers, tests) apply and verify; a human decides.

## How AI refactorings go wrong: six failure modes

Each is documented in research or industrial reports; several can pass a test suite.

| Failure mode                      | Evidence                                                                                                                                       |
|-----------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| Silent behavior change            | 13 of 176 ChatGPT and 9 of 137 Gemini refactorings changed functionality or broke syntax (Liu et al.)                                          |
| Plausible but invalid suggestions | 76.3% of LLM Extract Method suggestions were hallucinations: invalid or useless (Pomian et al.)                                                |
| Edits beyond the request          | Reformat-only, comment-only, and irrelevant changes at industrial scale (Google migration study)                                               |
| Non-determinism                   | The same prompt yields different results on different runs; outputs must be checked every time                                                 |
| Changing the test to fit the code | A failing test is ‘fixed’ by editing its expectation, which removes the evidence                                                               |
| Debt amplification                | Across 211 million changed lines, moved (refactored) code fell from 24.8% to 9.5% while copy-pasted code overtook it (GitClear; correlational) |

Mitigation reported to work: detect what the model did, then re-apply it with a tested refactoring engine. That approach re-applied 94.3% of model refactorings and avoided every buggy one (Liu et al.).

## Demonstration: an AI-style cleanup that looks better

Illustrative: constructed to reproduce two reported failure categories; not captured from a particular model.

|                                                                                                                     | Proposed replacement for booking/policy.py                                                 | Line 9: a hidden fix                                                                    |
|---------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| 4 def                                                                                                               | check(user, room, start, end, bookings, flag=False, now=None): now = now or datetime.now() | Comparing full durations is “cleaner”, and it                                           |
| 6                                                                                                                   | limit = 4 if user["type"] == "grad" else 2                                                 | changes the answer for bookings that span days: a behavior change inside a refactoring. |
|                                                                                                                     | if start < now: return "ERR1" if end - start > timedelta(hours=limit):                     |                                                                                         |
| 10                                                                                                                  | return "ERR2"                                                                              |                                                                                         |
| 11                                                                                                                  | if start.hour < 7 or end.hour > 22:                                                        |                                                                                         |
| 12                                                                                                                  | return "ERR3"                                                                              |                                                                                         |
| 13                                                                                                                  | if start.weekday() >= 5 and user["type"] == "undergrad":                                   | Line 15: an over-narrow condition                                                       |
| 14                                                                                                                  | return "ERR4"                                                                              |                                                                                         |
| 15                                                                                                                  | active = [b for b in bookings if b["status"] == "confirmed"]                               | “Not cancelled” became “confirmed”,                                                     |
| 16                                                                                                                  | if any(b["room"] == room and start < b["end"] and b["start"] < end                         | assuming those are the only two statuses.                                               |
| 17                                                                                                                  | for b in active):                                                                          |                                                                                         |
| 18                                                                                                                  | return "ERR5"                                                                              |                                                                                         |
| 19                                                                                                                  | upcoming = sum(1 for b in active                                                           |                                                                                         |
| 20                                                                                                                  | if b["user"] == user["id"] and b["start"] > now)                                           |                                                                                         |
| 21                                                                                                                  | if upcoming >= 3 and not flag:                                                             |                                                                                         |
| 22                                                                                                                  | return "ERR6"                                                                              |                                                                                         |
| Why it looks better                                                                                                 |                                                                                            |                                                                                         |
| 23                                                                                                                  | return "OK"                                                                                |                                                                                         |
| 21 source lines instead of 25; MI 51.5 instead of 47.9.                                                             |                                                                                            |                                                                                         |
| Same task as before: refactor check() without changing behavior. Reviewer’s question: which lines change an answer? |                                                                                            |                                                                                         |

## Did the safety net catch it? Three executed runs

The characterization suite from earlier, run against the AI-style version.

| Run 1 · original suite         | The tempting move                                                                 | Run 2 · edited suite           | Run 3 · data-derived test                               |
|--------------------------------|-----------------------------------------------------------------------------------|--------------------------------|---------------------------------------------------------|
| 14 pass, 1 fail: the multi-day |                                                                                   | 15 pass, 0 fail. Line coverage | Statuses in the real expected 'ERR5': a double booking. |
| booking test. The hidden fix   | ERR2: “the old behavior was                                                       | 19/19 and branch coverage      | database: confirmed,                                    |
| is caught.                     | Edit the failing test to expect a bug anyway.” Code and test now change together. | 12/12: 100%. Looks done.       | pending, cancelled. New test: 1 fail, got 'OK',         |

Control: the same data-derived test against the hand-refactored code: 16 pass, 0 fail.

## Three lessons

A green run with 100% coverage shows the tests ran, not that behavior was preserved. Tests protect only the input classes they contain. A test edited in the same change as the code is no longer evidence.

## Measuring the net itself: mutation testing

Seed small faults (mutants) into the code. A good suite fails, killing each mutant.

|          | Mutation score: mutants killed out of 88 100.0% | Surviving mutant (before)           | What it revealed                          |
|----------|-------------------------------------------------|-------------------------------------|-------------------------------------------|
| 100% 90% | 90.9%                                           | 3600 → 3601 in both duration checks | No test 1 second over a limit             |
| 80% 70%  |                                                 | hour < 7 → hour <= 7, or < 8        | No booking starting at 07:00              |
| 60% -    |                                                 | end.hour > 22 → >= 22               | No booking ending at 22:30                |
| 50%      |                                                 |                                     |                                           |
| 40%      |                                                 | b["start"] < e → <= e               | Touching bookings tested on one side only |
| 30%      |                                                 |                                     |                                           |
| 20%      |                                                 | b["start"] > now → >= now           | No booking starting exactly now           |
| 10%      |                                                 |                                     |                                           |

| 0% |                        |                  | now = datetime.now() → None | Default clock path never run |
|----|------------------------|------------------|-----------------------------|------------------------------|
|    | Characterization suite | + targeted tests |                             |                              |

Before: 80 of 88 killed, 8 survived.

After 7 boundary tests and the data test: 88 of 88.

Limit: no surviving mutant pointed to the missing ‘pending’ status. Mutation testing finds weak assertions at existing boundaries, not input classes nobody thought of.

## A protocol for safe refactoring, with and without AI

The same discipline in both columns; AI adds specific checks, it never removes one.

| Step                | Without AI                                                          | With AI, add                                                               |
|---------------------|---------------------------------------------------------------------|----------------------------------------------------------------------------|
| 1 · Pin behavior    | Characterization tests from the code and from real production data  | AI may draft tests; a human checks every expectation                       |
| 2 · Test the tests  | Coverage to find unrun code; mutation score to find weak assertions | Same; never let the model judge its own tests                              |
| 3 · Small steps     | One named refactoring per commit; full suite after each             | Prompt names the refactoring, the scope, and ‘no behavior or test changes’ |
| 4 · Separate hats   | Behavior changes in their own commit, with their own test           | Reject any AI change that edits code and tests together                    |
| 5 · Review the diff | Read every changed condition, constant, and rule order              | Prefer IDE engines to apply what the model proposed                        |
| 6 · Gate            | Continuous-integration checks must pass before merge                | Record AI assistance as the team’s policy requires                         |

Red flags in any refactoring diff: a changed comparison, a narrowed condition, reordered guards, or an edited test expectation.

## Modernizing a legacy system without stopping it

Replace a running system piece by piece, behind a stable interface.

| 1 · Intercept                              | 2 · Grow                                                                                         |                        | 3 · Retire             |
|--------------------------------------------|--------------------------------------------------------------------------------------------------|------------------------|------------------------|
| Facade / routing layer                     |                                                                                                  | Facade / routing layer | Facade / routing layer |
| Legacy                                     |                                                                                                  | New rules Legacy       | New rules              |
| All traffic still goes to the legacy code. | Booking checks go to the new service; the rest stays. Legacy receives no traffic and is removed. |                        |                        |

Strangler fig (Fowler): the new system grows around the old one until the old one can be removed.

| Branch by abstraction                     | Parallel change |
|-------------------------------------------|-----------------|
| Put an interface in front of the old code |                 |
| inside the codebase, build the new        |                 |
| implementation behind it, switch, then    |                 |
| delete the old one.                       |                 |

Expand: support old and new forms. Migrate callers. Contract: remove the old form. Each phase ships and can be rolled back.

The big-bang rewrite Discards the knowledge buried in the old code, such as the quirks the characterization tests found, and delivers nothing until the end.

## Case study: an LLM-assisted code migration at Google

Peer-reviewed industrial report: changing integer identifiers from 32 to 64 bits across a monorepo.

| Find references | Classify | LLM edits | Validate | Human review |
|-----------------|----------|-----------|----------|--------------|
|-----------------|----------|-----------|----------|--------------|

Validation ladder: the model answered; not whitespace-only; parses and differs; a second model call judges necessity; builds; ex isting tests pass. Then code owners approve.

|                       | 595 submitted code changes |        |     |     |     |     |
|-----------------------|----------------------------|--------|-----|-----|-----|-----|
| LLM only              |                            |        |     |     |     | 214 |
| LLM, then human edits |                            |        |     |     |     | 229 |
| Human only            |                            |        |     | 152 |     |     |
|                       | 0                          | 50 100 | 150 |     | 200 | 250 |

## Results and caveats

39 migrations, 3 developers, 12 months; 74.45% of changes and 69.46% of edits generated by the model.

The 50% time saving is the developers’ own estimate, not a measurement; there was no controlled comparison. An earlier manual migration of one identifier took about two years.

What made it safe: builds and existing regression tests checked every change; pre-existing test failures blocked automation; the two largest migrations rolled out slowly.

## Check your understanding

Work individually, then compare with a neighbor. Each problem has a precise answer.

1 · Pay or carry?

## 2 · Kill the mutant

A feature takes 3 days in clean code and 5 with the cruft. Cleaning up costs 7 days. From which upcoming feature does cleaning up first become cheaper? Show the cumulative totals. check() contains if hours > 2. The tests use 1 hour and 3 hours. Which mutant of this line survives, and what single test kills it?

3 · Refactoring or not?

## 4 · Review the pull request

Classify each: (a) rename n to upcoming; (b) replace .seconds with total\_seconds(); (c) move the past-start check after the length check; (d) extract \_overlaps(). An AI change rewrites status != "cancelled" as status == "confirmed". All tests pass with 100% coverage. Name two checks you would make before approving it.

## Key takeaways and sources

• Decay is the default. Complexity grows unless someone works to reduce it.  
• Debt has principal and interest; repay where code keeps changing (hotspots).  
• Every metric has a blind spot. Use several, and read their assumptions.  
• Legacy code is code without tests: open a seam, pin behavior, then refactor in small verified steps.  
• Green tests are not proof. Tests guard only the inputs they contain; mutation testing and real data close gaps.  
• With AI: the model proposes, tools verify, humans decide; never accept code and test edits together.

| Sources                                                                                                       |
|---------------------------------------------------------------------------------------------------------------|
| Lehman, M. M. Programs, life cycles, and laws of software evolution. Proc. IEEE 68(9), 1980.                  |
| ISO/IEC/IEEE 14764:2022; IEEE Computer Society, SWEBOK Guide v4.0, 2024.                                      |
| Avgeriou, P., Kruchten, P., Ozkaya, I., Seaman, C. Managing technical debt (Dagstuhl Seminar 16162), 2016.    |
| Fowler, M. Refactoring, 2nd ed., 2018; TechnicalDebt and TechnicalDebtQuadrant, martinfowler.com.             |
| Feathers, M. Working Effectively with Legacy Code. Prentice Hall, 2004.                                       |
| Watson, A. H., McCabe, T. J. Structured Testing. NIST SP 500-235, 1996.                                       |
| Xia, X., et al. Measuring program comprehension. IEEE TSE 44(10), 2018.                                       |
| U.S. SEC. In the Matter of Knight Capital Americas LLC, Release 34-70694, 2013.                               |
| Inozemtseva, L., Holmes, R. Coverage is not strongly correlated with test suite effectiveness. ICSE 2014.     |
| Liu, B., et al. Potential of LLMs in automated software refactoring. Automated Software Engineering, 2025.    |
| Pomian, D., et al. EM-Assist: safe automated Extract Method refactoring with LLMs.                            |
| FSE Companion 2024.                                                                                           |
| Ziftci, C., Nikolov, S., et al. Migrating code at scale with LLMs at Google. FSE 2025.                        |
| GitClear. AI Copilot Code Quality report, 2025. Data: psf/requests v2.32.3; tools radon, coverage.py, mutmut. |