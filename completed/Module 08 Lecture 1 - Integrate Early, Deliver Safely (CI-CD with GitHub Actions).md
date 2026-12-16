## Integrate Early, Deliver Safely

## Continuous Integration & Continuous Delivery with GitHub Actions

Module 8 · Lecture 1 Two developers, two green branches, one red main. Today you learn why that happens, how a pipeline catches it, and how the same pipeline carries a tested build all the way to production. Running example A campus study-room booking API Django · Django REST Framework · MongoDB GitHub Actions

CSC 325 Software Engineering

Computer Systems Department

Farmingdale State College · State University of New York

Developed by Ilknur Aydin, Moaath Alrajab, Lorraine Greenwald | Computer Systems Department, Farmingdale State College

## What you will be able to do after today

Four parts. Each one ends with something you can apply to a real repository.

| Part 1 · Why                                                                              | Part 2 · First workflow                                                                       | Part 3 · Delivery                                                                                    | Part 4 · Measure                                                                         |
|-------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------|
| Why integration hurts, what CI actually is, and what the evidence does and does not show. | The GitHub Actions model, a first workflow read line by line, and the ways a red build hides. | Continuous Delivery vs. Continuous Deployment, the deployment pipeline, and a multi- stage workflow. | How delivery performance is measured, and a set of problems to check your understanding. |

By the end of this lecture you should be able to:

• Explain a semantic merge conflict and why only an automated test suite on an integrated mainline catches it  
• Apply a three-question test to decide whether a team is really doing CI or only running a build service  
• Write and read a GitHub Actions workflow: events, jobs, steps, runners — and say which commit each run actually tested  
• Distinguish Continuous Delivery from Continuous Deployment precisely, and state the deployment-pipeline principles  
• Build a multi-stage workflow with job dependencies, a database service, one promoted artifact, and a deployment gate

Lecture SLO: Build and configure a working GitHub Actions CI/CD pipeline (build, test, stage, deploy) and justify each stage against the problem it solves.

## The problem: integration cost grows faster than the work

Three ways a team can combine its work. They differ mainly in how often they do it.

| Pre-release integration                                                               |           | Why frequency                                                  |
|---------------------------------------------------------------------------------------|-----------|----------------------------------------------------------------|
| Everyone builds separately for months; integration is a phase at the end.             | integrate | matters Integration is about connections between changes.      |
| Feature branches                                                                      |           | 3 changes → 3 pairs                                            |
| Each feature merges when it is finished; others integrate with it on their next pull. |           | 4 changes → 6 pairs 10 changes → 45 pairs n changes → n(n−1)/2 |

Continuous integration Everyone pushes to one mainline at least daily; each integration is minutes of work.

time →

Read the evidence carefully. The author most associated with CI argues that integration effort grows non-linearly with the amount integrated — and states plainly that he knows of no serious study measuring it; his support is practitioner experience.

The pair-counting model is an argument for plausibility, not a measurement. Keep that distinction; we will meet the actual measurements on slide 9.

## Case: two green branches

Ana and Ben both start from the same main. Each runs the tests. Each sees green.

Ana — changes what duration() returns

# main, before def duration(start, end): """Length of a booking, in hours.""" return (end - start).total\_seconds() / 3600 # ana/minutes, after (her test now expects 90) def duration(start, end): """Length of a booking, in whole minutes.""" return int((end - start).total\_seconds() // 60)

Ben — adds a two-hour booking limit

# ben/limit, branched from the old main MAX\_HOURS = 2

def exceeds\_limit(start, end): """Bookings longer than MAX\_HOURS are refused.""" return duration(start, end) > MAX\_HOURS # his tests def test\_three\_hours\_is\_refused(): assert exceeds\_limit(T(9), T(12)) def test\_one\_hour\_is\_fine(): assert not exceeds\_limit(T(9), T(10))

ana/minutes: 3 passed

ben/limit: 5 passed

Predict before the next slide: Ana merges first. Ben merges second. Git reports no conflict. What happens to main — and which of Ben's two tests notices?

## What the merge did: a clean merge and a red main

Git merges text. It has no idea what the text means.

git log --graph (real output)

pytest on the merged main (real output, trimmed)

\* 8d2af5c Merge branch 'ben/limit'

def test\_one\_hour\_is\_fine():

| \                                        | assert not exceeds\_limit(T(9), T(10))                                                |
|------------------------------------------|---------------------------------------------------------------------------------------|
| * d123142 Add 2-hour booking limit       | E assert not True                                                                     |
| *   29609b4 duration() returns minutes / | FAILED booking/tests/test_limit.py::test_one_hour_is_fine 1 failed, 4 passed in 0.02s |
| * 6f27341 Booking rules + tests          |                                                                                       |

