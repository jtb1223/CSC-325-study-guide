## AI-Assisted Estimation and Professional Practice

Analogy search, human sanity checks, and the obligations that come with AI-assisted work

## Two questions

When an AI assistant helps you estimate, how do you know the number is any good? And when AI helps you build, what do you owe your client, your employer, and the public?

CSC 325 Software Engineering

Computer Systems Department

Farmingdale State College · State University of New York

Developed by Ilknur Aydin, Moaath Alrajab, Lorraine Greenwald | Computer Systems Department, Farmingdale State College

## What an effort estimate is: a probability, not a promise

Effort is person-hours of work. An honest estimate states a range and a confidence level.

Illustrative effort distribution (hours)

| 400 | 600 | 800 | 1,000 | 1,200 | 1,400 | 1,600 | 1,800 | 2,000 | 2,200 | 2,400 | 2,600 |
|-----|-----|-----|-------|-------|-------|-------|-------|-------|-------|-------|-------|
|-----|-----|-----|-------|-------|-------|-------|-------|-------|-------|-------|-------|

| Family | Source of the number |
|--------|----------------------|
|--------|----------------------|

| Term  | Meaning                                            |
|-------|----------------------------------------------------|
| P50   | Half of outcomes below it (here 1,000 h)           |
| P80   | Four in five below it (here 1,343 h)               |
| Range | The interval you would bet on, with its confidence |

## Right-skewed by nature

| Expert judgment   | Experienced people                  |
|-------------------|-------------------------------------|
| Analogy           | Similar completed projects          |
| Algorithmic model | An equation fitted to many projects |

Work can overrun far more than it can underrun.

## Typical weakness

Optimism; influence of others

Finding truly similar ones

Fitted to someone else’s data

## Estimation by analogy: find similar finished projects, then adapt

A transparent, data-driven method. Its logic is exactly what an AI retrieval tool automates.

| 1 Describe                                               | 2 Normalize                                          | 3 Retrieve                                              | 4 Adapt                                                | 5 Review                                                |
|----------------------------------------------------------|------------------------------------------------------|---------------------------------------------------------|--------------------------------------------------------|---------------------------------------------------------|
| Record features of the new project that are known early. | Rescale features to 0–1 so no single unit dominates. | Find the k completed projects at the smallest distance. | Adjust their actual effort, for example by size ratio. | Inspect each analog, then record what was used and why. |

## distance(p, q) = √ Σ (p\_f − q\_f)² estimate = mean of k analogs’ effort

Why practitioners like it Explainable: you can name the projects behind the number.

## Strengths

Uses real outcomes, not a theory of effort. Works with a small data set; no equation to fit.

## Weaknesses

Depends on which features you choose and how distance is defined. One unusual analog can dominate a small k.

## Worked example on real data: three nearest analogs

Public research data set of 77 completed business projects. Effort in person-hours.

|             | Team exp. | Manager exp. | Transactions | Entities | Distance | Actual effort | Size ratio | Size-adapted |
|-------------|-----------|--------------|--------------|----------|----------|---------------|------------|--------------|
| New project | 2         | 3            | 150          | 90       |          | ?             |            |              |
| Project 72  | 2         | 3            | 134          | 77       | 0.039    | 2,275         | 1.14       | 2,588        |
| Project 51  | 2         | 3            | 116          | 72       | 0.061    | 2,989         | 1.28       | 3,816        |
| Project 53  | 2         | 3            | 221          | 121      | 0.115    | 14,434        | 0.70       | 10,129       |

6,566 5,511

hours: mean of 3 analogs

6.3×

hours: size-adapted mean

spread between the analogs

Inspect before you average. Project 53 took 14,434 hours, over six times the closest analog, although its features look alike. One outlier moves the mean by thousands of hours.

Ask what made it expensive. If the reason does not apply, exclude it and say so.

## Does analogy beat a naive guess? Test it before you trust it

Leave-one-out test on all 77 projects: each one is predicted from the other 76.

