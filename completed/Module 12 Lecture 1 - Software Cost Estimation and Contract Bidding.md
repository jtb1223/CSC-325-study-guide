## Software Cost Estimation and Contract Bidding

## Sizing, algorithmic models, uncertainty, and the economics of a defensible bid

## The question behind every bid

How much will it cost to build, how sure are we, and what should we charge? We size one system three ways, check the answers against each other, put honest uncertainty around them, and turn the result into a price.

## Running example

## CSC 325 Software Engineering

Computer Systems Department

Farmingdale State College · State University of New York

RoomBook: a campus study-room booking service Python and Django back end, web front end All numbers computed by script

Developed by Ilknur Aydin, Moaath Alrajab, Lorraine Greenwald | Computer Systems Department, Farmingdale State College

## What you will be able to do after this lecture

Four parts. Each ends with a number you can defend and a reason you can explain.

| Part 1 · Vocabulary                                                                                       | Part 2 · Size to effort                                                        | Part 3 · Uncertainty                                                                           | Part 4 · Price and bid                                                            |
|-----------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| Six quantities that must not be mixed up, the families of methods, and why your own history matters most. | Lines of code, IFPUG function points, and COCOMO II, calibrated to local data. | Triangulation, the cone of uncertainty, three-point estimates, Monte Carlo, and risk reserves. | From salary to bill rate, contract types, and the dynamics of competitive bidding |

## By the end you should be able to:

• Distinguish an estimate, a target, and a commitment; and effort, duration, cost, and price  
• Size a system in logical lines of code and IFPUG function points, and convert size to effort with historical data  
• Apply COCOMO II and calibrate it to your organization's completed projects  
• Express an estimate as a distribution (P50, P80) using three-point estimates and Monte Carlo simulation  
• Build a bid price from rates, risk reserves, and margin, under a contract type that puts each risk where it can be managed

Learning outcome: Produce a defensible cost estimate for a small software system, and show the evidence and assumptions behind every number in it.

## Six quantities that must never be mixed up

Most estimation disputes are really vocabulary disputes.

| Estimate, target, commitment                                                                  | Quantity | Meaning                                             | Typical unit                 |
|-----------------------------------------------------------------------------------------------|----------|-----------------------------------------------------|------------------------------|
| Estimate: an analytical prediction of how much work a result will take, with its uncertainty. | Effort   | Human labor consumed                                | person-hours, person- months |
| Target: a desired business outcome, such as “live before registration opens”.                 | Duration | Calendar time from start to finish                  | calendar days, months        |
| Commitment: a promise to deliver a defined result, by a date, for a price.                    | Cost     | What the work costs the supplier                    | dollars                      |
| Confusing a target with an estimate is the most common estimation failure.                    | Price    | What the buyer pays: cost plus reserves plus margin | dollars                      |
| COCOMO II counts 152 person-hours in one person-month.                                        |          |                                                     |                              |

Effort is not duration. Effort divided by people does not give duration, because people must communicate. Among n people there are n(n−1)/2 communication paths: 4 people have 6, 8 people have 28.

This is the root of Brooks’s law: adding people to a late software project makes it later. New staff must be trained by the people who are already behind.

Productivity is always output divided by effort, never by duration.

## Families of estimation methods, and two that are not estimates

A classic taxonomy of seven approaches. Five are engineering methods; two are pricing decisions.

| Expert judgment                                                     | Analogy                                                               | Algorithmic model                                                                               |
|---------------------------------------------------------------------|-----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| Experienced people estimate, ideally independently, then reconcile. | Find completed projects like this one and adjust their actual effort. | An equation fitted to many projects, such as COCOMO II.                                         |
| Bottom-up                                                           | Top-down                                                              | Not estimates                                                                                   |
| Break the work into small pieces, estimate each, then add them.     | Estimate the whole from its overall properties, then allocate.        | Parkinson: effort equals the resources available. Price-to-win: cost equals the buyer’s budget. |

Every engineering method needs data from completed work. Experts recall it, analogies retrieve it, models are fitted to it, and bottom-up estimates need it to set the rate for each piece.