| Kind of conflict                                            | Detected by                                  | In this case                                                                         |
|-------------------------------------------------------------|----------------------------------------------|--------------------------------------------------------------------------------------|
| Textual — both edit the same lines                          | Git, at merge time                           | None. The edits touch different lines, so Git merges silently.                       |
| Semantic — a change alters meaning another change relies on | - Only tests that run on the integrated code | duration() now returns 60 for one hour, and 60 > 2 — a one- hour booking is refused. |

Look at the test that still passed. test\_three\_hours\_is\_refused is green on the broken main: 180 > 2 is true. It passes for the wrong reason. A suite that tested only refusals would have shipped this bug. A test earns its keep by being able to fail — the boundary on both sides is what caught it.

## What continuous integration is — and a three-question test

CI is a practice. A CI service is a tool that supports the practice.

Definition. Each team member “merges their changes into a codebase together with their colleagues changes at least daily”; each integration is verified by an automated build, including tests, to detect integration errors quickly.

The unit of CI is the shared mainline. A build that never lands on it has not integrated with anyone.

A widely used test: keep your hand up only while every answer is yes.

| Does everyone push to a shared mainline | Does every one of those pushes trigger | When the build breaks, is it usually green |
|-----------------------------------------|----------------------------------------|--------------------------------------------|
|-----------------------------------------|----------------------------------------|--------------------------------------------|

| 1 | at least once a day? | 2 | an automated build and test? | 3 | again within ten minutes? |
|---|----------------------|---|------------------------------|---|---------------------------|
|---|----------------------|---|------------------------------|---|---------------------------|

Over half of hands usually go down here. About half of the rest go down. Only a few hands remain.

Question 3 has a precise meaning. “Green” means the fast commit build (compile and unit tests) passes. If you cannot fix it within ten minutes, the expected move is to revert to the last green commit, then fix calmly.

Why revert first: a red mainline blocks everyone else’s integration. Reverting restores the team’s shared state in seconds; debugging can take hours.

## Contested: is a build service on feature branches “CI”?

Two defensible positions. You should be able to argue both.

## The strict position The pull-request position

CI requires full mainline integration. Running builds on a branch that others cannot see is semi-integration: it checks your branch against main, not against your colleagues’ unmerged work. Pull requests add pre-integration review, which matters for teams whose members are part-time, unfamiliar with each other, or new — the open-source setting where the workflow originated.

Its proponents call the tool-without-practice pattern “CI theater”, and note that “trunk-based development” was coined partly to escape the diluted term. Short-lived branches with a build on every update capture much of the benefit, and the build tests the merged result (slide 15).

| The real variable | Why it decides the argument                                                                                                   |
|-------------------|-------------------------------------------------------------------------------------------------------------------------------|
| Branch lifetime   | A branch merged within a day is, in effect, continuous integration. A branch open for two weeks is not, whatever the tooling. |
| Review latency    | Waiting days for approval is where pull-request workflows most often lose the rapid feedback CI exists to give.               |

Why this matters beyond words: a study that counts “projects using a CI service” measures tool adoption, not the practice defined on slide 6. Keep that in mind when you read any statistic about CI — including the ones on slide 9.

## The practices behind CI, grouped into four demands

Eleven named practices. Each group comes with a test you can apply to your own repository.

| Demand                     | Named practices                                                                                                                 | Test you can apply today                                                                                                                           |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| Everything is reproducible | Put everything in a version-controlled mainline · Automate the build                                                            | A fresh clone on a machine with only an OS can build and test with one command.                                                                    |
| The build judges itself    | Make the build self-testing · Keep the build fast                                                                               | Any failing test fails the build (“99.9% green is still red”), and the commit build takes minutes, not hours.                                      |
| The rhythm is daily        | Everyone pushes to the mainline every day · Every push triggers a build · Fix broken builds immediately · Hide work-in-progress | Nobody’s work sits unintegrated for more than a day; unfinished features ship switched off (feature flag, or the entry point added last).          |
| Reality is visible         | Test in a clone of production · Everyone can see what’s happening · Automate deployment                                         | Tests use the same database engine and versions as production; build status is visible to the whole team; deployment is a script, not a checklist. |

For this stack: “a clone of production” means your tests run against real MongoDB, not a mock — which is why the multi-stage pipeline later adds a MongoDB service container for its integration stage.

## What the evidence shows — and what it cannot show

The most-cited large study of CI adoption, read the way a reviewer would read it.

## Findings (Hilton et al., ASE 2016)

34,544 GitHub projects; 1.53 million builds; 442 surveyed developers. 40% of all projects used a CI service; in the most-starred group, 70% did.

Projects with CI released 0.54 times a month vs. 0.24 without — and 0.34 for the same projects before they adopted CI.

Median pull request with CI status merged 1.6 hours sooner.

Top reasons for not using CI: unfamiliarity (47%), no automated tests (44%).

## Limits a careful reader notes

Correlational. Popular, active projects may adopt CI and release often for the same underlying reason.

Construct. “Uses CI” means “uses a CI service” — tool adoption (slide 7). Self-selection. 92% of survey respondents used CI, against 40% in the corpus.