| Median absolute error (hours, lower is better) |       |       | Method                       | MdAE (h) | Median error | Within 25% |
|------------------------------------------------|-------|-------|------------------------------|----------|--------------|------------|
| Median of all other projects                   | 1,645 |       | Median of all other projects | 1,645    | 47.6%        | 28.6%      |
|                                                |       |       | Analogy, k = 1               | 2,177    | 49.8%        | 26.0%      |
| Analogy, k = 1                                 | 2,177 |       | Analogy, k = 3               | 2,196    | 55.2%        | 26.0%      |
| Analogy, k = 3                                 |       | 2,196 | Analogy, k = 3, size-adapted | 1,745    | 41.1%        | 33.8%      |

| Analogy, k = 3, size-adapted |   |     |       |       | 1,745 |       |                                             |
|------------------------------|---|-----|-------|-------|-------|-------|---------------------------------------------|
|                              | 0 | 500 | 1,000 |       |       |       | No method is accurate here                  |
|                              |   |     |       | 1,500 | 2,000 | 2,500 | Typical errors are 40–55% of actual effort. |

Result: plain analogy is worse than “predict the median of all other projects”. Only the size-adapted version is competitive. Any estimation method, human or AI, must be compared with a naive baseline on your own data before it is trusted.

## The outside view: reference class forecasting

Planners overrate the details of their own plan. Distributions of similar finished work correct for it.

| Inside view                                                                                                                                                                                      |                                                   | Outside view                                                                                                                                                                       |                                                                        |
|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------|
| Build the estimate from this project’s own plan: tasks, people, steps. Prone to the planning fallacy: plans describe the best case, and the many small things that go wrong are not on the plan. |                                                   | Ignore the details at first. Ask: how did similar finished projects turn out, relative to their own estimates? Use that distribution of outcomes to adjust the inside-view number. |                                                                        |
| Choose a reference class of comparable 1 completed work.                                                                                                                                         | Get the distribution 2 actual ÷ estimated effort. | of outcomes, such as                                                                                                                                                               | Place the new project in that distribution, 3 and adjust deliberately. |

Where AI fits: retrieval tools can assemble a reference class from your records far faster than a person can. Choosing the class, and judging whether the new project truly belongs in it, remain human decisions with consequences someone must own.

## Where an AI assistant fits: a workflow with human gates

The assistant accelerates retrieval and drafting. Humans hold every decision that commits the firm.

## Human

Independent estimate first recorded before any AI output is seen

Verify and reconcile check each analog and figure; explain gaps Sign off and record who decided, with which sources

## AI assistant

Retrieve analogs from your own records (retrieval-augmented generation) Draft breakdown • tasks, three-point ranges, risk list

## Why estimate first

A number seen first becomes an anchor. Your own estimate is the control.

## Why retrieval, not recall

A model answering from memory can invent benchmarks. Retrieval ties each claim to a record you can open.

## Why record provenance

Later you must show which data, model, and prompt produced each number.

## Retrieval by similarity: similar words are not similar work

Executed demo: TF-IDF cosine similarity over ten past tickets (illustrative history).

## New ticket: “Export bookings to PDF for administrators”

| Rank | Retrieved past ticket                                                          | Similarity | Actual hours |
|------|--------------------------------------------------------------------------------|------------|--------------|
| 1    | T-101 Export bookings to CSV file for administrators                           | 0.59       | 6            |
| 2    | T-114 Export bookings to signed PDF with university letterhead and audit trail | 0.44       | 54           |
| 3    | T-120 Add room capacity filter to the search page                              | 0.00       | 5            |

## What went wrong

The top match shares the most words (“export”, “bookings”, “administrators”) but took 6 h. The truly similar ticket, a signed PDF, took 54 h: 9× more.

## What to do about it

Treat retrieval output as candidates, never as the estimate.

Semantic embeddings reduce this problem but do not remove it: the costly part, a signature, can hide in one word.

## What the evidence says about LLM-produced estimates

A recent study: four LLMs predicting story points (relative effort units) on 16 open-source projects.