The one data set that describes your people, tools, and definitions is your own project history. Industry benchmarks describe somebody else.

## Your most valuable estimating asset: your own history

Records of five completed web projects (illustrative). Every rate used later is derived from this table.

| Completed project         | Function points | Logical SLOC | Effort (hours) | Hours per FP | SLOC per person-month |
|---------------------------|-----------------|--------------|----------------|--------------|-----------------------|
| Library hold service      | 180             | 9,000        | 2,150          | 11.9         | 636                   |
| Clinic appointment portal | 260             | 14,800       | 3,900          | 15.0         | 577                   |
| Parking permit system     | 140             | 6,600        | 1,650          | 11.8         | 608                   |
| Event ticketing app       | 320             | 17,900       | 4,700          | 14.7         | 579                   |
| Course feedback platform  | 210             | 10,900       | 2,650          | 12.6         | 625                   |

12.6 608

hours per function point median project delivery rate

SLOC per person-month

median productivity

1.30

local COCOMO constant A

fitted to these five (slide 13)

Data hygiene decides whether history helps or misleads: count size the same way every time, record all effort (including testing and rework), and record which phases the effort covers.

## Lines of code: decide what you count before you count

The same 19-line file yields three different sizes under three common definitions.

| 1  | # booking/rules.py (excerpt)                        | Size of the same file                                               |    |    |
|----|-----------------------------------------------------|---------------------------------------------------------------------|----|----|
| 2  | from datetime import timedelta                      |                                                                     |    |    |
| 4  | atements MAX_LENGTH = timedelta(hours=2)            |                                                                     | 10 |    |
| 6  |                                                     |                                                                     |    |    |
| 7  | comment def overlaps(astart, aend, bstart, bend):   |                                                                     | 12 |    |
| 8  | """True if two bookings share any minute."""        |                                                                     |    |    |
| 9  | return a_start < b_end and b_start < a_end          |                                                                     |    |    |
| 10 | sical lines                                         |                                                                     |    | 19 |
| 11 |                                                     |                                                                     |    |    |
| 12 | def canbook(room, start, end, existing):            | 0 5 10 14 19                                                        |    |    |
| 13 | # reject zero-length or reversed bookings           |                                                                     |    |    |
| 14 | if end <= start:                                    |                                                                     |    |    |
| 15 | return False                                        | The convention used by COCOMO II                                    |    |    |
| 16 | if end - start > MAXLENGTH:                         |                                                                     |    |    |
| 17 | return False                                        | Count logical source statements; exclude comments, blank lines, and |    |    |
| 18 | return not any(overlaps(start, end, b.start, b.end) | off-the-shelf libraries. Lines 18–19 are one statement.             |    |    |
| 19 | for b in existing if b.room == room)                |                                                                     |    |    |

Strengths Objective and automatable once code exists Natural input to many cost models

## Weaknesses

Unknown until the code exists Language-dependent; rewards verbose code

## Sizing a system that does not exist yet: three-point estimates

Each component gets an optimistic (a), most-likely (m), and pessimistic (b) size in logical SLOC.

| Component                     | a     | m     | b     | Expected E | σ   |
|-------------------------------|-------|-------|-------|------------|-----|
| Booking core                  | 1,400 | 1,900 | 2,900 | 1,983      | 250 |
| Rooms & buildings admin       | 600   | 800   | 1,200 | 833        | 100 |
| Search & availability         | 500   | 700   | 1,200 | 750        | 117 |
| Notifications                 | 300   | 450   | 800   | 483        | 83  |
| Reports & export              | 400   | 600   | 1,000 | 633        | 100 |
| Integrations (SSO, calendars) | 700   | 1,000 | 2,000 | 1,117      | 217 |
| Web front end                 | 1,600 | 2,300 | 3,400 | 2,367      | 300 |
| Total                         |       | 7,750 |       | 8,167      | 490 |

E = (a + 4m + b) / 6 σ = (b − a) / 6 σ\_total = √( Σ σ² ) the last line assumes independent components