Era. Data were from the Travis CI period, before GitHub Actions existed. The authors state several of these threats themselves.

A second, independent line of evidence. Large practitioner surveys by the DORA research program associate higher delivery performance with teams that keep three or fewer active branches, merge to the mainline at least daily, and avoid code freezes and integration phases.

What to conclude: two different methods — repository mining and practitioner surveys — point the same way. Neither is a controlled experiment. “CI causes better outcomes” is a well-supported hypothesis, not a proven law.

## Keep the build fast: feedback time is a cost you pay on every push

The guideline: a commit build of about ten minutes. Slower checks move to a later stage.

|                                                                                                                               |         |                                            | Worked example: what waiting costs                     |
|-------------------------------------------------------------------------------------------------------------------------------|---------|--------------------------------------------|--------------------------------------------------------|
| Commit build compile · lint · unit tests                                                                                      | I I L - | Secondary build real database · end-to-end | 5 developers × 6 integrations a day = 30 builds/day.   |
|                                                                                                                               |         |                                            | If each developer waits for the result:                |
|                                                                                                                               |         |                                            | 20-minute build → 600 developer-minutes/day (10 hours) |
| 5-minute build → 150 developer-minutes/day (2.5 hours) An upper bound — people switch tasks — but switching has its own cost. |         |                                            |                                                        |

Commit build: minutes; takes shortcuts (test doubles) to stay fast; a failure stops the line.

Secondary build: slower and more realistic. When it finds a bug, add a commit-stage test so the bug is caught earlier next time.

| Where the minutes go                          | Typical fix                                                            |
|-----------------------------------------------|------------------------------------------------------------------------|
| Re-downloading dependencies on every run      | Cache them, keyed on the lock file (slide 20)                          |
| Tests that talk to a real database or network | Move them to the secondary stage; use test doubles in the commit stage |
| Running everything in one sequence            | Split into jobs that run in parallel (slide 25)                        |

Rule of thumb: the moment your commit build drifts past ten minutes, treat it as a defect in the build — it is far cheaper to fix while the code base is small.

## Part 2 · How GitHub Actions runs your checks

An event starts a workflow; a workflow runs jobs; each job runs steps on a fresh machine.

| Event Workflow push · pull_request .github/workflows/ci.yml                                                                                            |                  | Job “test” on a fresh ubuntu-24.04 VM                       |
|--------------------------------------------------------------------------------------------------------------------------------------------------------|------------------|-------------------------------------------------------------|
|                                                                                                                                                        |                  | uses: actions/checkout@v7                                   |
| Three rules that explain most surprises                                                                                                                |                  | uses: actions/setup-python@v7 Check                         |
|                                                                                                                                                        | or on the commit |                                                             |
| One job = one fresh machine. Nothing survives from the previous run or from other jobs, except what you explicitly pass as an artifact or cache.       |                  | run: pip install -r requirements.txt                        |
| Steps run in order and share a file system. A step fails when its command exits non-zero; the remaining steps are skipped and the job fails.           |                  | run: python -m pytest                                       |
| Jobs run in parallel by default. Order them only when one needs another’s result — the key for multi-stage pipelines in part 3.                        | L                | Job 2 (if any) — runs in parallel unless it needs job 1 - - |
| An “action” is a reusable, versioned step someone published (checkout, setup- python). A run step is just a shell command. Most CI logic is run steps. |                  |                                                             |

## Six terms, each with the rule that bites

Know the definition. More importantly, know the consequence.

| Term     | What it is                                                         | The rule that bites                                                                                                          |
|----------|--------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| Workflow | A YAML file in .github/workflows/                                  | GitHub reads it from the commit that triggered the event, so a branch runs its own version of the workflow.                  |
| Event    | What starts a run: push, pull_request, workflow_dispatch, schedule | By default pull_request fires when a PR is opened, reopened, or its head branch is updated — not when the base branch moves. |
| Job      | A group of steps on one runner                                     | Jobs run in parallel; needs: orders them. Default timeout is 360 minutes — set your own.                                     |
| Step     | uses: an action, or run: a shell command                           | Fails on a non-zero exit code. The default Linux shell is bash -e without pipefail (slide 17).                               |
| Action   | A reusable, versioned step, e.g. actions/checkout@v7               | @v7 is a tag the publisher can move. A full commit SHA cannot move — stricter, and harder to keep updated.                   |
| Runner   | The machine that executes a job                                    | GitHub-hosted runners are fresh per job. Labels like ubuntu- latest change what machine you get over time (slide 16).        |

## The repository under test

Organised so the pipeline can run fast checks first and slow checks later.

## roombook/

.github/workflows/ci.yml .github/workflows/pipeline.yml booking/rules.py booking/models.py booking/views.py booking/tests/unit/ booking/tests/integration/ config/settings.py requirements.txt ruff.toml first workflow multi-stage pipeline booking rules, pure Python Django model DRF endpoint fast: no database slow: needs MongoDB reads MONGODB\_URI exact versions lint rules, pinned

