# CSC 325 Final Review (Modules 8–13)

Built from the six chapter quizzes, which use the same questions as the final, with supporting facts from the lecture slides.
Each question shows **only its correct answer**, then the slide facts behind it.

**Focus:** Chapters **8** and **12** are the most important, so they come first and carry the most slide detail. Chapters 9, 10,
11 and 13 follow with their quiz answers and a short "also know" list.

**Accuracy notes:**
- Every answer was checked against the lecture notes in [`completed/`](../completed/).
- Where a saved quiz answer was wrong or incomplete, the lecture's answer is used and marked **⚠ Corrected**.
- Chapter 8 is missing Question 1, and Chapter 9 is missing Question 8.
- Chapter 8 and 12 questions that referred to an image show the matching code or data from the lecture or the saved answer.
  Chapter 13's images are shown directly.

## Contents

- [Chapter 8: CI/CD, DevSecOps, and Branch Protection](#chapter-8-cicd-devsecops-and-branch-protection) ★ focus
- [Chapter 12: Cost Estimation and Professional Practice](#chapter-12-cost-estimation-and-professional-practice) ★ focus
- [Chapter 9: Building AI-Powered Features](#chapter-9-building-ai-powered-features)
- [Chapter 10: Testing AI-Powered Systems](#chapter-10-testing-ai-powered-systems)
- [Chapter 11: Software Security and AI-Specific Risks](#chapter-11-software-security-and-ai-specific-risks)
- [Chapter 13: Maintenance, Technical Debt, and Refactoring](#chapter-13-maintenance-technical-debt-and-refactoring)
- [Last-minute formula sheet](#last-minute-formula-sheet)

---

# Chapter 8: CI/CD, DevSecOps, and Branch Protection

**Running example:** RoomBook, a campus study-room booking API (Django, Django REST Framework, MongoDB) with a GitHub
Actions pipeline: lint → unit (Python 3.12 and 3.13 matrix) → integration (real MongoDB) → package → deploy-staging →
deploy-production.

## The pipeline used in the questions

`pipeline.yml`, as the jobs relate (from the lecture):

| Job | `needs` | Runs when | Notes |
|-----|---------|-----------|-------|
| lint | none | every run | ruff, pinned |
| unit (3.12), unit (3.13) | none | every run | matrix job; **fail-fast by default** (one failure cancels the rest) |
| integration | `[lint, unit]` | after lint and unit pass | `mongo:8.0` service container |
| package | `integration` | `if: github.ref == 'refs/heads/main'` | **build once**: `git archive`, uploaded as `roombook-${{ github.sha }}` |
| deploy-staging | `package` | main only (package skipped on PRs) | `environment: staging` |
| deploy-production | `deploy-staging` | main only | `environment: production`; downloads the **same artifact**; `sha256sum` must match staging |

- **Parallel by default:** lint and both unit jobs start together. The slowest one sets the commit-stage time.
- **Stop the line:** if any job fails, **every job that needs it is skipped**.
- **One run per branch at a time:** a newer PR commit cancels the older run. **On main, runs queue instead**, so a deploy is
  never cancelled half-way.

---

### Q2. The package job has the condition `if: github.ref == 'refs/heads/main'`, and the workflow uses concurrency with `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`. Select all that apply.

**Answer:**
- ✅ On a pull request, package, deploy-staging and deploy-production are skipped.
- ✅ lint, unit (3.12) and unit (3.13) start at the same time.
- ✅ If unit (3.13) fails, integration, package and both deploy jobs are skipped.

**From the slides:**
- On a PR, `github.ref` is `refs/pull/N/merge`, so the `if` is false and package is skipped. Both deploy jobs need package,
  so they're skipped too. "Shaded jobs run only on a push to main; on a pull request they are skipped."
- lint and unit have no `needs`, so they run in parallel. Each matrix entry is its own job.
- A matrix fails fast by default, and "if any job fails, every job that needs it is skipped."
- On main, `github.event_name` is `push`, so `cancel-in-progress` is false and runs queue. The lecture's rule is to never
  cancel a deploy half-way.
- **Build once, promote the same package:** both deploy jobs download the artifact built by package. Production never
  rebuilds from source.

### Q3. Each branch's tests pass on its own. Ana's branch merges first, then Ben's, and Git reports no conflict. What happens when the full test suite runs on the merged main?

**Answer:** `test_one_hour_is_fine` fails, because `duration()` now returns 60 for one hour and 60 > MAX_HOURS.

**From the slides (the semantic-conflict case):**
- **Ana** changed `duration()` to return **minutes** instead of hours.
- **Ben** added `exceeds_limit()`: bookings longer than `MAX_HOURS = 2` are refused, using `duration()`.
- Ben's tests are `test_three_hours_is_refused` and `test_one_hour_is_fine`.
- After both merge, a 1-hour booking gives 60 > 2, so it's refused and **1 test fails**. The 3-hour test still passes, but
  only because 180 > 2.
- Git reported no conflict because they edited **different lines**. This is a **semantic conflict**, not a textual one.

### Q4. A private repository on GitHub Free uses standard Linux 2-core runners. On every pull-request push the workflow runs lint (1 minute), a unit job with a two-version matrix (3 minutes per version), and integration (5 minutes); package and deploy jobs are skipped. Three developers each push 4 times a day for 20 working days. Using the monthly quota and per-minute price from the lecture, what do the minutes over the quota cost?

**Answer:** **$5.28**

| Step | Work |
|------|------|
| Minutes per push | lint 1 + unit 3 × 2 + integration 5 = **12** (every job is billed, even when jobs run in parallel) |
| Pushes per month | 3 × 4 × 20 = **240** |
| Monthly minutes | 240 × 12 = **2,880** |
| Over quota | 2,880 − **2,000** (private repo, GitHub Free) = **880** |
| Cost | 880 × **$0.006** = **$5.28** |

**From the slides (billing table):**

| GitHub-hosted, standard runners | Included per month |
|---------------------------------|--------------------|
| Public repositories | Free |
| Private, GitHub Free | 2,000 minutes |
| Private, GitHub Pro / Team | 3,000 minutes |
| Beyond quota, Linux 2-core | $0.006 per minute |

- **Hard limits:** a job may run at most **6 hours**, and a matrix may produce at most **256 jobs** per run.
- Minutes are charged to the **repository owner**, not the person who pushed.
- A matrix gives **twice the confidence and twice the minutes**.

### Q5. Which statements about rulesets and required status checks are true? Select all that apply.

**Answer:**
- ✅ If a path filter skips the whole workflow, its required check stays Pending and the PR cannot merge.
- ✅ Unless an expected source such as GitHub Actions is set, anyone with write access can post a status with the
  required name.
- ✅ Required checks are chosen by name from checks that succeeded in the last seven days.

**From the slides (the four traps of required status checks):**
1. **A skipped workflow blocks forever.** If path or branch filters skip the whole workflow, its required check stays Pending.
2. **A skipped job may let failures through.** If job B needs job A and A fails, B is skipped, and **a skipped job counts as
   passing**.
3. **Names must match, and must have run recently.** Checks are chosen by name from those that succeeded in the **last seven
   days**. A matrix makes one check per combination.
4. **Anyone with write access can set a status.** Unless you choose an **expected source (GitHub Actions)**, a script can post
   a green status with that name.

The false options, corrected:
- **Several rulesets can apply to one branch, and the most restrictive version of each rule wins.**
- **On GitHub Free, rulesets work only in public repositories.** Private repositories need Pro, Team or Enterprise.
- **A merge queue needs the `merge_group` event** as well as `pull_request`. Otherwise it waits for checks that never run.

### Q6. About the integration job in the image (Django with django-mongodb-backend), choose the true statements. Select all that apply.

The integration job from the lecture:

```yaml
integration:
  needs: [lint, unit]
  runs-on: ubuntu-24.04
  services:
    mongodb:
      image: mongo:8.0
      ports: ["27017:27017"]
      options: >-
        --health-cmd "mongosh --eval 'db.runCommand({ping:1})'"
        --health-interval 5s --health-retries 10
  env:
    MONGODB_URI: mongodb://localhost:27017
  steps:
    - uses: actions/checkout@v7
    - uses: actions/setup-python@v7
      with: { python-version: "3.12", cache: pip }
    - run: pip install -r requirements.txt
    - run: python manage.py test booking.tests.integration
```

**Answer:**
- ✅ The mongo:8.0 service container is created for this job and destroyed when the job ends.
- ✅ The health-check options make the steps wait until MongoDB answers a ping, avoiding a connection-refused race.
- ✅ Service containers like this one require a Linux runner.

**From the slides:**
- **Stack-specific fact:** in this MongoDB backend, `transaction.atomic()` is a **no-op**, so TestCase isolates tests by
  **flushing the database after each one**. That's slower, but correct on a standalone server.
- **A replica set is needed only for the backend's own transaction API**, not for the test runner.
- `settings.py` reads `MONGODB_URI`, so the same code runs locally and in CI. Django's test runner creates, uses and removes
  its own test database.

### Q7. Which design rules and findings about AI tools in CI/CD match the lecture? Select all that apply.

**Answer:**
- ✅ An AI step should post advisory comments rather than be a required gate, because its verdicts can vary between runs.
- ✅ On untrusted triggers, an AI step should get a read-only token, no secrets, and no shell access.
- ✅ In Pearce et al. (IEEE S&P 2022), about 40% of 1,689 programs generated for 89 security-relevant scenarios contained
  the targeted vulnerability.

**From the slides:**

| Design rule for an AI step | Why |
|----------------------------|-----|
| Advisory comments, not a required gate | Its verdicts vary between runs |
| Read-only token, no secrets, no shell on untrusted triggers | Text it reads can contain instructions |
| Changes go through a pull request and a Code Owner | Green can be manufactured |

- **AI code review:** a 2025 evaluation (preprint) found an AI PR reviewer **rarely flagged known vulnerabilities**, commented
  mostly on **style**, and gave **different results on re-review**.
- **Agents as a target:** late 2025, agents in CI that read issue titles or bodies could be instructed to **run commands and
  leak secrets**.
- **Key difference:** an environment variable stops **shell** injection. **Nothing equivalent stops prompt injection**, so
  limit what the agent can do.

### Q8. A ruleset requires only the integration check. A pull request breaks a unit test, so the unit job fails. What happens, and what changes if the team requires the ci-gate job in the image instead?

The ci-gate job from the lecture:

```yaml
ci-gate:
  if: always()
  needs: [lint, unit, integration]
  runs-on: ubuntu-24.04
  steps:
    - run: exit 1     # if any needed job's result is failure or cancelled
      if: contains(needs.*.result, 'failure') || contains(needs.*.result, 'cancelled')
```

**Answer:** Integration is skipped, a skipped job counts as passing, and the PR can merge. ci-gate runs anyway and exits 1
because a needed job failed, so the PR is blocked.

**From the slides:**
- `if: always()` means the gate runs even when a stage fails.
- **Require ci-gate (and security), not the individual stages.** Adding or renaming jobs then doesn't need a ruleset change.

### Q9. Which statements about pinning in CI match the lecture? Select all that apply.

**Answer:**
- ✅ ubuntu-latest moves from Ubuntu 24.04 to 26.04 in a gradual rollout from 19 October to 19 November 2026, and during
  it a job may land on either image.
- ✅ A lint configuration stored outside the repository can make the same code pass on one machine and fail on another.
- ✅ Pinned versions stop drifting but also stop receiving fixes, so upgrade deliberately in a commit of its own.

**From the slides ("pin everything that floats"):**

| What floats | Pin it as | Why |
|-------------|-----------|-----|
| Runner image `ubuntu-latest` | `ubuntu-24.04` | Moves to 26.04 in a gradual rollout, **19 Oct – 19 Nov 2026**; a job may land on either image |
| Python "3.x" | `"3.12"` | Django 6.1 and the MongoDB backend require **Python ≥ 3.12** |
| Packages `django` | `django==6.1.1` | **django-mongodb-backend 6.1.0 accepts only Django 6.1.x**, so 6.2 breaks installation |
| Actions `…@main` | `…@v7`, or a full commit SHA | **Current majors (Sep 2026): checkout v7, setup-python v7, upload-artifact v7, download-artifact v8.** Many tutorials still show v4. |
| Tool configuration | `ruff.toml` committed to the repo | A lint config outside the repo made the same code **fail 6 checks on one machine and pass on another** |

"If a green build can turn red with no code change, something in it was not pinned."

### Q10. The workflow in the image runs when an issue is opened. An outsider opens an issue with the title shown. What does the step print on the runner?

The vulnerable step (`on: issues, opened`) and the attacker's title:

```yaml
run: echo "Triage ${{ github.event.issue.title }}"
```

```text
Bug"; echo "INJECTED as $(whoami)
```

**Answer:** Two lines: `Triage Bug`, then `INJECTED as` followed by the runner's user name.

**From the slides:**
- The shell actually ran `echo "Triage Bug"; echo "INJECTED as $(whoami)"`. In the lecture's real run it printed
  `Triage Bug` and then `INJECTED as root`.
- **Why it happens:** GitHub **replaces the expression in the script text before the shell starts**. The shell can't tell your
  quotes from the attacker's.

### Q11. About the script-injection case and its fix (passing the title through an environment variable), choose the true statements. Select all that apply.

**Answer:**
- ✅ In the environment-variable version, the shell expands `$TITLE` as a value and prints the title literally.
- ✅ actionlint flags the vulnerable version for using potentially untrusted input in an inline script.
- ✅ GitHub substitutes `${{ ... }}` expressions into the script text before the shell starts.

**The fix from the slides:**

```yaml
- env:
    TITLE: ${{ github.event.issue.title }}
  run: echo "Triage $TITLE"
```

- With an environment variable, the shell expands `$TITLE` as a value, so **it is never parsed as code**. With the fixed
  version, **actionlint reports no findings**.
- actionlint's message: "`github.event.issue.title` is potentially untrusted. Avoid using it directly in inline scripts.
  Instead, pass it through an environment variable."
- **No write access is needed.** Any outsider can open an issue.
- **This does not stop prompt injection** against an AI agent that reads the issue.

### Q12. The image shows excerpts from a security workflow. Choose the true statements. Select all that apply.

The `security.yml` excerpt from the lecture:

```yaml
 8  permissions:
 9    contents: read
16  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
17    with:
18      persist-credentials: false
19  - uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0
```

**Answer:**
- ✅ Line 18 stops checkout from leaving the job's token in the local git configuration for later steps.
- ✅ Since v7, checkout refuses to check out fork code in `pull_request_target` and `workflow_run` workflows unless
  explicitly allowed.
- ✅ Line 16 references the action by a full commit SHA, the only immutable way to reference an action.

**From the slides:**
- **Lines 8–9, least-privilege token:** the job's token can read the repository and nothing more.
- **Lines 16 and 19, SHA pins:** a tag can be moved, which is exactly what happened in March 2025. The `# v7.0.1` comment
  is **only for humans**, and GitHub doesn't check it.
- **Trade-off:** SHA pins never update themselves. Let a bot such as **Dependabot** propose updates, and review each one.
- **Case, March 2025 (tj-actions/changed-files, CVE-2025-30066):**
  - An attacker pointed the action's version tags at a malicious commit.
  - Every workflow using it **by tag** dumped runner memory, including secrets, into the job log.
  - The action was used in **more than 23,000 repositories**, and public repositories have public logs.
  - Advice: rotate every secret those workflows could see.

### Q13. The set of DORA software delivery metrics has changed over time. Which metric was added in 2024, turning four key metrics into five?

**Answer:** **Deployment rework rate**

**From the slides (five metrics, two factors):**

| Factor | Metric | Definition |
|--------|--------|------------|
| Throughput | Change lead time | Commit to successful production deployment |
| Throughput | Deployment frequency | How often changes are deployed |
| Throughput | Failed deployment recovery time | Time to recover from a deployment needing immediate intervention |
| Instability | Change fail rate | Share of deployments needing immediate intervention (rollback, hotfix) |
| Instability | **Deployment rework rate** | Share of deployments that are **unplanned, caused by a production incident** |

- **2023:** "mean time to recover" became **failed deployment recovery time**.
- **2024:** deployment rework rate added, so four keys became five.
- **Use:** track one application over time. **Don't rank teams by them (Goodhart's law).**

### Q14. Consider the merged main from the two-branch case in the lecture (Ana changed `duration()` to return minutes; Ben added a two-hour limit that calls `duration()`). Select all that apply.

**Answer:**
- ✅ Only a test that runs on the integrated code can detect this kind of conflict.
- ✅ `test_three_hours_is_refused` still passed on the broken main, but for the wrong reason.
- ✅ Git merged the two branches without reporting any conflict.

**From the slides:**
- Only **one** failure was reported ("1 failed, 4 passed").
- It's a semantic conflict, so the merge order doesn't matter.
- **The stale green check:**
  - Ben's PR check tested Ben + main at time t1.
  - Ana's PR then merged and main moved, but **Ben's check was not re-run**.
  - Ben merged on a stale ✓, and the push to main went ✗.
  - "The green check promised Ben + main@t1 passes. It said nothing about main at t3."
- **Ways teams close the gap:**
  - update the branch from main before merging;
  - **require branches to be up to date** (a repository rule);
  - use a **merge queue**, which tests each PR combined with the PRs merging ahead of it.

### Q15. The lecture read the Hilton et al. (ASE 2016) study of CI adoption the way a reviewer would. Which reported comparison is the most persuasive, because it partly controls for the possibility that popular projects are simply different?

**Answer:** The same projects released **0.34** times a month before adopting CI, versus **0.54** with CI.

**From the slides (Hilton et al., ASE 2016):**
- **Data:** 34,544 GitHub projects, 1.53 million builds, 442 surveyed developers.
- **40%** of all projects used a CI service, but **70%** of the most-starred did.
- Projects with CI released **0.54/month vs. 0.24** without, and **0.34 for the same projects before CI**.
- The median PR with CI status merged **1.6 hours sooner**.
- Top reasons for not using CI: unfamiliarity (**47%**) and no automated tests (**44%**).
- **Limits a careful reader notes:**
  - **Correlational:** popular, active projects may adopt CI and release often for the same reason.
  - **Construct:** "uses CI" means uses a CI *service*, which is tool adoption, not the practice.
  - **Self-selection:** 92% of survey respondents used CI, against 40% in the corpus.
  - **Era:** the data are from the Travis CI period.
- **DORA surveys** independently associate better delivery with **three or fewer active branches**, merging at least daily, and
  no code freezes.
- **Conclusion:** "CI causes better outcomes" is a **well-supported hypothesis, not a proven law**.

### Q16. The lecture examined the widely cited chart claiming a defect costs about 100 times more to fix in production than in design, attributed to the 'IBM Systems Sciences Institute'. What did tracing the claim show?

**Answer:** It led back to course notes from **1981 or earlier** with **no published data**, and a later study of **171
projects** found time to fix usually **did not differ significantly by phase**.

**From the slides:**
- The sources are Bossavit, *The Leprechauns of Software Engineering* (2015), and Menzies et al. (EMSE, 2017).
- **Why shift left anyway:** arguments that hold up.
  - **Fast feedback:** a finding on the PR reaches the author while the change is fresh.
  - **Exposure:** a vulnerable dependency or leaked secret that reaches main is public, deployed, or both.
  - **Automation:** a check that runs on every change can't be forgotten under deadline pressure.
- **DevSecOps:** security checks become pipeline stages with the same red/green verdict as tests. The pipeline itself is part
  of the software supply chain. **NIST SP 800-204D (2024)** maps these measures to the SSDF.

### Q17. The image shows lines 23–33 of a security workflow. Before `--fail-level WARNING` was added to line 33, the deployment check on the example service's original settings reported four security warnings. What did that step do?

The `security.yml` lines from the lecture:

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

**Answer:** It **exited with code 0**, so the step and the build stayed green despite the warnings.

**From the slides (security checks as pipeline stages):**

| Check | Question it answers | Blind spot | Result on the example |
|-------|---------------------|------------|-----------------------|
| **pip-audit** (dependencies) | Do our pinned packages have published vulnerabilities? | Unknown flaws; our own code | Pinned set: none. On Django 4.2.0: **51 advisories, exit 1** |
| **bandit** (our Python code) | Risky patterns (shell=True, eval, weak crypto)? | Misconfiguration; cross-file data flow | **0 findings** |
| **manage.py check --deploy** (settings) | Are production settings safe? | Anything outside settings | **4 warnings, exit 0** |
| **Secret scanning** (GitHub) | Did someone commit a credential? | Secrets it has no pattern for | Push protection can block the push |

- The four warnings:
  - **W001:** no SecurityMiddleware. True positive.
  - **W002:** no clickjacking middleware. Low risk.
  - **W003:** no CSRF middleware. Not exploitable today.
  - **W009:** weak SECRET_KEY. True positive, and **bandit did not flag it**.
- **The fixes:**
  - add the middleware, with `DJANGO_SECURE=1` switching hardening on;
  - run with `--fail-level WARNING`, which exits 1 on any warning;
  - result: 0 issues.
- **Line 32:** a strong throw-away key generated per run. No real secret is needed to check settings.
- **Triage is a decision, recorded:** every finding ends as fix, accept with a reason, or false positive with a reason.

### Q18. A pipeline deploys automatically to staging. Its deploy-production job uses `environment: production`, and that environment has a required-reviewer protection rule. The team deletes the rule in the repository settings. What changes?

**Answer:** The YAML does not change. The practice becomes **Continuous Deployment**, and every change that passes the
automated stages reaches production with no human gate.

**From the slides ("one setting separates Delivery from Deployment"):**

| Term | Meaning |
|------|---------|
| **Continuous Integration** | Everyone integrates to the mainline **at least daily**; every integration is verified by an automated build and tests |
| **Continuous Delivery** | Every change that passes the pipeline is **releasable** at any moment; releasing is a **business decision, a button** |
| **Continuous Deployment** | Every change that passes the pipeline is **released automatically**; **there is no button** |

- **Continuous Delivery is a prerequisite for Continuous Deployment.** The two differ only in whether the release gate is a
  person or nothing.
- **Plan caveat:** on GitHub Free, Pro and Team plans, required reviewers and wait timers work **only in public
  repositories**. A substitute is a separate production workflow started by hand with `workflow_dispatch`.
- **A reviewer should approve a release decision** (timing, communication, risk), **not be the only correctness check**.
  Environment secrets are released to a job only after approval.

### Q19. The repository has the CODEOWNERS file in the image and a ruleset with 'Require review from Code Owners' turned on. A pull request changes only the expected value in one assertion in `booking/tests/unit/test_rules.py`, and all checks pass. Who must approve it?

The `.github/CODEOWNERS` file from the lecture:

```text
# Changes to the pipeline or to the tests need a maintainer review
/.github/        @fsc-csc325/roombook-maintainers
/booking/tests/  @fsc-csc325/roombook-maintainers
```

**Answer:** A member of **roombook-maintainers**, because the file is under `/booking/tests/` and changing an expected
value changes the specification.

**From the slides:**

| Change in the pull request | Who must approve |
|----------------------------|------------------|
| Application code only | Any one reviewer |
| A workflow file | A maintainer (code owner of /.github/) |
| A test's expected value | A maintainer (code owner of /booking/tests/) |

- **The loophole:** a PR can edit the workflow that checks it, for example deleting the test step, adding
  `continue-on-error`, or loosening an assertion. **Required checks alone can't catch this.**
- **The rule:** "A failing test is evidence about the product until proven otherwise. Any automated change to an assertion is
  a specification change."
- **"Self-healing" tests:** changing `assert not exceeds_limit(...)` to `assert exceeds_limit(...)` gives **5 passed**, and
  "the bug is now protected by a test that asserts it."

### Q20. The image shows a complete workflow file. A developer pushes a new commit to a feature branch that has an open pull request into main. For the pull_request run that starts, what does line 16 check out?

The `.github/workflows/ci.yml` file from the lecture:

```yaml
 1  name: CI
 3  on:
 4    push:
 5      branches: [main]
 6    pull_request:
 8  permissions:
 9    contents: read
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

**Answer:** A **merge commit** that GitHub creates by merging the branch head into main (`refs/pull/N/merge`).

**From the slides ("Which commit did that green check actually test?"):**

| Trigger | GITHUB_REF | What is tested | Runs again when |
|---------|------------|----------------|-----------------|
| push to main | `refs/heads/main` | The commit that was pushed | Every later push to main |
| pull_request | `refs/pull/N/merge` | **A merge commit: your code as it would look after merging** | PR opened, reopened, or its head branch gets a new commit. **Not when the base branch moves.** |

- **Lines 4–5 limit only `push`** to main. Pull-request runs aren't limited.
- If a step needs the PR's own head commit, use `github.event.pull_request.head.sha`, because `GITHUB_SHA` is the merge
  commit.
- **Line notes:**
  - **8–9:** least privilege (read-only token).
  - **13:** a pinned image, not ubuntu-latest.
  - **14:** fail after 10 minutes instead of the 360-minute default.
  - **16:** checkout fetches only the commit under test.
  - **22:** pytest's exit code decides green or red.

---

## Chapter 8: also know (slides not covered by a question)

**What CI is:**
- **Definition:** each member merges to a shared codebase **at least daily**, and each integration is verified by an
  automated build and tests. **CI is a practice; a CI service is a tool.**
- **The three-question test:**
  1. Does everyone push to the mainline **at least once a day**?
  2. Does every push trigger an **automated build and test**?
  3. When the build breaks, is it green again **within ten minutes**?
- **Can't fix it in ten minutes? Revert first**, then investigate. A red mainline blocks everyone.
- **Contested: is a build on feature branches "CI"?**
  - The **strict position** calls it "semi-integration" or "CI theater."
  - The **PR position** says pre-integration review helps.
  - The real variables are **branch lifetime** and **review latency**.
- **Eleven practices in four demands:** everything is reproducible; the build judges itself ("99.9% green is still red");
  the rhythm is daily; reality is visible (test in a clone of production, meaning real MongoDB).
- **Keep the build fast:** aim for about a **10-minute commit build**. For example, with 5 developers × 6 integrations a day,
  a 20-minute build costs **600 developer-minutes a day** and a 5-minute build costs **150**.

**GitHub Actions:**
- **The model:** workflow → jobs (each on a fresh runner) → steps (`uses:` an action, or `run:` a shell command).
- **A step fails on a non-zero exit code.** The default Linux shell is **bash -e without pipefail**.
- **pytest exit codes:** 0 = all passed (green); 1 = some failed; 4 = usage error; **5 = no tests collected** (red, which
  is useful).
- **Three ways a failing suite reports green:**
  - `pytest || true`;
  - `pytest | tee log.txt` (fix it with `shell: bash` for `-eo pipefail`);
  - `continue-on-error: true`.
- "A pipeline that cannot turn red is worse than no pipeline." **Break a test on purpose** to prove the check can go red.
- **Cache vs. artifact:**
  - A **cache** reuses slow-to-fetch files, and a job must still work without it.
  - An **artifact** keeps files a job produced, for **90 days** by default.

**The deployment pipeline:** commit stage (minutes) → acceptance → staging → production. Each stage is slower, and
confidence rises.

**Six pipeline principles** (RoomBook meets **five**; the smoke test is missing):

| Principle | Failure it prevents |
|-----------|---------------------|
| Build once; promote the same package | What you tested isn't what you shipped |
| Deploy the same way to every environment | Production is the first place the deploy procedure runs |
| Smoke-test every deployment | "Deployed" is mistaken for "working" |
| Test in a copy of production | Bugs that only exist in the real engine |
| Every change goes through the pipeline | Batches hide which change broke things |
| Stop the line on any failure | Bad candidates slip onward |

**Case: a manual deployment, eight servers, one missed (Knight Capital):** why deployment should be automated and
identical everywhere.

**Threat model for a workflow** (principle: treat everything from outside the maintainers **as data, never as code**):

| Entry point | Standard defence |
|-------------|------------------|
| PR from a fork | `pull_request` runs with a read-only token and no secrets; avoid `pull_request_target` |
| Third-party actions | Pin to a full commit SHA |
| The job's GITHUB_TOKEN | `permissions: contents: read`; grant more per job, only when needed |
| Secrets | Few secrets; never structured (JSON/YAML), because redaction relies on exact match |
| Status checks | Require checks from an expected source (GitHub Actions) |

**Rulesets for main:** restrict deletions and block force pushes; require a PR; required approvals and Code Owner review;
required status checks; require branches to be up to date. Keep the **bypass list empty or tiny**.

**Flaky tests:**
- **How common:**
  - Google (2016): **about 1.5%** of runs were flaky, **16%** of tests showed some flakiness, and **84%** of pass-to-fail
    transitions involved a flaky test.
  - Luo et al. (2014) top causes: async wait, concurrency, test order.
- **The lecture's example:** `first_free()` used set order and failed **60 in 100** runs.
  - **Retrying 3 times** still leaves it red 0.6³ ≈ **22%** of the time (green 78%), and users get a random room.
  - **The fix is in the product:** `min(free_rooms)` gave **0 failures in 100 runs**.
  - **What the product should do is a requirement, decided by people.**
- **FlakyFix (2024–25):** LLMs can predict the fix category (13 categories) for test-side flakiness only.

---

# Chapter 12: Cost Estimation and Professional Practice

### Q1. In the lecture's leave-one-out test on the public data set of completed projects, which findings were reported?

**Answer:**
- ✅ Size-adapted analogy was competitive with the naive baseline.
- ✅ Typical errors for every method were roughly 40 to 55 percent of actual effort.
- ✅ Plain analogy with one or with three neighbors had a higher median absolute error than always predicting the median
  of the other projects.

**From the slides (Desharnais data set, 77 projects; each predicted from the other 76):**

| Method | MdAE (hours) | Median error | Within 25% |
|--------|--------------|--------------|------------|
| Median of all other projects (naive baseline) | **1,645** | 47.6% | 28.6% |
| Analogy, k = 1 | 2,177 | 49.8% | 26.0% |
| Analogy, k = 3 | 2,196 | 55.2% | 26.0% |
| **Analogy, k = 3, size-adapted** | **1,745** | **41.1%** | **33.8%** |

- **Rule:** any estimation method, human or AI, must be **compared with a naive baseline on your own data** before it's
  trusted.
- Leave-one-out means each project is held out. **No model has seen the project it predicts.**

### Q2. An estimate supports a price of $427,000. The client's budget is $350,000, and a sales lead asks the estimator to change the estimate. Which response does the lecture identify as consistent with the Software Engineering Code of Ethics?

**Answer:** Keep the estimate and offer options that fit the budget, such as **less scope, a phased contract, or an openly
stated lower confidence level**.

**From the slides (the dilemma):**

| Option | Verdict |
|--------|---------|
| A: quietly lower the numbers | **Violates 3.09 and 1.06**: a deceptive estimate |
| B: refuse to discuss it | Honest but unhelpful; the code also asks you to serve the client (principle 2) |
| **C: change the scope, not the estimate** ✓ | Honest numbers, a real choice for the client, assumptions written down |

- **"Price is negotiable; the estimate is evidence."** Negotiate scope, schedule, contract type, or confidence level, and
  record which one moved.
- **Clause 3.09:** "Ensure realistic quantitative estimates…" and "provide an uncertainty assessment of these estimates."
- **Clause 1.06:** avoid deception. **2.05:** keep confidential information confidential. **5.05:** ensure realistic
  estimates.
- ⚠ **Corrected:** the saved answer cited "Principles 2 and 3." The lecture cites **clauses 3.09 and 1.06**.

### Q3. Using the IFPUG complexity matrices and weights from the lecture, what is the total unadjusted function point count of the two data functions in the image?

The image: **ILF** Reservation (52 DETs, 3 RETs); **EIF** Registrar course feed (12 DETs, 1 RET).

**Answer:** **20**
- ILF with 3 RETs (2–5) and 52 DETs (51+) is **High = 15**.
- EIF with 1 RET and 12 DETs (1–19) is **Low = 5**.
- 15 + 5 = **20**.

**From the slides (memorize the weights and matrices):**

| Function type | Low | Avg | High |
|---------------|-----|-----|------|
| ILF (internal logical file: data the app maintains) | 7 | 10 | 15 |
| EIF (external interface file: data another system maintains) | 5 | 7 | 10 |
| EI (external input: brings data in, updates an ILF) | 3 | 4 | 6 |
| EO (external output: with calculated or derived data) | 4 | 5 | 7 |
| EQ (external inquiry: retrieve and display, no calculation) | 3 | 4 | 6 |

**ILF/EIF (RETs × DETs):**

| RETs \ DETs | 1–19 | 20–50 | 51+ |
|-------------|------|-------|-----|
| 1 | Low | Low | Avg |
| 2–5 | Low | Avg | **High** |
| 6+ | Avg | High | High |

- **DET:** a unique, user-recognizable field. **FTR:** a file a transaction reads or updates. **RET:** a subgroup inside a
  file.
- Function points are counted **from requirements, before design**, and are **language-independent** (ISO/IEC 20926).

### Q4. The image summarizes a study of LLM story-point estimates. For the best result shown, roughly what share of the variation in the team's story points is left unexplained?

**Answer:** **About 79%**
- The best r is **0.46**, and 0.46² ≈ **0.21** explained, so 1 − 0.21 ≈ **0.79** is unexplained.

**From the slides (Shetty et al., 2026: 4 LLMs, 16 open-source projects, Pearson r with the team's story points):**

| Model | Zero-shot | Five examples |
|-------|-----------|---------------|
| Kimi K2 | 0.37 | 0.44 |
| DeepSeek-V3.2 | 0.40 | **0.46** |
| Gemini Flash-Lite | 0.24 | 0.34 |
| GPT-5 nano | 0.27 | 0.34 |

- **Read it like a reviewer:**
  - It measures agreement with **story points, not actual hours**.
  - **r ≈ 0.4 leaves over 80% unexplained.**
  - The benchmark is **public**, so a model may have seen it in training.
  - The authors note there are **no statistical tests**.
- **Conclusion:** promising as a **second opinion**, not a substitute for calibrated data.

### Q5. For one system, a team has these effort estimates: lines of code with history productivity 13.4 PM; function points with history rate 12.5 PM; locally calibrated COCOMO II 13.1 PM; COCOMO II with its default calibration 29.6 PM. Which actions are consistent with the lecture?

**Answer:**
- ✅ Combine the three calibrated estimates, which agree within about 8 percent.
- ✅ Explain the default-calibration result rather than averaging it in or silently deleting it.
- ✅ Treat the agreement as meaningful only because the three methods used independent inputs.

**From the slides (triangulation):**
- Calibrated methods agree: largest ÷ smallest = **1.08**. The **working estimate is their mean, 13.0 PM**.
- **The outlier is explained:** the default model disagrees **because of its data** (other organizations, eras, tools), not
  because the system differs. **Diagnose, then decide.**
- **Independence is the point:** the LOC path used component experts, the FP path used requirements, and COCOMO used a fitted
  equation. **"Agreement between methods that share an error proves nothing."**
- Many firms set a written spread threshold (for example **25%**) that forces a review.

### Q6. Which statements about responsible-AI governance frameworks match the lecture?

**Answer:**
- ✅ The EU AI Act includes transparency duties such as telling people they are dealing with AI.
- ✅ Organizations can be audited and certified against ISO/IEC 42001.
- ✅ The NIST AI Risk Management Framework has four functions: Govern, Map, Measure, and Manage.

**From the slides:**

| Framework | Type | Content |
|-----------|------|---------|
| **NIST AI RMF 1.0** (2023) | **Voluntary** | **Govern** (applies across the others) · **Map** · **Measure** · **Manage** |
| **ISO/IEC 42001** (2023) | **Certifiable** management standard | AI management system; third-party audit |
| **EU AI Act** (Reg. 2024/1689, as amended) | **Binding law, risk tiers** | Unacceptable (prohibited) · High (strict duties) · Transparency (tell people; mark AI content) · Minimal (no specific duties) |

### Q7. Using the IFPUG complexity matrices and weights from the lecture, what is the total unadjusted function point count of the four transactions in the image?

**Answer:** **20**

| Transaction | DETs / FTRs | Complexity | FP |
|-------------|-------------|------------|----|
| EI: Join a room waitlist | 7 / 2 | Average | 4 |
| EI: Bulk-import rooms from a file | 18 / 3 | High | 6 |
| EO: Monthly no-show summary | 21 / 2 | High | 7 |
| EQ: Show a building's opening hours | 4 / 1 | Low | 3 |

**From the slides (memorize):**

**EI (FTRs × DETs):**

| FTRs \ DETs | 1–4 | 5–15 | 16+ |
|-------------|-----|------|-----|
| 0–1 | Low | Low | Avg |
| 2 | Low | Avg | High |
| 3+ | Avg | High | High |

**EO / EQ (FTRs × DETs):**

| FTRs \ DETs | 1–5 | 6–19 | 20+ |
|-------------|-----|------|-----|
| 0–1 | Low | Low | Avg |
| 2–3 | Low | Avg | High |
| 4+ | Avg | High | High |

- **RoomBook's full count:** 29 functions, **150 UFP**, × 12.6 h/FP = **1,893 h**, ÷ 152 = **12.5 PM**.
- *Create booking* is High because it touches **three files**. **Size depends on how the data model is described.**
- **VAF is optional** (0.65–1.35, 14 characteristics), not in ISO, and **COCOMO II uses unadjusted FP**.

### Q8. Using the lecture's three-point formulas and assuming the components are independent, what are the total expected size and the total standard deviation for the components in the image?

The image:

| Component | a | m | b |
|-----------|---|---|---|
| Room search | 200 | 400 | 900 |
| Check-in kiosk | 500 | 700 | 1,100 |
| Admin reports | 300 | 500 | 700 |

**Answer:** Expected **1,683 SLOC**; standard deviation about **167.5 SLOC**

| Component | E = (a + 4m + b)/6 | σ = (b − a)/6 |
|-----------|--------------------|---------------|
| Room search | 450 | 116.7 |
| Check-in kiosk | 733.3 | 100 |
| Admin reports | 500 | 66.7 |
| **Total** | **1,683** | **√(116.7² + 100² + 66.7²) ≈ 167.5** |

**From the slides:**
- **σ_total = √(Σσ²)** assumes **independent** components. Adding σ's directly (giving 283) assumes perfect correlation.
- **Adding most-likely values is biased low.** For RoomBook, Σm = 7,750 but ΣE = 8,167, which is **5.1% low**, because
  pessimistic tails are longer.
- The three values come from the **people who will build each component**, estimated **independently before discussion**.

### Q9. Using the lecture's license summary, which component in the image creates an obligation to offer source code, even though the service is never distributed as copies?

The image's dependencies: tz-tools (GPL-3.0-only), **pdf-sign (AGPL-3.0-only, modified, part of the hosted service)**,
chart-render (Apache-2.0), rest-helpers (MIT).

**Answer:** **pdf-sign (AGPL-3.0-only)**

**From the slides:**

| License | Family | Main obligation when you distribute |
|---------|--------|-------------------------------------|
| MIT | Permissive | Keep the copyright and permission notice |
| BSD-3-Clause | Permissive | Keep notices; don't use contributors' names to endorse |
| Apache-2.0 | Permissive | Keep notices; state significant changes; **express patent grant** |
| LGPL-3.0 | Weak copyleft | Share changes to the library; users must be able to replace it |
| GPL-3.0 | Strong copyleft | Release the whole combined work's source |
| **AGPL-3.0** | **Network copyleft** | GPL duties **also triggered by offering the software over a network** |

- **For a hosted web app:** GPL source duties are triggered by **distributing copies**. **AGPL's network clause applies
  even when users only interact over a network.**
- **Compliance practices:**
  - SPDX identifiers (ISO/IEC 5962);
  - an SBOM (SPDX or CycloneDX);
  - scanning in the pipeline;
  - checking AI suggestions, which can reproduce public code;
  - human sign-off on code origin.

### Q10. A new system is 10 KSLOC. Its scale-factor ratings are in the image, all effort multipliers are Nominal, and the default constant A = 2.94 is used. What effort does COCOMO II predict?

The image's ratings: Precedentedness **High (2.48)**, Development flexibility **Nominal (3.04)**, Architecture/risk
resolution **Low (5.65)**, Team cohesion **Very High (1.10)**, Process maturity **Nominal (4.68)**.

**Answer:** **35.3 person-months**
1. ΣSF = 2.48 + 3.04 + 5.65 + 1.10 + 4.68 = **16.95**
2. E = 0.91 + 0.01 × 16.95 = **1.0795**
3. PM = 2.94 × 10^1.0795 × 1.0 = 2.94 × 12.01 ≈ **35.3**

**From the slides (memorize):**
- **PM = A × Size^E × ΠEM**, with Size in **KSLOC**.
- **E = B + 0.01 × ΣSF**.
- **TDEV = C × PM^F**, with **F = D + 0.2 × (E − B)**.
- Defaults: **A = 2.94, B = 0.91, C = 3.67, D = 0.28** (161 projects).

| Scale factor | VL | L | N | H | VH | XH |
|--------------|----|---|---|---|----|----|
| Precedentedness | 6.20 | 4.96 | 3.72 | 2.48 | 1.24 | 0.00 |
| Development flexibility | 5.07 | 4.05 | 3.04 | 2.03 | 1.01 | 0.00 |
| Architecture / risk resolution | 7.07 | 5.65 | 4.24 | 2.83 | 1.41 | 0.00 |
| Team cohesion | 5.48 | 4.38 | 3.29 | 2.19 | 1.10 | 0.00 |
| Process maturity | 7.80 | 6.24 | 4.68 | 3.12 | 1.56 | 0.00 |

- E ranges from **0.91 to 1.226**. **E > 1 means doubling size more than doubles effort.**
- All-nominal ratings give ΣSF = **18.97** and E = **1.0997**.
- Ignoring the scale factors gives 2.94 × 10 = **29.4**, the trap answer.
- **RoomBook:** the default A gives **29.6 PM**. **Calibrated to local history, A = 1.30, which gives 13.1 PM.**
  - The default is **2.26× higher** because it's fitted to other organizations.
  - **Calibrate at least A and C** to local data: A = exp(mean(ln(actual PM ÷ Size^E))).

### Q11. A new system measures 180 unadjusted function points. Following the lecture's method (median hours per function point from the firm's history in the image, and the COCOMO II convention for hours per person-month), what is the effort estimate?

The image's history: Alumni portal 100 FP / 1,300 h; Lab scheduler 150 FP / 2,100 h; Club finance app 200 FP / 2,400 h;
Shuttle tracker 120 FP / 1,680 h.

**Answer:** **16.0 person-months**
- The rates are 13.0, 14.0, 12.0 and 14.0 h/FP, so the **median is 13.5**.
- 180 × 13.5 = **2,430 h**, and 2,430 ÷ **152** = **16.0 PM**.

**From the slides:**
- **COCOMO II counts 152 person-hours in one person-month.**
- **Your own history is your most valuable estimating asset.** RoomBook's history gives a median **12.6 h/FP** (PDR) and
  **608 SLOC/PM**.
- **Data hygiene:** count size the same way every time, record all effort (including testing and rework), and record
  which phases it covers.
- The pooled rate (7,480 h ÷ 570 FP ≈ 13.12) gives 15.5 PM, the trap answer. **The lecture uses the median.**

### Q12. The registrar's office tells the team the booking system must be live before registration opens in four months. The project manager types "4 months" into the Estimate column of the plan. Using the lecture's vocabulary, what has happened?

**Answer:** **A target has been recorded as if it were an estimate.**

**From the slides:**

| Term | Meaning |
|------|---------|
| **Estimate** | An analytical prediction of the work, **with its uncertainty** |
| **Target** | A desired business outcome ("live before registration opens") |
| **Commitment** | A promise to deliver a defined result, by a date, for a price |

**"Confusing a target with an estimate is the most common estimation failure."**

| Quantity | Meaning |
|----------|---------|
| Effort | Human labor (person-hours, person-months) |
| Duration | Calendar time |
| Cost | What the work costs **the supplier** |
| Price | What **the buyer** pays: cost + reserves + margin |

- **Effort ÷ people ≠ duration.** n people have **n(n−1)/2** communication paths (4 → 6, 8 → 28).
  - **Brooks's law:** adding people to a late project makes it later.
- **Seven approaches:** expert judgment, analogy, algorithmic model, bottom-up, top-down, and two that **aren't estimates**:
  **Parkinson** (effort = resources available) and **price-to-win** (cost = buyer's budget).

### Q13. A client wants a firm fixed price when only an approved product definition exists. According to the lecture's cone of uncertainty, what is the best-case range at that milestone, and what does the lecture advise?

**Answer:** **0.5× to 2×** of the eventual actual, a **4× spread**. **Commit only after the cone has narrowed.**

**From the slides:**

| Milestone | Range | High ÷ Low |
|-----------|-------|------------|
| Initial concept | 0.25× – 4× | **16×** |
| Approved definition | 0.5× – 2× | **4×** |
| Requirements complete | 0.67× – 1.5× | **2.25×** |
| UI design complete | 0.8× – 1.25× | **1.6×** |
| Detailed design complete | 0.9× – 1.1× | **1.2×** |

- **Two cautions:**
  1. The cone is a **best case**; results can easily be worse.
  2. It narrows **only when the team makes decisions** and resolves unknowns, **never merely because time passes**.

### Q14. Which statements about COCOMO II effort multipliers match the lecture?

**Answer:**
- ✅ The six personnel drivers together span roughly 17 times between best and worst ratings.
- ✅ Product complexity has the largest range of any single driver, about 2.38 times.
- ✅ Demanding 75% of the nominal schedule multiplies effort by 1.43.

**From the slides (17 cost drivers; highest ÷ lowest):**

| Driver | Range |
|--------|-------|
| **Product complexity** | **2.38×** (0.73 to 1.74) |
| Analyst capability | 2.00× |
| Programmer capability | 1.76× |
| Execution-time limit | 1.63× |
| Personnel continuity | 1.59× |
| Required reliability | 1.54× |
| Multisite development | 1.52× |
| Documentation needs | 1.52× |
| Application experience | 1.51× |
| Use of software tools | 1.50× |

- **Largest group: people.** The six personnel drivers span **16.9×**.
- **Schedule compression costs effort.** It never reduces it.

### Q15. Which statements about contract types match the lecture?

**Answer:**
- ✅ A phased fixed price moves cost risk to the supplier as the cone of uncertainty narrows.
- ✅ Under firm fixed price, the supplier absorbs any cost overrun.
- ✅ Under time and materials with a ceiling price, the buyer carries cost risk up to the ceiling.

**From the slides ("place each risk with the party best able to control it"):**

| Contract type | Cost risk sits with | Fits when |
|---------------|---------------------|-----------|
| Firm fixed price | **Supplier** | Requirements are stable and well understood |
| Fixed price incentive | Shared (formula, up to a ceiling) | Scope clear, cost uncertain |
| Time and materials | **Buyer** (up to the ceiling) | Scope can't be estimated with confidence |
| Cost plus fee | **Buyer** | Research or high uncertainty, strong buyer oversight |
| Phased fixed price | **Moves to supplier as the cone narrows** | Iterative delivery of an evolving product |

- **Match the contract to the cone.** U.S. federal rules are in **FAR Part 16**.

### Q16. What is the expected exposure of the risk register in the image, and which reserve does the lecture say should cover these risks?

**Answer:** **95 hours; the contingency reserve, controlled by the project manager.**

| Risk (image) | P × Impact |
|--------------|------------|
| Payment-gateway sandbox unavailable | 0.40 × 50 = 20 |
| Database migration fails | 0.10 × 400 = 40 |
| Late UX sign-off | 0.25 × 80 = 20 |
| Test environment outages | 0.50 × 30 = 15 |
| **Expected exposure** | **95 h** (summing raw impacts gives 560, the trap answer) |

**From the slides:**

| Reserve | Covers | Held |
|---------|--------|------|
| **Contingency reserve** | **Identified risks ("known unknowns")** | **In the project budget; the project manager controls it** |
| **Management reserve** | **Unidentified risks ("unknown unknowns")** | **Outside the project budget; management releases it** |

- **Merging the two reserves makes overruns impossible to audit.**
- **RoomBook:** register exposure is **143 h** (≈ $19,400). The contingency is **P80 − P50 = $24,900**, and the management
  reserve is **P90 − P80 = $14,000**.

### Q17. The commit message in the image was produced during an AI agent session for a Linux kernel patch. Under the kernel's policy as described in the lecture, which line is the problem?

**Answer:** **Line 7:** an AI agent added a `Signed-off-by` tag, which only a human may add.

**From the slides:**
- **Linux kernel:** allow AI help, **disclose it, and require human sign-off**.
  - AI agents **must not add `Signed-off-by`**. Only a human can certify the **Developer Certificate of Origin**.
  - Contributions should carry an **`Assisted-by`** tag naming the tools.
- **QEMU:** declines AI-generated content, though other uses such as researching APIs are allowed.
- **Demo:** `git log -1 --format='%(trailers:key=Assisted-by,valueonly)'` prints `LLM pytest`.
- Policies evolve, so **follow the strictest rule that applies**.

### Q18. A follow-up dataset on AI coding tools reported a speedup of minus 18 percent, in the same notation in which the earlier randomized study reported that tasks took 19 percent longer. How does the lecture say to read and use this?

**Answer:** As a **point estimate of about 18 percent less time** with AI, which its **authors call unreliable**. Measure your
own team's delivery rate instead of applying a blanket discount.

**From the slides:**

| Study | Finding | Limits |
|-------|---------|--------|
| Peng et al. (Copilot) | **55.8% faster** | One well-defined, new-code task |
| METR, first study (16 experienced devs) | Tasks took **19% longer**; devs **estimated they were 20% faster** | Small sample; tools of that period |
| METR follow-up (**57 devs, 800+ tasks**) | Point estimate **18% less time** | Authors call it **unreliable (selection effects)** |

**Never apply a blanket "AI discount."** Several articles misreported the follow-up as a slowdown, so **read the primary
source**.

### Q19. In the lecture's AI-assisted estimation workflow, which steps are assigned to humans?

**Answer:**
- ✅ Recording an independent estimate before any AI output is seen
- ✅ Verifying each analog and figure, and reconciling gaps with the independent estimate
- ✅ Signing off and recording who decided, with which sources

**From the slides:**

| Step | Who | Action |
|------|-----|--------|
| 1 | **Human** | Independent estimate **first** |
| 2 | AI | Retrieve analogs from your own records (RAG) |
| 3 | AI | Draft breakdown: tasks, three-point ranges, risk list |
| 4 | **Human** | Verify and reconcile |
| 5 | **Human** | Sign off and record |

- **Anchoring:** "a number seen first becomes an anchor."
  - **Controls:** write your own estimate before opening AI output; reveal estimates simultaneously (**planning poker**);
    remove irrelevant numbers such as the budget.
  - **"I only used the AI number as a starting point" describes anchoring precisely.**
- **Seven failure modes, each with a control:**
  - fabricated evidence → open every source;
  - false precision → require P50 and P80;
  - wrong reference class → check features;
  - unit drift → state unit and scope;
  - stale knowledge → retrieve current sources;
  - confidential data leak → approved tools only;
  - automation bias → a named human signs.
- **Eight sanity checks:** independence, provenance, baseline, definitions, outliers, range, assumptions, accountability.

### Q20. Using size-adapted analogy as in the lecture (scale each analog's effort by new size divided by analog size, then average), what is the estimate for the new project in the image?

The image: P1 size 100, 2,000 h; P2 size 200, 3,000 h; new project size 150.

**Answer:** **2,625 hours**
- P1: 2,000 × 150/100 = **3,000**
- P2: 3,000 × 150/200 = **2,250**
- Mean: **2,625**

**From the slides (estimation by analogy):**
- **The five steps:** describe → normalize (0–1) → retrieve the k nearest → adapt (by size ratio) → review.
  - Distance = √Σ(p_f − q_f)².
- **The Desharnais example:**
  - The analogs were 72, 51 and 53, with a mean of **6,566 h**, a size-adapted mean of **5,511 h**, and a **6.3× spread**.
  - Project 53 took **14,434 h**. **Inspect before you average.**
- **Retrieval demo** (TF-IDF):
  - The top match, T-101 CSV export (similarity 0.59), took **6 h**.
  - The truly similar ticket, T-114 signed PDF (0.44), took **54 h, which is 9× more**.
  - **Retrieval gives candidates, never the estimate.**
- **Reference class forecasting (the outside view):**
  1. Choose a reference class.
  2. Get its distribution of outcomes (actual ÷ estimated).
  3. Place the new project in it and adjust deliberately.

---

## Chapter 12: also know (slides not covered by a question)

**Lines of code:**
- The same 19-line file has **10 logical statements**, **12 non-blank non-comment lines**, and **19 physical lines**.
- **COCOMO II counts logical statements.**

**Schedule:**
- **TDEV = 3.67 × PM^F.**
- RoomBook calibrated: F = **0.3179**, TDEV = **8.3 months**, average staff ≈ **1.6**.

**Monte Carlo** (100,000 trials):
- **P50 2,173 h**, **P80 2,356 h**, **P90 2,459 h**.
- The single-point estimate of **2,042 h is met only 25%** of the time.
- Correlation widens P80 − P50 from **182 h to 335 h**.

**From salary to bill rate:**

| Step | Amount |
|------|--------|
| Salary | $110,000 |
| + Benefits (30% of compensation = 30/70 of salary) | $47,143 |
| + Overhead (35% of compensation) | $55,000 |
| = Annual cost (**1.93×** salary) | $212,143 |
| ÷ Billable hours (2,080 × 75%) | 1,560 |
| = **Cost rate** | **$136/h** |
| ÷ (1 − 25% margin) = **Bill rate** | **$181/h** |

- At **65%** utilization the cost rate rises **15.4%**.
- **A 25% margin on price is a 33.3% markup on cost.**

**The RoomBook bid:**
- P50 cost $295,500 + contingency $24,900 = **P80 cost $320,400**.
- \+ margin $106,800 = **bid price $427,000**.
- The management reserve of $14,000 is held outside the price.
- Pricing from the point estimate would give **$370,000**, which is **$57,000 lower**, on a cost met only 25% of the time.
- **A defensible bid states its confidence level, its assumptions, and its exclusions.**

**The winner's curse:**
- With honest bidders and a true cost of 100, the median winning estimate for 1–8 bidders is
  **100, 90, 85, 82, 80, 78, 77, 76**.
- With **5 bidders**, the winning estimate is **20% low**, and **below true cost 97% of the time**.
- This comes from selection, not dishonesty.
- **Defenses:** bid from P80; widen when competition is fierce; prefer risk-sharing contracts; treat price-to-win as a
  written business decision.

**Bidding playbooks:**
- An **established firm** uses calibrated history and gives fixed prices only after requirements are complete.
- A **new venture** uses public data, expert panels, or a short paid prototype, prefers T&M with a ceiling or phased
  fixed price, and **never accepts unlimited liability**.

**IP and AI:**
- **U.S. copyright requires a human author** (*Thaler v. Perlmutter*, D.C. Cir. 2025; cert. denied 2026).
- Human selection, arrangement and modification can still be protected.
- **Agree on ownership and AI use in the contract.**

**Data classes and AI tools:**

| Class | AI tool allowed |
|-------|-----------------|
| Public | Any approved tool |
| Internal | Approved enterprise tools |
| Confidential (requirements, rate cards, bids) | Only tools contracted to exclude training and limit retention |
| Restricted (personal data, credentials) | None unless specifically authorized |

**"If you wouldn't email it to a stranger, don't paste it into an unapproved assistant."**

**Licensure:** the U.S. PE exam for software was **discontinued after 5 offerings drew 81 candidates** (NCEES, 2018).
Obligations come from codes, contracts, employers and sector rules.

---

# Chapter 9: Building AI-Powered Features

**Running example:** Brightline Electronics' review service (Maya Chen, Store Operations Manager). Each review is tagged with
a sentiment, 1–3 topics and a summary by an LLM, with a keyword-rule fallback.

### Q1. `validate` raises ValueError unless sentiment is an allowed value and topics is a list of 1 to 3 allowed items. `analyze` runs `validate` on the model's text inside a try block; if an SDK error or ValueError is raised, it returns keyword-rule results with source `fallback:rules` and `needs_human_review` set to True, and otherwise it sets source to the active prompt version. The model finishes normally, with `stop_reason` `end_turn`, and returns `{"sentiment": "negative", "topics": ["shipping", "quality", "price", "support"], "summary": "Late, damaged, and overpriced"}`. What does analyze return?

**Answer:** Keyword-rule tags with source `fallback:rules` and `needs_human_review` set to True.
- Four topics breaks the 1–3 rule, so `validate` raises and the error is caught inside `analyze`.
- **`end_turn` only means the model stopped on its own, not that the output is valid.**

**Slides:** the fallback triggers on **any APIError, invalid JSON, an off-list value, or truncation**
(`stop_reason == "max_tokens"`). The fallback is **keyword rules with `needs_human_review = True`**.

### Q2. Acceptance criteria state that if the AI is unavailable or returns invalid output, the review is still published, tagged by rules, and flagged for human review. Which fallback design best meets these criteria?

**Answer:** Catch SDK **and** validation errors, publish with keyword-rule tags, set a human-review flag, and record the
fallback as the source.

**Slides:** "Every result records which prompt version, **or the fallback**, produced it." "A review flag that nobody checks
isn't a fallback; it's a place where problems get lost."

### Q3. Which element of a well-designed prompt states the exact JSON keys, the allowed values, and the length limits the model must follow?

**Answer:** **Output format**

**Slides:** the prompt elements are **role & context**, **task**, **rules & constraints**, **delimited input**, **output
format**, and examples (optional, 1–3 input → output pairs).

### Q4. Why is prompt injection harder to prevent than SQL injection?

**Answer:** Instructions and user text reach the model as **one token stream**, with **nothing like a parameterized query**
to separate them.

**Slides:** "No hard boundary like a parameterized SQL query." Delimiters help but are only a hint. **Jailbreaking** attacks
the model's own safety rules; **prompt injection** attacks *your application* built on the model.

### Q5. Why should the code that calls the LLM live in a service layer rather than inside the view that handles the web request?

**Answer:** **Model, prompt, timeout, and fallback changes happen in one place, and failure paths can be tested without real
calls.**

**Slides:** "Service layer, never views." `review_service.analyze(review)` holds the business logic, validation and fallback.
The model comes from config, not hard-coded. Tests run over a **mocked transport**.

### Q6. A feature processes 1,000 reviews per day. Each call uses 500 input tokens and 100 output tokens. The model costs $1 per million input tokens and $5 per million output tokens. What is the estimated cost per day?

**Answer:** **$1.00**
- Input: 500,000 tokens × $1/M = $0.50
- Output: 100,000 tokens × $5/M = $0.50

### Q7. Over one week, the share of reviews tagged with the topic shipping falls from 30% to 12% on the operations dashboard. No application code was deployed. Before anyone reports this as a real improvement, which check best rules out a change in how reviews are being measured?

**Answer:** **Compare results before and after the drop by the prompt version and model logged with each result.**
- A prompt can change through configuration (`REVIEW_PROMPT_VERSION`), and a provider can update the model behind an alias,
  with no code deploy.

### Q9. A validator accepts model output only if it is a JSON object whose sentiment is one of positive, neutral, or negative, and whose topics field is a list of 1 to 3 items, each from shipping, quality, price, support, sizing, or other. Which output does the validator reject?

**Answer:** `{"sentiment": "negative", "topics": []}`, because an empty list breaks the 1–3 rule.

### Q10. A teammate adds a new prompt file, v3.txt, that rewrites three parts of v2 at once, tries it on two reviews, and opens a pull request saying the results look better. Which response is best supported?

**Answer:** **Hold the merge:** run the old and new versions on the **same golden set**, **changing one thing at a time**.

**Slides:**
- **Golden-set method:** change one thing at a time, then rerun.
- **Prompts are specifications:** versioned in Git (`prompts/reviews/v1.txt`, `v2.txt`, plus a CHANGELOG).
- **Never edit a version in place.**
- GitHub Actions runs the golden set in CI.

### Q11. Which three kinds of things can a Model Context Protocol (MCP) server offer to an AI application that connects to it?

**Answer:** **Tools** to call, **resources** to read, and reusable **prompt templates**.

### Q12. A teammate wants to install a local MCP server from a popular public repository because it offers many convenient tools for the team's AI coding assistant. Which response is best supported?

**Answer:** **Hold off until someone reviews its code**, since a local server can do anything the user's account can.

**Slides (also Chapter 11):** "A tool server runs with your privileges. Install one the way you would install any package:
only from a source you have reason to trust."

### Q13. A team wants a question-answering feature for one product line with about 900 short reviews, roughly 120,000 tokens in total, updated about once a week. A teammate proposes building a vector database and a full retrieval pipeline. Which judgment is best supported?

**Answer:** **Put the reviews in the prompt with prompt caching first**, and move to retrieval if the data grows large.
- 120,000 tokens fits in many models' context windows. **Retrieval is worth it only when the data doesn't fit.**

### Q14. A question-answering feature has the latency budget p95 of 5 seconds or less, end to end. What does this target require?

**Answer:** **At least 95 percent of requests finish within 5 seconds.** A percentile catches what an average hides.

### Q15. A Budget object has `daily_usd = 5.00` and `per_user_per_min = 3`, and has spent $4.98 so far today. `allow` first removes a user's call times that are more than 60 seconds old, then returns False if the user's remaining call count is at least the per-user limit or if spending has reached the daily cap. A user's earlier calls were at t = 100, 130, 150, and 165 seconds. What does allow return at now = 170?

**Answer:** **False**, because three calls remain in the last 60 seconds, which meets the per-user limit.
- t = 100 is 70 s old and is removed. 130, 150 and 165 remain, and 3 ≥ 3.
- $4.98 is still under the $5.00 cap.

### Q16. A manager asks what customers say about battery life. The retriever returns its top 5 reviews, and the answer cites only reviews about charging cases. Logs show that a review describing severe battery drain was indexed and scored 0.41, while the fifth returned review scored 0.43. Which failure best explains the missing complaint, and what is a reasonable first fix?

**Answer:** **Wrong top-k:** the key review ranked just below the cutoff. Try **hybrid search, reranking, or tuning k**.

**Slides (RAG failure modes):**

| Failure | Symptom | Fix |
|---------|---------|-----|
| Lost context in chunks | A review says "it broke," but which product? | Store product ID and date with each chunk |
| **Wrong top-k** | **The key complaint ranked 6th, never seen** | **Hybrid search, reranking, tune k** |
| Stale index | This morning's reviews aren't searchable yet | Index on write; store dates |
| Retrieved but ignored | Model answers from general knowledge | "Use only context" + validate citations |
| Poisoned review | A stored review contains instructions | Treat as data |

- **Hybrid search** combines keyword and semantic search, merged with rank fusion, and is often the most accurate.
- **Measured gains** (Anthropic, Contextual Retrieval, 2024): adding context to chunks cut retrieval failures by **35%**,
  adding keyword search by **49%**, and adding reranking by **67%**.

### Q17. A retriever is called with k = 2 and min_score = 0.3. It scores five reviews, in stored order, as 0.18, 0.62, 0.05, 0.35, and 0.31. It sorts the reviews by score, keeps the top k, and then drops any below min_score. How many reviews does it return?

**Answer:** **2** (0.62 and 0.35)

**Slides:**
- Retrieve up to 5 reviews above a minimum score. If nothing is relevant, say "Not enough reviews to answer" and **don't
  call the model**.
- **Citations are validated:** a citation not in the context (R-999), or an answer with no citations, is rejected and
  routed to the fallback.

### Q18. In LLM tool use, why is the application's own code described as the security checkpoint?

**Answer:** The model **only asks for a tool call**. The application decides whether to run it and sends back the result.

### Q19. In a retrieval-augmented generation pipeline, which step is done ahead of time during indexing rather than on every user request?

**Answer:** **Splitting the reviews into chunks, embedding each chunk, and storing the vectors.**

**Slides:**
- **Index ahead of time:** reviews → chunks → vectors → vector store.
- **On each question:** retrieve top-k → augment the prompt → generate a grounded answer with IDs.

### Q20. A team caches whole answers so that identical questions skip the model. After the team deploys a new question-answering prompt version, users who ask previously seen questions still get answers in the old format. Which explanation best fits this evidence?

**Answer:** **The cache key leaves out the prompt version**, so answers made by the old prompt are still served.

---

# Chapter 10: Testing AI-Powered Systems

### Q1. A test asserts that the summary generated for one review equals one exact sentence. The test fails on most runs, even though a reviewer judges every generated summary acceptable. What best explains this?

**Answer:** The test assumes **exactly one acceptable output**, but many different wordings are correct.

**Slides:**
- "Move the oracle": use exact tests for the **deterministic shell**, and **properties, agreement and metamorphic relations**
  for model output.
- **Four strategies:** test the deterministic shell, assert properties, measure agreement, and use metamorphic relations.

### Q2. A developer sets temperature to 0 so that the model always picks its most likely next token, yet repeated identical requests still return different answers. Which explanation fits?

**Answer:** **Servers batch requests differently under load**, which can change the arithmetic and the most likely token.

**Slides:** across 829 problems from 3 benchmarks, temperature 0 **reduced the variation but didn't remove it**.

### Q3. On 500 reviews, 25 of which are negative, Model A scores 0.95 accuracy and Model B scores 0.91 accuracy. Model A's recall on the negative class is 0.00 and Model B's is 0.80. Which explanation best accounts for Model A's higher accuracy?

**Answer:** Model A **labels every review not negative**, which is right 95 percent of the time because complaints are
rare (475/500 = 0.95).

### Q4. Prompt v2 was run five times on the same 20-review labeled set, with F1 scores from 0.70 to 0.86 and a mean of 0.78. Prompt v3 was run once on that set and scored 0.84. A teammate says v3 is better. Which judgment is best supported?

**Answer:** **Not yet supported.** Run v3 several times and adopt it only if its gain exceeds v2's run-to-run spread.

### Q5. A test is meant to check that the service falls back to keyword rules and flags the review for a person when the model returns prose instead of JSON. The test calls the real model with an ordinary review, and it passes on some pipeline runs and fails on others. What is the most likely cause?

**Answer:** The test relies on the real model to produce bad output. It should **pass in a fake model that returns prose**.

**Slides:** "Don't retry until green: write the tolerance into the test instead," for example "at least 4 of 5 runs
agree." Fallback logic belongs to the deterministic shell, so test it with a stub.

### Q6. A model has precision 0.60 and recall 0.90 on the negative class. Using F1 = 2PR / (P + R), what is its F1 score?

**Answer:** **0.72**, from 2 × 0.60 × 0.90 / 1.50 = 1.08 / 1.50.

### Q7. In metamorphic testing of an LLM feature, what is a metamorphic relation?

**Answer:** **A required relationship between the outputs for two related inputs.**
- For example, rewording a review without changing its meaning should keep the same label.
- Mutation testing changes the code to test the tests. Metamorphic testing changes the input to test the model
  (ISTQB CT-AI §6.1.5).

### Q8. Using the counts from a confusion matrix, which formula gives precision for the class the model is trying to detect?

**Answer:** **TP / (TP + FP)**

**Recall** = TP / (TP + FN). **Accuracy** = (TP + TN) / all.

### Q9. A team is writing a quality target for a feature that flags reviews mentioning shipping problems. Which target is best supported as a requirement?

**Answer:** On a 40-review labeled set **run 5 times**, shipping recall **at least 0.85 in every run** and precision **at
least 0.70**.

### Q10. A three-class sentiment model reports micro-averaged F1 of 0.88 and macro-averaged F1 of 0.64 on the same labeled set. Positive reviews make up most of the set. What does the gap most likely show?

**Answer:** The model does well on the common positive class but **poorly on at least one less common class**.

**Slides:** in a **macro** average every class counts equally, so a rare class isn't drowned out. In a **micro** average
every review counts equally, so the common class dominates.

### Q11. When an LLM is used as a judge to grade another model's summaries, why is it recommended that the judge be a different model from the one being tested?

**Answer:** A judge from the same model family **tends to favor that family's answers and share its blind spots**.

**Slides:**
- **Self-enhancement bias:** a judge prefers answers from its own model family, so judge with a different model.
- Strong LLM judges reach **over 80% agreement** with human preferences, about the same as humans agree with each other
  (Zheng et al., 2023).

### Q12. Evals are often described in three levels of increasing cost. Which level shows two versions of a feature to real users and compares the outcomes?

**Answer:** **A/B testing**

**Slides (Husain, 2024):**

| Level | What it is | When it runs | Cost |
|-------|------------|--------------|------|
| 1 · Assertions | Code checks: schema, allowed values, grounding, unsupported claims | Every change | Cheap |
| 2 · Human & model review | People or an LLM judge score what code can't check | Prompt or model change; weekly | Medium |
| 3 · A/B testing | Two versions shown to real users | Mature product, real traffic | Expensive |

**An eval = dataset + task + grader + threshold.**

### Q13. A change makes some summaries invent claims. A harness runs the golden set five times. Sentiment accuracy stays at 1.00 in every run, and the hallucination rate has a mean of 0.15 with a range of 0.00 to 0.50. A teammate who checked one run saw no problem. Which explanation best accounts for that?

**Answer:** **Accuracy doesn't measure invented claims**, and the run the teammate checked may have been one that scored 0.00.

**Slides:** the harness reports **mean, min and max per metric**. In the lecture's report, the hallucination rate was
0.00 (0.00–0.00) at baseline and **0.15 (0.00–0.50)** after the change, which is above tolerance.

### Q14. The rule of thumb for graders is to use code wherever a rule exists, a model judge for the rest, and people to check the judge. Why does code come first?

**Answer:** Code graders are **fast, cheap, and give the same verdict every time**, but only for what a rule can express.

### Q15. A team needs two checks on a summary feature: (1) the sentiment is one of positive, neutral, or negative, and (2) the summary does not exaggerate or paraphrase claims the review does not support. Which plan is best supported?

**Answer:** A **code check for (1)**, and a **model judge for (2)** whose verdicts are first **compared with human labels**.

**Slides:** a keyword list "only knows the features on the list, and misses paraphrases ('charge lasts' vs. 'battery')."

### Q16. Five runs of a known-good version show mean accuracy moving by about 0.04 from run to run. A team is choosing the tolerance for its drift check on mean accuracy. Which choice is best supported?

**Answer:** **0.05**, slightly larger than the normal spread, so real drops are caught without constant false alarms.

### Q17. A pipeline runs the evals on pull requests that touch prompts, eval files, or the AI service code, and again on a weekly schedule. A teammate proposes removing the weekly run to save cost, arguing that if no files changed the results cannot change. Which response is best supported?

**Answer:** **Keep the weekly run**, because the model behind a name and the real inputs can change with no commit.

**Slides:**
- **Trigger 2** is a weekly schedule, `cron: "0 6 * * 1"` (Mondays 06:00 UTC).
- "**Pin versions, log versions, keep a known-good report, and compare with a tolerance.**"

### Q18. Humans label 20 summaries and flag 4 as containing unsupported claims. An LLM judge flags 2 summaries, and both are among the 4 the humans flagged. The judge agrees with the humans on 18 of 20 summaries. Which conclusion best fits these results?

**Answer:** **The judge misses half of the real hallucinations.** Agreement is high only because most summaries are fine.
- Recall is 2/4 = 0.50, and precision is 2/2 = 1.0.

### Q19. A drift check uses tolerance = 0.05. It reports a problem if mean accuracy falls below the baseline minus the tolerance, or if the mean hallucination rate rises above the baseline plus the tolerance. Baseline: accuracy 0.90, hallucination rate 0.04. New run: accuracy 0.86, hallucination rate 0.10. What does the check report?

**Answer:** **Only that the hallucination rate rose beyond tolerance.**
- The accuracy floor is 0.85, and 0.86 is above it.
- The hallucination ceiling is 0.09, and 0.10 exceeds it.

**Slides:** `compare(report, baseline, tolerance=0.05)`. The simulated drift printed
`['hallucination rate rose beyond tolerance']`.

### Q20. A grounding check passes an answer only if it has at least one citation, every cited ID was retrieved, and each citation's quote appears in that review, ignoring case. The retriever returned R-201: "Charging case cracked after a week" and R-204: "Sound is clear but the bass is weak". Which answer passes?

**Answer:** Citations **R-201 with quote "Case Cracked"** and **R-204 with quote "bass is weak"**.

---

# Chapter 11: Software Security and AI-Specific Risks

### Q1. A signup form collects customers' phone numbers, but no feature uses them. The threat model flags that the numbers could leak. Which response is best supported?

**Answer:** **Stop collecting phone numbers**, which removes the risk entirely at the lowest cost.

**Slides (decide what you're going to do):**

| Fix it | Remove it | Pass it on | Accept it |
|--------|-----------|------------|-----------|
| Add a check, close the gap | **Don't collect the data, don't offer the feature. Often the cheapest answer, and the most overlooked.** | Let a provider or insurer carry it. **You can hand off the work, not the responsibility.** | Write it down, name who owns it, set a date to look again |

"All four are legitimate engineering decisions. **Only silence isn't.**"

### Q2. A program builds a lookup as `query = "find the review where id = " + user_input`, and the whole string is read as one instruction. A user types `R-310 or 1=1`. What does the lookup return?

**Answer:** **Every review**, because the added condition 1=1 is true for every review checked.

**Slides:** "You built a sentence out of two pieces: what you meant to say, and what the user typed." The fix is to send the
instruction and the data **separately** (a parameterized query).

### Q3. Why does a successful login not guarantee that a request for a particular record should be allowed?

**Answer:** A login answers **who the user is**, not **whether that user may access that specific record**.

**Slides:**
- "Being known is not the same as being permitted."
- Example: "Can one customer read another's order? Nobody checked."
- **The fix is proved by a test**, `a_customer_cannot_read_another_customers_order`.

### Q4. Which set lists the three questions to ask wherever something crosses into a system from outside the part you control?

**Answer:** **Who is this, what are they allowed to do, and what exactly are they sending.**
- These are authentication, authorization, and checking the thing.
- "Every security control you have ever heard of is one of these three, answered well or answered badly."

### Q5. An online store lets sellers enter a web address for a product image, and the store's server fetches the image. A seller enters an address that only works inside the company's internal network, and the server returns what it found there. Which mechanism does this example show?

**Answer:** **The user steers the system into using access that the user does not have.** This is server-side request
forgery (SSRF).

### Q6. A staff dashboard checks that the staff member may see a review, then sends back the full review record, including the customer's email address, which the dashboard never displays. Which of the six threat-modeling questions catches this?

**Answer:** **Could something private leak out?**

**Slides (six things to ask about every piece; industry shorthand STRIDE):**
1. Could someone **pretend to be someone else** here?
2. Could someone **change something** they shouldn't?
3. Could someone **do something and then deny it**?
4. Could something **private leak out**?
5. Could someone **break it, or make it too slow** to use?
6. Could someone **get more power** than they should have?

"Ask all six about every piece. The point is that it's mechanical: it finds what intuition skips."

### Q7. Which statement best defines a vulnerability in software?

**Answer:** **An assumption the software is built on that someone else gets to break.**

"Finding your own assumptions is the skill."

### Q8. After a threat model produces a list of risks, which four responses are all legitimate engineering decisions?

**Answer:** **Fix it, remove it, pass it on, or accept it.** See the table in Q1.

**Slides:**
- Prioritize where **likelihood and impact are both high**.
- **"The output of a threat model is decisions, not observations."**
- Threat models **go stale** whenever the design changes.

### Q9. A campus room-booking site publishes a public calendar showing which person booked which room and at what time. The feature works exactly as specified. Which analysis best identifies the risk?

**Answer:** It publishes **where named people will physically be**, which is private data leaking out.

### Q10. Why does a passing test suite fail to show that a system is free of security problems?

**Answer:** Tests check **only what developers thought to test**. Security problems live in what nobody imagined.

### Q11. An AI assistant reviews a feature's design and returns twelve security findings. A teammate proposes reporting all twelve as completed security work. Which response is best supported?

**Answer:** **Use the list for breadth, then rank it and close the top finding with evidence.**

**Slides:** "Anyone can list problems. **Ranking them is the job.**"

### Q12. Customer reviews often contain names and order numbers, and the full review text is sent to an outside model provider. Which response is best supported?

**Answer:** **Redact names and order numbers before sending**, so that data never leaves at all.

**Slides:** "Strip what you don't need: redact before sending." This addresses the **"What leaves"** risk, LLM02 Sensitive
Information Disclosure.

### Q13. A team lists four claims about its AI feature's security. Which claim does not depend on the model cooperating?

**Answer:** **"The feature cannot reach private data, so an injection gives a wrong answer."**

**Slides:**

| Honest claims (don't depend on the model) | Dishonest claims (depend on the model cooperating) |
|-------------------------------------------|----------------------------------------------------|
| "Cannot reach private data, so an injection is a wrong answer, not a leak." | "We prompt the model not to follow injected instructions." |
| "Always rendered as text, so unchecked output cannot execute." | "We filter malicious inputs." |
| "A person approves anything that costs money." | "We tested it and it was fine." |

### Q14. An agent's code accepts tool requests only through the allowlist `TOOL_FUNCS = {"search_reviews": search_reviews}`. After reading a planted review, the model requests a tool named `send_email` with a report attached. What happens?

**Answer:** **An error is returned and nothing is sent**, because the name is not in the allowlist.

**Slides:** the model asks and **your code decides**. Excessive Agency (LLM03, 2026 numbering): "the same successful injection is a
nuisance or a catastrophe depending on what the model is allowed to do."

### Q15. Why can't the fix of sending the instruction and the data separately be applied to a language model?

**Answer:** **Instructions and data arrive in one stream of words**, with nothing marking their source.

**Slides:** "The model has one wire... so the Lecture 1 fix is unavailable and everything else is layering." "Delimiters are
a hint to the model. Output checks are a decision by your code. Only one of those is a control."

### Q16. A team's mitigation record lists "None, all risks addressed" under what's left. Which judgment is best supported?

**Answer:** **It is incomplete.** No fix removes the risk, so the open gap must be named.

**Slides:** "Field six is not a confession." "The last one, what's left, is the one that marks professional work."

### Q17. A help-desk assistant reads incoming emails from customers, can look up any customer's account details, and can only display its answers on the support agent's own screen. Which legs of the three-part test does it have?

**Answer:** **Private data and untrusted content, but no way to send things out.**

**Slides (three-part test, also called the "lethal trifecta"; Willison, 2025; all three in one system is exploitable):**
1. Access to private data
2. Exposure to untrusted content
3. A way to send things out

"Keep the other two off and an injection stays a wrong answer instead of a breach."

### Q18. In an incident, a planted review steers an assistant's answer, and that answer is inserted unchecked into a staff page, where a script in it runs. Which analysis best describes the role of each risk?

**Answer:** **Injection put the attacker's words in; trusting the output gave them an effect.**

**Slides:** the control is to **encode for the destination**: "the answer is text, not markup" (LLM10 Improper Output
Handling).

### Q19. Which list gives the six fields of a complete mitigation record?

**Answer:** **Which risk, the scenario, the control, where it lives, the evidence, what's left.**

| # | Field | Brightline example |
|---|-------|--------------------|
| 1 | Which risk | Named, with its industry label |
| 2 | The scenario | Who does what, concretely |
| 3 | The control | Validated citations; answer rendered as text, never markup |
| 4 | Where it lives | `review_service.answer()` (citation check); dashboard template (escaping) |
| 5 | The evidence | A test that would have failed before |
| 6 | What's left | The free-text summary can still be influenced |

"'We're aware of prompt injection' is not a mitigation. Six filled-in fields is."

### Q20. Among the outside components of an AI review feature, who controls the reviews stored in the store's own database?

**Answer:** ⚠ **Corrected:** **The customers, because they are the ones who write the reviews.**

The saved quiz answer said "the developers." The lecture's table says otherwise:

| Component | Who controls it |
|-----------|-----------------|
| The model | The provider, and it can change under you |
| The client library | Whoever publishes it |
| A tool server you installed | Whoever wrote it; **it runs with your privileges** |
| **The reviews in your own store** | **Your customers** |

The database is yours, but its **content** is written by outsiders, so stored reviews are untrusted input. This is how a
planted review reaches the model.

---

# Chapter 13: Maintenance, Technical Debt, and Refactoring

### Q1. The function in the image is called from 14 places and cannot be tested reliably. Which single change creates a seam without changing behavior for any existing caller?

![question 1](../images%20for%20chapter%2013%20review/question1.png)

**Answer:** **Add an optional parameter `now=None` that falls back to `datetime.now()` when omitted.**

**Slides:**
- **A seam is a place where you can change behavior without editing that place** (Feathers).
- RoomBook's seam was `def check(..., now=None): if now is None: now = datetime.now()`, and **old callers are unaffected**.

### Q2. Select ALL correct statements about the static-analysis debt ratio.

**Answer:**
- ✅ It measures principal only.
- ✅ It cannot see interest because it ignores how often each file changes.
- ✅ The grade can change without any line of code changing.

**Slides:**
- debt ratio = Σ remediation estimates ÷ (minutes per line × LOC). SonarQube's default is **30 minutes per line**, and **its
  origin is undocumented**.
- **"The grade moved; the code did not."**
- **Use the figure for trends inside one codebase, not as a verdict.**
- **Goodhart's law:** once a number becomes a target, teams optimize the number.

### Q3. Which combination most directly let one server turn a small number of customer orders into millions of executions?

**Answer:** **Old, unused trading code left in place, a reused activation flag, and a deployment that missed one server.**

**Slides (Knight Capital, SEC order):**
- The **Power Peg** feature was unused for years but never removed.
- Its logic was moved and **never retested**.
- A new feature **reused its flag**, and the deployment **missed 1 of 8 servers**.
- **212 orders** became **over 4 million executions in about 45 minutes**, a loss of **over $460 million**.
- "Dead code and a reused flag are debt whose interest came due at once."

### Q4. Select ALL correct statements about the characterization tests written for the legacy booking rules.

**Answer:**
- ✅ They record what the code does, not what it should do.
- ✅ Surprising behavior is pinned and raised with the product owner rather than fixed in passing.
- ✅ The single line they did not cover was the default call to the system clock.

⚠ **Corrected:** the saved answer confirmed only the first two. The lecture confirms the third: "**15 tests**, all passing.
Coverage: lines **25/26**, branches 25/26. **The one missed line is the default clock call itself.**"

**Slides:**
- **Pinned quirks:** the 23:00 end, the 26-hour booking, and rule order.
- **Feathers' legacy code change algorithm:**
  1. identify change points;
  2. find test points;
  3. break dependencies (seams);
  4. write tests;
  5. make changes and refactor.

### Q5. In the same AI cleanup, the original treated every status except 'cancelled' as active. Which line lets a 'pending' reservation stop blocking the room?

![question 17](../images%20for%20chapter%2013%20review/question%2017.png)

**Answer:** **Line 9**: `live = [r for r in reservations if r["status"] == "confirmed"]`

⚠ This question appeared twice in the saved quiz. The first copy said it couldn't see the code. Line 9 is correct.

**Slides:**
- "'Not cancelled' became 'confirmed', assuming those are the only two statuses."
- The real database also holds **pending**. A data-derived test failed, returning 'OK' where 'ERR5' (a double booking) was
  expected.

### Q6. From the image, what percentage of submitted code changes involved the model (generated by it, with or without later human edits)?

![question 6](../images%20for%20chapter%2013%20review/question%206.png)

**Answer:** **74.45%**, because (214 + 229) / 595 = 443 / 595.

**Slides (Google's 32-to-64-bit ID migration):**
- The scale was **39 migrations, 3 developers, 12 months**, with **69.46% of edits** generated by the model.
- The **50% time saving is the developers' own estimate**, with no controlled comparison.
- An earlier manual migration of one identifier took about **two years**.
- **The validation ladder:**
  1. the model answered;
  2. not whitespace-only;
  3. parses and differs;
  4. a second model call judges necessity;
  5. builds;
  6. existing tests pass.
- Then **code owners approve**.

### Q7. The image shows a running system during a modernization. Which strategy and stage does it show?

![question 7](../images%20for%20chapter%2013%20review/question%207.png)

**Answer:** **Strangler fig, while the new system is growing.**

**Slides:**
- **Strangler fig** has three phases: **intercept** (all traffic goes to legacy), **grow** (booking checks go to the new
  service), and **retire** (legacy is removed).
- **Branch by abstraction** puts an interface in front of the old code *inside the codebase*.
- **Parallel change** is expand → migrate → contract.
- **A big-bang rewrite** discards the knowledge buried in old code and delivers nothing until the end.

### Q8. The table shows measurements before and after a refactoring. Which interpretation is best supported?

![question 8](../images%20for%20chapter%2013%20review/question%208.png)

**Answer:** **Essential complexity was moved into named functions.** The main function got simpler while behavior stayed the
same.

**Slides:**

| Measure | Legacy | Refactored |
|---------|--------|------------|
| CC of check() | 20 | 11 |
| Total complexity | 20 | 28 |
| Functions | 1 | 9 |
| Maintainability index | 47.9 | 59.5 |
| Source lines | 25 | 43 |
| Tests | 0 | 15 |

- "Six business rules are essential complexity; check() now reads like the policy."
- The legacy and final versions gave **identical results on all 6,048 generated cases**.

### Q9. From the deductions shown in the image, approximately what share of the total deduction comes from the complexity term?

![question 9](../images%20for%20chapter%2013%20review/question%209.png)

**Answer:** **5.2%**, from 4.6 / (52.1 + 32.3 + 4.6) = 4.6 / 89.0.

### Q10. Select ALL statements consistent with Lehman's laws of continuing change and increasing complexity.

**Answer:**
- ✅ A system used in the real world must keep being adapted, or it becomes progressively less satisfactory.
- ✅ As a system evolves, its complexity grows unless work is done to maintain or reduce it.
- ✅ Reducing complexity therefore has to be deliberate, budgeted work.

**Slides:** "**Decay is the default, not an accident.**"

### Q11. The chart compares two plans for features that take 3 days each in clean code and 7 days each with the cruft; cleaning up first costs 9 days. From which feature onward is the clean-up plan cheaper in total?

![question 11](../images%20for%20chapter%2013%20review/question%2011.png)

**Answer:** **From the 3rd feature.**
- Keeping the cruft costs 7, 14, **21**.
- Cleaning up first costs 12, 15, **18**.

**Slides:**
- **Principal** is the effort to remove the shortcut. **Interest** is the extra effort every later change pays.
- **Interest is paid only when the code is changed.**
- Fowler's example (4 / 6 / 5 days) pays off at the 3rd feature, 17 vs. 18.

### Q12. In Feathers' legacy code change algorithm, which step comes immediately before writing tests?

**Answer:** **Break dependencies**

The full order is: identify change points → find test points → **break dependencies** → write tests → make changes and
refactor.

### Q13. Using the definition of technical debt taught (shortcuts whose cost falls on internal qualities), select ALL items that ARE technical debt in RoomBook.

**Answer:**
- ✅ Booking limits written as unexplained numbers scattered through one function (code debt)
- ✅ No automated tests on the booking rules (test debt)
- ✅ A framework version pinned past its end of support (build/dependency debt)

**Slides:** debt **is not** a user-visible defect or a feature not yet built.

**Fowler's quadrant:**

| | Reckless | Prudent |
|--|----------|---------|
| **Deliberate** | "We don't have time for tests or design." | "Ship now, record the shortcut, repay next release." |
| **Inadvertent** | "What's a seam?" | "Now we know how we should have built it." |

### Q14. The plot shows six files of one service. Using the hotspot idea (interest is paid where complex code keeps changing), which file should be repaid first?

![question 14](../images%20for%20chapter%2013%20review/question%2014.png)

**Answer:** **File C**, with about 260 commits × 150 complexity, the highest product.

**Slides:**
- In **psf/requests** v2.32.3, the hotspot is **models.py**: **816 commits**, total complexity **214**, worst function
  21, hotspot score 1.00 vs. 0.30 for the next file.
- The top three files hold 59.2% of commits but also 50.5% of the code. **It's the product of churn and complexity that
  matters.**
- Churn: `git log --follow --format=%H -- FILE | wc -l`. Complexity: `radon cc -s -t FILE`.

### Q15. A legacy function scores cyclomatic complexity 20 (above the limit of 10) yet its maintainability index (47.9) is ranked A by radon. What best explains the disagreement?

**Answer:** **The index is dominated by size and volume terms.** Complexity carries only a small share of its deductions.

**Slides:**
- **MI = 100/171 × (171 − 5.2·ln V − 0.23·G − 16.2·ln L + comment term)**.
- Radon calls anything above **19** fine.
- Complexity is only 5.2% of the deductions. To fall from A to B on complexity alone would need a CC of about **235**.
- The CC limit of 10 comes from **NIST SP 500-235**.

### Q16. A 3,200-line component has 40 hours of remediation estimates. Using the grid in the image, what grade does it get with the default of 30 minutes per line, and what grade if the per-line cost is set to 10 minutes?

![question 16](../images%20for%20chapter%2013%20review/question%2016.png)

**Answer:** **A, then B**
- At 30 minutes per line: 40 / 1,600 h = **2.5%**, grade A.
- At 10 minutes per line: 40 / 533 h = **7.5%**, grade B.

### Q17. The image shows an AI cleanup of a function whose original computed duration with `(finish - begin).seconds / 3600`. Which line changes the result for bookings that span more than one day?

![question 17](../images%20for%20chapter%2013%20review/question%2017.png)

**Answer:** **Line 5**: `if finish - begin > timedelta(hours=cap):`

**Slides:**
- "`.seconds` ignores whole days: a 26-hour booking reads as 2 hours." Comparing full durations is a **hidden fix**, which
  is a **behavior change inside a refactoring**.
- **The three runs:**
  1. The original suite gave **14 pass, 1 fail**, and the hidden fix was caught.
  2. The edited suite gave **15 pass** with **100% coverage**.
  3. A data-derived test gave **1 fail**.
- **Lessons:**
  - Green + 100% coverage shows the tests ran, not that behavior was preserved.
  - **A test edited in the same change as the code is no longer evidence.**

### Q18. The image lists four RoomBook change requests. Which pairing is correct under the five-category classification of maintenance?

![question 18](../images%20for%20chapter%2013%20review/question%2018.png)

**Answer:** **Q is adaptive and R is perfective.**

**Slides (ISO/IEC/IEEE 14764 via SWEBOK v4):**

| Category | Why | Example |
|----------|-----|---------|
| Corrective | A fault found in use | P: fix a double booking |
| **Adaptive** | **Environment changed** | **Q: new sign-in provider** |
| **Perfective** | **Improve performance or maintainability** | **R: restructure search code** |
| Preventive | Fix a latent fault before it fails | A time-zone bug found in review |
| Additive | Add capability | S: waitlists |

### Q19. What is the mutation score for the results in the image?

![question 19](../images%20for%20chapter%2013%20review/question%2019.png)

**Answer:** **85.0%**, from 102 / (102 + 18) = 102 / 120.

**Slides:**
- RoomBook's suite killed **80 of 88** mutants (90.9%). After **7 boundary tests** and the data test it killed **88 of 88**.
- **Limit:** no mutant pointed to the missing 'pending' status. **Mutation testing finds weak assertions at existing
  boundaries, not input classes nobody thought of.**

### Q20. Counting decisions the way radon does (each if, loop, and boolean and/or adds one, plus one for the function), what is the cyclomatic complexity of the function in the image?

![question 20](../images%20for%20chapter%2013%20review/question%2020.png)

**Answer:** **7**
- Start at 1 for the function.
- Line 2: `if` and `or` (+2).
- Line 4: `for` (+1).
- Line 5: `if` and `and` (+2).
- Line 7: `or` (+1).

## Chapter 13: also know

**AI refactoring:**
- **Good at the how, weak at the where.**
  - ChatGPT matched or beat experts in **63.6% of 176** cases, but found only **28 of 180** opportunities unprompted.
  - Naming the type raised this from **15.6% to 86.7%** (Liu et al.).
  - **EM-Assist** recovered **53.4%** vs. **39.4%**.
- **Six failure modes:**
  - silent behavior change (13/176 ChatGPT, 9/137 Gemini);
  - **76.3% hallucinated** Extract Method suggestions;
  - edits beyond the request;
  - non-determinism;
  - changing the test to fit the code;
  - debt amplification (GitClear: moved code fell from **24.8% to 9.5%**).
- **Mitigation:** re-apply with a tested refactoring engine. This re-applied **94.3%** and avoided every buggy one.
- **Pattern:** the model proposes, tools verify, a human decides.

**Refactoring:**
- **The two hats:** never change behavior while refactoring, and commit separately.
- **Smells → refactorings:**
  - mysterious name → Rename;
  - magic literals → Replace Magic Literal;
  - duplicated code or a long function → Extract Function;
  - flag argument → Remove Flag Argument;
  - hand-written loop → Replace Loop with Pipeline.

**Safe-refactoring protocol (six steps):**
1. pin behavior;
2. test the tests (coverage + mutation);
3. small steps;
4. separate hats (reject AI changes that edit code and tests together);
5. review the diff;
6. gate in CI.

**Red flags in a refactoring diff:** a changed comparison, a narrowed condition, reordered guards, or an edited test
expectation.

**Program comprehension:** about **58%** of developer time (78 developers, 3,148 hours). Feathers: **legacy code is code
without tests**.

---

# Last-minute formula sheet

| Formula | Chapter |
|---------|---------|
| Billed minutes = sum of **every** job's minutes (parallel jobs still bill); overage = (used − 2,000) × $0.006 | 8 |
| Retry-until-green: P(all n tries fail) = p^n | 8 |
| E = (a + 4m + b)/6; σ = (b − a)/6; σ_total = √Σσ² | 12 |
| UFP = Σ count × weight; effort = UFP × median h/FP; PM = hours ÷ 152 | 12 |
| PM = A × KSLOC^E × ΠEM; E = 0.91 + 0.01 ΣSF; TDEV = 3.67 × PM^F; F = 0.28 + 0.2(E − 0.91) | 12 |
| Exposure = Σ p × impact | 12 |
| Price = cost ÷ (1 − margin); markup = margin ÷ (1 − margin) | 12 |
| Size-adapted analogy = mean(effort × new size ÷ analog size) | 12 |
| Unexplained variation = 1 − r² | 12 |
| Daily LLM cost = calls × (in tokens × in rate + out tokens × out rate) | 9 |
| Precision = TP/(TP+FP); Recall = TP/(TP+FN); F1 = 2PR/(P+R); Accuracy = (TP+TN)/all | 10 |
| Drift: flag if mean < baseline − tol, or bad-rate > baseline + tol | 10 |
| Debt ratio = remediation ÷ (min/line × LOC); A ≤ 5%, B 6–10%, C 11–20%, D 21–50%, E > 50% | 13 |
| MI deductions: 0.23·G, 5.2·ln V, 16.2·ln L | 13 |
| CC = 1 + each if / loop / and / or | 13 |
| Mutation score = killed ÷ (killed + survived) | 13 |
| Hotspot ≈ commits × complexity | 13 |
