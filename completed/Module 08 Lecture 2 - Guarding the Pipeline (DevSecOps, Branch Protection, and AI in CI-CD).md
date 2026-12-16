## Guarding the Pipeline

## DevSecOps, Branch Protection, and AI in CI/CD

| Module 8 · Lecture 2                                                                                        | Running example A campus study-room booking API |
|-------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| A pipeline can read your code, hold your secrets, and deploy to production.                                 | Django · Django REST Framework · MongoDB        |
| Today: how attackers use that, how to make main unbreakable by accident, and where AI helps — and misleads. | GitHub Actions                                  |

CSC 325 Software Engineering

Computer Systems Department

Farmingdale State College · State University of New York

Developed by Ilknur Aydin, Moaath Alrajab, Lorraine Greenwald | Computer Systems Department, Farmingdale State College

## Part 1 · The pipeline is a target

It runs code from many sources, with access to everything you protect.

| What a pipeline can reach                                                                   | Case: a trusted action turns hostile (March 2025) |                                                                                                                             |
|---------------------------------------------------------------------------------------------|---------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------|
| The source code, and often permission to change it.                                         | 14 Mar                                            | An attacker with write access to a popular action, tj-actions/changed-files, points its version tags at a malicious commit. |
| Secrets: database passwords, cloud keys, deploy tokens. The artifact that will be deployed. | Effect                                            | Every workflow using the action by tag runs code that dumps runner memory, including secrets, into the job log.             |
| Production, through the deploy job.                                                         | Scale                                             | Used in more than 23,000 repositories. Public repositories have public logs.                                                |
|                                                                                             | 15 Mar                                            | Advisory published; tracked as CVE-2025-30066. Advice: rotate every secret those workflows could see.                       |

Running example. A campus study-room booking API — Django, Django REST Framework, MongoDB, with a GitHub Actions pipeline: lint and unit tests, integration tests against a real MongoDB, then package, staging, and production.

The question for today: nothing in that pipeline was malicious when it was written. What would it take for someone else to make it so, and what stops them?

## DevSecOps and “shift left” — and a claim to stop repeating

Security becomes a set of automated checks in the same pipeline, run on every change.

| What DevSecOps means in practice                                                                                     | The famous “100× later” chart                                                                                    |
|----------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| Security checks become pipeline stages, run automatically on every change, with the same red/green verdict as tests. | Widely cited: a defect costs ~100 times more to fix in production than in design, attributed to the “IBM Systems |
| The pipeline itself — its actions, tokens, and secrets — is                                                          | Sciences Institute”.                                                                                             |
| part of the software supply chain and must be secured too.                                                           | Traced back, the source is 1981-or-older internal course                                                         |
| U.S. guidance (NIST SP 800-204D, 2024) maps these pipeline                                                           | notes, with no published data.                                                                                   |
| measures to the Secure Software Development Framework.                                                               | A later study of 171 projects found time-to-fix was usually not significantly different by phase.                |

So why shift left at all? Use the arguments that hold up:

Fast feedback. A finding on the pull request reaches the author while the change is fresh, the same reason tests run in the pipeline.

Exposure. A vulnerable dependency or leaked secret that reaches main is public, deployed, or both. Blocking before merge narrows that window.

Automation. A check that runs on every change cannot be forgotten under deadline pressure.

## A threat model for one workflow

Every input an outsider can influence is an entry point. Each has a standard defence.

| Entry point                                                                                                                                                 | What an outsider controls                        | Standard defence                                                                   |
|-------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|------------------------------------------------------------------------------------|
| Issue / PR titles, bodies, branch names                                                                                                                     | Arbitrary text that ends up inside your workflow | Never put it in a script; pass it as an environment variable (slide 6)             |
| Pull request from a fork                                                                                                                                    | The code, and the workflow file, on their branch | pull_request runs with a read-only token and no secrets; avoid pull_request_target |
| Third-party actions                                                                                                                                         | Whatever commit a version tag points to today    | Pin to a full commit SHA (slide 7)                                                 |
| The job’s GITHUB_TOKEN                                                                                                                                      | Anything the token is allowed to do              | permissions: contents: read; grant more per job, only when needed                  |
| Secrets                                                                                                                                                     | Anything that prints, encodes, or sends them     | Few secrets; never structured (JSON/YAML) secrets, redaction relies on exact match |
| Status checks                                                                                                                                               | Anyone with write access can set any status      | Require checks from an expected source: GitHub Actions (slide 12)                  |
| Principle: treat everything that arrives from outside the repository’s maintainers as data, never as code, then check where your workflow breaks that rule. |                                                  |                                                                                    |