requirements.txt (complete file) django==6.1.1 djangorestframework==3.18.1 django-mongodb-backend==6.1.0 pytest==9.1.1 The MongoDB backend 6.1.0 declares Django ≥ 6.1, < 6.2 and Python ≥ 3.12. Its version must track Django’s minor version.

## Why the rules live in pure Python

rules.py imports nothing from Django or MongoDB, so its tests need no database and run in hundredths of a second That makes them ideal for the fast commit build. The HTTP → ORM → MongoDB path is tested separately, in a later stage, against a real database.

## Why the tests are split by folder

The folder is the pipeline stage: unit/ runs on every push in seconds; integration/ runs once the fast stage is green. A pipeline can then say, in one line each, which tests belong to which stage.

## Your first workflow, line by line

.github/workflows/ci.yml — the complete file, exactly as verified.

| 1  | name: CI                                   | 3–6   | Run on every push to main and on every pull request. Slide 15 shows these test different commits. |
|----|--------------------------------------------|-------|---------------------------------------------------------------------------------------------------|
| 3  | on:                                        |       |                                                                                                   |
| 4  | push:                                      | 8–9   | The job’s token may read the repository and nothing else: least privilege by default.             |
|    | branches: [main]                           |       |                                                                                                   |
| 6  | pull_request:                              |       |                                                                                                   |
| 8  | permissions:                               | 13    | A pinned image, not ubuntu-latest (slide 16).                                                     |
| 9  | contents: read                             |       |                                                                                                   |
| 10 |                                            |       |                                                                                                   |
| 11 | jobs:                                      |       | Fail after 10 minutes instead of the 360-minute default.                                          |
| 12 | test:                                      | 14    |                                                                                                   |
| 13 | runs-on: ubuntu-24.04                      |       |                                                                                                   |
| 14 | timeout-minutes: 10                        |       |                                                                                                   |
| 15 | steps:                                     |       | The runner starts empty. Checkout fetches the commit under test —                                 |
| 16 | - uses: actions/checkout@v7                | 16    | only that one commit, by default.                                                                 |
| 17 | - uses: actions/setup-python@v7            |       |                                                                                                   |
| 18 | with:                                      |       |                                                                                                   |
| 19 | python-version: "3.12"                     |       | Install Python 3.12 and cache pip downloads between runs.                                         |
| 20 | cache: pip                                 | 17–20 |                                                                                                   |
| 21 | - run: pip install -r requirements.txt     |       |                                                                                                   |
| 22 | - run: python -m pytest booking/tests/unit | 22    | The verdict. pytest’s exit code decides green or red (slide 17).                                  |

## Which commit did that green check actually test?

push and pull\_request look similar in YAML. They test different code.

| Trigger                                                                                                | GITHUB_REF                                                                                                                                      | What is checked out and tested                                               |                                                                                                                                                 | When it runs again                                                                                     |
|--------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| push to main                                                                                           | refs/heads/main                                                                                                                                 | The commit that was pushed.                                                  |                                                                                                                                                 | On every later push to main.                                                                           |
| pull_request                                                                                           | refs/pull/N/merge                                                                                                                               | A merge commit GitHub PR head into the base branch would look after merging. | creates by merging the — your code as it                                                                                                        | When the PR is opened, reopened, or its head branch gets a new commit. Not when the base branch moves. |
| Why not simply “on: push” for everything?                                                              |                                                                                                                                                 |                                                                              | Two details that trip people up                                                                                                                 |                                                                                                        |
|                                                                                                        | A push to a feature branch tests the branch alone, not the branch merged with the current main — the semantic conflict from slide 5 would pass. |                                                                              | If a workflow step needs the PR’s own head commit, use github.event.pull_request.head.sha — GITHUB_SHA is the merge commit.                     |                                                                                                        |
| Restricting push to main and adding pull_request avoids running twice for every commit on a PR branch. |                                                                                                                                                 |                                                                              | A general YAML 1.1 parser reads the key on: as the boolean true. GitHub parses it correctly; your own scripts that read workflow files may not. |                                                                                                        |

## A fresh machine every run: pin everything that floats

If a green build can turn red with no code change, something in it was not pinned.

| What floats                  | Pin it as                       | Why, concretely, right now                                                                                                                                       |
|------------------------------|---------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Runner image: ubuntu- latest | ubuntu-24.04                    | ubuntu-latest moves from Ubuntu 24.04 to 26.04 in a gradual rollout, 19 Oct – 19 Nov 2026. During the rollout any job may land on either image.                  |
| Python: “3.x”                | "3.12"                          | Django 6.1 and the MongoDB backend require Python ≥ 3.12. An older or newer interpreter changes what installs.                                                   |
| Packages: django             | django==6.1.1                   | The MongoDB backend 6.1.0 accepts only Django 6.1.x; an unpinned upgrade breaks installation.                                                                    |
| Actions: …@main              | …@v7, or a full commit SHA      | Current majors (Sep 2026): checkout v7, setup-python v7, upload-artifact v7, download-artifact v8. Many tutorials still show v4.                                 |
| Tool configuration           | ruff.toml committed to the repo | While preparing this example, a lint configuration outside the repository added extra rules: the same code failed 6 checks on one machine and passed on another. |