Adding most-likely values is biased Σm = 7,750 but ΣE = 8,167: 5.1% low, because pessimistic tails are longer than optimistic ones.

Effort from size: 8,167 SLOC ÷ 608 SLOC per person-month (history, slide 5) = 13.4 person-months

The three values come from the people who will build each component, estimated independently before discussion.

## Function points: measuring what the user gets

Counted from requirements, before design, independent of programming language. Standardized as ISO/IEC 20926.

| Function type               | What it is                                               | Low | Avg | High |
|-----------------------------|----------------------------------------------------------|-----|-----|------|
| ILF Internal logical file   | A group of data the application maintains                | 7   | 10  | 15   |
| EIF External interface file | Data the application reads but another system maintains  | 5   | 7   | 10   |
| EI External input           | A process that brings data in and updates an ILF         | 3   | 4   | 6    |
| EO External output          | Output with calculated or derived data, such as a report | 4   | 5   | 7    |
| EQ External inquiry         | Retrieval and display with no calculation                | 3   | 4   | 6    |

Unadjusted FP UFP = Σ count × weight data + transactions

| Strengths                                                      | Weaknesses                                                         |
|----------------------------------------------------------------|--------------------------------------------------------------------|
| Available from requirements, before any code.                  | Counting needs training; two counters can differ.                  |
| Language-independent, so projects in different stacks compare. | Measures functional size only, not performance or security effort. |

## Classifying complexity: DETs, FTRs, and RETs

Complexity is not a judgment call. Three published matrices decide it.

|     | data element type: a unique, user- |     | file type referenced: an ILF or EIF a |     | record element type: a user-recognizable |
|-----|------------------------------------|-----|---------------------------------------|-----|------------------------------------------|
| DET | recognizable field                 | FTR | transaction reads or updates          | RET | subgroup inside a file                   |

| RETs \ DETs | 1–19 | 20–50 | 51+  |     |
|-------------|------|-------|------|-----|
| 1           | Low  | Low   | Avg  | 0–1 |
| 2–5         | Low  | Avg   | High |     |
| 6+          | Avg  | High  | High |     |

| ILF / EIF (RETs × DETs) | EI (FTRs × DETs) | EO / EQ (FTRs × DETs) |
|-------------------------|------------------|-----------------------|
|-------------------------|------------------|-----------------------|

| FTRs \ DETs | 1–4 | 5–15 | 16+ | FTRs \ DETs | 1–5 | 6–19 | 20+ |
|-------------|-----|------|-----|-------------|-----|------|-----|
|             | Low | Low  | Avg | 0–1         | Low | Low  | Avg |

| 2 | Low | Avg | High | 2–3 | Low | Avg | High |
|---|-----|-----|------|-----|-----|-----|------|
|---|-----|-----|------|-----|-----|-----|------|

| 3+ | Avg | High | High | 4+ | Avg | High | High |
|----|-----|------|------|----|-----|------|------|
|----|-----|------|------|----|-----|------|------|

The value adjustment factor is optional. The older IFPUG procedure multiplies UFP by 0.65–1.35 using 14 general system characteristics. It is not part of the ISO standard, and COCOMO II deliberately uses unadjusted FP because a 5% cap per characteristic understates effects such as reuse.

Related methods: IFPUG’s SNAP sizes non-functional work separately; COSMIC (ISO/IEC 19761) counts data movements and has no adjustment factor.

## Worked count: RoomBook in function points

Twenty-nine functions identified from the requirements. Six shown in full; all are in the worksheet.

| Function                  | Type | DET | FTR / RET | Class | FP | Type | Low | Avg | High | FP  |
|---------------------------|------|-----|-----------|-------|----|------|-----|-----|------|-----|
| Booking                   | ILF  | 18  | 2         | L     | 7  | ILF  | 5   | 1   | 0    | 45  |
| Facilities calendar       | EIF  | 26  | 2         | A     | 7  | EIF  | 1   | 2   | 0    | 19  |
| Create booking            | EI   | 9   | 3         | H     | 6  | EI   | 5   | 2   | 3    | 41  |
| Cancel booking            | EI   | 4   | 2         | L     | 3  | EO   | 0   | 6   | 0    | 30  |
| Search available rooms    | EQ   | 12  | 3         | A     | 4  | EQ   | 1   | 3   | 0    | 15  |
| Weekly utilization report |      |     |           |       |    | UFP  |     |     |      | 150 |
|                           | EO   | 15  | 3         | A     | 5  |      |     |     |      |     |

