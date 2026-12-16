# Module 8 Study Guide: CI/CD, DevSecOps, and Branch Protection

**Lecture 1:** Integrate Early, Deliver Safely: Continuous Integration & Continuous Delivery with GitHub Actions
**Lecture 2:** Guarding the Pipeline: DevSecOps, Branch Protection, and AI in CI/CD

**Running example (both lectures):** a campus study-room booking API called **RoomBook**, built with Django,
Django REST Framework (DRF), and MongoDB, with a GitHub Actions pipeline.

**Course:** CSC 325 Software Engineering, Computer Systems Department, Farmingdale State College (SUNY).
Developed by Ilknur Aydin, Moaath Alrajab, and Lorraine Greenwald.

---

## Contents

- [Big picture](#big-picture)
- [Lecture 1: CI/CD with GitHub Actions](#lecture-1-cicd-with-github-actions)
  - [Learning goals and SLO](#l1-learning-goals-and-slo)
  - [Part 1: Why integrate continuously](#part-1-why-integrate-continuously)
  - [Part 2: How GitHub Actions runs your checks](#part-2-how-github-actions-runs-your-checks)
  - [Part 3: Delivery and the deployment pipeline](#part-3-delivery-and-the-deployment-pipeline)
  - [Part 4: Measuring delivery (DORA)](#part-4-measuring-delivery-dora)
  - [Lecture 1 takeaways and sources](#lecture-1-takeaways-and-sources)
- [Lecture 2: Guarding the Pipeline](#lecture-2-guarding-the-pipeline)
  - [Part 1: The pipeline is a target](#part-1-the-pipeline-is-a-target)
  - [Part 2: Security checks as pipeline stages](#part-2-security-checks-as-pipeline-stages)
  - [Part 3: Protect main with a ruleset](#part-3-protect-main-with-a-ruleset)
  - [Part 4: Flaky tests, self-healing tests, and AI in the pipeline](#part-4-flaky-tests-self-healing-tests-and-ai-in-the-pipeline)
  - [Lecture 2 sources](#lecture-2-sources)
- [Glossary](#glossary)
- [Numbers and facts to memorize](#numbers-and-facts-to-memorize)
- [Self-check questions](#self-check-questions)

---

## Big picture

- **Lecture 1** is about *integrating* work often and *delivering* it safely. A team's pipeline should catch
  semantic merge conflicts, be able to turn red, pin everything that floats, build one artifact, and promote
  it through staging to production behind a release gate.
- **Lecture 2** is about *protecting* that pipeline. The pipeline reads your code, holds your secrets, and can
  deploy to production, so attackers target it. Defences: treat outside input as data, use least-privilege
  tokens, pin actions by SHA, run security checks as stages, protect `main` with rulesets and Code Owners,
  and never let flaky-test retries, "self-healing" tests, or AI agents decide what "correct" means.

---

# Lecture 1: CI/CD with GitHub Actions

Opening hook: *"Two developers, two green branches, one red main."* The lecture explains why that happens,
how a pipeline catches it, and how the same pipeline carries a tested build all the way to production.

## L1 learning goals and SLO

The lecture has four parts. Each ends with something you can apply to a real repository.

| Part | Topic |
|------|-------|
| 1 · Why | Why integration hurts, what CI actually is, and what the evidence does and does not show |
| 2 · First workflow | The GitHub Actions model, a first workflow read line by line, and the ways a red build hides |
| 3 · Delivery | Continuous Delivery vs. Continuous Deployment, the deployment pipeline, and a multi-stage workflow |
| 4 · Measure | How delivery performance is measured, plus problems to check your understanding |

By the end you should be able to:

1. Explain a **semantic merge conflict** and why only an automated test suite on an integrated mainline catches it.
2. Apply a **three-question test** to decide whether a team is really doing CI or only running a build service.
3. Write and read a **GitHub Actions workflow** (events, jobs, steps, runners) and say **which commit each run actually tested**.
4. Distinguish **Continuous Delivery** from **Continuous Deployment** precisely, and state the **deployment-pipeline principles**.
5. Build a **multi-stage workflow** with job dependencies, a database service, one promoted artifact, and a deployment gate.

**Lecture SLO:** Build and configure a working GitHub Actions CI/CD pipeline (build, test, stage, deploy) and
justify each stage against the problem it solves.

---

## Part 1: Why integrate continuously

### The problem: integration cost grows faster than the work

Three ways a team can combine its work. They differ mainly in **how often** they integrate:

| Approach | How it works |
|----------|--------------|
| **Pre-release integration** | Everyone builds separately for months; integration is a phase at the end. |
| **Feature branches** | Each feature merges when it is finished; others integrate with it on their next pull. |
| **Continuous integration** | Everyone pushes to one mainline at least daily; each integration is minutes of work. |

**Why frequency matters:** integration is about the *connections between changes*. The number of pairs of
changes that might interact grows as **n(n−1)/2**:

| Changes | Pairs |
|---------|-------|
| 3 | 3 |
| 4 | 6 |
| 10 | 45 |
| n | n(n−1)/2 |

**Read the evidence carefully:**
- The author most associated with CI (Martin Fowler) argues integration effort grows **non-linearly** with
  the amount integrated, but **states plainly he knows of no serious study measuring it**. His support is
  practitioner experience.
- The pair-counting model is an argument for **plausibility, not a measurement**. The actual measurements
  come later (Hilton et al., below).

### Case: two green branches (semantic merge conflict)

Ana and Ben both start from the same `main`. Each runs the tests. Each sees green.

**Ana changes what `duration()` returns** (hours → whole minutes):

```python
# main, before
def duration(start, end):
    """Length of a booking, in hours."""
    return (end - start).total_seconds() / 3600

# ana/minutes, after (her test now expects 90)
def duration(start, end):
    """Length of a booking, in whole minutes."""
    return int((end - start).total_seconds() // 60)
```

**Ben adds a two-hour booking limit** (branched from the *old* main):

```python
# ben/limit, branched from the old main
MAX_HOURS = 2

def exceeds_limit(start, end):
    """Bookings longer than MAX_HOURS are refused."""
    return duration(start, end) > MAX_HOURS

# his tests
def test_three_hours_is_refused():
    assert exceeds_limit(T(9), T(12))

def test_one_hour_is_fine():
    assert not exceeds_limit(T(9), T(10))
```

Results on each branch: `ana/minutes: 3 passed`, `ben/limit: 5 passed`.

**Prediction question:** Ana merges first, Ben second. Git reports no conflict. What happens to main, and which
of Ben's two tests notices?

### What the merge did: a clean merge and a red main

*Git merges text. It has no idea what the text means.*

`git log --graph` (real output):

```
*   8d2af5c Merge branch 'ben/limit'
|\
| * d123142 Add 2-hour booking limit
* | 29609b4 duration() returns minutes
|/
* 6f27341 Booking rules + tests
```

`pytest` on the merged main (real output, trimmed):

```
def test_one_hour_is_fine():
    assert not exceeds_limit(T(9), T(10))
E   assert not True
FAILED booking/tests/test_limit.py::test_one_hour_is_fine
1 failed, 4 passed in 0.02s
```

| Kind of conflict | Detected by | In this case |
|------------------|-------------|--------------|
| **Textual**: both edit the same lines | Git, at merge time | None. The edits touch different lines, so Git merges silently. |
| **Semantic**: a change alters meaning another change relies on | **Only tests that run on the integrated code** | `duration()` now returns 60 for one hour, and 60 > 2, so a one-hour booking is refused. |

**Key lesson, the test that still passed:** `test_three_hours_is_refused` is green on the broken main because
180 > 2 is true. **It passes for the wrong reason.** A suite that tested only refusals would have shipped this
bug. *A test earns its keep by being able to fail.* Testing **both sides of the boundary** is what caught it.

### What continuous integration is, and the three-question test

**CI is a practice. A CI service is a tool that supports the practice.**

**Definition:** each team member "merges their changes into a codebase together with their colleagues changes
at least daily"; each integration is verified by an automated build, including tests, to detect integration
errors quickly.

**The unit of CI is the shared mainline.** A build that never lands on it has not integrated with anyone.

**The three-question test** (Humble's test, as described by Fowler). Keep your hand up only while every answer is yes:

1. Does everyone push to a shared mainline **at least once a day**?
2. Does every one of those pushes trigger **an automated build and test**?
3. When the build breaks, is it usually green **again within ten minutes**?

Typical audience result: over half of hands go down at Q1, about half of the rest at Q2, and only a few remain.

**Question 3 has a precise meaning.** "Green" means the **fast commit build** (compile and unit tests) passes.
If you can't fix it within ten minutes, the expected move is to **revert to the last green commit, then fix calmly**.

**Why revert first:** a red mainline blocks everyone else's integration. Reverting restores the team's shared
state in seconds; debugging can take hours.

### Contested: is a build service on feature branches "CI"?

Two defensible positions. You should be able to argue both.

| The strict position | The pull-request position |
|---------------------|---------------------------|
| CI requires **full mainline integration**. Running builds on a branch others can't see is **semi-integration**: it checks your branch against main, not against colleagues' unmerged work. | Pull requests add **pre-integration review**, which matters for teams whose members are part-time, unfamiliar with each other, or new: the **open-source setting** where the workflow originated. |
| Proponents call the tool-without-practice pattern **"CI theater"**, and note that **"trunk-based development"** was coined partly to escape the diluted term. | **Short-lived branches** with a build on every update capture much of the benefit, and the build tests the **merged result**. |

**The real variables that decide the argument:**

| Variable | Why it decides the argument |
|----------|-----------------------------|
| **Branch lifetime** | A branch merged within a day is, in effect, CI. A branch open for two weeks is not, whatever the tooling. |
| **Review latency** | Waiting days for approval is where pull-request workflows most often lose the rapid feedback CI exists to give. |

**Why this matters beyond words:** a study that counts "projects using a CI service" measures **tool adoption,
not the practice**. Keep that in mind when you read any statistic about CI.

### The practices behind CI: eleven practices in four demands

| Demand | Named practices | Test you can apply today |
|--------|-----------------|--------------------------|
| **Everything is reproducible** | Put everything in a version-controlled mainline · Automate the build | A fresh clone on a machine with only an OS can build and test with **one command**. |
| **The build judges itself** | Make the build self-testing · Keep the build fast | Any failing test fails the build (**"99.9% green is still red"**), and the commit build takes minutes, not hours. |
| **The rhythm is daily** | Everyone pushes to the mainline every day · Every push triggers a build · Fix broken builds immediately · Hide work-in-progress | Nobody's work sits unintegrated for more than a day; unfinished features ship switched off (**feature flag**, or the entry point added last). |
| **Reality is visible** | Test in a clone of production · Everyone can see what's happening · Automate deployment | Tests use the same database engine and versions as production; build status is visible to the whole team; deployment is a **script, not a checklist**. |

**For this stack:** "a clone of production" means tests run against **real MongoDB, not a mock**. That's why
the multi-stage pipeline adds a MongoDB service container for its integration stage.

### What the evidence shows, and what it can't show

**Findings (Hilton et al., ASE 2016), the most-cited large study of CI adoption:**
- **34,544** GitHub projects; **1.53 million** builds; **442** surveyed developers.
- **40%** of all projects used a CI service; in the most-starred group, **70%** did.
- Projects with CI released **0.54** times a month vs. **0.24** without, and **0.34** for the same projects *before* they adopted CI.
- Median pull request with CI status merged **1.6 hours sooner**.
- Top reasons for *not* using CI: **unfamiliarity (47%)**, **no automated tests (44%)**.

**Limits a careful reader notes:**
- **Correlational.** Popular, active projects may adopt CI *and* release often for the same underlying reason.
- **Construct.** "Uses CI" means "uses a CI service": tool adoption, not practice.
- **Self-selection.** **92%** of survey respondents used CI, against 40% in the corpus.
- **Era.** Data came from the **Travis CI** period, before GitHub Actions existed.
- The authors state several of these threats themselves.

**Second, independent line of evidence: DORA.** Large practitioner surveys by the DORA research program associate
higher delivery performance with teams that:
- keep **three or fewer active branches**,
- merge to the mainline **at least daily**,
- avoid **code freezes** and **integration phases**.

**What to conclude:** two different methods (repository mining and practitioner surveys) point the same way.
Neither is a controlled experiment. **"CI causes better outcomes" is a well-supported hypothesis, not a proven law.**

### Keep the build fast: feedback time is a cost on every push

**Guideline:** a commit build of **about ten minutes**. Slower checks move to a later stage.

| Stage | Contents | Behaviour |
|-------|----------|-----------|
| **Commit build** | compile · lint · unit tests | Minutes; takes shortcuts (**test doubles**) to stay fast; **a failure stops the line**. |
| **Secondary build** | real database · end-to-end | Slower and more realistic. When it finds a bug, **add a commit-stage test** so the bug is caught earlier next time. |

**Worked example: what waiting costs**
- 5 developers × 6 integrations a day = **30 builds/day**.
- If each developer waits for the result:
  - 20-minute build → **600 developer-minutes/day (10 hours)**
  - 5-minute build → **150 developer-minutes/day (2.5 hours)**
- This is an upper bound (people switch tasks), but switching has its own cost.

| Where the minutes go | Typical fix |
|----------------------|-------------|
| Re-downloading dependencies on every run | **Cache** them, keyed on the lock file |
| Tests that talk to a real database or network | Move them to the secondary stage; use test doubles in the commit stage |
| Running everything in one sequence | Split into **jobs that run in parallel** |

**Rule of thumb:** the moment your commit build drifts past ten minutes, **treat it as a defect in the build**.
It's far cheaper to fix while the code base is small.

---

## Part 2: How GitHub Actions runs your checks

**An event starts a workflow; a workflow runs jobs; each job runs steps on a fresh machine.**

Example: Event (`push` · `pull_request`) → Workflow (`.github/workflows/ci.yml`) → Job "test" on a fresh
`ubuntu-24.04` VM → steps: `uses: actions/checkout@v7`, `uses: actions/setup-python@v7`,
`run: pip install -r requirements.txt`, `run: python -m pytest` → Check on the commit. A Job 2 (if any) runs
in parallel unless it `needs` job 1.

**Three rules that explain most surprises:**
1. **One job = one fresh machine.** Nothing survives from the previous run or from other jobs, except what you
   explicitly pass as an **artifact** or **cache**.
2. **Steps run in order and share a file system.** A step fails when its command **exits non-zero**; the
   remaining steps are skipped and the job fails.
3. **Jobs run in parallel by default.** Order them only when one needs another's result. This is the key for
   multi-stage pipelines.

An **action** is a reusable, versioned step someone published (checkout, setup-python). A **run step** is just
a shell command. **Most CI logic is run steps.**

### Six terms, each with the rule that bites

| Term | What it is | The rule that bites |
|------|------------|---------------------|
| **Workflow** | A YAML file in `.github/workflows/` | GitHub reads it **from the commit that triggered the event**, so a branch runs its own version of the workflow. |
| **Event** | What starts a run: `push`, `pull_request`, `workflow_dispatch`, `schedule` | By default `pull_request` fires when a PR is **opened, reopened, or its head branch is updated**, *not* when the base branch moves. |
| **Job** | A group of steps on one runner | Jobs run in parallel; `needs:` orders them. **Default timeout is 360 minutes**; set your own. |
| **Step** | `uses:` an action, or `run:` a shell command | Fails on a non-zero exit code. **The default Linux shell is `bash -e` without `pipefail`.** |
| **Action** | A reusable, versioned step, e.g. `actions/checkout@v7` | `@v7` is a **tag the publisher can move**. A full **commit SHA cannot move**: stricter, and harder to keep updated. |
| **Runner** | The machine that executes a job | GitHub-hosted runners are **fresh per job**. Labels like `ubuntu-latest` change what machine you get over time. |

### The repository under test

Organised so the pipeline can run fast checks first and slow checks later.

```
roombook/
  .github/workflows/ci.yml        first workflow
  .github/workflows/pipeline.yml  multi-stage pipeline
  booking/rules.py                booking rules, pure Python
  booking/models.py               Django model
  booking/views.py                DRF endpoint
  booking/tests/unit/             fast: no database
  booking/tests/integration/      slow: needs MongoDB
  config/settings.py              reads MONGODB_URI
  requirements.txt                exact versions
  ruff.toml                       lint rules, pinned
```

**`requirements.txt` (complete file):**

```
django==6.1.1
djangorestframework==3.18.1
django-mongodb-backend==6.1.0
pytest==9.1.1
```

The MongoDB backend 6.1.0 declares **Django ≥ 6.1, < 6.2** and **Python ≥ 3.12**. **Its version must track Django's minor version.**

- **Why the rules live in pure Python:** `rules.py` imports nothing from Django or MongoDB, so its tests need no
  database and run in **hundredths of a second**. That makes them ideal for the fast commit build. The HTTP → ORM →
  MongoDB path is tested separately, in a later stage, against a real database.
- **Why the tests are split by folder:** **the folder is the pipeline stage.** `unit/` runs on every push in
  seconds; `integration/` runs once the fast stage is green. A pipeline can then say, in one line each, which
  tests belong to which stage.

### Your first workflow, line by line (`.github/workflows/ci.yml`, complete)

```yaml
 1  name: CI
 2
 3  on:
 4    push:
 5      branches: [main]
 6    pull_request:
 7
 8  permissions:
 9    contents: read
10
11  jobs:
12    test:
13      runs-on: ubuntu-24.04
14      timeout-minutes: 10
15      steps:
16        - uses: actions/checkout@v7
17        - uses: actions/setup-python@v7
18          with:
19            python-version: "3.12"
20            cache: pip
21        - run: pip install -r requirements.txt
22        - run: python -m pytest booking/tests/unit
```

| Lines | Meaning |
|-------|---------|
| 3–6 | Run on every push to `main` and on every pull request. These test **different commits** (see below). |
| 8–9 | The job's token may read the repository and nothing else: **least privilege by default**. |
| 13 | A **pinned image**, not `ubuntu-latest`. |
| 14 | Fail after **10 minutes** instead of the **360-minute** default. |
| 16 | The runner starts empty. Checkout fetches the commit under test, **only that one commit, by default**. |
| 17–20 | Install Python 3.12 and **cache pip downloads** between runs. |
| 22 | **The verdict.** pytest's exit code decides green or red. |

### Which commit did that green check actually test?

`push` and `pull_request` look similar in YAML. **They test different code.**

| Trigger | `GITHUB_REF` | What is checked out and tested | When it runs again |
|---------|--------------|-------------------------------|--------------------|
| `push` to main | `refs/heads/main` | The commit that was pushed. | On every later push to main. |
| `pull_request` | `refs/pull/N/merge` | A **merge commit** GitHub creates by merging the PR head into the base branch: your code as it would look **after merging**. | When the PR is opened, reopened, or its head branch gets a new commit. **Not when the base branch moves.** |

**Why not simply `on: push` for everything?**
- A push to a feature branch tests **the branch alone**, not the branch merged with the current main. The
  semantic conflict from the Ana/Ben case **would pass**.
- Restricting `push` to `main` and adding `pull_request` avoids **running twice** for every commit on a PR branch.

**Two details that trip people up:**
- If a step needs the PR's own head commit, use **`github.event.pull_request.head.sha`**. `GITHUB_SHA` is the
  **merge commit**.
- A general **YAML 1.1** parser reads the key `on:` as the **boolean `true`**. GitHub parses it correctly; your
  own scripts that read workflow files may not.

### A fresh machine every run: pin everything that floats

*If a green build can turn red with no code change, something in it was not pinned.*

| What floats | Pin it as | Why, concretely |
|-------------|-----------|-----------------|
| Runner image: `ubuntu-latest` | `ubuntu-24.04` | `ubuntu-latest` moves from Ubuntu 24.04 to **26.04** in a gradual rollout, **19 Oct – 19 Nov 2026**. During the rollout any job may land on either image. |
| Python: "3.x" | `"3.12"` | Django 6.1 and the MongoDB backend require **Python ≥ 3.12**. An older or newer interpreter changes what installs. |
| Packages: `django` | `django==6.1.1` | The MongoDB backend 6.1.0 accepts **only Django 6.1.x**; an unpinned upgrade breaks installation. |
| Actions: `…@main` | `…@v7`, or a full commit SHA | Current majors (Sep 2026): **checkout v7, setup-python v7, upload-artifact v7, download-artifact v8**. Many tutorials still show v4. |
| Tool configuration | `ruff.toml` committed to the repo | While preparing this example, a lint config outside the repo added extra rules: the same code **failed 6 checks on one machine and passed on another**. |

**Pinning is a trade-off, not a free win.** Pinned versions stop drifting, and also stop receiving fixes.
**Pin, then upgrade deliberately, in a commit of its own**, so CI tells you whether the upgrade broke anything.

### Green or red is an exit code, and exit codes can be hidden

Every result was reproduced on the example repository with pytest 9.1.1.

| pytest exit code | Meaning | Build |
|------------------|---------|-------|
| **0** | All collected tests passed | green |
| **1** | Some tests failed | red |
| **4** | Usage error, e.g. the test path does not exist | red |
| **5** | No tests were collected | red |

**Exit code 5 is your friend.** A wrong path, or files named `check_*.py` instead of `test_*.py`, gives red
instead of a silent "0 tests, all passed".

**Three ways a failing suite reports green:**

| Pattern | What happens |
|---------|--------------|
| `pytest \|\| true` | Exit status **forced to 0**. Measured: suite with 1 failure → exit 0. |
| `pytest \| tee log.txt` | **A pipeline's status is its last command.** The default run shell is `bash -e` without `pipefail`. Measured: exit 0; with pipefail: exit 1. |
| `continue-on-error: true` | The **step shows red, but the job (and the check) is green.** |

**The fix for the pipe case:**

```yaml
- run: python -m pytest | tee pytest.log
  shell: bash          # bash -eo pipefail
```

(Explicitly setting `shell: bash` makes GitHub run `bash -eo pipefail`.)

**Why this matters:** *a pipeline that cannot turn red is worse than no pipeline.* It tells the team broken code is fine.
**Test your pipeline:** break a test on purpose and confirm the check turns red.

### Hands-on: make it green, make it red, read the log

1. Create `.github/workflows/ci.yml` with the file above; commit it on a branch.
2. Push and open a pull request. Open the **Actions** tab and watch the run: queued → in progress → ✓.
3. Break a test on purpose (change `== 90` to `== 91` in `test_rules.py`) and push.
4. Open the red run, expand the failing step, and find the `FAILED` line and the assertion above it.
5. Revert the change and push again. The same pull request turns green.
6. Compare the SHA shown on each run with your branch's head commit. Why do they differ? (Because the PR run tests the **merge commit**.)

What step 4 shows (real output, trimmed):

```
def test_duration_of_ninety_minutes():
    assert duration(T(9), T(10, 30)) == 91
E   assert 90 == 91
booking/tests/unit/test_rules.py:11: AssertionError
FAILED booking/tests/unit/test_rules.py::test_duration... 1 failed, 4 passed in 0.03s
```

**Reading a red run like a professional:**
- **Read from the bottom up.** The summary names the test; the `E` lines show **actual vs. expected**; the `file:line` points at the assertion.
- **Ask what changed.** With small, frequent integrations only a few commits can be responsible: diff them.
  Reproduce locally with the same command the step ran.
- **Can't fix it in ten minutes? Revert first, then investigate.**

### The stale green check

Reproduced with the example: Ben's PR is green, main goes red. Nobody did anything wrong.

| Time | Event | Check result |
|------|-------|--------------|
| **t1** | Ben opens his PR. Check tests Ben + main@t1 | ✓ 5 passed |
| **t2** | Ana's PR merges; main moves. Ben's check is **not re-run** | still ✓ (**stale**) |
| **t3** | Ben merges on that ✓. Push to main runs CI on Ben + Ana | ✗ 1 failed |

**What the green check promised:** "Ben's change merged into main *as it was at t1* passes." That was true. It
said nothing about main at t3.

The push-to-main run still catches the bug, **but only after main is broken for everyone**. That's why the workflow
keeps **both triggers**.

**Ways teams close the gap:**
- **Update the branch from main** before merging, which re-runs the check.
- **Require branches to be up to date** before merging (a repository rule).
- A **merge queue** tests each PR combined with the PRs merging ahead of it, then merges only if that combination is green.

### Speed and cost: caching, matrices, and minutes

*Every minute a job runs is a minute someone waits, and in private repositories, pays for.*

**A matrix job (from `pipeline.yml`, lines 24–36):**

```yaml
unit:
  runs-on: ubuntu-24.04
  strategy:
    matrix:
      python-version: ["3.12", "3.13"]
  steps:
    - uses: actions/checkout@v7
    - uses: actions/setup-python@v7
      with:
        python-version: ${{ matrix.python-version }}
        cache: pip
    - run: pip install -r requirements.txt
    - run: python -m pytest booking/tests/unit
```

One job definition becomes **two jobs**, one per Python version, running in parallel. **Twice the confidence,
twice the minutes.** The matrix **fails fast by default**: one failure cancels the rest.

**Cache vs. artifact (not interchangeable):**

| | Cache | Artifact |
|--|-------|----------|
| Purpose | Reuse slow-to-fetch files between runs (pip downloads) | Keep files a job **produced**: pass them to later jobs, or download them after the run |
| Rule | A job **must still work if the cache is missing** | Kept **90 days** by default |

**Billing (GitHub-hosted, standard runners):**

| Account | Included per month |
|---------|--------------------|
| Public repositories | **Free** |
| Private: GitHub Free | **2,000 minutes** |
| Private: GitHub Pro / Team | **3,000 minutes** |
| Beyond quota, Linux 2-core | **$0.006 per minute** |

**Hard limits:** a job on a GitHub-hosted runner may run **at most 6 hours**; a matrix may produce **at most 256
jobs per run**. Minutes are charged to the **repository owner**, not the person who pushed.

---

## Part 3: Delivery and the deployment pipeline

### Three terms, used precisely

"CD" is ambiguous in conversation. It names two different policies.

Flow: Commit to mainline → Build + automated tests → Deploy to staging + acceptance → **release gate (a person decides)** → Production.

| Term | Definition |
|------|------------|
| **Continuous Integration** | Everyone integrates to the mainline at least daily; every integration is verified by an automated build and tests. |
| **Continuous Delivery** | Every change that passes the pipeline is **releasable at any moment**. Releasing it is a **business decision: a button**. |
| **Continuous Deployment** | Every change that passes the pipeline is **released to production automatically**. **There is no button.** |

- **Continuous Delivery is a prerequisite for Continuous Deployment.** The two differ **only** in whether the
  release gate is **a person or nothing**.
- When someone says "we do CD", **ask which one**. The engineering is almost identical; the **risk policy is completely different**.

### The deployment pipeline: every commit is a release candidate

Each stage tries to **reject** the candidate. Surviving every stage earns release-readiness.

| Stage | Contents | Time |
|-------|----------|------|
| **Commit stage** | compile · lint · unit tests | minutes |
| **Acceptance stage** | integration and behaviour tests | tens of minutes |
| **Staging** | deployed like production · smoke tests | per release candidate |
| **Production** | same artifact, same deploy script | business decision / automatic |

Confidence in the candidate rises left to right; each stage is slower and more expensive to run.

**What makes it a pipeline, not a script:**
- Every commit to the mainline enters it. **There is no special "release build".**
- A failure at any stage **stops that candidate**; later stages never run on it.
- Stages are ordered **cheap and fast first**, so most bad candidates die quickly.

**How pipelines get better over time:** when a late stage catches a bug, ask *could an earlier, faster stage have
caught it?* If so, add that test there. Over time the commit stage gets stronger and the expensive stages find
less. The pipeline **improves instead of just growing longer**.

### Six pipeline principles, and the failure each prevents

| Principle | Failure it prevents | In `pipeline.yml` |
|-----------|---------------------|-------------------|
| **Build once; promote the same package** | What you tested is not what you shipped | `package` builds one archive; both deploy jobs download that artifact |
| **Deploy the same way to every environment** | Production is the first place the deploy procedure ever runs | The staging and production jobs are identical except for `environment:` |
| **Smoke-test every deployment** | "Deployed" is mistaken for "working" | **Not yet**: the deploy steps are placeholders; a real one would call a health endpoint |
| **Test in a copy of production** | Bugs that only exist in the real engine | Integration tests run against a real **MongoDB 8.0** container |
| **Every change goes through the pipeline** | Batches hide which change broke things | Runs on every push to main and every pull request |
| **Stop the line on any failure** | Bad candidates slip onward; failures pile up | `needs:`: if a stage fails, every job after it is skipped |

**Being honest about gaps is part of the method.** The pipeline meets **five of the six** (missing: smoke tests).
Knowing which one it doesn't meet is more useful than pretending it meets all.

### Case: Knight Capital, August 2012 (a manual deployment, eight servers, one missed)

As documented in the regulator's (U.S. SEC) findings:

| When | What happened |
|------|---------------|
| **27 Jul 2012** | New order-routing code is deployed **by hand**, a few servers a day, to **8 production servers**. A technician **does not copy it to one of them**. |
| No review | No second technician checks the deployment; no written procedure requires one. |
| **1 Aug, 9:30** | The new code **reuses a flag** that once switched on long-retired logic. On the eighth server, the old logic is still there, and the flag activates it. |
| **≈ 45 min** | **212** customer orders fan out into **over 4 million executions**, **397 million shares**, **154 stocks**. |
| Outcome | A loss of about **$460 million** on unwanted positions. |

**Which principles were missing:**
- **Deploy the same way everywhere:** a person copied files server by server.
- **Build once, promote the same package:** servers ended up running different code.
- **Smoke-test deployments:** nothing checked that all 8 ran the new version.

**Resist the easy conclusion.** "A pipeline would have prevented it" is a **counterfactual**. Safety researchers
(Allspaw) warn that **hindsight makes one missing step look obvious**. The code also reused a flag and left dead
logic in production. **Accidents come from interactions of several weaknesses; automation removes one of them.**

### A multi-stage workflow: `pipeline.yml`, six jobs

Arrows are `needs:` dependencies:

```
lint (ruff, pinned) ─┐
unit (3.12) matrix ──┼──> integration (MongoDB 8.0 service) ──> package (main only · build once)
unit (3.13) matrix ──┘          ──> deploy-staging (environment: staging)
                                ──> deploy-production (environment: production)
```

`package`, `deploy-staging`, and `deploy-production` (the shaded jobs) **run only on a push to main**; on a pull
request they're skipped.

- **Parallel by default:** lint and both unit jobs start together. **The slowest one sets the commit-stage time, not the sum.**
- **Stop the line:** if any job fails, every job that needs it is skipped. **No red candidate ever reaches packaging.**
- **One run per branch at a time:** a newer PR commit **cancels** the older run. On main, runs **queue** instead:
  **never cancel a deploy half-way.**

### The integration stage: a real MongoDB for every run

```yaml
38  integration:
39    needs: [lint, unit]
40    runs-on: ubuntu-24.04
41    services:
42      mongodb:
43        image: mongo:8.0
44        ports: ["27017:27017"]
45        options: >-
46          --health-cmd "mongosh --eval 'db.runCommand({ping:1})'"
47          --health-interval 5s --health-retries 10
48    env:
49      MONGODB_URI: mongodb://localhost:27017
50    steps:
51      - uses: actions/checkout@v7
52      - uses: actions/setup-python@v7
53        with: { python-version: "3.12", cache: pip }
54      - run: pip install -r requirements.txt
55      - run: python manage.py test booking.tests.integration
```

| Line | Meaning |
|------|---------|
| 41 | `services:` a fresh `mongo:8.0` container starts beside the job and is **destroyed when the job ends**. **Linux runners only.** |
| 44 | Port mapping: the job's steps reach it at `localhost:27017`. |
| 46 | **Health check:** steps wait until MongoDB answers a ping, so there's no "connection refused" race. |
| 49 | `settings.py` reads `MONGODB_URI`, so **the same code runs locally and in CI**. |
| 55 | Django's test runner creates, uses, and removes its own test database. |

**Stack-specific fact:** in this MongoDB backend, Django's **`transaction.atomic()` is a no-op**, so `TestCase`
isolates tests by **flushing the database after each one**: slower, but correct on a standalone server. A
**replica set** is needed only for the backend's own transaction API.

### Build once, promote the same artifact

```yaml
57  package:
58    needs: integration
59    if: github.ref == 'refs/heads/main'
60    runs-on: ubuntu-24.04
61    steps:
62      - uses: actions/checkout@v7
63      - run: git archive -o roombook.tar.gz HEAD
64      - uses: actions/upload-artifact@v7
65        with:
66          name: roombook-${{ github.sha }}
67          path: roombook.tar.gz
68
69  deploy-staging:
70    needs: package
71    runs-on: ubuntu-24.04
72    environment: staging
73    steps:
74      - uses: actions/download-artifact@v8
75        with:
76          name: roombook-${{ github.sha }}
77      - run: sha256sum roombook.tar.gz   # record what was deployed
```

| Line | Note |
|------|------|
| **59** | **Package only on main.** On a PR, `github.ref` is `refs/pull/N/merge`, so this one test is enough for the two triggers. |
| **63** | **Build the candidate once**, from the exact commit that passed every stage. |
| **66** | The artifact is **named by commit SHA**: one candidate per commit, **never overwritten**. |
| **72** | Refers to a **configured environment**, the hook for **protection rules**. |
| **77** | **Placeholder deploy.** It records the **SHA-256** of what was deployed; production must print the **same hash**. |

### The release gate: one setting separates Delivery from Deployment

```yaml
79  deploy-production:
80    needs: deploy-staging
81    runs-on: ubuntu-24.04
82    environment: production
83    steps:
84      - uses: actions/download-artifact@v8
85        with:
86          name: roombook-${{ github.sha }}
87      - run: sha256sum roombook.tar.gz   # must match staging
```

**The YAML is the same either way.** What differs is how the environment "production" is configured:

| Environment "production" configured with… | Result |
|---------------------------------------------|--------|
| **A required reviewer rule** | The job **waits for a named person to approve** → **Continuous Delivery** |
| **No protection rule** | The job runs **as soon as staging succeeds** → **Continuous Deployment** |

**Plan caveat (check before you rely on it):**
- On GitHub **Free, Pro and Team** plans, **required reviewers and wait timers work only in public repositories**.
- Environments in private repositories need **Pro, Team or Enterprise**. A private repo on the **Free** plan has
  **no environment gate**.
- Common substitute: a separate production workflow **started by hand with `workflow_dispatch`**.

**What a gate is (and isn't) for:**
- A reviewer should approve a **release decision**: timing, communication, risk.
- A reviewer should **not** be the only thing checking correctness. If approval is where bugs get caught, the
  automated stages are missing tests.
- **Environment secrets are released to a job only after its approval.**

---

## Part 4: Measuring delivery (DORA)

**Five metrics, two factors.** These are the measures used by the largest long-running research program on
software delivery (DORA).

| Factor | Metric | Definition | Where your pipeline's data comes from |
|--------|--------|------------|----------------------------------------|
| **Throughput** | **Change lead time** | Time from commit to successful production deployment | Commit timestamp → production job finish |
| **Throughput** | **Deployment frequency** | How often changes are deployed | Count of successful production jobs |
| **Throughput** | **Failed deployment recovery time** | Time to recover from a deployment that needs immediate intervention | Incident start → fixing deployment |
| **Instability** | **Change fail rate** | Share of deployments needing immediate intervention (rollback, hotfix) | Deployments followed by a fix or revert |
| **Instability** | **Deployment rework rate** | Share of deployments that are unplanned, caused by a production incident | Deployments linked to incidents |

**How the set has changed:**
- **2023:** "mean time to recover" became **failed deployment recovery time**.
- **2024:** **deployment rework rate** added: **four keys became five**.

**How to use them, and how not to:** track **one application over time**. **Do not rank teams by them**: a
measure that becomes a target stops measuring (**Goodhart's law**).

---

## Lecture 1 takeaways and sources

**Key takeaways:**
- CI is a **practice**: integrate to one mainline at least daily, verified by automated tests. A build service alone is not CI.
- **Git merges text; only tests catch meaning.** Test both sides of every boundary.
- Know **which commit your check tested**, and when it went **stale**.
- A pipeline **must be able to turn red**. Check exit codes and pipes; break it on purpose.
- **Pin what floats**, then upgrade deliberately.
- **Build once, deploy the same way everywhere, stop the line.** Delivery vs. deployment is **one setting**.

**Sources:**
- Fowler, M. "Continuous Integration." martinfowler.com, rev. 18 Jan 2024.
- Fowler, M. "Continuous Integration Certification." bliki, 18 Jan 2017 (Humble's test).
- Humble, J., & Farley, D. *Continuous Delivery*. Addison-Wesley, 2010. Ch. 5.
- Hilton, M., et al. "Usage, Costs, and Benefits of Continuous Integration in Open-Source Projects." ASE 2016, 426–437. doi:10.1145/2970276.2970358
- U.S. SEC. In the Matter of Knight Capital Americas LLC, Rel. No. 70694, 16 Oct 2013.
- Allspaw, J. "Counterfactual Thinking, Rules, and the Knight Capital Accident." 2013.
- DORA. "Software delivery performance metrics"; "A history of DORA's metrics." dora.dev.
- GitHub Docs: workflow syntax; events; service containers; environments; billing; limits. GitHub Changelog, 17 Sep 2026 (Ubuntu 26.04).
- django-mongodb-backend 6.1 documentation and source (transactions, configuration).
- All facts, versions and outputs checked 27 September 2026.

---

# Lecture 2: Guarding the Pipeline

*A pipeline can read your code, hold your secrets, and deploy to production.* Today: how attackers use that,
how to make main unbreakable by accident, and where AI helps, and misleads.

## Part 1: The pipeline is a target

It runs code from many sources, with access to everything you protect.

**What a pipeline can reach:**
- The **source code**, and often permission to change it.
- **Secrets**: database passwords, cloud keys, deploy tokens. The **artifact** that will be deployed.
- **Production**, through the deploy job.

### Case: a trusted action turns hostile (March 2025, tj-actions/changed-files)

| When | What |
|------|------|
| **14 Mar** | An attacker with write access to a popular action, **`tj-actions/changed-files`**, **points its version tags at a malicious commit**. |
| Effect | Every workflow using the action **by tag** runs code that **dumps runner memory, including secrets, into the job log**. |
| Scale | Used in **more than 23,000 repositories**. Public repositories have **public logs**. |
| **15 Mar** | Advisory published; tracked as **CVE-2025-30066**. Advice: **rotate every secret** those workflows could see. |

The RoomBook pipeline: lint and unit tests, integration tests against a real MongoDB, then package, staging, and production.

**The question for today:** nothing in that pipeline was malicious when it was written. What would it take for
someone else to make it so, and what stops them?

### DevSecOps and "shift left", and a claim to stop repeating

Security becomes a set of automated checks in the same pipeline, run on every change.

**What DevSecOps means in practice:**
- Security checks become **pipeline stages**, run automatically on every change, with the **same red/green verdict as tests**.
- **The pipeline itself (its actions, tokens, and secrets) is part of the software supply chain** and must be secured too.
- U.S. guidance (**NIST SP 800-204D, 2024**) maps these pipeline measures to the **Secure Software Development Framework (SSDF)**.

**The famous "100× later" chart: a claim to stop repeating.**
- Widely cited: a defect costs **~100 times more** to fix in production than in design, attributed to the
  "**IBM Systems Sciences Institute**".
- Traced back, the source is **1981-or-older internal course notes, with no published data**.
- A later study of **171 projects** found **time-to-fix was usually not significantly different by phase**.

**So why shift left at all? Use the arguments that hold up:**
1. **Fast feedback.** A finding on the pull request reaches the author while the change is fresh, the same reason tests run in the pipeline.
2. **Exposure.** A vulnerable dependency or leaked secret that reaches main is public, deployed, or both. Blocking before merge narrows that window.
3. **Automation.** A check that runs on every change cannot be forgotten under deadline pressure.

### A threat model for one workflow

Every input an outsider can influence is an entry point. Each has a standard defence.

| Entry point | What an outsider controls | Standard defence |
|-------------|---------------------------|------------------|
| Issue / PR titles, bodies, branch names | Arbitrary text that ends up inside your workflow | **Never put it in a script; pass it as an environment variable** |
| Pull request from a fork | The code, and the workflow file, on their branch | `pull_request` runs with a **read-only token and no secrets**; **avoid `pull_request_target`** |
| Third-party actions | Whatever commit a version tag points to today | **Pin to a full commit SHA** |
| The job's `GITHUB_TOKEN` | Anything the token is allowed to do | `permissions: contents: read`; grant more **per job, only when needed** |
| Secrets | Anything that prints, encodes, or sends them | **Few secrets; never structured (JSON/YAML) secrets**, because redaction relies on **exact match** |
| Status checks | Anyone with write access can set any status | **Require checks from an expected source: GitHub Actions** |

**Principle:** treat everything that arrives from outside the repository's maintainers as **data, never as code**,
then check where your workflow breaks that rule.

### Script injection: when an issue title becomes code

Reproduced: the workflow, the linter's finding, and what the shell actually ran.

**Vulnerable step** (`on: issues, opened`):

```yaml
run: echo "Triage ${{ github.event.issue.title }}"
```

**An attacker opens an issue titled:**

```
Bug"; echo "INJECTED as $(whoami)
```

**What the shell ran, and printed (real run):**

```
echo "Triage Bug"; echo "INJECTED as $(whoami)"
Triage Bug
INJECTED as root
```

**actionlint caught it before any run:** *"github.event.issue.title" is potentially untrusted. Avoid using it
directly in inline scripts. Instead, pass it through an environment variable.*

**The fix: the title travels as data.**

```yaml
- env:
    TITLE: ${{ github.event.issue.title }}
  run: echo "Triage $TITLE"
```

Output: `Triage Bug"; echo "INJECTED as $(whoami)` (printed literally, not executed).

- **Why it happens:** GitHub **replaces the expression in the script text before the shell starts**. The shell
  can't tell your quotes from the attacker's.
- **Why the fix works:** with an environment variable, the shell expands `$TITLE` **as a value**; it's never
  parsed as code. Fixed version: **actionlint reports no findings**.

### Lock down what the workflow trusts (`security.yml`)

```yaml
 8  permissions:
 9    contents: read
...
16  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
17    with:
18      persist-credentials: false
19  - uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97  # v7.0.0
```

| Control | Lines | Why |
|---------|-------|-----|
| **Least-privilege token** | 8–9 | The job's token can read the repository and nothing more. A compromised step **cannot push code or create releases**. |
| **Pin by commit SHA** | 16, 19 | A tag can be moved: exactly what happened in March 2025. **A full commit SHA is the only immutable reference.** The comment keeps it human-readable. |
| **`persist-credentials: false`** | 18 | By default checkout **leaves the token in the local git config** for later steps. This job never pushes, so it removes it. |

**Trade-off:** SHA pins **never update themselves**. Let a bot (such as **Dependabot**) propose updates, and
review each one. **Since v7, checkout refuses to check out fork code in `pull_request_target` and `workflow_run`
unless you explicitly opt in.**

---

## Part 2: Security checks as pipeline stages

Three checks (plus a GitHub feature), different questions. Results are from real runs on the example.

| Check | Question it answers | Blind spot | Result on the example |
|-------|---------------------|------------|-----------------------|
| **pip-audit** (dependencies) | Do our pinned packages have published vulnerabilities? | Unknown flaws; our own code | Pinned set: **none**. Same app on **Django 4.2.0: 51 advisories, exit 1** |
| **bandit** (our Python code) | Does our code use risky patterns (`shell=True`, `eval`, weak crypto…)? | Framework misconfiguration; data flow across files | **0 findings** |
| **`manage.py check --deploy`** (Django settings) | Are the production settings safe (HTTPS, cookies, middleware, key)? | Anything outside settings | Original settings: **4 warnings, exit 0** |
| **Secret scanning** (GitHub feature) | Did someone commit a credential? | Secrets it has no pattern for | **Push protection** can block the push itself |

**Look at the last column.** Three of the four checks found nothing, and **the one that found real problems exited 0,
so a pipeline would have stayed green**. **No single tool is "the security check".** Each answers one question, and
each has its **own exit-code contract you must verify**.

### Triage: what the four warnings really meant

`manage.py check --deploy` on the example's original settings:

| Warning | What it says | Triage for this API |
|---------|--------------|---------------------|
| **security.W001** | No `SecurityMiddleware`: HSTS, SSL redirect, and nosniff settings have no effect | **True positive.** Production must force HTTPS. |
| **security.W002** | No clickjacking (`X-Frame-Options`) middleware | **Low risk now** (a JSON API is not framed) but cheap to fix. |
| **security.W003** | No CSRF middleware | **Not exploitable today** (no cookie sessions). **Becomes critical the day session login is added.** |
| **security.W009** | `SECRET_KEY` is short or weak | **True positive**: the code fell back to a weak default key. **bandit did not flag it.** |

**Triage is a decision, recorded.** Every finding ends as **fix**, **accept with a reason**, or **false positive with
a reason**: written down, not silenced. **A check that cries wolf gets disabled.** Keep the rules sharp enough that
red means act.

**Two fixes, both verified:**
1. Add the middleware, and switch production hardening on with an environment variable (**`DJANGO_SECURE=1`**), so
   local tests still run over plain HTTP.
2. Run the check with **`--fail-level WARNING`**: exit 1 on any warning.
Result: **0 issues**.

### The security stage, as code (`security.yml`, lines 23–33)

```yaml
23  - run: pip install -r requirements.txt pip-audit==2.10.1 bandit==1.9.4
24  - name: Known-vulnerable dependencies
25    run: pip-audit -r requirements.txt
26  - name: Static analysis of our own code
27    run: bandit -q -r booking config -x booking/tests
28  - name: Production settings check
29    env:
30      DJANGO_SECURE: "1"
31    run: |
32      export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
33      python manage.py check --deploy --fail-level WARNING
```

| Line | Note |
|------|------|
| 23 | **Tools pinned to exact versions**, like the application's own dependencies. |
| 25 | **pip-audit exits 1** when any pinned package has a published vulnerability. |
| 27 | **bandit scans our code, not the tests** (tests use `assert` by design). |
| 32 | A **strong throw-away key, generated per run.** No real secret is needed to check settings. |
| 33 | **`--fail-level WARNING` turns warnings into a red build.** |

*Every tool pinned, every gate on an exit code.*

---

## Part 3: Protect main with a ruleset

Rules that hold for everyone, including people who are in a hurry.

| Rule | What it guarantees |
|------|--------------------|
| Restrict deletions · Block force pushes | Main **cannot be deleted** or have its **history rewritten** |
| Require a pull request before merging | **No direct pushes**; every change is proposed and visible |
| Required approvals · Require review from Code Owners | A second person (**the right person**) reads each change |
| Require status checks to pass | **Named checks** must succeed on the pull request |
| Require branches to be up to date (**strict**) | Checks ran against the **current** main, not an old one |

**Rulesets vs. classic branch protection:**
- **Several rulesets can apply to one branch**; the **most restrictive** version of each rule wins.
- **Anyone with read access can see** the active rulesets.
- A **bypass list** names who may skip them: **keep it empty or tiny**.

**Plan caveat:** rulesets and protected branches work in **public repositories on GitHub Free**. **Private repositories
need Pro, Team, or Enterprise.** A private repo on the Free plan has **no enforceable protection**: the rules become
**team agreements only**.

### Required status checks: four traps

Each is documented behaviour. Each has let broken code merge somewhere.

| Trap | What happens |
|------|--------------|
| **1. A skipped workflow blocks forever** | If path or branch filters skip the whole workflow, its required check stays **Pending** and the PR **cannot merge**. |
| **2. A skipped job may let failures through** | If job B needs job A and A fails, B is skipped, and **a skipped job counts as passing**. Requiring only B is not enough. |
| **3. Names must match, and recently run** | Required checks are chosen **by name**, from checks that **succeeded in the last seven days**. **A matrix makes one check per combination.** |
| **4. Anyone with write access can set a status** | Unless you choose an **expected source (GitHub Actions)**, a script can post a green status with that name. |

**The fix for trap 2: one gate job.**

```yaml
57  ci-gate:
58    if: always()
59    needs: [lint, unit, integration]
60    runs-on: ubuntu-24.04
```

- Line 58, **`if: always()`**: the gate runs **even when a stage fails**. Its first step **exits 1 if any needed
  job's result is `failure` or `cancelled`**.
- **Require `ci-gate` (and `security`), not the individual stages.**

**Also:** a **merge queue** only works if your workflow listens for the **`merge_group`** event as well as
`pull_request`; otherwise the queue waits for checks that never run.

### Hands-on: protect your team's main branch

About **fifteen minutes**. Needs **admin access** and a **public repository on the Free plan**.

1. Commit the `ci-gate` job and the security workflow. Let both run green once on a pull request, **so their names become selectable**.
2. **Settings → Rulesets → New ruleset → New branch ruleset.** Name it "protect-main", set enforcement to **Active**, target the default branch.
3. Turn on: restrict deletions, block force pushes, require a pull request (**1 approval, Code Owners review**).
4. Require status checks: add **`ci-gate` and `security`**; set the source to **GitHub Actions**; require branches to be **up to date**.
5. Test it: try to push straight to main; **it must be rejected**.
6. Open a pull request that breaks a test. **The merge button must stay blocked** until you fix it.

**You're done when:** a direct push to main is rejected; a red PR can't be merged, **even by you**; the rules page
is visible to every teammate.

**If your repository is private** (Free plan), rulesets can't be enforced. Options: make the repo public, use an
organization plan that supports it, or **document the rules as a team agreement, and say so honestly**.

### Who guards the guard? Changes to the pipeline itself

*A pull request runs the workflow file from its own merge commit, including its own edits.*

**The loophole:** a PR can edit the workflow that checks it: **delete the test step, add `continue-on-error`, or
loosen a test's assertion**. Its checks then pass, honestly, on the weakened pipeline. **Required checks alone cannot
catch this.**

**The fix: `.github/CODEOWNERS` (complete file):**

```
# Changes to the pipeline or to the tests need a maintainer review
/.github/         @fsc-csc325/roombook-maintainers
/booking/tests/   @fsc-csc325/roombook-maintainers
```

With **Require review from Code Owners**, any change under `.github/` or the tests needs a **maintainer's approval,
however green its checks are**.

| Change in the pull request | Who must approve |
|----------------------------|------------------|
| Application code only | Any one reviewer |
| A workflow file | A maintainer (code owner of `/.github/`) |
| A test's expected value | A maintainer (code owner of `/booking/tests/`) |

The team name is an example: replace it with your own team, or with individual `@usernames`.

---

## Part 4: Flaky tests, self-healing tests, and AI in the pipeline

### Flaky tests: same code, different verdict

**A flaky test passes and fails on the same code. Retrying it hides the question.**

**How common, and why:**
- **Google (2016):** about **1.5%** of test runs flaky; **16%** of tests showed some flakiness; **84%** of
  pass-to-fail transitions involved a flaky test.
- **Top causes in 201 fixes (Luo et al., 2014):** **async wait, concurrency, test order**. **Unordered collections**
  are a named smaller cause.

**A flaky test, written for this lecture:**

```python
# booking/rules.py
def first_free(free_rooms):
    """Suggest one free room to the user."""
    return next(iter(free_rooms))

# test
from booking.rules import first_free

def test_suggests_a_free_room():
    assert first_free({"L-204", "L-205", "L-206"}) == "L-204"
```

**Why it flips:** Python **randomises string hashing per process**, so a **set's iteration order changes between
runs**. Seeds 0 and 1 pass; 2 and 3 fail. **Measured: 60 failures in 100 runs of identical code.**

**Retry until green?** With a 60% failure rate, three attempts all fail only **0.6 × 0.6 × 0.6 ≈ 22%** of the time.
**The build is green 78% of the time.** The pipeline now says "fine", while users get a **random room suggestion** each time.

### AI flaky-test triage: what it can do, and where the fix lives

*Classifying and proposing repairs is real progress. Deciding what is correct is not automated.*

**What the research shows (FlakyFix, 2024–25):**
- Language models can predict the **category of fix** a flaky test needs (**13 categories**) **from the test code
  alone**, and that label improves LLM repair suggestions.
- **Scope:** only flakiness whose **root cause is in the test**, not in the product code.
- Failed repairs still needed **~16%** of the test code changed.

**The real fix is in the product code:**

```diff
- """Suggest one free room to the user."""
- return next(iter(free_rooms))
+ """Suggest one free room: the lowest room number."""
+ return min(free_rooms)
```

**Measured after the fix: 0 failures in 100 runs.**

| Proposed "fix" | Pipeline | What users get |
|----------------|----------|----------------|
| Retry the test up to 3 times | Green 78% of runs | A random room |
| Loosen the test: "result is one of the three rooms" | Always green | A random room |
| **Make the product deterministic: lowest room number** | Always green | **A predictable room** |

**Only the last row answers the real question: what should the product do?** That is a **requirement, decided by people**.

### "Self-healing" tests: green is not the same as correct

Reproduced: a real bug, a one-line "healing" edit, and a green build that ships the bug.

- **The bug:** `duration()` was changed to return minutes. A new rule still compares it with a limit of 2 hours:
  **60 > 2**, so a one-hour booking is refused. The test suite catches it: **1 failed, 4 passed**.
- **The "healing" edit to `test_one_hour_is_fine`:**

  ```diff
  - assert not exceeds_limit(T(9), T(10))
  + assert exceeds_limit(T(9), T(10))
  ```

  Build: **5 passed**. Every check is green. **The bug is now protected by a test that asserts it.**
  (`1-hour booking refused: True`)

**What "self-healing" usually means:** tools that repair a failing test automatically, originally by **updating a UI
test's element locator** after the page changed. **For a locator, the intent is unchanged. For an expected value,
changing the test changes the specification.**

**The rule this demands:** *a failing test is evidence about the product until proven otherwise.* Any automated
change to an assertion is a **specification change**: it goes through a **pull request and a Code Owner**, never
straight to green.

### AI agents in the pipeline: helpful, fallible, and attackable

**Use them as advisors. Keep deterministic checks as the gate.**

| Concern | Evidence |
|---------|----------|
| **Generated code** | **89** security-relevant scenarios, **1,689** programs from an AI coding assistant: about **40%** contained the targeted vulnerability (**IEEE S&P 2022**, Pearce et al., "Asleep at the Keyboard?"). |
| **AI code review** | An evaluation of an AI pull-request reviewer (2025, preprint) found it **rarely flagged known vulnerabilities**, commented **mostly on style**, and gave **different results on re-review**. |
| **Agents as a target** | **Late 2025:** researchers showed agents in CI that read issue titles or bodies could be **instructed to run commands and leak secrets**: the same entry point as script injection. |

**Design rule for an AI step:**
- **Advisory comments, not a required gate.**
- **Read-only token, no secrets, no shell on untrusted triggers.**
- **Changes go through a pull request and a Code Owner.**

**Why:**
- Its verdicts **vary between runs**.
- Text it reads can **contain instructions**.
- **Green can be manufactured** (status checks can be set by anyone with write access).

**Key difference:** *an environment variable stops shell injection. Nothing equivalent stops prompt injection*, so
**limit what the agent can do**.

---

## Lecture 2 sources

- GitHub Advisory **GHSA-mrrh-fwg8-r2c3 (CVE-2025-30066)**, tj-actions/changed-files, 2025.
- Chandramouli, Kautz, Torres-Arias. **NIST SP 800-204D**, Feb 2024.
- Bossavit, L. *The Leprechauns of Software Engineering*, 2015; Menzies et al., EMSE, 2017 (the "100×" claim and the 171-project study).
- GitHub Docs: secure use reference; `pull_request_target`; rulesets; required status checks; merge queue (docs source, Sep 2026).
- Micco, J. "Flaky Tests at Google and How We Mitigate Them," May 2016.
- Luo, Hariri, Eloussi, Marinov. "An Empirical Analysis of Flaky Tests," FSE 2014.
- Fatima, Hemmati, Briand. "FlakyFix," IEEE TSE / ICST 2025 journal-first.
- Pearce et al. "Asleep at the Keyboard?" IEEE S&P 2022.
- Amro & Alalfi. "GitHub's Copilot Code Review…" arXiv:2509.13650, 2025.
- All tools run and facts checked 27 September 2026.

**AI-use disclosure (the standard the course asks of students):** built with Claude (Anthropic) for source retrieval,
drafting and slide production; every statistic and claim independently verified against its primary source. One
unverifiable accessibility figure was cut.

---

## Glossary

| Term | Meaning |
|------|---------|
| **Continuous Integration (CI)** | A practice: everyone merges to one shared mainline at least daily; each integration is verified by an automated build with tests. |
| **CI service** | A tool (e.g., GitHub Actions, Travis CI) that supports the CI practice. Using one is not the same as doing CI. |
| **CI theater** | Running a CI tool without the practice (e.g., long-lived branches that rarely integrate). |
| **Trunk-based development** | Term coined partly to escape the diluted meaning of "CI": everyone works on/near one trunk. |
| **Semi-integration** | Building a branch against main without integrating colleagues' unmerged work. |
| **Mainline** | The shared branch (e.g., `main`) that is the unit of CI. |
| **Textual conflict** | Two changes edit the same lines; Git detects it at merge time. |
| **Semantic conflict** | One change alters meaning another relies on; only tests on integrated code catch it. |
| **Commit build** | Fast stage (compile, lint, unit tests), about 10 minutes max; failure stops the line. |
| **Secondary build** | Slower, realistic stage (real database, end-to-end). |
| **Test double** | Stand-in for a real dependency (database, network) to keep tests fast. |
| **Feature flag** | Switch that ships unfinished work turned off ("hide work-in-progress"). |
| **Workflow / Event / Job / Step / Action / Runner** | GitHub Actions building blocks (see the six-terms table). |
| **Matrix** | One job definition expanded into several jobs (e.g., per Python version); fails fast by default. |
| **Cache** | Reused downloads between runs; a job must work without it. |
| **Artifact** | Files a job produced; passed to later jobs or downloaded; kept 90 days by default. |
| **Service container** | A container (e.g., `mongo:8.0`) that runs beside a job for its lifetime; Linux runners only. |
| **Stale check** | A green PR check that no longer reflects current main because main moved after it ran. |
| **Merge queue** | Tests each PR combined with the PRs ahead of it before merging; needs the `merge_group` event. |
| **Continuous Delivery** | Every passing change is releasable; release is a human/business decision (a button). |
| **Continuous Deployment** | Every passing change is released automatically; no button. |
| **Deployment pipeline** | Ordered stages, each trying to reject a release candidate; every commit is a candidate. |
| **Release gate** | The point (environment protection rule) where a person approves, or nothing does. |
| **Smoke test** | A quick post-deploy check (e.g., health endpoint) that the deployment works. |
| **DORA metrics** | Change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate. |
| **Goodhart's law** | A measure that becomes a target stops measuring. |
| **DevSecOps** | Security checks as automated pipeline stages; the pipeline itself is part of the supply chain. |
| **Shift left** | Moving checks earlier (to the PR). Justified by fast feedback, exposure, automation, not the "100×" myth. |
| **Script injection** | Untrusted text (issue title) substituted into a shell script and executed. Fix: pass via env var. |
| **`pull_request_target`** | Event that runs with base-repo privileges/secrets; avoid with fork code. |
| **SHA pinning** | Referencing an action by full commit SHA, the only immutable reference. |
| **`persist-credentials: false`** | Stops checkout from leaving the token in git config. |
| **pip-audit / bandit / check --deploy / secret scanning** | Dependency vulns / risky code patterns / Django production settings / committed credentials. |
| **Triage** | Recorded decision per finding: fix, accept with reason, or false positive with reason. |
| **Ruleset** | GitHub's branch rules; several can stack (most restrictive wins); visible to readers; bypass list. |
| **Required status check** | Named check that must pass before merge; four traps (see above). |
| **Gate job (`ci-gate`)** | Job with `if: always()` that fails if any needed job failed or was cancelled; the one to require. |
| **CODEOWNERS** | File assigning required reviewers to paths (e.g., `/.github/`, `/booking/tests/`). |
| **Flaky test** | Passes and fails on the same code. |
| **Self-healing test** | Tool that auto-edits failing tests; fine for locators, a specification change for expected values. |
| **Prompt injection** | Instructions hidden in text an AI agent reads; no equivalent of the env-var fix exists. |

---

## Numbers and facts to memorize

**Lecture 1**
- Pairs of changes: **n(n−1)/2** (3→3, 4→6, 10→45).
- Three-question test: push **daily**; every push **builds and tests**; broken build green again within **10 minutes**.
- Eleven CI practices in **four demands**.
- Hilton et al. 2016: **34,544** projects, **1.53M** builds, **442** developers; **40%** used CI (**70%** most-starred);
  releases **0.54**/month with CI vs **0.24** without vs **0.34** before adoption; PRs merged **1.6 h** sooner;
  reasons not to use CI: unfamiliarity **47%**, no tests **44%**; **92%** of respondents used CI.
- DORA: **≤3 active branches**, merge **daily**, no code freezes / integration phases.
- Commit build **~10 minutes**. Waiting cost: 5 devs × 6 = **30 builds/day**; 20-min → **600 min (10 h)**; 5-min → **150 min (2.5 h)**.
- Default job timeout **360 min**; the example sets **10**.
- pytest exit codes **0/1/4/5**.
- Ubuntu 26.04 rollout **19 Oct – 19 Nov 2026**. Action majors: checkout **v7**, setup-python **v7**, upload-artifact **v7**, download-artifact **v8**.
- Pinned packages: django **6.1.1**, DRF **3.18.1**, django-mongodb-backend **6.1.0**, pytest **9.1.1**; Python **≥ 3.12**; MongoDB **8.0**.
- Lint config drift: **6** checks failed on one machine.
- Artifacts kept **90 days**. Billing: Free **2,000** min; Pro/Team **3,000** min; **$0.006**/min Linux 2-core; max job **6 h**; max **256** matrix jobs.
- Pipeline: **6 jobs**; meets **5 of 6** principles (missing smoke tests).
- Knight Capital: **27 Jul / 1 Aug 2012**, **8** servers, **≈45 min**, **212** orders → **4M+** executions, **397M** shares, **154** stocks, **~$460M** loss.
- DORA set: **2023** MTTR → failed deployment recovery time; **2024** rework rate added (**4 → 5** metrics).

**Lecture 2**
- tj-actions/changed-files: **14 Mar 2025** tags moved; **15 Mar** advisory; **23,000+** repos; **CVE-2025-30066**.
- "100×" claim: **1981-or-older** course notes, no data; **171**-project study found no significant difference.
- NIST **SP 800-204D (2024)** → SSDF.
- pip-audit **2.10.1**, bandit **1.9.4**; Django **4.2.0** → **51** advisories; check --deploy: **4** warnings (**W001, W002, W003, W009**), exit 0.
- Required checks chosen from those that succeeded in the last **7 days**.
- Ruleset hands-on: about **15 minutes**; **1** approval.
- Google 2016: **1.5%** runs flaky, **16%** tests flaky, **84%** pass→fail transitions; Luo 2014: **201** fixes.
- Flaky example: **60/100** failures; retries ×3 → **22%** all fail → green **78%**; after fix **0/100**.
- FlakyFix: **13** categories; failed repairs ~**16%** of test code changed.
- Pearce 2022: **89** scenarios, **1,689** programs, **~40%** vulnerable.

---

## Self-check questions

1. Ana changes `duration()` to minutes; Ben adds `exceeds_limit` with `MAX_HOURS = 2`. Why does Git merge cleanly, which test fails, and why does `test_three_hours_is_refused` still pass?
2. State the three-question CI test. What does "green" mean in question 3, and what should you do if you can't fix it in ten minutes?
3. Argue both sides: is running builds on feature branches "CI"? What two variables actually decide it?
4. List three limits of the Hilton et al. study. What can and can't we conclude about CI?
5. A PR check is green but main goes red after merge. Explain the stale check and three ways to close the gap.
6. What commit does a `pull_request` run test? What's `GITHUB_SHA` there, and how do you get the PR head SHA?
7. Name three ways a failing pytest suite can report green, and the fix for the pipe case.
8. What do pytest exit codes 0, 1, 4, and 5 mean? Why is 5 "your friend"?
9. List five things that float and how to pin each. Why is pinning a trade-off?
10. Cache vs. artifact: give the rule for each.
11. Define CI, Continuous Delivery, and Continuous Deployment. What single setting separates the last two in GitHub?
12. Name the six deployment-pipeline principles and which one the RoomBook pipeline doesn't meet.
13. Which pipeline principles were missing at Knight Capital, and why is "a pipeline would have prevented it" a weak conclusion?
14. Name the five DORA metrics, grouped by factor. What changed in 2023 and 2024? Why not rank teams by them?
15. Why is the "100× cost later" claim unreliable, and what are the three valid arguments for shifting left?
16. Explain the script-injection attack with an issue title, and why an environment variable fixes it.
17. Why pin actions by full commit SHA? What does `persist-credentials: false` do?
18. For pip-audit, bandit, `check --deploy`, and secret scanning: what question does each answer, and what's its blind spot?
19. Triage W001, W002, W003, and W009 for the RoomBook API.
20. Describe the four required-status-check traps and how a `ci-gate` job with `if: always()` fixes trap 2.
21. How can a PR weaken the pipeline that checks it, and how does CODEOWNERS stop it?
22. Why does `first_free` flake? Compare the three proposed fixes. Which answers the real question?
23. Why is a "self-healing" edit to an expected value dangerous, when a locator update is fine?
24. What design rules apply to an AI step in CI, and why can't prompt injection be fixed the way shell injection is?