Pinning is a trade-off, not a free win. Pinned versions stop drifting — and stop receiving fixes. Pin, then upgrade deliberately, in a commit of its own, so CI tells you whether the upgrade broke anything.

## Green or red is an exit code — and exit codes can be hidden

Every result below was reproduced on the example repository with pytest 9.1.1.

| pytest exit code | Meaning                                        | Build |
|------------------|------------------------------------------------|-------|
| 0                | All collected tests passed                     | green |
| 1                | Some tests failed                              | red   |
| 4                | Usage error, e.g. the test path does not exist | red   |
| 5                | No tests were collected                        | red   |

Exit code 5 is your friend. A wrong path, or files named check\_\*.py instead of test\_\*.py, gives red instead of a silent “0 tests, all passed”.

## The fix for the pipe case

- run: python - m pytest | tee pytest.log shell: bash # bash -eo pipefail

| Three ways a failing suite reports green |
|------------------------------------------|
| pytest    true                           |
| pytest   tee log.txt                     |

Exit status forced to 0. Measured: suite with 1 failure → exit 0.

A pipeline's status is its last command. The default run shell is bash -e without pipefail. Measured: exit 0; with pipefail: exit 1.

continue-onerror: true

The step shows red, but the job — and the check — is green.

Why this matters: a pipeline that cannot turn red is worse than no pipeline — it tells the team broken code is fine.

Test your pipeline: break a test on purpose and confirm the check turns red (the next slide does exactly that).

## Hands-on: make it green, make it red, read the log

Do this on your own repository, or a fork of the example.

| 1 | Create .github/workflows/ci.yml with the file from slide 14; commit it on a branch.               | What step 4 shows(real output, trimmed)                                                                                                                                 |
|---|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 2 | Push and open a pull request. Open the Actions tab and watch the run: queued → in progress → ✓.   | def test_duration_of_ninety_minutes(): assert duration(T(9), T(10, 30)) == 91 E assert 90 == 91 booking/tests/unit/test\_rules.py:11: AssertionError                      |
| 3 | Break a test on purpose — change == 90 to == 91 in test_rules.py — and push.                      | FAILED booking/tests/unit/test_rules.py::test_duration... 1 failed, 4 passed in 0.03s                                                                                   |
| 4 | Open the red run, expand the failing step, and find the FAILED line and the assertion above it.   | Reading a red run like a professional Read from the bottom up. The summary names the test; the E lines show actual vs. expected; the file:line points at the assertion. |
| 5 | Revert the change and push again. The same pull request turns green.                              | Ask what changed. With small, frequent integrations only a few commits can be responsible — diff them. Reproduce locally with the same command the step ran.            |
| 6 | Compare the SHA shown on each run with your branch’s head commit. Why do they differ? (Slide 15.) | Can’t fix it in ten minutes? Revert first, then investigate.                                                                                                            |

## The stale green check

Reproduced with the example: Ben’s PR is green, main goes red. Nobody did anything wrong.

| Ben opens his PR          | Ana’s PR merges; main moves | Ben merges on that ✓              |
|---------------------------|-----------------------------|-----------------------------------|
| t1                        | t2                          | t3                                |
| Check tests Ben + main@t1 | Ben’s check is not re-run   | push to main runs CI on Ben + Ana |
| ✓ 5 passed                | still ✓ (stale)             | ✗ 1 failed                        |

## What the green check promised

“Ben’s change merged into main as it was at t1 passes.” That was true. It said nothing about main at t3.

The push-to-main run still catches the bug — but only after main is broken for everyone. That is why the workflow keeps both triggers.

## Ways teams close the gap

Update the branch from main before merging, which re-runs the check. Require branches to be up to date before merging — a repository rule. A merge queue tests each PR combined with the PRs merging ahead of it, then merges only if that combination is green.

## Speed and cost: caching, matrices, and minutes

Every minute a job runs is a minute someone waits — and, in private repositories, pays for.

## A matrix job (from pipeline.yml)

24 25 26 27 28 29 30 31 32 33 34 35 36 unit: runs-on: ubuntu-24.04 strategy: matrix: python-version: ["3.12", "3.13"] steps: - uses: actions/checkout@v7 - uses: actions/setup-python@v7 with: python-version: \${{ matrix.python-version }} cache: pip - run: pip install -r requirements.txt - run: python -m pytest booking/tests/unit

One job definition becomes two jobs, one per Python version, running in parallel. Twice the confidence, twice the minutes. The matrix fails fast by default: one failure cancels the rest.