150 UFP × 12.6 hours per FP (history) 1,893 hours ÷ 152 hours per person-month

1,893 hours

12.5 person-months

Read the worksheet critically: Create booking is High because it touches three files (Booking, Room, User profile). Merge two of them in the requirements and the count changes. Size depends on how the data model is described.

## COCOMO II: a model with economies and diseconomies of scale

Post-Architecture model with its published default calibration (161 completed projects).

| PM = A × Size^E × ΠEM               | Scale factor                   | VL   | L    | N    | H    | VH   | XH   |
|-------------------------------------|--------------------------------|------|------|------|------|------|------|
| E = B + 0.01 × ΣSF TDEV = C × PM^F  | Precedentedness                | 6.20 | 4.96 | 3.72 | 2.48 | 1.24 | 0.00 |
| = D + 0.2 × (E − B) F               | Development flexibility        | 5.07 | 4.05 | 3.04 | 2.03 | 1.01 | 0.00 |
| A = 2.94 B = 0.91 C = 3.67 D = 0.28 | Architecture / risk resolution | 7.07 | 5.65 | 4.24 | 2.83 | 1.41 | 0.00 |
|                                     | Team cohesion                  | 5.48 | 4.38 | 3.29 | 2.19 | 1.10 | 0.00 |
|                                     | Process maturity               | 7.80 | 6.24 | 4.68 | 3.12 | 1.56 | 0.00 |

## What the exponent E means

E ranges from 0.91 (all scale factors Extra High) to 1.226 (all Very Low). E > 1: doubling size more than doubles effort — communication and integration overhead grow. All-nominal ratings give ΣSF = 18.97, E = 1.0997.

## Checked by execution

The script reproduces the manual’s own example: 100 KSLOC at E = 1.15 gives 586.61 PM and 29.7 months.

Size is in thousands of logical SLOC; function points are converted with a language ratio, ideally your own.

## Effort multipliers: what moves the number most

17 cost drivers, each rated Very Low to Extra High. Bars show highest ÷ lowest multiplier.

| duct complexity   |       | 2.38× |      |             | Largest single driver                                                                                  |
|-------------------|-------|-------|------|-------------|--------------------------------------------------------------------------------------------------------|
| nalyst capability |       |       |      | .00×        | Product complexity: from 0.73 to 1.74, a 2.38× swing.                                                  |
| mmer capability   |       |       | .76× |             |                                                                                                        |
| ution-time limit  |       | 1.63× |      |             |                                                                                                        |
| onnel continuity  |       | 1.59× |      |             | Largest group: people (gold) Six personnel drivers together span 16.9× between best and worst ratings. |
| uired reliability |       | 1.54× |      |             |                                                                                                        |
| te development    |       | 1.52× |      |             |                                                                                                        |
| entation needs    |       | 1.52× |      |             | Schedule compression costs effort                                                                      |
| tion experience   |       | 1.51× |      |             | Demanding 75% of the nominal schedule multiplies effort by 1.43.                                       |
| f software tools  |       | 1.50× |      |             |                                                                                                        |
| 1.00×             | 1.35× | 1.70× |      | 2.05× 2.40× |                                                                                                        |

## COCOMO II on RoomBook: the default model, then the calibrated one

Same size, same nominal ratings. The only change is the constant A.