## Script injection: when an issue title becomes code

Reproduced: the workflow, the linter’s finding, and what the shell actually ran.

Vulnerable step (on: issues, opened)

run: echo "Triage \${{ github.event.issue.title }}

An attacker opens an issue titled:

actionlint caught it before any run “github.event.issue.title” is potentially untrusted. Avoid using it directly in inline scripts. Instead, pass it through an environment variable.

## Bug"; echo "INJECTED as \$(whoami)

What the shell ran, and printed (real run)

echo "Triage Bug"; echo "INJECTED as \$(whoami)" Triage Bug

INJECTED as root

The fix — the title travels as data

- env:

}} TITLE: \${{ github.event.issue.title run: echo "Triage \$TITLE"

Triage Bug"; echo "INJECTED as \$(whoami)

Why it happens: GitHub replaces the expression in the script text before the shell starts. The shell cannot tell your quotes from the attacker’s.

With an environment variable, the shell expands \$TITLE as a value, it is never parsed as code. Fixed version: actionlint reports no findings.

## Lock down what the workflow trusts

security.yml in the example repository — tokens, checkout, and pinned actions.

8 permissions: 9 contents: read 16 17 18 19 - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1 with: persist-credentials: false - uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0

## Least-privilege token (lines 8–9)

The job’s token can read the repository and nothing more. A compromised step cannot push code or create releases.

## Pin by commit SHA (16, 19)

A tag can be moved — exactly what happened in March 2025. A full commit SHA is the only immutable reference. The comment keeps it human-readable.

persist-credentials: false (18)

By default checkout leaves the token in the local git config for later steps. This job never pushes, so it removes it.

Trade-off: SHA pins never update themselves — let a bot (such as Dependabot) propose updates, and review each one. Since v7, checkout refuses to check out fork code in pull\_request\_target and workflow\_run unless you explicitly opt in.

## Part 2 · Security checks as pipeline stages

Three checks, three different questions. Results are from real runs on the example.

| Check                                    | Question it answers                                                 | Blind spot                                         | Result on the example                                             |
|------------------------------------------|---------------------------------------------------------------------|----------------------------------------------------|-------------------------------------------------------------------|
| pip-audit dependencies                   | Do our pinned packages have published vulnerabilities?              | Unknown flaws; our own code                        | Pinned set: none. Same app on Django 4.2.0: 51 advisories, exit 1 |
| bandit our Python code                   | Does our code use risky patterns (shell=True, eval, weak crypto…)?  | Framework misconfiguration; data flow across files | 0 findings                                                        |
| manage.py check --deploy Django settings | Are the production settings safe (HTTPS, cookies, middleware, key)? | Anything outside settings                          | Original settings: 4 warnings — exit 0                            |
| Secret scanning GitHub feature           | Did someone commit a credential?                                    | Secrets it has no pattern for                      | Push protection can block the push itself                         |

Look at the last column. Three of the four checks found nothing — and the one that found real problems exited 0, so a pipeline would have stayed green. No single tool is “the security check”. Each answers one question, and each has its own exit-code contract you must verify.

## Triage: what the four warnings really meant

manage.py check --deploy on the example’s original settings (real output, abbreviated).

| Warning                                                                                                                                                                                                                              | What it says                                                                   | Triage for this API                                                                          |
|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| security.W001                                                                                                                                                                                                                        | No SecurityMiddleware: HSTS, SSL redirect, and nosniff settings have no effect | True positive. Production must force HTTPS.                                                  |
| security.W002                                                                                                                                                                                                                        | No clickjacking (X-Frame-Options) middleware                                   | Low risk now — a JSON API is not framed — but cheap to fix.                                  |
| security.W003                                                                                                                                                                                                                        | No CSRF middleware                                                             | Not exploitable today (no cookie sessions). Becomes critical the day session login is added. |
| security.W009                                                                                                                                                                                                                        | SECRET_KEY is short or weak                                                    | True positive — the code fell back to a weak default key. bandit did not flag it.            |
| Triage is a decision, recorded Every finding ends as fix, accept with a reason, or false positive with a reason — written down, not silenced. A check that cries wolf gets disabled. Keep the rules sharp enough that red means act. |                                                                                |                                                                                              |

## Two fixes, both verified

Add the middleware, and switch production hardening on with an environment variable (DJANGO\_SECURE=1), so local tests still run over plain HTTP. Run the check with --fail-level WARNING: exit 1 on any warning. Result: 0 issues.

## The security stage, as code

security.yml, lines 23–33 — every tool pinned, every gate on an exit code.

23 24 25 26 27 28 29 30 31 32 33 - run: pip install -r requirements.txt pip-audit==2.10.1 bandit==1.9.4 - name: Known-vulnerable dependencies run: pip-audit -r requirements.txt - name: Static analysis of our own code run: bandit -q -r booking config -x booking/tests - name: Production settings check env: DJANGO\_SECURE: "1" run: | export DJANGO\_SECRET\_KEY="\$(python -c 'import secrets; print(secrets.token\_urlsafe(50))')" python manage.py check --deploy --fail-level WARNING

23 25 27 32 A strong throw-away key, generated per run. No real secret is needed to check settings. 33 --fail-level WARNING turns warnings into a red build.

Tools pinned to exact versions, like the application’s own dependencies.

pip-audit exits 1 when any pinned package has a published vulnerability. bandit scans our code, not the tests (tests use assert by design).

## Part 3 · Protect main with a ruleset

Rules that hold for everyone, including people who are in a hurry.

| Rule                                                 | What it guarantees                                     | Rulesets vs. classic branch protection                                                    |
|------------------------------------------------------|--------------------------------------------------------|-------------------------------------------------------------------------------------------|
| Restrict deletions · Block force pushes              | Main cannot be deleted or have its history rewritten   | Several rulesets can apply to one branch; the most restrictive version of each rule wins. |
| Require a pull request before merging                | No direct pushes; every change is proposed and visible | Anyone with read access can see the active rulesets.                                      |
| Required approvals · Require review from Code Owners | A second person — the right person — reads each change | A bypass list names who may skip them — keep it empty or tiny.                            |
| Require status checks to pass                        | Named checks must succeed on the pull request          |                                                                                           |
| Require branches to be up to date (strict)           | Checks ran against the current main, not an old one    |                                                                                           |

Plan caveat — check your repository first. Rulesets and protected branches work in public repositories on GitHub Free. Private repositories need Pro, Team, or Enterprise.

A private repository on the Free plan has no enforceable protection — the rules on this slide become team agreements only.

## Required status checks: four traps

Each is documented behaviour. Each has let broken code merge somewhere.

| A skipped workflow blocks forever If path or branch filters skip the                                                             | A skipped job may let failures through                                                                                | The fix for trap 2: one gate job 57 ci-gate:                                                                                              |
|----------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| whole workflow, its required check stays Pending and the pull request cannot merge.                                              | If job B needs job A and A fails, B is skipped — and a skipped job counts as passing. Requiring only B is not enough. | 58 if: always() 59 needs: [lint, unit, integration                                                                                        |
|                                                                                                                                  |                                                                                                                       | 60 runs-on: ubuntu-24.04                                                                                                                  |
| Names must match, and recently run                                                                                               | Anyone with write access can set a status                                                                             | Line 58: if: always() — the gate runs even when a stage fails. Its first step exits 1 if any needed job’s result is failure or cancelled. |
| Required checks are chosen by name, from checks that succeeded in the last seven days. A matrix makes one check per combination. | Unless you choose an expected source (GitHub Actions), a script can post a green status with that name.               | Require ci-gate (and security) — not the individual stages.                                                                               |

Also: a merge queue only works if your workflow listens for the merge\_group event as well as pull\_request — otherwise the queue waits for checks that never run.

## Hands-on: protect your team’s main branch

About fifteen minutes. Needs admin access and a public repository on the Free plan.

| 1 | Commit the ci-gate job and the security workflow. Let both run green once on a pull request, so their names become selectable.         | You are done when…                                                                                                                              |
|---|----------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| 2 | Settings → Rulesets → New ruleset → New branch ruleset. Name it “protect- main”, set enforcement to Active, target the default branch. | A direct push to main is rejected. A red pull request cannot be merged, even by you.                                                            |
| 3 | Turn on: restrict deletions, block force pushes, require a pull request (1 approval, Code Owners review).                              | The rules page is visible to every teammate.                                                                                                    |
| 4 | Require status checks: add ci-gate and security; set the source to GitHub Actions; require branches to be up to date.                  |                                                                                                                                                 |
| 5 | Test it: try to push straight to main, it must be rejected.                                                                            | If your repository is private On the Free plan, rulesets cannot be enforced in private repositories.                                            |
| 6 | Open a pull request that breaks a test. The merge button must stay blocked until you fix it.                                           | Options: make the repository public, use an organization plan that supports it, or document the rules as a team agreement, and say so honestly. |

## Who guards the guard? Changes to the pipeline itself

A pull request runs the workflow file from its own merge commit — including its own edits.

| The loophole                                                                                                                                                                              | .github/CODEOWNERS (complete file)                                                                                                                             |
|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| A pull request can edit the workflow that checks it: delete the test step, add continue-on-error, or loosen a test’s assertion. Its checks then pass, honestly, on the weakened pipeline. | # Changes to the pipeline or to the tests need a maintainer review /.github/ @fsc-csc325/roombook-maintainers /booking/tests/ @fsc-csc325/roombook-maintainers |
| Required checks alone cannot catch this.                                                                                                                                                  | With Require review from Code Owners, any change under .github/ or the tests needs a maintainer’s approval — however green its checks are.                     |

## Change in the pull request

## Who must approve

| Application code only   | Any one reviewer                             |
|-------------------------|----------------------------------------------|
| A workflow file         | A maintainer (code owner of /.github/)       |
| A test’s expected value | A maintainer (code owner of /booking/tests/) |

The team name is an example: replace it with your own team, or with individual @usernames.

## Part 4 · Flaky tests: same code, different verdict

A flaky test passes and fails on the same code. Retrying it hides the question.

## How common, and why

Google (2016): about 1.5% of test runs flaky; 16% of tests showed some flakiness; 84% of pass-tofail transitions involved a flaky test.

Top causes in 201 fixes (Luo et al., 2014): async wait, concurrency, test order. Unordered collections are a named smaller cause.

A flaky test, written for this lecture

## Why it flips

Python randomises string hashing per process, so a set’s iteration order changes between runs. Seeds 0 and 1 pass; 2 and 3 fail.

def first\_free(free\_rooms): """Suggest one free room to the user.""" return next(iter(free\_rooms)) from booking.rules import first\_free

def test\_suggests\_a\_free\_room(): assert first\_free({"L-204", "L-205", "L-206"}) == "L-204"

Measured: 60 failures in 100 runs of identical code

Retry until green? With a 60% failure rate, three attempts all fail only 0.6 × 0.6 × 0.6 ≈ 22% of the time. The build is green 78% of the time.

The pipeline now says “fine”, while users get a random room suggestion each time.

## AI flaky-test triage: what it can do, and where the fix lives

Classifying and proposing repairs is real progress. Deciding what is correct is not automated.

## What the research shows (FlakyFix, 2024–25)

Language models can predict the category of fix a flaky test needs (13 categories) from the test code alone, and that label improves LLM repair suggestions. Scope: only flakiness whose root cause is in the test, not in the product code. Failed repairs still needed ~16% of the test code changed.

The real fix is in the product code

```diff
- """Suggest one free room to the user."""
- return next(iter(free_rooms))
+ """Suggest one free room: the lowest room number."""
+ return min(free_rooms)
```

Measured after the fix: 0 failures in 100 runs

| Proposed “fix”                                      | Pipeline          | What users get     |
|-----------------------------------------------------|-------------------|--------------------|
| Retry the test up to 3 times                        | Green 78% of runs | A random room      |
| Loosen the test: “result is one of the three rooms” | Always green      | A random room      |
| Make the product deterministic: lowest room number  | Always green      | A predictable room |

Only the last row answers the real question: what should the product do? That is a requirement, decided by people.

## “Self-healing” tests: green is not the same as correct

Reproduced: a real bug, a one-line “healing” edit, and a green build that ships the bug.

| The bug                                                                                         | The “healing” edit to test_one_hour_is_fine                               |
|-------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| duration() was changed to return minutes. A new rule still compares it with a limit of 2 hours: | assert not exceeds_limit(T(9), T(10)) assert exceeds_limit(T(9), T(10))  |
| 60 > 2, so a one-hour booking is refused.                                                       |                                                                           |
| The test suite catches it: 1 failed, 4 passed.                                                  | Build: 5 passed                                                           |
|                                                                                                 | Every check is green. The bug is now protected by a test that asserts it. |

1-hour booking refused: True

## What “self-healing” usually means

Tools that repair a failing test automatically, originally, updating a UI test’s element locator after the page changed. For a locator, the intent is unchanged. For an expected value, changing the test changes the specification.

## The rule this demands

A failing test is evidence about the product until proven otherwise. Any automated change to an assertion is a specification change: it goes through a pull request and a Code Owner — never straight to green.

## AI agents in the pipeline: helpful, fallible, and attackable

Use them as advisors. Keep deterministic checks as the gate.

| Generated code                        |
|---------------------------------------|
| 89 security-relevant scenarios, 1,689 |
| programs from an AI coding assistant: |
| about 40% contained the targeted      |
| vulnerability (IEEE S&P 2022).        |

## AI code review

An evaluation of an AI pull-request reviewer (2025, preprint) found it rarely flagged known vulnerabilities, commented mostly on style, and gave different results on re-review.

## Agents as a target

Late 2025: researchers showed agents in CI that read issue titles or bodies could be instructed to run commands and leak secrets, the same entry point as slide 6.

## Design rule for an AI step

Advisory comments, not a required gate Read-only token, no secrets, no shell on untrusted triggers Changes go through a pull request and a Code Owner

## Why

Its verdicts vary between runs Text it reads can contain instructions Green can be manufactured (slide 17)

Key difference: an environment variable stops shell injection. Nothing equivalent stops prompt injection — so limit what the agent can do.

## Thank You

## Sources

GitHub Advisory GHSA-mrrh-fwg8-r2c3 (CVE-2025-30066), tj-actions/changed-files, 2025. Chandramouli, Kautz, Torres-Arias. NIST SP 800-204D, Feb 2024. Bossavit, L. The Leprechauns of Software Engineering, 2015; Menzies et al., EMSE, 2017. GitHub Docs: secure use reference; pull\_request\_target; rulesets; required status checks; merge queue (docs source, Sep 2026). Micco, J. “Flaky Tests at Google and How We Mitigate Them,” May 2016. Luo, Hariri, Eloussi, Marinov. “An Empirical Analysis of Flaky Tests,” FSE 2014. Fatima, Hemmati, Briand. “FlakyFix,” IEEE TSE / ICST 2025 journal-first. Pearce et al. “Asleep at the Keyboard?” IEEE S&P 2022. Amro & Alalfi. “GitHub’s Copilot Code Review…” arXiv:2509.13650, 2025. All tools run and facts checked 27 September 2026.

AI-use disclosure (the standard we ask of you): built with Claude (Anthropic) for source retrieval, drafting and slide production; every statistic and claim independently verified against its primary source. One unverifiable accessibility figure was cut.