## Cache vs. artifact — not interchangeable

Cache: reuse slow-to-fetch files between runs (pip downloads). A job must still work if the cache is missing.

Artifact: keep files a job produced — pass them to later jobs, or download them after the run. Kept 90 days by default.

| GitHub-hosted, standard runners | Included per month |
|---------------------------------|--------------------|
| Public repositories             | Free               |
| Private — GitHub Free           | 2,000 minutes      |
| Private — GitHub Pro / Team     | 3,000 minutes      |
| Beyond quota, Linux 2-core      | \$0.006 per minute |

Hard limits: a job on a GitHub-hosted runner may run at most 6 hours; a matrix may produce at most 256 jobs per run. Minutes are charged to the repository owner, not the person who pushed.

## Part 3 · Three terms, used precisely

“CD” is ambiguous in conversation. It names two different policies.

| Commit to mainline | Build + automated tests | Deploy to staging + acceptance | release gate a person decides | Production |
|--------------------|-------------------------|--------------------------------|-------------------------------|------------|
|--------------------|-------------------------|--------------------------------|-------------------------------|------------|

## Continuous Integration

Everyone integrates to the mainline at least daily; every integration is verified by an automated build and tests.

## Continuous Delivery

Every change that passes the pipeline is releasable at any moment. Releasing it is a business decision — a button.

## Continuous Deployment

Every change that passes the pipeline is released to production automatically. There is no button.

The relationship: Continuous Delivery is a prerequisite for Continuous Deployment. The two differ only in whether the release gate is a person or nothing.

When someone says “we do CD”, ask which one. The engineering is almost identical; the risk policy is completely different.

## The deployment pipeline: every commit is a release candidate

Each stage tries to reject the candidate. Surviving every stage earns release-readiness.

| Commit stage compile · lint · unit tests         | Acceptance stage integration and behaviour tests | Staging deployed like production · smoke tests | Production same artifact, same deploy script |
|--------------------------------------------------|--------------------------------------------------|------------------------------------------------|----------------------------------------------|
| minutes                                          | tens of minutes                                  | per release candidate                          | business decision / automatic                |
| confidence in the candidate rises →              |                                                  |                                                |                                              |
| ← each stage is slower and more expensive to run |                                                  |                                                |                                              |

## What makes it a pipeline, not a script

## How pipelines get better over time

| Every commit to the mainline enters it. There is no special “release build”. | When a late stage catches a bug, ask: could an earlier, faster stage have                                                           |
|------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| A failure at any stage stops that candidate; later stages never run on it.   | caught it? If so, add that test there.                                                                                              |
| Stages are ordered cheap and fast first, so most bad candidates die quickly. | Over time the commit stage gets stronger and the expensive stages find less — the pipeline improves instead of just growing longer. |

## Six pipeline principles, and the failure each one prevents

The right column is where each principle lives in this lecture’s pipeline.

| Principle                                | Failure it prevents                                          | In pipeline.yml                                                                      |
|------------------------------------------|--------------------------------------------------------------|--------------------------------------------------------------------------------------|
| Build once; promote the same package     | What you tested is not what you shipped                      | package builds one archive; both deploy jobs download that artifact                  |
| Deploy the same way to every environment | Production is the first place the deploy procedure ever runs | The staging and production jobs are identical except for environment:                |
| Smoke-test every deployment              | “Deployed” is mistaken for “working”                         | Not yet: the deploy steps are placeholders — a real one would call a health endpoint |
| Test in a copy of production             | Bugs that only exist in the real engine                      | Integration tests run against a real MongoDB 8.0 container                           |
| Every change goes through the pipeline   | Batches hide which change broke things                       | Runs on every push to main and every pull request                                    |
| Stop the line on any failure             | Bad candidates slip onward; failures pile up                 | needs: — if a stage fails, every job after it is skipped                             |

Being honest about gaps is part of the method. Our pipeline meets five of the six. Knowing which one it does not meet is more useful than pretending it meets all.

## Case: a manual deployment, eight servers, one missed

Knight Capital, August 2012 — as documented in the regulator’s findings.

| 27 Jul 2012 | New order-routing code is deployed by hand, a few servers a day, to 8 production servers. A technician does not copy it to one of them.              | Which principles were missing                                                                                                                                                                                                                                                                 |
|-------------|------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| No review   | No second technician checks the deployment; no written procedure requires one.                                                                       | Deploy the same way everywhere — a person copied files server by server. Build once, promote the same package — servers ended up running different code.                                                                                                                                      |
| 1 Aug, 9:30 | The new code reuses a flag that once switched on long-retired logic. On the eighth server, the old logic is still there — and the flag activates it. | Smoke-test deployments — nothing checked that all 8 ran the new version.                                                                                                                                                                                                                      |
| ≈ 45 min    | 212 customer orders fan out into over 4 million executions, 397 million shares, 154 stocks.                                                          | Resist the easy conclusion                                                                                                                                                                                                                                                                    |
| Outcome     | A loss of about \$460 million on unwanted positions.                                                                                                 | “A pipeline would have prevented it” is a counterfactual. Safety researchers warn that hindsight makes one missing step look obvious. The code also reused a flag and left dead logic in production. Accidents come from interactions of several weaknesses — automation removes one of them. |