| 1          | Size             | 8.17 KSLOC (three-point expected size, slide 7)         |                                                                                 | 29.6 13.1 |
|------------|------------------|---------------------------------------------------------|---------------------------------------------------------------------------------|-----------|
| Exponent 2 |                  | all scale factors Nominal: ΣSF = 18.97, E = 1.0997      | PM, default calibration PM, calibrated to history                               |           |
| 3          | Multipliers      | all 17 rated Nominal, so ΠEM = 1.00 (stated assumption) |                                                                                 |           |
| 4          | Default A = 2.94 | PM = 2.94 × 8.17^1.0997 = 29.6 PM                       | Schedule and staffing (calibrated)                                              |           |
|            | Calibrate A      | fit A to the five completed projects: A = 1.30          | TDEV = 3.67 × 13.1^0.3179 = 8.3 months; average staff = PM ÷ TDEV ≈ 1.6 people. |           |
| 6          | Local estimate   | PM = 1.30 × 8.17^1.0997 = 13.1 PM                       | C should be calibrated too; here it keeps its default.                          |           |

Why the default is 2.26× higher: the calibration database describes other organizations, eras, and tools. The model’s own manual recommends calibrating at least A and C to the local environment.

Calibration fits A in log space: A = exp( mean( ln(actual PM ÷ Size^E) ) ) over completed projects.

## Triangulate: three independent methods, one defensible number

If calibrated methods agree, combine them. If they disagree, find out why before you average.

|                    | RoomBook effort estimates (person-months) |      |      |      | Calibrated methods agree                                          |
|--------------------|-------------------------------------------|------|------|------|-------------------------------------------------------------------|
| lt calibration     |                                           |      |      | 29.6 | Largest ÷ smallest = 1.08. Working estimate: their mean, 13.0 PM. |
| productivity       |                                           | 13.4 |      |      |                                                                   |
| history PDR        |                                           |      |      |      |                                                                   |
| lly calibrated 0.0 | 7.5                                       | 15.0 | 22.5 | 30.0 |                                                                   |

The outlier is explained The default model disagrees because of its data, not because the system differs. Diagnose, then decide.

Independence is the point. The LOC path used component experts, the FP path used requirements, and COCOMO used a fitted equation. Agreement between methods that share an error proves nothing.

Many firms set a written spread threshold (for example 25%) that forces a review.

## The cone of uncertainty: how wide an estimate can honestly be

Best-case ranges at each milestone, as multiples of the eventual actual.

4.50× 3.38× 2.25× 1.13× 0.00× Initial concept Requirements complete High Low Detailed design complete

| Milestone                | Range        | High ÷ Low |
|--------------------------|--------------|------------|
| Initial concept          | 0.25× – 4×   | 16×        |
| Approved definition      | 0.5× – 2×    | 4×         |
| Requirements complete    | 0.67× – 1.5× | 2.25×      |
| UI design complete       | 0.8× – 1.25× | 1.6×       |
| Detailed design complete | 0.9× – 1.1×  | 1.2×       |

## Commit only after narrowing

A fixed-price promise at initial concept embeds a 16× range.

Two cautions. The cone is a best case: its own authors stress that results can easily be worse. And it narrows only when the team makes decisions and resolves unknowns, never merely because time passes.

## Monte Carlo simulation: from three-point inputs to a probability

100,000 simulated projects. Size per component, productivity, and four risk events all vary.

Total effort (hours), share of trials per 100-hour bin 20% 15% 10% 5%

P50 half of outcomes below 2,173 h P80 four in five below 2,356 h

| 0% |       |       |       |       |       |       |       |       |       |       |       |
|----|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|
|    | 1,700 | 1,800 | 1,900 | 2,000 | 2,100 | 2,200 | 2,300 | 2,400 | 2,500 | 2,600 | 2,700 |

The single-point estimate (2,042 h) is met in only 25% of trials once risk events are included.

P90 2,459 h

nine in ten below

Correlation widens the spread. If component sizes move together, P80 − P50 grows from 182 h to 335 h.

## Risk exposure, contingency, and management reserve

Name the risks you can see; hold money for the ones you cannot.

| Identified risk                        | Probability | Impact (hours) | Exposure (hours) |
|----------------------------------------|-------------|----------------|------------------|
| Calendar-feed API changes during build | 0.30        | 160            | 48               |
| SSO integration fails security review  | 0.25        | 120            | 30               |
| A key developer leaves mid-project     | 0.15        | 300            | 45               |
| Accessibility audit finds major issues | 0.20        | 100            | 20               |
| Expected exposure Σ p × impact         |             |                | 143              |