| 0.60                    |         | Correlation with the team’s story points (Pearson r) |                                 |      |            |
|-------------------------|---------|------------------------------------------------------|---------------------------------|------|------------|
| 0.50                    |         | 0.44                                                 | 0.46                            |      |            |
| 0.40                    | 0.37    |                                                      | 0.40                            | 0.34 |            |
| 0.30                    |         |                                                      |                                 | 0.24 | 0.27       |
| 0.20                    |         |                                                      |                                 |      |            |
| 0.10                    |         |                                                      |                                 |      |            |
| 0.00                    |         |                                                      |                                 |      |            |
|                         | Kimi K2 |                                                      | DeepSeek-V3.2 Gemini Flash-Lite |      | GPT-5 nano |
| Zero-shot Five examples |         |                                                      |                                 |      |            |

Read it like a reviewer What was measured: agreement with the team’s own story points, not actual hours. Strength: r ≈ 0.4 leaves over 80% of the variation unexplained. 0.34 Data: the benchmark is public; a model may have seen it in training. Rigor: the authors note results lack statistical tests.

A second warning, from requirements research: an LLM chatbot conducting requirements interviews produced a project price when asked, although it had no reliable basis for any calculation. Fluent numbers are not evidence.

Conclusion: promising as a second opinion, not yet a substitute for calibrated data.

## Anchoring: why an AI number is dangerous before you estimate

A number seen first pulls later judgments toward it, even when people know it is irrelevant.

| Anchor                       | Adjustment                              | Biased estimate                                 |
|------------------------------|-----------------------------------------|-------------------------------------------------|
| an early number, from anyone | starts at the anchor and stops too soon | closer to the anchor than the evidence supports |

## Evidence from software estimation

## Controls that work

Randomized experiments with professional developers found that irrelevant or misleading information in a specification, such as a client’s stated expectation, shifted their effort estimates. An AI suggestion is exactly this kind of early number.

Write your own estimate before opening AI output. In groups, reveal estimates simultaneously, as in planning poker. Remove irrelevant numbers, such as the budget, from material given to estimators.

The trap: “I only used the AI number as a starting point” describes anchoring precisely. The order of operations is the control: human estimate first, AI second, reconciliation third, with every change explained.

## Failure modes of AI-assisted estimates, and the control for each

Each failure has been observed in practice. Each control is cheap compared with a lost bid or an overrun.

| Failure mode              | What it looks like                                          | Control                                              |
|---------------------------|-------------------------------------------------------------|------------------------------------------------------|
| Fabricated evidence       | A confident benchmark or citation that does not exist       | Open every cited source; reject unverifiable figures |
| False precision           | “2,437 hours” with no range or confidence                   | Require P50 and P80, and the assumptions behind them |
| Wrong reference class     | Analogs from a different domain, team size, or era          | Check features and definitions of every analog       |
| Unit and definition drift | Story points treated as hours; phases left out              | State the unit and scope beside every number         |
| Stale knowledge           | Rates, versions, or tools from the model’s training period  | Use retrieval from current, dated sources            |
| Confidential data leak    | Client requirements or rate cards pasted into a public tool | Approved tools only, under the data rules in Part B  |
| Automation bias           | Accepting output because the tool is usually right          | A named human signs, with recorded reasons           |

## A human sanity-check protocol for any AI-assisted estimate

Eight checks. Each produces a written answer that a reviewer can audit.

|   | Independence                                             |   | Provenance                                                      |
|---|----------------------------------------------------------|---|-----------------------------------------------------------------|
| 1 | Was a human estimate recorded before AI output was seen? | 2 | Can every analog and figure be traced to a record you can open? |

|   | Baseline                                                     |   | Definitions                                         |
|---|--------------------------------------------------------------|---|-----------------------------------------------------|
| 3 | Does the method beat a naive baseline on your own past data? | 4 | Same unit, same scope, same phases as your history? |

|   | Outliers                                                            |   | Range                                                |
|---|---------------------------------------------------------------------|---|------------------------------------------------------|
| 5 | Were extreme analogs inspected, and kept or excluded with a reason? | 6 | Is the result stated as P50 and P80, not one number? |