## A multi-stage workflow: jobs, dependencies, and one path to production

pipeline.yml — six jobs. Arrows are needs: dependencies.

lint ruff, pinned unit (3.12) matrix job unit (3.13) matrix job

integration MongoDB 8.0 service package main only · build once

deploy-staging environment: staging

Shaded jobs run only on a push to main; on a pull request they are skipped.

deploy-production environment: production

## Parallel by default

lint and both unit jobs start together. The slowest one sets the commit-stage time, not the sum.

## Stop the line

If any job fails, every job that needs it is skipped.

No red candidate ever reaches packaging.

## One run per branch at a time

A newer PR commit cancels the older run. On main, runs queue instead — never cancel a deploy half-way.

## The integration stage: a real MongoDB for every run

pipeline.yml, the integration job — a service container that lives exactly as long as the job.

| 38                                        | integration:                                            | 41 | services: a fresh mongo:8.0 container starts beside the job and is destroyed when the job ends. Linux |
|-------------------------------------------|---------------------------------------------------------|----|-------------------------------------------------------------------------------------------------------|
| 39                                        | needs: [lint, unit]                                     |    | runners only.                                                                                         |
| 40                                        | runs-on: ubuntu-24.04                                   |    |                                                                                                       |
| 41                                        | services:                                               |    |                                                                                                       |
| Port mapping: the job’s steps reach it at |                                                         |    |                                                                                                       |
| 42                                        | mongodb:                                                | 44 | localhost:27017.                                                                                      |
| 43                                        | image: mongo:8.0                                        |    |                                                                                                       |
| 44                                        | ports: ["27017:27017"]                                  |    |                                                                                                       |
| 45                                        | options: >-                                             |    |                                                                                                       |
| 46                                        | --health-cmd "mongosh --eval 'db.runCommand({ping:1})'" |    | Health check: steps wait until MongoDB answers a                                                      |
|                                           |                                                         | 46 | ping — no “connection refused” race.                                                                  |
| 47                                        | --health-interval 5s --health-retries 10                |    |                                                                                                       |
| 48                                        | env:                                                    |    |                                                                                                       |
| 49                                        | MONGODB\_URI: mongodb://localhost:27017                 |    |                                                                                                       |
| 50                                        | steps:                                                  |    | settings.py reads MONGODB_URI, so the same code                                                       |
| 1                                         | - uses: actions/checkout@v7                             | 49 | runs locally and in CI.                                                                               |
| 52                                        | - uses: actions/setup-python@v7                         |    |                                                                                                       |
| 53                                        | with: { python-version: "3.12", cache: pip }            |    |                                                                                                       |
| 54                                        | - run: pip install -r requirements.txt                  |    | Django’s test runner creates, uses and removes its                                                    |
| 55                                        | - run: python manage.py test booking.tests.integration  | 55 | own test database.                                                                                    |

Stack-specific fact: in this MongoDB backend, Django’s transaction.atomic() is a no-op, so TestCase isolates tests by flushing the database after each one — slower, but correct on a standalone server. A replica set is needed only for the backend’s own transaction API.

## Build once, promote the same artifact

pipeline.yml, package and deploy-staging — the artifact is the release candidate.

| 57 | package:                                   |    |                                         |
|----|--------------------------------------------|----|-----------------------------------------|
| 58 | needs: integration                         | 59 |                                         |
| 59 | if: github.ref == 'refs/heads/main'        |    |                                         |
| 60 | runs-on: ubuntu-24.04                      |    |                                         |
| 61 | steps:                                     |    |                                         |
| 62 | - uses: actions/checkout@v7                | 63 |                                         |
| 63 | - run: git archive -o roombook.tar.gz HEAD |    |                                         |
| 64 | - uses: actions/upload-artifact@v7         |    |                                         |
| 65 | with:                                      |    |                                         |
| 66 | name: roombook-\${{ github.sha }}          |    |                                         |
| 67 | path: roombook.tar.gz                      | 66 |                                         |
| 68 |                                            |    |                                         |
| 69 | deploy-staging:                            |    |                                         |
| 70 | needs: package                             |    |                                         |
| 71 | runs-on: ubuntu-24.04                      |    |                                         |
|    |                                            | 72 |                                         |
| 72 | environment: staging                       |    |                                         |
| 73 | steps:                                     |    |                                         |
| 74 | - uses: actions/download-artifact@v8       |    |                                         |
| 75 | with:                                      |    |                                         |
| 76 | name: roombook-\${{ github.sha }}          | 77 | Placeholder deploy. It records the SHA- |
| 77 |                                            |    | 256 of what was deployed; production    |