## Contingency reserve

For identified risks (“known unknowns”). Part of the project budget;

controlled by the project manager.

Here: P80 − P50 cost = \$24,900. The register alone gives 143 h × \$136 ≈ \$19,400.

## Management reserve

For unidentified risks (“unknown unknowns”). Held outside the project budget; released by management.

Here: P90 − P80 cost = \$14,000. Merging the two reserves makes overruns impossible to audit.

## From salary to bill rate: the fully burdened cost of an hour

Salary is the smallest number in this table. Bidding from salary books a loss on day one.

| Step | Item                    | Rule used                                   | Amount    | 1.93×                                    |
|------|-------------------------|---------------------------------------------|-----------|------------------------------------------|
| 1    | Annual salary           | given                                       | \$110,000 |                                          |
| 2    | Benefits                | 30% of total compensation 㱺 30/70 of salary | \$47,143  | annual cost ÷ salary                     |
| 3    | Total compensation      | 1 + 2                                       | \$157,143 |                                          |
| 4    | Overhead allocation     | 35% of compensation (facilities, IT, admin) | \$55,000  | +15.4%                                   |
| 5    | Annual cost to the firm | 3 + 4                                       | \$212,143 | cost rate if utilization is 65%, not 75% |

| 6 | Billable hours | 2,080 × 75% utilization | 1,560      |                      |
|---|----------------|-------------------------|------------|----------------------|
| 7 | Cost rate      | 5 ÷ 6                   | \$136/hour | Margin is not markup |
| 8 | Bill rate      | cost ÷ (1 − 25% margin) | \$181/hour |                      |

Data note: across U.S. private industry, wages are about 70% of employer compensation cost and benefits about 30% (Bureau of Labor Statistics, Employer Costs for Employee Compensation). 30% of compensation is about 43% of salary.

A 25% margin on price is a 33.3% markup on cost. Confusing the two silently cuts profit by a quarter.

## Assembling the bid: cost, reserves, and margin

Fixed-price bid for RoomBook at \$136/hour cost rate and 25% target margin.

| Component             | How it is derived                                | Amount    |                                | Bid price (\$ thousands) | \$427k         |
|-----------------------|--------------------------------------------------|-----------|--------------------------------|--------------------------|----------------|
| P50 cost              | 2,173 h × \$136                                  | \$295,500 | \$430k                         |                          |                |
| + Contingency reserve | P80 − P50 cost (identified risks)                | \$24,900  | \$323k                         | \$370k                   |                |
| = P80 cost            | cost the firm will cover 4 times in 5            | \$320,400 |                                |                          |                |
| + Margin              | so margin is 25% of price                        | \$106,800 | \$215k                         |                          |                |
| = Bid price           | P80 cost ÷ (1 − margin)                          | \$427,000 | \$108k                         |                          |                |
| Management reserve    | P90 − P80; held by management, outside the price | \$14,000  |                                |                          |                |
|                       |                                                  |           | \$0k Price from point estimate |                          | Price from P80 |

Pricing from the single-point estimate gives \$370,000: \$57,000 lower, built on a cost that is met in only 25% of simulated outcomes.

A defensible bid states its confidence level (here P80), its assumptions (nominal ratings, the four named risks), and what is excluded.

## Contract types decide who pays when the estimate is wrong

Principle: place each risk with the party best able to control it.

| Contract type         | How the price works                                                                  | Cost risk sits with                   | Fits when                                                 |
|-----------------------|--------------------------------------------------------------------------------------|---------------------------------------|-----------------------------------------------------------|
| Firm fixed price      | One price agreed at signing                                                          | Supplier                              | Requirements are stable and well understood               |
| Fixed price incentive | Target cost and profit; overruns and underruns are shared by formula up to a ceiling | Shared                                | Scope is clear but cost is uncertain                      |
| Time and materials    | Hourly rates for hours worked, usually with a ceiling price                          | Buyer (up to the ceiling)             | Scope cannot be estimated with confidence                 |
| Cost plus fee         | Allowable cost reimbursed, plus a fixed or incentive fee                             | Buyer                                 | Research or high uncertainty, with strong buyer oversight |
| Phased fixed price    | Discovery on time and materials; each later increment priced when it is defined      | Moves to supplier as the cone narrows | Iterative delivery of an evolving product                 |

