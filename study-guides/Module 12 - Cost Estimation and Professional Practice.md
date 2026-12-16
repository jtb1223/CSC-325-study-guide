# Module 12 Study Guide: Cost Estimation and Professional Practice

**Lecture 1:** Software Cost Estimation and Contract Bidding: sizing, algorithmic models, uncertainty, and the
economics of a defensible bid
**Lecture 2:** AI-Assisted Estimation and Professional Practice: analogy search, human sanity checks, and the
obligations that come with AI-assisted work

**Course:** CSC 325 Software Engineering, Computer Systems Department, Farmingdale State College (SUNY).
Developed by Ilknur Aydin, Moaath Alrajab, and Lorraine Greenwald.

**Running example:** **RoomBook**, a campus study-room booking service (Python and Django back end, web front end).
**All numbers computed by script.**

---

## Contents

- [Lecture 1: Software Cost Estimation and Contract Bidding](#lecture-1-software-cost-estimation-and-contract-bidding)
  - [Part 1: Vocabulary and methods](#part-1-vocabulary-and-methods)
  - [Part 2: Size to effort (LOC, function points, COCOMO II)](#part-2-size-to-effort)
  - [Part 3: Uncertainty](#part-3-uncertainty)
  - [Part 4: Price and bid](#part-4-price-and-bid)
  - [Lecture 1 takeaways and sources](#lecture-1-takeaways-and-sources)
- [Lecture 2: AI-Assisted Estimation and Professional Practice](#lecture-2-ai-assisted-estimation-and-professional-practice)
  - [Part A: AI-assisted estimation](#part-a-ai-assisted-estimation)
  - [Part B: Professional practice](#part-b-professional-practice)
  - [Lecture 2 takeaways and sources](#lecture-2-takeaways-and-sources)
- [Formulas](#formulas)
- [Glossary](#glossary)
- [Numbers to memorize](#numbers-to-memorize)
- [Self-check questions](#self-check-questions)

---

# Lecture 1: Software Cost Estimation and Contract Bidding

**The question behind every bid:** *How much will it cost to build, how sure are we, and what should we charge?* We
size one system three ways, check the answers against each other, put honest uncertainty around them, and turn the
result into a price.

## L1 goals

Four parts. Each ends with **a number you can defend and a reason you can explain**.

| Part | Topic |
|------|-------|
| 1 · Vocabulary | Six quantities that must not be mixed up, the families of methods, and why your own history matters most |
| 2 · Size to effort | Lines of code, IFPUG function points, and COCOMO II, calibrated to local data |
| 3 · Uncertainty | Triangulation, the cone of uncertainty, three-point estimates, Monte Carlo, and risk reserves |
| 4 · Price and bid | From salary to bill rate, contract types, and the dynamics of competitive bidding |

By the end you should be able to:
- Distinguish an **estimate, a target, and a commitment**; and **effort, duration, cost, and price**.
- Size a system in **logical lines of code** and **IFPUG function points**, and convert size to effort with **historical data**.
- Apply **COCOMO II** and **calibrate** it to your organization's completed projects.
- Express an estimate as a **distribution (P50, P80)** using **three-point estimates** and **Monte Carlo simulation**.
- Build a **bid price** from rates, risk reserves, and margin, under a **contract type** that puts each risk where it can be managed.

**Learning outcome:** Produce a **defensible cost estimate** for a small software system, and show the **evidence and
assumptions behind every number** in it.

---

## Part 1: Vocabulary and methods

### Six quantities that must never be mixed up

*Most estimation disputes are really vocabulary disputes.*

**Estimate vs. target vs. commitment:**

| Term | Meaning |
|------|---------|
| **Estimate** | An **analytical prediction** of how much work a result will take, **with its uncertainty** |
| **Target** | A **desired business outcome**, such as "live before registration opens" |
| **Commitment** | A **promise** to deliver a defined result, by a date, for a price |

**Confusing a target with an estimate is the most common estimation failure.**

**Effort, duration, cost, price:**

| Quantity | Meaning | Typical unit |
|----------|---------|--------------|
| **Effort** | Human labor consumed | person-hours, person-months |
| **Duration** | Calendar time from start to finish | calendar days, months |
| **Cost** | What the work costs **the supplier** | dollars |
| **Price** | What **the buyer** pays: **cost plus reserves plus margin** | dollars |

- **COCOMO II counts 152 person-hours in one person-month.**
- **Effort is not duration.** Effort divided by people does not give duration, because people must communicate.
  Among n people there are **n(n−1)/2 communication paths**: **4 people have 6, 8 people have 28**.
- This is the root of **Brooks's law: adding people to a late software project makes it later.** New staff must be
  trained by the people who are already behind.
- **Productivity is always output divided by effort, never by duration.**

### Families of estimation methods, and two that are not estimates

A classic taxonomy of **seven approaches. Five are engineering methods; two are pricing decisions.**

| Method | How it works |
|--------|--------------|
| **Expert judgment** | Experienced people estimate, **ideally independently, then reconcile**. |
| **Analogy** | Find completed projects like this one and **adjust their actual effort**. |
| **Algorithmic model** | An **equation fitted to many projects**, such as COCOMO II. |
| **Bottom-up** | Break the work into small pieces, estimate each, then add them. |
| **Top-down** | Estimate the whole from its overall properties, then allocate. |
| ✗ **Parkinson** (not an estimate) | Effort equals **the resources available**. |
| ✗ **Price-to-win** (not an estimate) | Cost equals **the buyer's budget**. |

- **Every engineering method needs data from completed work.** Experts recall it, analogies retrieve it, models are
  fitted to it, and bottom-up estimates need it to set the rate for each piece.
- **The one data set that describes your people, tools, and definitions is your own project history.** Industry
  benchmarks describe somebody else.

### Your most valuable estimating asset: your own history

Records of five completed web projects (illustrative). **Every rate used later is derived from this table.**

| Completed project | Function points | Logical SLOC | Effort (hours) | Hours per FP | SLOC per person-month |
|-------------------|-----------------|--------------|----------------|--------------|-----------------------|
| Library hold service | 180 | 9,000 | 2,150 | 11.9 | 636 |
| Clinic appointment portal | 260 | 14,800 | 3,900 | 15.0 | 577 |
| Parking permit system | 140 | 6,600 | 1,650 | 11.8 | 608 |
| Event ticketing app | 320 | 17,900 | 4,700 | 14.7 | 579 |
| Course feedback platform | 210 | 10,900 | 2,650 | 12.6 | 625 |

**Derived rates:**
- **12.6 hours per function point**: median **project delivery rate (PDR)**.
- **608 SLOC per person-month**: median **productivity**.
- **1.30**: local **COCOMO constant A**, fitted to these five.

(Check: Library hold service 2,150 h ÷ 152 = 14.1 PM; 9,000 ÷ 14.1 ≈ 636 SLOC/PM.)

**Data hygiene decides whether history helps or misleads:** count size **the same way every time**, record **all effort
(including testing and rework)**, and record **which phases** the effort covers.

---

## Part 2: Size to effort

### Lines of code: decide what you count before you count

**The same 19-line file yields three different sizes under three common definitions.**

```python
 1  # booking/rules.py (excerpt)
 2  from datetime import timedelta
 3
 4  MAX_LENGTH = timedelta(hours=2)
 5
 6
 7  def overlaps(a_start, a_end, b_start, b_end):
 8      """True if two bookings share any minute."""
 9      return a_start < b_end and b_start < a_end
10
11
12  def can_book(room, start, end, existing):
13      # reject zero-length or reversed bookings
14      if end <= start:
15          return False
16      if end - start > MAX_LENGTH:
17          return False
18      return not any(overlaps(start, end, b.start, b.end)
19                     for b in existing if b.room == room)
```

| Definition | Count |
|------------|-------|
| **Logical statements** | **10** |
| **Non-blank, non-comment** lines | **12** |
| **Physical lines** | **19** |

**The convention used by COCOMO II:** count **logical source statements**; exclude comments, blank lines, and
off-the-shelf libraries. **Lines 18–19 are one statement.**

| Strengths of LOC | Weaknesses of LOC |
|------------------|-------------------|
| Objective and automatable once code exists | **Unknown until the code exists** |
| Natural input to many cost models | **Language-dependent; rewards verbose code** |

### Sizing a system that doesn't exist yet: three-point estimates

Each component gets an **optimistic (a)**, **most-likely (m)**, and **pessimistic (b)** size in logical SLOC.

| Component | a | m | b | Expected E | σ |
|-----------|---|---|---|------------|---|
| Booking core | 1,400 | 1,900 | 2,900 | 1,983 | 250 |
| Rooms & buildings admin | 600 | 800 | 1,200 | 833 | 100 |
| Search & availability | 500 | 700 | 1,200 | 750 | 117 |
| Notifications | 300 | 450 | 800 | 483 | 83 |
| Reports & export | 400 | 600 | 1,000 | 633 | 100 |
| Integrations (SSO, calendars) | 700 | 1,000 | 2,000 | 1,117 | 217 |
| Web front end | 1,600 | 2,300 | 3,400 | 2,367 | 300 |
| **Total** | | **7,750** | | **8,167** | **490** |

**Formulas (PERT):**
- **E = (a + 4m + b) / 6**
- **σ = (b − a) / 6**
- **σ_total = √(Σ σ²)** (assumes **independent** components)

(Check, Booking core: (1,400 + 4×1,900 + 2,900)/6 = 11,900/6 = 1,983; σ = 1,500/6 = 250.)

- **Adding most-likely values is biased:** Σm = 7,750 but ΣE = 8,167: **5.1% low**, because **pessimistic tails are
  longer than optimistic ones**.
- **Effort from size:** 8,167 SLOC ÷ 608 SLOC per person-month (history) = **13.4 person-months**.
- The three values come from **the people who will build each component**, estimated **independently before discussion**.

### Function points: measuring what the user gets

Counted **from requirements, before design, independent of programming language.** Standardized as **ISO/IEC 20926**.

| Function type | What it is | Low | Avg | High |
|---------------|------------|-----|-----|------|
| **ILF**: Internal logical file | A group of data **the application maintains** | 7 | 10 | 15 |
| **EIF**: External interface file | Data the application reads but **another system maintains** | 5 | 7 | 10 |
| **EI**: External input | A process that brings data in and **updates an ILF** | 3 | 4 | 6 |
| **EO**: External output | Output with **calculated or derived data**, such as a report | 4 | 5 | 7 |
| **EQ**: External inquiry | Retrieval and display **with no calculation** | 3 | 4 | 6 |

**Unadjusted FP: UFP = Σ count × weight** (data functions ILF/EIF + transaction functions EI/EO/EQ).

| Strengths | Weaknesses |
|-----------|------------|
| Available from requirements, **before any code** | **Counting needs training; two counters can differ** |
| **Language-independent**, so projects in different stacks compare | Measures **functional size only**, not performance or security effort |

### Classifying complexity: DETs, FTRs, and RETs

**Complexity is not a judgment call. Three published matrices decide it.**

| Term | Meaning |
|------|---------|
| **DET**: data element type | A unique, user-recognizable **field** |
| **FTR**: file type referenced | An ILF or EIF a transaction **reads or updates** |
| **RET**: record element type | A user-recognizable **subgroup inside a file** |

**ILF / EIF (RETs × DETs):**

| RETs \ DETs | 1–19 | 20–50 | 51+ |
|-------------|------|-------|-----|
| 1 | Low | Low | Avg |
| 2–5 | Low | Avg | High |
| 6+ | Avg | High | High |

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

- **The value adjustment factor (VAF) is optional.** The older IFPUG procedure multiplies UFP by **0.65–1.35** using
  **14 general system characteristics**. It is **not part of the ISO standard**, and **COCOMO II deliberately uses
  unadjusted FP** because a **5% cap per characteristic** understates effects such as reuse.
- **Related methods:** IFPUG's **SNAP** sizes **non-functional** work separately; **COSMIC (ISO/IEC 19761)** counts
  **data movements** and has **no adjustment factor**.

### Worked count: RoomBook in function points

**Twenty-nine functions** identified from the requirements. Six shown in full; all are in the worksheet.

| Function | Type | DET | FTR / RET | Class | FP |
|----------|------|-----|-----------|-------|----|
| Booking | ILF | 18 | 2 | L | 7 |
| Facilities calendar | EIF | 26 | 2 | A | 7 |
| Create booking | EI | 9 | 3 | H | 6 |
| Cancel booking | EI | 4 | 2 | L | 3 |
| Search available rooms | EQ | 12 | 3 | A | 4 |
| Weekly utilization report | EO | 15 | 3 | A | 5 |

**Full worksheet summary (all 29 functions):**

| Type | Low | Avg | High | FP |
|------|-----|-----|------|----|
| ILF | 5 | 1 | 0 | 45 |
| EIF | 1 | 2 | 0 | 19 |
| EI | 5 | 2 | 3 | 41 |
| EO | 0 | 6 | 0 | 30 |
| EQ | 1 | 3 | 0 | 15 |
| **UFP** | | | | **150** |

(Check: ILF 5×7 + 1×10 = 45; EIF 5 + 2×7 = 19; EI 5×3 + 2×4 + 3×6 = 41; EO 6×5 = 30; EQ 3 + 3×4 = 15.)

**Effort:** 150 UFP × 12.6 hours per FP (history) = **1,893 hours** ÷ 152 hours per person-month = **12.5 person-months**.

**Read the worksheet critically:** *Create booking* is **High** because it touches **three files** (Booking, Room, User
profile). Merge two of them in the requirements and the count changes. **Size depends on how the data model is described.**

### COCOMO II: a model with economies and diseconomies of scale

**Post-Architecture model** with its published default calibration (**161 completed projects**).

**Equations:**
- **PM = A × Size^E × ΠEM** (effort in person-months; Size in KSLOC; EM = effort multipliers)
- **E = B + 0.01 × ΣSF** (SF = scale factors)
- **TDEV = C × PM^F** (schedule in months)
- **F = D + 0.2 × (E − B)**
- Defaults: **A = 2.94, B = 0.91, C = 3.67, D = 0.28**

**Scale factors:**

| Scale factor | VL | L | N | H | VH | XH |
|--------------|----|---|---|---|----|----|
| Precedentedness | 6.20 | 4.96 | 3.72 | 2.48 | 1.24 | 0.00 |
| Development flexibility | 5.07 | 4.05 | 3.04 | 2.03 | 1.01 | 0.00 |
| Architecture / risk resolution | 7.07 | 5.65 | 4.24 | 2.83 | 1.41 | 0.00 |
| Team cohesion | 5.48 | 4.38 | 3.29 | 2.19 | 1.10 | 0.00 |
| Process maturity | 7.80 | 6.24 | 4.68 | 3.12 | 1.56 | 0.00 |

**What the exponent E means:**
- E ranges from **0.91** (all scale factors Extra High) to **1.226** (all Very Low).
- **E > 1: doubling size more than doubles effort** (communication and integration overhead grow).
- **All-nominal ratings give ΣSF = 18.97, E = 1.0997.** (3.72 + 3.04 + 4.24 + 3.29 + 4.68 = 18.97; 0.91 + 0.1897 = 1.0997.)

**Checked by execution:** the script reproduces the manual's own example: **100 KSLOC at E = 1.15 gives 586.61 PM and
29.7 months.**

Size is in **thousands of logical SLOC**; function points are converted with a **language ratio**, ideally your own.

### Effort multipliers: what moves the number most

**17 cost drivers**, each rated Very Low to Extra High. Highest ÷ lowest multiplier:

| Cost driver (top 10) | Highest ÷ lowest |
|----------------------|------------------|
| Product complexity | **2.38×** |
| Analyst capability | **2.00×** |
| Programmer capability | **1.76×** |
| Execution-time limit | 1.63× |
| Personnel continuity | 1.59× |
| Required reliability | 1.54× |
| Multisite development | 1.52× |
| Documentation needs | 1.52× |
| Application experience | 1.51× |
| Use of software tools | 1.50× |

*(Some driver names were clipped in the source PDF; full names follow the standard COCOMO II driver list.)*

- **Largest single driver: product complexity**, from **0.73 to 1.74**, a **2.38× swing**.
- **Largest group: people.** **Six personnel drivers together span 16.9×** between best and worst ratings.
- **Schedule compression costs effort:** demanding **75% of the nominal schedule multiplies effort by 1.43**.

### COCOMO II on RoomBook: the default model, then the calibrated one

**Same size, same nominal ratings. The only change is the constant A.**

| Step | Item | Value |
|------|------|-------|
| 1 | Size | **8.17 KSLOC** (three-point expected size) |
| 2 | Exponent | All scale factors Nominal: ΣSF = 18.97, **E = 1.0997** |
| 3 | Multipliers | All 17 rated Nominal, so **ΠEM = 1.00** (stated assumption) |
| 4 | Default A = 2.94 | PM = 2.94 × 8.17^1.0997 = **29.6 PM** |
| 5 | Calibrate A | Fit A to the five completed projects: **A = 1.30** |
| 6 | Local estimate | PM = 1.30 × 8.17^1.0997 = **13.1 PM** |

**Schedule and staffing (calibrated):** F = 0.28 + 0.2 × (1.0997 − 0.91) = **0.3179**;
**TDEV = 3.67 × 13.1^0.3179 = 8.3 months**; **average staff = PM ÷ TDEV ≈ 1.6 people**.
(C should be calibrated too; here it keeps its default.)

- **Why the default is 2.26× higher:** the calibration database describes **other organizations, eras, and tools**. The
  model's own manual recommends **calibrating at least A and C** to the local environment.
- **Calibration fits A in log space:** **A = exp( mean( ln(actual PM ÷ Size^E) ) )** over completed projects.

---

## Part 3: Uncertainty

### Triangulate: three independent methods, one defensible number

*If calibrated methods agree, combine them. If they disagree, find out why before you average.*

| Method (RoomBook effort estimates) | Person-months |
|------------------------------------|---------------|
| COCOMO II, default calibration | 29.6 |
| LOC ÷ history productivity | 13.4 |
| FP × history PDR | 12.5 |
| COCOMO II, fully calibrated | 13.1 |

*(Method names were clipped in the source PDF and are reconstructed from the earlier slides.)*

- **Calibrated methods agree:** largest ÷ smallest = **1.08**. **Working estimate: their mean, 13.0 PM.**
- **The outlier is explained:** the default model disagrees **because of its data, not because the system differs**.
  **Diagnose, then decide.**
- **Independence is the point.** The LOC path used **component experts**, the FP path used **requirements**, and
  COCOMO used a **fitted equation**. **Agreement between methods that share an error proves nothing.**
- Many firms set a **written spread threshold (for example 25%)** that forces a review.

### The cone of uncertainty: how wide an estimate can honestly be

Best-case ranges at each milestone, as multiples of the eventual actual:

| Milestone | Range | High ÷ Low |
|-----------|-------|------------|
| Initial concept | 0.25× – 4× | **16×** |
| Approved definition | 0.5× – 2× | **4×** |
| Requirements complete | 0.67× – 1.5× | **2.25×** |
| UI design complete | 0.8× – 1.25× | **1.6×** |
| Detailed design complete | 0.9× – 1.1× | **1.2×** |

- **Commit only after narrowing.** A fixed-price promise at initial concept **embeds a 16× range**.
- **Two cautions:**
  1. **The cone is a best case**: its own authors stress that results can easily be worse.
  2. It **narrows only when the team makes decisions and resolves unknowns**, **never merely because time passes**.

### Monte Carlo simulation: from three-point inputs to a probability

**100,000 simulated projects.** Size per component, productivity, and **four risk events** all vary.

| Percentile | Meaning | Total effort |
|------------|---------|--------------|
| **P50** | Half of outcomes below | **2,173 h** |
| **P80** | Four in five below | **2,356 h** |
| **P90** | Nine in ten below | **2,459 h** |

- **The single-point estimate (2,042 h) is met in only 25% of trials** once risk events are included.
- **Correlation widens the spread.** If component sizes move together, **P80 − P50 grows from 182 h to 335 h**.

### Risk exposure, contingency, and management reserve

*Name the risks you can see; hold money for the ones you can't.*

| Identified risk | Probability | Impact (hours) | Exposure (hours) |
|-----------------|-------------|----------------|------------------|
| Calendar-feed API changes during build | 0.30 | 160 | 48 |
| SSO integration fails security review | 0.25 | 120 | 30 |
| A key developer leaves mid-project | 0.15 | 300 | 45 |
| Accessibility audit finds major issues | 0.20 | 100 | 20 |
| **Expected exposure Σ p × impact** | | | **143** |

| Reserve | Covers | Where it's held | RoomBook |
|---------|--------|-----------------|----------|
| **Contingency reserve** | **Identified risks ("known unknowns")** | **Part of the project budget; controlled by the project manager** | **P80 − P50 cost = $24,900.** (The register alone gives 143 h × $136 ≈ $19,400.) |
| **Management reserve** | **Unidentified risks ("unknown unknowns")** | **Held outside the project budget; released by management** | **P90 − P80 cost = $14,000** |

**Merging the two reserves makes overruns impossible to audit.**

---

## Part 4: Price and bid

### From salary to bill rate: the fully burdened cost of an hour

*Salary is the smallest number in this table. Bidding from salary books a loss on day one.*

| Step | Item | Rule used | Amount |
|------|------|-----------|--------|
| 1 | Annual salary | given | **$110,000** |
| 2 | Benefits | 30% of total compensation ⇒ 30/70 of salary | **$47,143** |
| 3 | Total compensation | 1 + 2 | **$157,143** |
| 4 | Overhead allocation | 35% of compensation (facilities, IT, admin) | **$55,000** |
| 5 | Annual cost to the firm | 3 + 4 | **$212,143** |
| 6 | Billable hours | 2,080 × 75% utilization | **1,560** |
| 7 | **Cost rate** | 5 ÷ 6 | **$136/hour** |
| 8 | **Bill rate** | cost ÷ (1 − 25% margin) | **$181/hour** |

- **1.93×** = annual cost ÷ salary ($212,143 ÷ $110,000).
- **+15.4%**: the increase in cost rate if utilization is **65%, not 75%**.
- **Data note:** across U.S. private industry, **wages are about 70%** of employer compensation cost and **benefits about
  30%** (Bureau of Labor Statistics, Employer Costs for Employee Compensation). **30% of compensation is about 43% of salary.**
- **Margin is not markup.** A **25% margin on price is a 33.3% markup on cost.** Confusing the two **silently cuts profit
  by a quarter**.

### Assembling the bid: cost, reserves, and margin

Fixed-price bid for RoomBook at **$136/hour** cost rate and **25%** target margin.

| Component | How it is derived | Amount |
|-----------|-------------------|--------|
| **P50 cost** | 2,173 h × $136 | **$295,500** |
| + Contingency reserve | P80 − P50 cost (identified risks) | **$24,900** |
| = **P80 cost** | Cost the firm will cover **4 times in 5** | **$320,400** |
| + Margin | So margin is 25% of price | **$106,800** |
| = **Bid price** | **P80 cost ÷ (1 − margin)** | **$427,000** |
| Management reserve | P90 − P80; **held by management, outside the price** | **$14,000** |

- **Pricing from the single-point estimate gives $370,000**: **$57,000 lower**, built on a cost that is met in only
  **25%** of simulated outcomes.
- **A defensible bid states its confidence level** (here **P80**), **its assumptions** (nominal ratings, the four named
  risks), and **what is excluded**.

### Contract types decide who pays when the estimate is wrong

**Principle: place each risk with the party best able to control it.**

| Contract type | How the price works | Cost risk sits with | Fits when |
|---------------|---------------------|---------------------|-----------|
| **Firm fixed price** | One price agreed at signing | **Supplier** | Requirements are stable and well understood |
| **Fixed price incentive** | Target cost and profit; overruns and underruns shared by formula up to a ceiling | **Shared** | Scope is clear but cost is uncertain |
| **Time and materials** | Hourly rates for hours worked, usually with a ceiling price | **Buyer** (up to the ceiling) | Scope can't be estimated with confidence |
| **Cost plus fee** | Allowable cost reimbursed, plus a fixed or incentive fee | **Buyer** | Research or high uncertainty, with strong buyer oversight |
| **Phased fixed price** | Discovery on T&M; each later increment priced when it is defined | **Moves to supplier as the cone narrows** | Iterative delivery of an evolving product |

- **Match the contract to the cone.** Fixed price before requirements are complete asks the supplier to absorb a
  **2× to 16×** uncertainty.
- U.S. federal procurement codifies these types and how to choose among them (**FAR Part 16**).

### Why winning bids are usually too low: the winner's curse

**Simulation:** n firms estimate the same true cost of **100** with **honest, unbiased error**. The **lowest bid wins**.

| Number of bidders | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|-------------------|---|---|---|---|---|---|---|---|
| **Median winning cost estimate** (true = 100) | 100 | 90 | 85 | 82 | **80** | 78 | 77 | 76 |

- **With five honest bidders:** the winner's cost estimate is **typically 20% too low**, and **below the true cost in 97%
  of competitions**.
- **Not dishonesty: selection.** Nobody is biased. **Choosing the lowest of several noisy estimates selects the most
  optimistic one.**
- **Defenses:**
  - **bid from your P80**, not your point estimate;
  - **widen your estimate when competition is fierce**;
  - **prefer contracts that share risk**;
  - treat **price-to-win as a business decision recorded in writing, never as an estimate**.

### Bidding playbooks: established firm versus new venture

| | Established firm | New venture |
|--|------------------|-------------|
| **Assets / gap** | Years of **calibrated history**, rate cards, a bid team, legal review | **No history of its own.** Substitutes: **public data sets as a reference class**, **independent expert panels**, and **a short paid prototype** to measure real productivity |
| **Tactics** | Two or three **independent methods**; **price from P80**; **fixed price only after requirements are complete**; a **pre-agreed change-control rate card** | **Time and materials with a ceiling**, or **phased fixed price**; **show the client the distribution**; **never accept unlimited liability** |
| **Risk** | Heavy process and high overhead make bids slow and expensive; **leaner competitors undercut** | **One overrun can exhaust the firm's cash** |

**Common to both:** write down **every assumption and exclusion**, price changes from **a rate card agreed in advance**, and
**compare actual effort with the estimate after delivery**, so the next bid starts from better history.

---

## Lecture 1 takeaways and sources

- **Separate estimates from targets and commitments, and price from cost.**
- **Size first, with written counting rules**: logical SLOC or IFPUG function points.
- **Calibrate every model to your own history**; *an uncalibrated model is an outside opinion*.
- **Triangulate with independent methods**, and explain disagreements before averaging.
- **Bid from a distribution (P80)**, with named contingency and management reserves.
- **Choose the contract that puts each risk where it can be controlled, and beware the winner's curse.**

(Slides note: "Created with the use of AI.")

**Sources:** Boehm, B. W. *Software Engineering Economics*. Prentice Hall, 1981. Boehm, B. W., et al. *Software Cost
Estimation with COCOMO II*. Prentice Hall, 2000. USC Center for Software Engineering. *COCOMO II Model Definition Manual*,
v2.1 (COCOMO II.2000 calibration). IFPUG. *Function Point Counting Practices Manual* 4.3.1; ISO/IEC 20926:2009.
McConnell, S. *Software Estimation: Demystifying the Black Art*. Microsoft Press, 2006. Brooks, F. P. *The Mythical
Man-Month*. Addison-Wesley, 1975. Capen, E. C., Clapp, R. V., & Campbell, W. M. Competitive bidding in high-risk
situations. *J. Petroleum Technology*, 23(6), 1971. Jørgensen, M., & Grimstad, S. Over-optimism in software development
projects: "the winner's curse." IEEE CONIELECOMP, 2005. U.S. Bureau of Labor Statistics. Employer Costs for Employee
Compensation (quarterly). Federal Acquisition Regulation, Part 16: Types of Contracts. PMI. *A Guide to the Project
Management Body of Knowledge* (reserves).

---

# Lecture 2: AI-Assisted Estimation and Professional Practice

**Two questions:** *When an AI assistant helps you estimate, how do you know the number is any good?* And *when AI
helps you build, what do you owe your client, your employer, and the public?*

---

## Part A: AI-assisted estimation

### What an effort estimate is: a probability, not a promise

**Effort is person-hours of work. An honest estimate states a range and a confidence level.**

| Term | Meaning (illustrative distribution) |
|------|-------------------------------------|
| **P50** | Half of outcomes below it (here **1,000 h**) |
| **P80** | Four in five below it (here **1,343 h**) |
| **Range** | The interval you would bet on, with its confidence |

**Right-skewed by nature:** work can **overrun far more than it can underrun**.

| Family | Source of the number | Typical weakness |
|--------|----------------------|------------------|
| **Expert judgment** | Experienced people | **Optimism; influence of others** |
| **Analogy** | Similar completed projects | **Finding truly similar ones** |
| **Algorithmic model** | An equation fitted to many projects | **Fitted to someone else's data** |

### Estimation by analogy: find similar finished projects, then adapt

**A transparent, data-driven method. Its logic is exactly what an AI retrieval tool automates.**

| Step | Action |
|------|--------|
| 1 **Describe** | Record features of the new project that are **known early** |
| 2 **Normalize** | Rescale features to **0–1** so no single unit dominates |
| 3 **Retrieve** | Find the **k completed projects at the smallest distance** |
| 4 **Adapt** | Adjust their actual effort, for example **by size ratio** |
| 5 **Review** | **Inspect each analog**, then record what was used and why |

**Formulas:** **distance(p, q) = √ Σ (p_f − q_f)²** (Euclidean over normalized features); **estimate = mean of k analogs' effort**.

| Why practitioners like it | Strengths | Weaknesses |
|---------------------------|-----------|------------|
| **Explainable:** you can name the projects behind the number | Uses **real outcomes**, not a theory of effort. Works with a **small data set**; no equation to fit. | Depends on **which features you choose and how distance is defined**. **One unusual analog can dominate a small k.** |

### Worked example on real data: three nearest analogs

Public research data set of **77 completed business projects** (the **Desharnais** data set, PROMISE repository).
Effort in person-hours.

| | Team exp. | Manager exp. | Transactions | Entities | Distance | Actual effort | Size ratio | Size-adapted |
|--|-----------|--------------|--------------|----------|----------|---------------|------------|--------------|
| **New project** | 2 | 3 | 150 | 90 | | ? | | |
| Project 72 | 2 | 3 | 134 | 77 | 0.039 | 2,275 | 1.14 | 2,588 |
| Project 51 | 2 | 3 | 116 | 72 | 0.061 | 2,989 | 1.28 | 3,816 |
| Project 53 | 2 | 3 | 221 | 121 | 0.115 | 14,434 | 0.70 | 10,129 |

- **6,566 hours:** mean of 3 analogs. **5,511 hours:** size-adapted mean. **6.3×:** spread between the analogs.
- **Inspect before you average.** Project 53 took **14,434 hours**, **over six times** the closest analog, although its
  features look alike. **One outlier moves the mean by thousands of hours.**
- **Ask what made it expensive.** If the reason doesn't apply, **exclude it and say so**.

### Does analogy beat a naive guess? Test it before you trust it

**Leave-one-out test on all 77 projects:** each one is predicted from the other 76.

| Method | MdAE (hours, lower is better) | Median error | Within 25% |
|--------|-------------------------------|--------------|------------|
| **Median of all other projects** (naive baseline) | **1,645** | 47.6% | 28.6% |
| Analogy, k = 1 | 2,177 | 49.8% | 26.0% |
| Analogy, k = 3 | 2,196 | 55.2% | 26.0% |
| **Analogy, k = 3, size-adapted** | **1,745** | **41.1%** | **33.8%** |

- **No method is accurate here:** typical errors are **40–55%** of actual effort.
- **Result: plain analogy is worse than "predict the median of all other projects".** Only the **size-adapted** version
  is competitive.
- **Any estimation method, human or AI, must be compared with a naive baseline on your own data before it is trusted.**

### The outside view: reference class forecasting

*Planners overrate the details of their own plan. Distributions of similar finished work correct for it.*

| Inside view | Outside view |
|-------------|--------------|
| Build the estimate from **this project's own plan**: tasks, people, steps. Prone to the **planning fallacy**: plans describe the best case, and the many small things that go wrong aren't on the plan. | **Ignore the details at first.** Ask: how did **similar finished projects** turn out, **relative to their own estimates**? Use that distribution to **adjust the inside-view number**. |

**Reference class forecasting in three steps:**
1. Choose a **reference class** of comparable completed work.
2. Get the **distribution of outcomes**, such as **actual ÷ estimated effort**.
3. **Place the new project** in that distribution, and **adjust deliberately**.

**Where AI fits:** retrieval tools can **assemble a reference class** from your records far faster than a person can.
**Choosing the class, and judging whether the new project truly belongs in it, remain human decisions** with
consequences someone must own.

### Where an AI assistant fits: a workflow with human gates

**The assistant accelerates retrieval and drafting. Humans hold every decision that commits the firm.**

| Step | Who | Action |
|------|-----|--------|
| 1 | **Human** | **Independent estimate first**, recorded **before any AI output is seen** |
| 2 | **AI assistant** | **Retrieve analogs** from your own records (retrieval-augmented generation) |
| 3 | **AI assistant** | **Draft breakdown**: tasks, three-point ranges, risk list |
| 4 | **Human** | **Verify and reconcile**: check each analog and figure; explain gaps |
| 5 | **Human** | **Sign off and record** who decided, with which sources |

| Why… | Because… |
|------|----------|
| **Estimate first** | **A number seen first becomes an anchor.** Your own estimate is **the control**. |
| **Retrieval, not recall** | A model answering from memory **can invent benchmarks**. Retrieval ties each claim to **a record you can open**. |
| **Record provenance** | Later you must show **which data, model, and prompt** produced each number. |

### Retrieval by similarity: similar words are not similar work

**Executed demo:** TF-IDF cosine similarity over ten past tickets (illustrative history).
**New ticket: "Export bookings to PDF for administrators"**

| Rank | Retrieved past ticket | Similarity | Actual hours |
|------|-----------------------|------------|--------------|
| 1 | T-101 Export bookings to CSV file for administrators | 0.59 | **6** |
| 2 | T-114 Export bookings to signed PDF with university letterhead and audit trail | 0.44 | **54** |
| 3 | T-120 Add room capacity filter to the search page | 0.00 | 5 |

- **What went wrong:** the top match shares the most words ("export", "bookings", "administrators") but took **6 h**.
  The truly similar ticket, a **signed PDF**, took **54 h: 9× more**.
- **What to do:** **treat retrieval output as candidates, never as the estimate.**
- **Semantic embeddings reduce this problem but don't remove it:** the costly part, a signature, **can hide in one word**.

### What the evidence says about LLM-produced estimates

A recent study (**Shetty et al., 2026**): **four LLMs** predicting **story points** (relative effort units) on **16
open-source projects**. Correlation with the team's story points (**Pearson r**):

| Model | Zero-shot | Five examples |
|-------|-----------|---------------|
| Kimi K2 | 0.37 | 0.44 |
| DeepSeek-V3.2 | 0.40 | 0.46 |
| Gemini Flash-Lite | 0.24 | 0.34 |
| GPT-5 nano | 0.27 | 0.34 |

*(Bar-to-model pairing reconstructed from the chart layout in the PDF; values are all in the 0.24–0.46 range, and
adding five examples raised r for every model.)*

**Read it like a reviewer:**
- **What was measured:** agreement with the **team's own story points, not actual hours**.
- **Strength:** **r ≈ 0.4 leaves over 80% of the variation unexplained** (r² ≈ 0.16).
- **Data:** the benchmark is **public**; a model **may have seen it in training**.
- **Rigor:** the authors note results **lack statistical tests**.

**A second warning, from requirements research (Korn, Gorsch & Vogelsang, LLMREI, 2025):** an LLM chatbot conducting
requirements interviews **produced a project price when asked**, although it had **no reliable basis** for any
calculation. **Fluent numbers are not evidence.**

**Conclusion: promising as a second opinion, not yet a substitute for calibrated data.**

### Anchoring: why an AI number is dangerous before you estimate

**A number seen first pulls later judgments toward it, even when people know it's irrelevant.**

Anchor (an early number, from anyone) → **Adjustment** (starts at the anchor and **stops too soon**) → **Biased estimate**
(closer to the anchor than the evidence supports).

- **Evidence from software estimation (Jørgensen & Grimstad, 2011):** randomized experiments with professional developers
  found that **irrelevant or misleading information in a specification, such as a client's stated expectation, shifted
  their effort estimates**. An AI suggestion is exactly this kind of early number.
- **Controls that work:**
  - **Write your own estimate before opening AI output.**
  - In groups, **reveal estimates simultaneously**, as in **planning poker**.
  - **Remove irrelevant numbers**, such as the budget, from material given to estimators.
- **The trap:** *"I only used the AI number as a starting point"* **describes anchoring precisely.**
- **The order of operations is the control: human estimate first, AI second, reconciliation third, with every change explained.**

### Failure modes of AI-assisted estimates, and the control for each

| Failure mode | What it looks like | Control |
|--------------|--------------------|---------|
| **Fabricated evidence** | A confident benchmark or citation that doesn't exist | **Open every cited source**; reject unverifiable figures |
| **False precision** | "2,437 hours" with no range or confidence | **Require P50 and P80**, and the assumptions behind them |
| **Wrong reference class** | Analogs from a different domain, team size, or era | **Check features and definitions** of every analog |
| **Unit and definition drift** | Story points treated as hours; phases left out | **State the unit and scope** beside every number |
| **Stale knowledge** | Rates, versions, or tools from the model's training period | **Use retrieval from current, dated sources** |
| **Confidential data leak** | Client requirements or rate cards pasted into a public tool | **Approved tools only**, under the data rules in Part B |
| **Automation bias** | Accepting output because the tool is usually right | **A named human signs**, with recorded reasons |

**Each failure has been observed in practice. Each control is cheap compared with a lost bid or an overrun.**

### A human sanity-check protocol for any AI-assisted estimate

**Eight checks. Each produces a written answer that a reviewer can audit.**

| # | Check | Question |
|---|-------|----------|
| 1 | **Independence** | Was a human estimate recorded **before** AI output was seen? |
| 2 | **Provenance** | Can every analog and figure be **traced to a record** you can open? |
| 3 | **Baseline** | Does the method **beat a naive baseline** on your own past data? |
| 4 | **Definitions** | **Same unit, same scope, same phases** as your history? |
| 5 | **Outliers** | Were extreme analogs **inspected, and kept or excluded with a reason**? |
| 6 | **Range** | Is the result stated as **P50 and P80**, not one number? |
| 7 | **Assumptions** | Are **assumptions and exclusions** written beside the number? |
| 8 | **Accountability** | Which **named person signs** it, and **is AI use disclosed**? |

**A "no" is not a failure of the tool; it is information.** Fix the gap or state it in the estimate. **An unchecked AI
number should never reach a client.**

### AI tools also change the productivity input itself

Estimates convert size to effort with a productivity rate. Does AI assistance change that rate?

| Study | Design | Finding | Limits |
|-------|--------|---------|--------|
| **Peng et al. (GitHub Copilot)** | Controlled experiment; recruited developers; one HTTP server task in JavaScript | Treatment group finished **55.8% faster** | Single, well-defined, new-code task |
| **METR, first study** | Randomized trial; **16 experienced developers** on their own large open-source repositories | Tasks took **19% longer** with AI; developers **estimated they were 20% faster** | Small sample; tools of that period |
| **METR, follow-up data** | **57 developers, 800+ tasks** | Point estimate **18% less time** with AI (wide interval) | Authors call it **unreliable: selection effects** |

- **Implication for estimating:** **never apply a blanket "AI discount".** Measure **your own delivery rate with the tools
  you actually use**, and update your history.
- **A lesson in reading sources:** several articles reported the follow-up as a **slowdown**. In the authors' notation,
  **−18% means 18% *less* time.** **Read the primary source.**

---

## Part B: Professional practice

### Professional obligations: codes of ethics, not licenses

**Software Engineering Code of Ethics and Professional Practice** (ACM and IEEE Computer Society), **eight principles**:

| # | Principle | Obligation |
|---|-----------|------------|
| 1 | **Public** | Act consistently with the public interest |
| 2 | **Client and employer** | Act in their best interests, consistent with the public |
| 3 | **Product** | Meet the highest professional standards possible |
| 4 | **Judgment** | Maintain integrity and independence |
| 5 | **Management** | Promote an ethical approach to managing software work |
| 6 | **Profession** | Advance the integrity and reputation of the profession |
| 7 | **Colleagues** | Be fair to and supportive of colleagues |
| 8 | **Self** | Participate in lifelong learning |

**Clauses that matter for estimation:**
- **3.09** (quoted in part): *Ensure realistic quantitative estimates of cost, scheduling, personnel, quality and outcomes …
  and "provide an uncertainty assessment of these estimates."*
- **1.06:** avoid deception in all statements.
- **2.05:** keep confidential information confidential.
- **5.05:** ensure realistic estimates.

**What about licensure?** In the U.S. the **professional-engineer exam for software was discontinued** after **five
offerings drew 81 candidates in total** (NCEES notice, 2018). **Obligations come from codes, contracts, employers, and
sector rules.**

### A dilemma: "Make the estimate fit the budget"

Your **P80 price is $427,000**. The client's **budget is $350,000**. A sales lead asks you to change the estimate.

| Option | Action | Verdict |
|--------|--------|---------|
| **A: Quietly lower the numbers** | Adjust productivity until the total fits; say nothing | **Violates 3.09 and 1.06**: a deceptive estimate, and the overrun lands on the team and client later |
| **B: Refuse to discuss it** | Insist the estimate is final and walk away | **Honest but unhelpful**: the code also asks you to serve the client's legitimate interests (principle 2) |
| **C: Change the scope, not the estimate** ✓ | Offer options that fit $350,000: **fewer features, a phased contract, or a stated lower confidence (P50)** | **Consistent with the code**: honest numbers, a real choice for the client, assumptions written down |

**The principle: price is negotiable; the estimate is evidence.** Negotiate **scope, schedule, contract type, or confidence
level**, and record which one moved. **Never change the evidence to match the desired answer.**

### Software licenses: permissive, weak copyleft, strong copyleft

*Every dependency, snippet, and AI suggestion arrives under some license. Know the obligations.*

| License | Family | Main obligation when you distribute | Note |
|---------|--------|-------------------------------------|------|
| **MIT** | Permissive | Keep the copyright and permission notice | Short and widely used |
| **BSD-3-Clause** | Permissive | Keep notices; **don't use contributors' names to endorse** | |
| **Apache-2.0** | Permissive | Keep notices; **state significant changes** | **Express patent grant**, ending for anyone who sues over patents |
| **LGPL-3.0** | Weak copyleft | **Share changes to the library itself**; users must be able to **replace it** | **Linking from proprietary code is possible** |
| **GPL-3.0** | Strong copyleft | **Release the whole combined work's source** under the GPL | **Incompatible with closed distribution** |
| **AGPL-3.0** | Network copyleft | GPL duties **also triggered by offering the software over a network** | **Matters for web services** |

**For a hosted web application:** GPL source duties are triggered by **distributing copies**; **AGPL's network clause
applies even when users only interact over a network.**

### License compliance in practice, including AI-generated code

*Make licensing machine-readable, check it automatically, and keep a human accountable for origin.*

```python
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: Example Corp
def can_book(room, start, end, existing):
```

| Practice | Detail |
|----------|--------|
| **SPDX identifiers** | A standard, **one-line license tag per file**, readable by tools. **SPDX is an ISO/IEC standard (5962).** |
| **SBOM** | A **software bill of materials** lists every component and license (**SPDX or CycloneDX** formats). |
| **Scan in the pipeline** | License and dependency scanners **fail the build on a disallowed license**. |
| **Check AI suggestions** | Assistants **can reproduce public code**. Enable filters or references that flag matches. |
| **Human sign-off** | **A person certifies the code's origin**; a tool cannot take that responsibility. |

**Why it matters:** **one copyleft snippet** merged into a proprietary product can force **either publication of source or
an expensive removal**. Catching it at review costs minutes; catching it after shipping costs far more.

### Intellectual property: who owns what, and what AI output changes

*General information, not legal advice. Contracts and jurisdiction decide specific cases.*

| Protection | Covers | Software example |
|------------|--------|------------------|
| **Copyright** | Original expression, **automatically on creation** | Source code, documentation |
| **Patent** | A **novel, non-obvious invention, if granted** | A new algorithmic technique |
| **Trade secret** | Valuable information **kept confidential** | Rate cards, estimation data, prompts |
| **Contract** | Ownership and use terms **agreed between parties** | Who owns code written for a client |

**AI output and copyright (U.S.):** **copyright requires a human author.** A federal appeals court upheld this for a work
generated autonomously (**Thaler v. Perlmutter, D.C. Cir. 2025**), and the **Supreme Court declined review (cert. denied
2026)**. **Human selection, arrangement, and modification can still be protected.** (U.S. Copyright Office,
Copyrightability report, 2025.)

| Practical consequences | What professionals do |
|------------------------|-----------------------|
| **Purely AI-generated code may have no owner to enforce rights.** | **Agree ownership, warranties, and AI-use terms in the contract before work starts.** |
| **Clients increasingly ask suppliers to warrant originality and to disclose AI use.** | **Keep records showing meaningful human authorship and review.** |

### Confidential data and AI tools: prompts leave your control

Estimation work is full of sensitive data: client requirements, rates, margins, and personal information.

| Data class | Examples | AI tool allowed |
|------------|----------|-----------------|
| **Public** | Published documentation, open-source code | **Any approved tool** |
| **Internal** | Process guides, anonymized historical metrics | **Approved enterprise tools** |
| **Confidential** | Client requirements, rate cards, margins, bids | **Only tools contracted to exclude training and limit retention** |
| **Restricted** | Personal data, credentials, security details | **None, unless specifically authorized** |

**Why the risk is real:**
- Prompts **may be stored, reviewed, or used for training** under some terms.
- **Sensitive information disclosure:** a model or its logs **may later reveal data to others**.

**Obligations stack:** a **non-disclosure agreement** with the client, the **employer's data policy**, **privacy law** for
personal data, and **code clause 2.05** on confidentiality.

**Practical rule: classify first, then choose the tool. If you wouldn't email it to a stranger, don't paste it into an
unapproved assistant.**

### Responsible-AI governance: three frameworks professionals meet

**A voluntary risk framework, a certifiable management standard, and a binding law.**

| Framework | Type | Content |
|-----------|------|---------|
| **NIST AI Risk Management Framework** (AI RMF 1.0, 2023) | **Voluntary** | Four functions: **Govern** (policies, roles, accountability) · **Map** (context and intended use) · **Measure** (test and track risks) · **Manage** (prioritize and respond). **Govern applies across the other three.** |
| **ISO/IEC 42001** (2023) | **Certifiable** management standard | An **AI management system** standard: organization-wide policy, roles, risk and impact assessment, and continual improvement. **Certifiable by third-party auditors**, like ISO quality and security standards. |
| **EU AI Act** (Regulation (EU) 2024/1689, as amended) | **Binding law**, risk tiers | **Unacceptable risk:** prohibited · **High risk:** strict conformity duties · **Transparency:** tell people they deal with AI; mark AI content · **Minimal risk:** no specific duties |

**EU AI Act timing:** obligations **phase in on published timetables that have been amended**. **Check the current dates in
the official texts before advising anyone.**

### Disclosure in practice: how engineering communities handle AI help

*Policies differ sharply. The common thread: a human remains accountable and the use is visible.*

| Project | Policy |
|---------|--------|
| **Linux kernel** | **Allow, disclose, human sign-off.** AI agents **must not add the `Signed-off-by` tag**; only a human can certify the **Developer Certificate of Origin** and take responsibility. Contributions should carry an **`Assisted-by`** tag naming the tools. |
| **QEMU** | **Decline AI-generated content.** Declines contributions believed to include or derive from AI-generated content; **other uses, such as researching APIs, are allowed**. |

**Executed demo: a disclosed commit, read back by git:**

```
Reject bookings longer than two hours

Draft generated with an AI coding assistant; logic, tests, and edge cases
reviewed and rewritten by the author.

Assisted-by: LLM pytest
Signed-off-by: Priya Shah <priya@example.edu>
```

```
$ git log -1 \
    --format='%(trailers:key=Assisted-by,valueonly)'
LLM pytest
```

**Policies evolve:** the kernel's own tag format **has already changed once**. Read the project's current contribution
guide before submitting, and **follow the strictest rule that applies to you**.

---

## Lecture 2 takeaways and sources

- **Estimate first, then consult AI**; your number is **the control against anchoring**.
- **Retrieval gives candidates, not estimates**; inspect every analog.
- **Test any method against a naive baseline** on your own data.
- **State uncertainty**: the code requires an uncertainty assessment.
- **Know the license of everything you ship**, including AI suggestions.
- **Protect confidential data, and disclose AI assistance; a human signs.**

**Sources:** Shepperd, M., & Schofield, C. Estimating software project effort using analogies. IEEE TSE 23(11), 1997.
Desharnais data set, PROMISE Software Engineering Repository. Flyvbjerg, B. From Nobel Prize to project management:
getting risks right. PMJ 37(3), 2006. Jørgensen, M., & Grimstad, S. The impact of irrelevant and misleading information
on effort estimates. IEEE TSE 37(5), 2011. Shetty, P. P., et al. Story point estimation using LLMs. arXiv:2603.06276,
2026. Korn, Gorsch, & Vogelsang. LLMREI. IEEE RE, 2025. Peng, S., et al. arXiv:2302.06590, 2023. METR: early-2025
study; uplift update, 2026. ACM/IEEE-CS Software Engineering Code of Ethics, v5.2. NCEES notice, 2018. SPDX license
texts (Apache-2.0, AGPL-3.0). ISO/IEC 5962:2021. Thaler v. Perlmutter (D.C. Cir. 2025; cert. denied 2026). U.S.
Copyright Office, Copyrightability report, 2025. NIST AI RMF 1.0, 2023. ISO/IEC 42001:2023. Regulation (EU) 2024/1689,
as amended. Linux kernel coding-assistants.rst; QEMU code-provenance.rst.

---

## Formulas

| Formula | Use |
|---------|-----|
| **Communication paths = n(n−1)/2** | Why effort ÷ people ≠ duration (Brooks's law) |
| **Productivity = output ÷ effort** | Never ÷ duration |
| **E = (a + 4m + b) / 6** | Three-point (PERT) expected value |
| **σ = (b − a) / 6** | Three-point standard deviation |
| **σ_total = √(Σ σ²)** | Combined σ (independent components) |
| **UFP = Σ count × weight** | Unadjusted function points |
| **Effort (h) = UFP × hours per FP** | FP → effort via PDR |
| **PM = A × Size^E × ΠEM** | COCOMO II effort (Size in KSLOC) |
| **E = B + 0.01 × ΣSF** | COCOMO II exponent |
| **TDEV = C × PM^F**, **F = D + 0.2 × (E − B)** | COCOMO II schedule |
| **A = exp(mean(ln(actual PM ÷ Size^E)))** | Calibrating A in log space |
| **Average staff = PM ÷ TDEV** | Staffing |
| **Exposure = Σ p × impact** | Risk register |
| **Cost rate = annual cost ÷ billable hours** | Fully burdened hourly cost |
| **Price = cost ÷ (1 − margin)** | Margin on price (not markup on cost) |
| **Markup = margin ÷ (1 − margin)** | 25% margin = 33.3% markup |
| **distance(p, q) = √Σ(p_f − q_f)²** | Analogy distance over normalized features |
| **Analogy estimate = mean of k analogs' effort** (optionally × size ratio) | Analogy |

---

## Glossary

| Term | Meaning |
|------|---------|
| **Estimate / target / commitment** | Analytical prediction with uncertainty / desired business outcome / promise of result, date, price. |
| **Effort / duration / cost / price** | Labor (person-hours) / calendar time / supplier's cost / buyer pays (cost + reserves + margin). |
| **Person-month** | 152 person-hours in COCOMO II. |
| **Brooks's law** | Adding people to a late project makes it later. |
| **Parkinson / price-to-win** | Not estimates: effort = resources available / cost = buyer's budget. |
| **PDR (project delivery rate)** | Hours per function point (12.6 here). |
| **Logical SLOC** | Logical source statements (COCOMO II convention). |
| **Three-point estimate** | Optimistic a, most-likely m, pessimistic b → E and σ. |
| **Function points (IFPUG)** | Functional size from requirements; ISO/IEC 20926. |
| **ILF / EIF / EI / EO / EQ** | Internal logical file / external interface file / external input / external output / external inquiry. |
| **DET / FTR / RET** | Data element type / file type referenced / record element type. |
| **VAF** | Optional value adjustment factor 0.65–1.35 from 14 characteristics; not in ISO; COCOMO II uses UFP. |
| **SNAP / COSMIC** | IFPUG non-functional sizing / ISO/IEC 19761 data-movement sizing with no adjustment factor. |
| **COCOMO II** | Algorithmic effort model: PM = A × Size^E × ΠEM; 5 scale factors, 17 effort multipliers. |
| **Scale factors** | Precedentedness, development flexibility, architecture/risk resolution, team cohesion, process maturity. |
| **Calibration** | Fitting A (and ideally C) to local completed projects. |
| **Triangulation** | Comparing independent methods; explain disagreements before averaging. |
| **Cone of uncertainty** | Best-case estimate range by milestone (16× at concept → 1.2× at detailed design). |
| **Monte Carlo simulation** | Sampling many simulated projects to get a distribution (P50/P80/P90). |
| **P50 / P80 / P90** | Value with 50% / 80% / 90% of outcomes below it. |
| **Risk exposure** | Probability × impact. |
| **Contingency reserve** | Known unknowns; in project budget; PM controls. |
| **Management reserve** | Unknown unknowns; outside budget; management releases. |
| **Fully burdened cost rate** | Salary + benefits + overhead ÷ billable hours. |
| **Utilization** | Share of 2,080 annual hours that are billable. |
| **Margin vs. markup** | Profit as % of price vs. % of cost. |
| **FFP / FPI / T&M / cost plus / phased FP** | Contract types (see table). |
| **FAR Part 16** | U.S. federal rules on contract types. |
| **Winner's curse** | Lowest of several honest noisy bids is systematically too low. |
| **Estimation by analogy** | Describe, normalize, retrieve k nearest, adapt, review. |
| **Leave-one-out** | Predict each project from all the others to test a method. |
| **MdAE** | Median absolute error. |
| **Naive baseline** | E.g., predict the median of all other projects. |
| **Reference class forecasting / outside view** | Adjust estimates using distributions of similar finished work. |
| **Planning fallacy** | Plans describe the best case. |
| **Anchoring** | A first number pulls later judgments toward it. |
| **Planning poker** | Simultaneous reveal of estimates to avoid anchoring. |
| **Automation bias** | Accepting output because the tool is usually right. |
| **TF-IDF cosine similarity** | Word-overlap similarity used in the retrieval demo. |
| **Story points** | Relative effort units (not hours). |
| **ACM/IEEE-CS Code of Ethics** | 8 principles; clauses 3.09, 1.06, 2.05, 5.05. |
| **Permissive / weak copyleft / strong copyleft / network copyleft** | MIT, BSD, Apache / LGPL / GPL / AGPL. |
| **SPDX / SBOM / CycloneDX** | License tag standard (ISO/IEC 5962) / bill of materials / SBOM format. |
| **Copyright / patent / trade secret / contract** | Forms of IP protection (see table). |
| **NIST AI RMF / ISO/IEC 42001 / EU AI Act** | Voluntary framework / certifiable AI management standard / binding risk-tiered law. |
| **Signed-off-by / Assisted-by / DCO** | Human certification tag / AI-tool disclosure tag / Developer Certificate of Origin. |

---

## Numbers to memorize

**Lecture 1**
- **152** person-hours per person-month; **4** people → **6** paths, **8** → **28**.
- **7** estimation approaches: **5** engineering, **2** pricing (Parkinson, price-to-win).
- History medians: **12.6 h/FP**, **608 SLOC/PM**; local **A = 1.30**.
- LOC sample: **10** logical, **12** non-blank non-comment, **19** physical.
- Three-point totals: Σm **7,750**, ΣE **8,167** (5.1% low), σ_total **490**; effort **13.4 PM**.
- FP weights: ILF **7/10/15**, EIF **5/7/10**, EI **3/4/6**, EO **4/5/7**, EQ **3/4/6**.
- VAF **0.65–1.35**, **14** characteristics, **5%** cap; ISO/IEC **20926**; COSMIC ISO/IEC **19761**.
- RoomBook FP: **29** functions, **150** UFP → **1,893 h** → **12.5 PM**.
- COCOMO II: **161** projects; A **2.94**, B **0.91**, C **3.67**, D **0.28**; E range **0.91–1.226**; nominal ΣSF **18.97**, E **1.0997**;
  manual check **100 KSLOC, E 1.15 → 586.61 PM, 29.7 months**.
- **17** cost drivers; product complexity **0.73–1.74 (2.38×)**; analyst **2.00×**; programmer **1.76×**; personnel group **16.9×**;
  **75%** schedule → **×1.43** effort.
- RoomBook COCOMO: default **29.6 PM**, calibrated **13.1 PM** (default **2.26×** higher); TDEV **8.3 months**; F **0.3179**; staff **≈1.6**.
- Triangulation: **29.6 / 13.4 / 12.5 / 13.1**; spread **1.08**; working estimate **13.0 PM**; review threshold e.g. **25%**.
- Cone: **16× / 4× / 2.25× / 1.6× / 1.2×**.
- Monte Carlo: **100,000** trials; P50 **2,173 h**, P80 **2,356 h**, P90 **2,459 h**; point **2,042 h** met **25%**;
  correlation widens P80−P50 **182 → 335 h**.
- Risks: exposure **48 + 30 + 45 + 20 = 143 h**; contingency **$24,900** (register alone ≈ **$19,400**); management reserve **$14,000**.
- Rate build-up: salary **$110,000**; benefits **$47,143**; compensation **$157,143**; overhead **$55,000** (35%);
  annual cost **$212,143** (**1.93×** salary); **1,560** billable h (**75%** of 2,080); cost rate **$136/h**; bill rate **$181/h**;
  65% utilization → **+15.4%**; BLS **70/30**; 30% of comp ≈ **43%** of salary; **25%** margin = **33.3%** markup.
- Bid: P50 cost **$295,500**; P80 cost **$320,400**; margin **$106,800**; bid **$427,000**; point-estimate price **$370,000**
  (**$57,000** lower).
- Winner's curse: medians **100, 90, 85, 82, 80, 78, 77, 76** for 1–8 bidders; **5** bidders → **20%** low, below true cost **97%** of the time.

**Lecture 2**
- Illustrative P50 **1,000 h**, P80 **1,343 h**.
- Desharnais: **77** projects; analogs **72, 51, 53** (distances **0.039, 0.061, 0.115**); mean **6,566 h**; size-adapted **5,511 h**;
  spread **6.3×**; project 53 **14,434 h**.
- Leave-one-out MdAE: baseline **1,645**; k=1 **2,177**; k=3 **2,196**; k=3 size-adapted **1,745**; errors **40–55%**.
- Retrieval demo: T-101 **0.59 / 6 h**; T-114 **0.44 / 54 h** (**9×**); T-120 **0.00 / 5 h**.
- LLM story points: **4** LLMs, **16** projects; r **0.24–0.46**; r ≈ 0.4 → **>80%** unexplained.
- Productivity: Peng **55.8%** faster; METR **16** devs **19%** slower (felt **20%** faster); follow-up **57** devs, **800+** tasks, **18%** less time (unreliable).
- Code of Ethics: **8** principles; clauses **3.09, 1.06, 2.05, 5.05**; v**5.2**.
- PE exam for software: **5** offerings, **81** candidates (NCEES **2018**).
- Dilemma: P80 **$427,000** vs budget **$350,000**.
- SPDX = ISO/IEC **5962**; ISO/IEC **42001:2023**; NIST AI RMF **1.0 (2023)**; EU AI Act **2024/1689**.
- Data classes: **4** (public, internal, confidential, restricted).

---

## Self-check questions

1. Distinguish estimate, target, and commitment. Which confusion is the most common failure?
2. Distinguish effort, duration, cost, and price. Why isn't duration = effort ÷ people?
3. List the seven estimation approaches. Which two aren't estimates, and why?
4. Why is your own project history the most valuable estimating asset? What data hygiene rules apply?
5. Count the logical, non-blank non-comment, and physical lines of the `rules.py` excerpt. Which does COCOMO II use?
6. Compute E and σ for a component with a = 600, m = 800, b = 1,200. Why is Σm biased low?
7. Name the five function types and their weights. What do DET, FTR, and RET mean?
8. Classify an EI with 9 DETs and 3 FTRs. Why does "Create booking" rate High?
9. Why does COCOMO II use unadjusted FP? What are SNAP and COSMIC?
10. Write the COCOMO II equations and default constants. What does E > 1 mean?
11. Which effort multiplier and which group of drivers move effort most? What does schedule compression cost?
12. Compute RoomBook's default and calibrated COCOMO estimates. Why is the default 2.26× higher? How is A calibrated?
13. Why does triangulation require independent methods? What's the working estimate and why?
14. Give the cone-of-uncertainty ranges. What two cautions apply?
15. What do P50, P80, and P90 mean in the Monte Carlo results? How often is the single-point estimate met?
16. Compute the risk register's expected exposure. Contrast contingency and management reserves.
17. Walk through salary → bill rate. Why is margin not markup?
18. Assemble the RoomBook bid. Why price from P80 rather than the point estimate?
19. Match each contract type to who carries cost risk and when it fits.
20. Explain the winner's curse with the simulation. What are the four defenses?
21. Compare the established-firm and new-venture bidding playbooks.
22. List the five steps of estimation by analogy. What are its strengths and weaknesses?
23. In the Desharnais example, why must Project 53 be inspected before averaging?
24. What did the leave-one-out test show? What's the general rule?
25. Contrast the inside and outside views. What are the three steps of reference class forecasting?
26. Describe the human-gated AI estimation workflow and the three "why"s.
27. Why did TF-IDF retrieval rank the CSV ticket first? What's the lesson?
28. Summarize the LLM story-points study and four reasons to read it cautiously.
29. What is anchoring? What three controls work, and why is "only a starting point" a trap?
30. Name the seven AI-estimation failure modes and their controls.
31. List the eight sanity checks.
32. Compare Peng et al. and the two METR results. Why no blanket "AI discount"?
33. Name the eight Code of Ethics principles. What do clauses 3.09, 1.06, 2.05, and 5.05 say?
34. Analyze the $427,000 vs. $350,000 dilemma. Which option is consistent with the code, and what's the principle?
35. Compare MIT, BSD-3, Apache-2.0, LGPL, GPL, and AGPL obligations. Which matters for web services and why?
36. What are SPDX identifiers and SBOMs? Why must a human certify code origin?
37. Can purely AI-generated code be copyrighted in the U.S.? What should professionals do about it?
38. Map the four data classes to allowed AI tools. What obligations stack?
39. Compare NIST AI RMF, ISO/IEC 42001, and the EU AI Act.
40. Contrast the Linux kernel and QEMU AI policies. What do `Signed-off-by` and `Assisted-by` mean?