|   | Assumptions                                               |   | Accountability                                        |
|---|-----------------------------------------------------------|---|-------------------------------------------------------|
| 7 | Are assumptions and exclusions written beside the number? | 8 | Which named person signs it, and is AI use disclosed? |

A “no” is not a failure of the tool; it is information. Fix the gap or state it in the estimate. An unchecked AI number should never reach a client.

## AI tools also change the productivity input itself

Estimates convert size to effort with a productivity rate. Does AI assistance change that rate?

| Study                                                                                                                         | Design                                                                                  | Finding                                                                                                                             | Limits                                        |
|-------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| Peng et al. (GitHub Copilot)                                                                                                  | Controlled experiment; recruited developers; one HTTP server task in JavaScript         | Treatment group finished 55.8% faster                                                                                               | Single, well-defined, new-code task           |
| METR, first study                                                                                                             | Randomized trial; 16 experienced developers on their own large open-source repositories | Tasks took 19% longer with AI; developers estimated they were 20% faster                                                            | Small sample; tools of that period            |
| METR, follow-up data                                                                                                          | 57 developers, 800+ tasks                                                               | Point estimate 18% less time with AI (wide interval)                                                                                | Authors call it unreliable: selection effects |
| Implication for estimating                                                                                                    |                                                                                         | A lesson in reading sources                                                                                                         |                                               |
| Never apply a blanket “AI discount”. Measure your own delivery rate with the tools you actually use, and update your history. |                                                                                         | Several articles reported the follow-up as a slowdown. In the authors’ notation, −18% means 18% less time. Read the primary source. |                                               |

## Professional obligations: codes of ethics, not licenses

Software Engineering Code of Ethics and Professional Practice (ACM and IEEE Computer Society).

| 1 Public                                                                                                                                                                                                                                                                                                                         | 2 Client and employer                                   | 3 Product                                        | 4 Judgment                                                                                                                                                                                                            |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------|--------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Act consistently with the public interest                                                                                                                                                                                                                                                                                        | Act in their best interests, consistent with the public | Meet the highest professional standards possible | Maintain integrity and independence                                                                                                                                                                                   |
| 5 Management                                                                                                                                                                                                                                                                                                                     | 6 Profession                                            | 7 Colleagues                                     | 8 Self                                                                                                                                                                                                                |
| Promote an ethical approach to managing software work                                                                                                                                                                                                                                                                            | Advance the integrity and reputation of the profession  | Be fair to and supportive of colleagues          | Participate in lifelong learning                                                                                                                                                                                      |
| Clause 3.09, quoted in part: Ensure realistic quantitative estimates of cost, scheduling, personnel, quality and outcomes … and “provide an uncertainty assessment of these estimates.” Also relevant: 1.06 avoid deception in all statements; 2.05 keep confidential information confidential; 5.05 ensure realistic estimates. |                                                         |                                                  | What about licensure? In the U.S. the professional-engineer exam for software was discontinued after five offerings drew 81 candidates in total. Obligations come from codes, contracts, employers, and sector rules. |

## A dilemma: “Make the estimate fit the budget”

Your P80 price is \$427,000. The client’s budget is \$350,000. A sales lead asks you to change the estimate.

| A Quietly lower the numbers                                                                       | B Refuse to discuss it                                                                                 | C Change the scope, not the estimate                                                                     |
|---------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| Adjust productivity until the total fits; say nothing.                                            | Insist the estimate is final and walk away.                                                            | Offer options that fit \$350,000: fewer features, a phased contract, or a stated lower confidence (P50). |
| Violates 3.09 and 1.06: a deceptive estimate, and the overrun lands on the team and client later. | Honest but unhelpful: the code also asks you to serve the client’s legitimate interests (principle 2). | Consistent with the code: honest numbers, a real choice for the client, assumptions written down.        |

The principle: price is negotiable; the estimate is evidence. Negotiate scope, schedule, contract type, or confidence level, and record which one moved. Never change the evidence to match the desired answer.

## Software licenses: permissive, weak copyleft, strong copyleft