must print the same hash. run: sha256sum roombook.tar.gz # record what was deployed Package only on main. On a PR, github.ref is refs/pull/N/merge, so this one test is enough for our two triggers. Build the candidate once, from the exact commit that passed every stage.

Line notes for the YAML above:

- **59**: Package only on main. On a PR, github.ref is refs/pull/N/merge, so this one test is enough for our two triggers.
- **63**: Build the candidate once, from the exact commit that passed every stage.
- **66**: The artifact is named by commit SHA: one candidate per commit, never overwritten.
- **72**: Refers to a configured environment, the hook for protection rules (next slide).
- **77**: Placeholder deploy. It records the SHA-256 of what was deployed; production must print the same hash.

## The release gate: one setting separates Delivery from Deployment

pipeline.yml, deploy-production — the YAML is the same either way.

79 80 81 82 83 84 85 86 87 deploy-production: needs: deploy-staging runs-on: ubuntu-24.04 environment: production steps: - uses: actions/download-artifact@v8 with: name: roombook-\${{ github.sha }} - run: sha256sum roombook.tar.gz # must match staging

Environment “production” configured with… A required reviewer rule No protection rule

Result The job waits for a named person to approve: Continuous Delivery The job runs as soon as staging succeeds: Continuous Deployment

## Plan caveat — check before you rely on it

On GitHub Free, Pro and Team plans, required reviewers and wait timers work only in public repositories.

Environments in private repositories need Pro, Team or Enterprise. A private repository on the Free plan has no environment gate. A common substitute: a separate production workflow started by hand with workflow\_dispatch.

## What a gate is — and is not — for

A reviewer should approve a release decision: timing, communication, risk. A reviewer should not be the only thing checking correctness. If approval is where bugs get caught, the automated stages are missing tests. Environment secrets are released to a job only after its approval.

## Part 4 · Measuring delivery: five metrics, two factors

The measures used by the largest long-running research program on software delivery.

| Factor      | Metric                          | Definition                                                               | Where your pipeline’s data comes from    |
|-------------|---------------------------------|--------------------------------------------------------------------------|------------------------------------------|
| Throughput  | Change lead time                | Time from commit to successful production deployment                     | Commit timestamp → production job finish |
| Throughput  | Deployment frequency            | How often changes are deployed                                           | Count of successful production jobs      |
| Throughput  | Failed deployment recovery time | Time to recover from a deployment that needs immediate intervention      | Incident start → fixing deployment       |
| Instability | Change fail rate                | Share of deployments needing immediate intervention (rollback, hotfix)   | Deployments followed by a fix or revert  |
| Instability | Deployment rework rate          | Share of deployments that are unplanned, caused by a production incident | Deployments linked to incidents          |

## How the set has changed

How to use them — and not

2023: “mean time to recover” became failed deployment recovery time. 2024: deployment rework rate added — four keys became five.

Track one application over time. Do not rank teams by them: a measure that becomes a target stops measuring (Goodhart’s law).

## Key takeaways, and where the evidence comes from

• CI is a practice — integrate to one mainline at least daily, verified by automated tests. A build service alone is not CI.  
• Git merges text; only tests catch meaning. Test both sides of every boundary.  
• Know which commit your check tested — and when it went stale.  
• A pipeline must be able to turn red. Check exit codes and pipes; break it on purpose.  
• Pin what floats, then upgrade deliberately.  
• Build once, deploy the same way everywhere, stop the line. Delivery vs. deployment is one setting.

## Sources

| Fowler, M. “Continuous Integration.” martinfowler.com, rev. 18 Jan 2024.                                                                          |
|---------------------------------------------------------------------------------------------------------------------------------------------------|
| Fowler, M. “Continuous Integration Certification.” bliki, 18 Jan 2017 (Humble’s test).                                                            |
| Humble, J., & Farley, D. Continuous Delivery. Addison-Wesley, 2010. Ch. 5.                                                                        |
| Hilton, M., et al. “Usage, Costs, and Benefits of Continuous Integration in Open-Source Projects.” ASE 2016, 426–437. doi:10.1145/2970276.2970358 |
| U.S. SEC. In the Matter of Knight Capital Americas LLC, Rel. No. 70694, 16 Oct 2013.                                                              |
| Allspaw, J. “Counterfactual Thinking, Rules, and the Knight Capital Accident.” 2013.                                                              |
| DORA. “Software delivery performance metrics”; “A history of DORA’s metrics.” dora.dev.                                                           |
| GitHub Docs: workflow syntax; events; service containers; environments; billing; limits. GitHub Changelog, 17 Sep 2026 (Ubuntu 26.04).            |
| django-mongodb-backend 6.1 documentation and source (transactions, configuration).                                                                |
| All facts, versions and outputs checked 27 September 2026.                                                                                        |