Match the contract to the cone. Fixed price before requirements are complete asks the supplier to absorb a 2× to 16× uncertainty. U.S. federal procurement codifies these types and how to choose among them (FAR Part 16).

## Why winning bids are usually too low: the winner’s curse

Simulation: n firms estimate the same true cost of 100 with honest, unbiased error. The lowest bid wins.

|     |     | Median winning cost estimate vs number of bidders (true cost = 100) |   |   |
|-----|-----|---------------------------------------------------------------------|---|---|
| 110 |     |                                                                     |   |   |
|     | 100 |                                                                     |   |   |
|     |     | 90                                                                  |   |   |
| 83  |     |                                                                     |   | 6 |
| 55  |     |                                                                     |   |   |
| 2   |     |                                                                     |   |   |
| 0   |     |                                                                     |   |   |
|     |     |                                                                     | 6 | 8 |

With five honest bidders The winner’s cost estimate is typically 20% too low, and below the true cost in 97% of competitions.

Not dishonesty: selection Nobody is biased. Choosing the lowest of several noisy estimates selects the most optimistic one.

Defenses: bid from your P80, not your point estimate; widen your estimate when competition is fierce; prefer contracts that share risk; and treat price-to-win as a business decision recorded in writing, never as an estimate.

## Bidding playbooks: established firm versus new venture

The same principles, applied with very different data and risk capacity.

## Established firm New venture

Assets: years of calibrated history, rate cards, a bid team, legal review. Tactics: two or three independent methods; price from P80; fixed price only after requirements are complete; a pre-agreed change-control rate card.

Risk: heavy process and high overhead make bids slow and expensive; leaner competitors undercut.

Gap: no history of its own. Substitutes: public data sets as a reference class, independent expert panels, and a short paid prototype to measure real productivity.

Tactics: time and materials with a ceiling, or phased fixed price; show the client the distribution; never accept unlimited liability.

Risk: one overrun can exhaust the firm’s cash.

Common to both: write down every assumption and exclusion, price changes from a rate card agreed in advance, and compare actual effort with the estimate after delivery, so the next bid starts from better history.

## Thank you

• Separate estimates from targets and commitments, and price from cost.  
• Size first, with written counting rules: logical SLOC or IFPUG function points.  
• Calibrate every model to your own history; an uncalibrated model is an outside opinion.  
• Triangulate with independent methods, and explain disagreements before averaging.  
• Bid from a distribution (P80), with named contingency and management reserves.  
• Choose the contract that puts each risk where it can be controlled, and beware the winner’s curse.

Created with the use of AI

## Sources

Boehm, B. W. Software Engineering Economics. Prentice Hall, 1981. Boehm, B. W., et al. Software Cost Estimation with COCOMO II. Prentice Hall, 2000. USC Center for Software Engineering. COCOMO II Model Definition Manual, v2.1 (COCOMO II.2000 calibration). IFPUG. Function Point Counting Practices Manual 4.3.1; ISO/IEC 20926:2009. McConnell, S. Software Estimation: Demystifying the Black Art. Microsoft Press, 2006. Brooks, F. P. The Mythical Man-Month. Addison-Wesley, 1975. Capen, E. C., Clapp, R. V., & Campbell, W. M. Competitive bidding in high-risk situations. J. Petroleum Technology, 23(6), 1971. Jørgensen, M., & Grimstad, S. Over-optimism in software development projects: “the winner’s curse.” IEEE CONIELECOMP, 2005. U.S. Bureau of Labor Statistics. Employer Costs for Employee Compensation (quarterly). Federal Acquisition Regulation, Part 16: Types of Contracts. PMI. A Guide to the Project Management Body of Knowledge (reserves).