Every dependency, snippet, and AI suggestion arrives under some license. Know the obligations.

| License      | Family           | Main obligation when you distribute                                   | Note                                                          |
|--------------|------------------|-----------------------------------------------------------------------|---------------------------------------------------------------|
| MIT          | Permissive       | Keep the copyright and permission notice                              | Short and widely used                                         |
| BSD-3-Clause | Permissive       | Keep notices; do not use contributors’ names to endorse               |                                                               |
| Apache-2.0   | Permissive       | Keep notices; state significant changes                               | Express patent grant, ending for anyone who sues over patents |
| LGPL-3.0     | Weak copyleft    | Share changes to the library itself; users must be able to replace it | Linking from proprietary code is possible                     |
| GPL-3.0      | Strong copyleft  | Release the whole combined work’s source under the GPL                | Incompatible with closed distribution                         |
| AGPL-3.0     | Network copyleft | GPL duties also triggered by offering the software over a network     | - Matters for web services                                    |

For a hosted web application, GPL source duties are triggered by distributing copies; AGPL’s network clause applies even when users only interact over a network.

## License compliance in practice, including AI-generated code

Make licensing machine-readable, check it automatically, and keep a human accountable for origin.

# SPDX-License-Identifier: Apache-2.0 # SPDX-FileCopyrightText: Example Corp def can\_book(room, start, end, existing):

## SPDX identifiers

A standard, one-line license tag per file, readable by tools. SPDX is an ISO/IEC standard (5962).

| SBOM                                                           | Scan in the pipeline                                           | Check AI suggestions                                               | Human sign-off                                                |
|----------------------------------------------------------------|----------------------------------------------------------------|--------------------------------------------------------------------|---------------------------------------------------------------|
| A software bill of materials lists every component and license | License and dependency scanners fail the build on a disallowed | Assistants can reproduce public code. Enable filters or references | A person certifies the code’s origin; a tool cannot take that |
| (SPDX or CycloneDX formats).                                   | license.                                                       | that flag matches.                                                 | responsibility.                                               |

Why it matters: one copyleft snippet merged into a proprietary product can force either publication of source or an expensive removal. Catching it at review costs minutes; catching it after shipping costs far more.

## Intellectual property: who owns what, and what AI output changes

General information, not legal advice. Contracts and jurisdiction decide specific cases.

| Protection   | Covers                                         | Software example                     | AI output and copyright (U.S.)                                                                            |
|--------------|------------------------------------------------|--------------------------------------|-----------------------------------------------------------------------------------------------------------|
| Copyright    | Original expression, automatically on creation | Source code, documentation           | Copyright requires a human author. A federal appeals court upheld this for a work generated autonomously, |
| Patent       | A novel, non-obvious invention, if granted     | A new algorithmic technique          | and the Supreme Court declined review. Human selection, arrangement, and modification can still           |
| Trade secret | Valuable information kept confidential         | Rate cards, estimation data, prompts | be protected.                                                                                             |
| Contract     | Ownership and use terms agreed between parties | Who owns code written for a client   |                                                                                                           |

## Practical consequences What professionals do

Purely AI-generated code may have no owner to enforce rights.

Clients increasingly ask suppliers to warrant originality and to disclose AI use.

Agree ownership, warranties, and AI-use terms in the contract before work starts.

Keep records showing meaningful human authorship and review.

## Confidential data and AI tools: prompts leave your control

Estimation work is full of sensitive data: client requirements, rates, margins, and personal information.

| Data class   | Examples                                       | AI tool allowed                                               | Why the risk is real                                                                   |
|--------------|------------------------------------------------|---------------------------------------------------------------|----------------------------------------------------------------------------------------|
| Public       | Published documentation, open-source code      | Any approved tool                                             | Prompts may be stored, reviewed, or used for training under some terms.                |
| Internal     | Process guides, anonymized historical metrics  | Approved enterprise tools                                     | Sensitive information disclosure: a model or its logs may later reveal data to others. |
| Confidential | Client requirements, rate cards, margins, bids | Only tools contracted to exclude training and limit retention |                                                                                        |
| Restricted   | Personal data, credentials, security details   | None, unless specifically authorized                          |                                                                                        |

Obligations stack: a non-disclosure agreement with the client, the employer’s data policy, privacy law for personal data, and code clause 2.05 on confidentiality.

Practical rule: classify first, then choose the tool. If you would not email it to a stranger, do not paste it into an unapproved assistant.

## Responsible-AI governance: three frameworks professionals meet

A voluntary risk framework, a certifiable management standard, and a binding law.

| NIST AI Risk Management Framework |                                 | ISO/IEC 42001                                                                                                             | EU AI Act: risk tiers                                       |
|-----------------------------------|---------------------------------|---------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| Govern                            | policies, roles, accountability | An AI management system standard: organization-wide policy, roles, risk and impact assessment, and continual improvement. | Unacceptable risk prohibited                                |
| Map                               | context and intended use        | Certifiable by third-party auditors, like ISO quality and security standards.                                             | High risk strict conformity duties                          |
| Measure                           | test and track risks            |                                                                                                                           | Transparency tell people they deal with AI; mark AI content |
| Manage                            | prioritize and respond          |                                                                                                                           | Minimal risk no specific duties                             |

| Voluntary; Govern applies across the other three functions. | Obligations phase in on published timetables that have been amended. Check the current dates in the official texts before advising anyone. |
|-------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|
|-------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|

## Disclosure in practice: how engineering communities handle AI help

Policies differ sharply. The common thread: a human remains accountable and the use is visible.

Linux kernel: allow, disclose, human sign-off AI agents must not add the Signed-off-by tag; only a human can certify the Developer Certificate of Origin and take responsibility. Contributions should carry an Assisted-by tag naming the tools.

Executed demo: a disclosed commit, read back by git Reject bookings longer than two hours Draft generated with an AI coding assistant; logic, tests, and edge cases reviewed and rewritten by the author.

Assisted-by: LLM pytest Signed-off-by: Priya Shah <priya@example.edu>

## QEMU: decline AI-generated content

Declines contributions believed to include or derive from AI-generated content; other uses, such as researching APIs, are allowed.

\$ git log -1 \ --format='%(trailers:key=Assisted-by,valueonly)' LLM pytest

Policies evolve: the kernel’s own tag format has already changed once. Read the project’s current contribution guide before submitting, and follow the strictest rule that applies to you.

## Thank you

• Estimate first, then consult AI; your number is the control against anchoring.  
• Retrieval gives candidates, not estimates; inspect every analog.  
• Test any method against a naive baseline on your own data.  
• State uncertainty: the code requires an uncertainty assessment.  
• Know the license of everything you ship, including AI suggestions.  
• Protect confidential data, and disclose AI assistance; a human signs.

Create with AI

## Sources

Shepperd, M., & Schofield, C. Estimating software project effort using analogies. IEEE TSE 23(11), 1997. Desharnais data set, PROMISE Software Engineering Repository. Flyvbjerg, B. From Nobel Prize to project management: getting risks right. PMJ 37(3), 2006. Jørgensen, M., & Grimstad, S. The impact of irrelevant and misleading information on effort estimates. IEEE TSE 37(5), 2011. Shetty, P. P., et al. Story point estimation using LLMs. arXiv:2603.06276, 2026. Korn, Gorsch, & Vogelsang. LLMREI. IEEE RE, 2025. Peng, S., et al. arXiv:2302.06590, 2023. METR: early-2025 study; uplift update, 2026. ACM/IEEE-CS Software Engineering Code of Ethics, v5.2. NCEES notice, 2018. SPDX license texts (Apache-2.0, AGPL-3.0). ISO/IEC 5962:2021. Thaler v. Perlmutter (D.C. Cir. 2025; cert. denied 2026). U.S. Copyright Office, Copyrightability report, 2025. NIST AI RMF 1.0, 2023. ISO/IEC 42001:2023. Regulation (EU) 2024/1689, as amended. Linux kernel coding-assistants.rst; QEMU code-provenance.rst.