Module 11 · Lecture 1

## Designing Software That Expects an Attacker

Software Security & Secure Coding

By the end: you can threat-model a small system

CSC 325 — Software Engineering · Computer Systems Department, Farmingdale State College Developed by: Ilknur Aydin, Lorraine Greenwald, Moaath Alrajab

## Where This Fits: Module 10, 11 and 12

Previously · Module 10 Testing AI-Powered Systems Why AI features are hard to test; measuring quality when the output changes every time.

Now · Module 11

Software Security & Secure

Coding

L1 (today): how to think about security, and how to examine your own design for weaknesses.

Next · Module 12 Cost Estimation & Professional Practice What software costs, and the professional and ethical duties that come with building it.

L2: risks specific to AI features.

9 9

Module 9 ended with a slide called “Defenses Preview — full treatment in Module 11.” This is it. And Module 10 asked: the tests all pass — what else matters? Today is one of the answers.

## What This Session Is, and Is Not

| This session is not…                      | This session is…                                           |
|-------------------------------------------|------------------------------------------------------------|
| A catalog of attacks to memorize          | A way of thinking about your own design                    |
| A list of vulnerability names and numbers | Four ideas that explain most of what goes wrong            |
| A replacement for your security course    | The engineering half: where security fits in how you build |
| Teaching you to break into systems        | Teaching you to notice what you assumed                    |

You will meet the names and the numbers in your security course. Here, we are after the reasoning underneath them.

## Your System Has Edges

Draw any system and you can draw a line around the part you control. Things cross that line.

customers & staff I edge Brightline's system edge the model provider

Things that cross an edge at Brightline

a product review a photo upload a reply from the model service a review out of storage

Inside the line, you and your teammates share assumptions. Outside, nobody agreed to them.

! An edge is any place where something arrives that you did not write.

## Three Questions to Ask at Every Edge

Who is this?

… and how do I know?

The technical name for answering this is authentication.

## What are they allowed to do?

Being known is not the same as being permitted.

The technical name is authorization.

3

What exactly are they sending me? … and what shape is it supposed to be?

This one has no fancy name. It is just: check the thing.

★

Three questions.

Every security control you have ever heard of is one of these three, answered well or answered badly.

## A Vulnerability Is a Broken Assumption

Software is built on assumptions. A vulnerability is an assumption that someone else gets to break.

| You assumed…                   | They did…                                  | What broke                                            |
|--------------------------------|--------------------------------------------|-------------------------------------------------------|
| A star rating is 1 to 5        | Sent 7                                     | The product shows 7 stars; the average is meaningless |
| Only our own app posts reviews | Called the endpoint directly with a script | Ten thousand fake reviews overnight                   |
| A review is a few sentences    | Pasted 40,000 words                        | One review, one very large model bill                 |

No attacker needed a clever trick here.

They just didn't agree to your assumption. That is what the word “vulnerability” actually means.

## The Assumptions You Are Making Right Now

“That ID in the URL belongs to the person asking.”

“The front end already checked that.”

“Nobody will upload a 4 GB file.”

“Only staff know this page exists.”

“The data in our database is clean — we put it there.” “Nobody would bother attacking a class project.”

Every one of these is reasonable.

✓ Every one of these is an assumption nobody outside your team agreed to. Reasonable assumptions are invisible to the person making them.

## Why You Won't Find These Yourself

## Two different questions

What you can actually test

| you: “What should a user be able to do?”                           | Everything your system can do                                                                                                         |
|--------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|
| them: “What can I do?”                                             | What you thought to test                                                                                                              |
| you: Uses the form them: Skips the form, calls the thing behind it | ← every security problem you will ever have lives in this gap                                                                         |
| you: Reads your documentation them: Reads your error messages      | Your tests check that the system does what you intended. A test suite is a record of your imagination, not of your system's behavior. |

You can only test what you thought of.

Which is why something has to make you go looking before the code exists.

## Data That Turns Into Instructions

You built a sentence out of two pieces: what you meant to say, and what the user typed. Something downstream reads the whole sentence as one instruction.

## What the programmer wrote

query = "find the review where id = " + user\_input

## What the user typed

"R-207" → find the review where id = R-207 "R-207 or 1=1" → find the review where id = R-207 or 1=1 …which is true for every review

Nothing was hacked. No password was broken.

The user's text stopped being a value and became part of the command. That is the whole trick — and it has a name: injection.

## The One Fix

Send the instruction and the data separately, so the part that acts on them never has to guess which is which.

## The same move, in three places

| Ask the database                                                                                         | Run a program                                               | Build a page                                         |
|----------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|------------------------------------------------------|
| Tell it the shape of the question first, then hand it the value. Now the value can only ever be a value. | Hand it the arguments as a list, not as one typed-out line. | Put the user's text in a field, not in the sentence. |

★

Don't try to spot bad input. Build it so bad input cannot be read as an instruction. Spotting bad input means guessing every bad thing anyone will ever type — which is Idea 4 again.

## Knowing Who ≠ Knowing What They May Do

• Checked. You are logged in to Brightline. ✓ Step 1 — Who are you?

? Step 2 — Are you allowed to see this one? (nobody wrote this part)

The whole attack:

brightline.com/api/orders/1042 brightline.com/api/orders/1043 ← your order ← someone else's order

The attacker is a real Brightline customer

The entire technique is: change the number

Hiding the button does not help — the button was never the lock

Consistently one of the most common serious bugs in real software.

! It is also one of the easiest to prevent: ask for the record by its identifier and its owner in the same breath.

## Your System Is Trusted in Ways Its Users Are Not

| customer |                     | internal systems | customer cannot reach these |
|----------|---------------------|------------------|-----------------------------|
| customer | Brightline's server |                  | internal systems            |

Brightline's server just did something for them that they could not do for themselves. Every component behaved as designed.

| A seller gives you a product-image address to fetch                                                           | The review export job takes a filename Your server can read files the customer cannot. |
|---------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| They give you an internal one instead. Your server can reach it; they cannot. Now they have what it returned. | They ask for one of those.                                                             |

★

Anything that lets a user steer your system hands them your system's privileges.

## All Three Are the Same Idea

| Mechanism | The assumption that got broken |
|-----------|--------------------------------|
|-----------|--------------------------------|

| Data turns into instructions      | “This text is just a value.”                       |
|-----------------------------------|----------------------------------------------------|
| Who, but not what-allowed         | “Anyone logged in asking for this record owns it.” |
| System trusted more than its user | “Only we decide where our server goes.”            |

Three mechanisms. One cause.

★

You cannot memorize your way to secure software. You can learn to find your own assumptions — and that skill works on systems nobody has built yet.

## Threat Modeling: Being Pessimistic On Purpose

Sitting down with your own design, before the code exists, and deliberately asking what could go wrong.

| What are we building?                                                           | What could go wrong? | What are we going to do about it?                  | Did it work? |
|---------------------------------------------------------------------------------|----------------------|----------------------------------------------------|--------------|
| It is a conversation, not a document                                            |                      | It finds what tests structurally cannot            |              |
| One hour, a whiteboard, everyone who owns a piece. The document is the residue. |                      | The problems in the gap from Idea nobody imagined. | 4 — the ones |

★ Four questions. That is the entire method. Everything else is a technique for answering one of them better.

## Draw It

Boxes outside actors Circle your system Shelf stored data Arrows what moves Dashed an edge

One page · label every arrow with what it carries · if you can't name it, stop — you just found something you don't understand

| #   | From                      | To                              | Arrow carries              |
|-----|---------------------------|---------------------------------|----------------------------|
| 1   | Customer                  | Brightline review service       | review, photo              |
| 2   | Brightline review service | Review storage                  | read / write               |
| 3   | Brightline review service | Model service (another company) | review, question           |
| 3   | Model service             | Brightline review service       | tags, answers              |
| —   | Maya                      | Brightline review service       | login, questions           |

Worth protecting:

• What customers wrote, and who wrote it
• Maya's staff login
• The key that pays for the model service

★ You built this system in Module 9. Three edges and three things worth protecting, already visible.

## Six Things to Ask About Every Piece

1 Could someone pretend to be someone else here? 2 Could someone change something they shouldn't? 3 Could someone do something and then deny it? 4 Could something private leak out? 5 Could someone break it, or make it too slow to use? 6 Could someone get more power than they should have?

Industry shorthand for this list is STRIDE — one letter per question. You'll meet the acronym; the questions are what matter.

Ask all six about every piece. The point is that it's mechanical — it finds what intuition skips.

## What the Six Questions Found

| Piece of the drawing              | Question that caught it      | What we found                                              |
|-----------------------------------|------------------------------|------------------------------------------------------------|
| Maya's staff login                | Pretend to be someone?       | Nothing stops endless password guessing                    |
| Reading an order                  | More power than they should? | Can one customer read another's order? Nobody checked      |
| What the dashboard sends back     | Private leak?                | The review record includes the customer's email address    |
| Arrow to the model service -      | Private leak?                | Review text and customer details leave Brightline entirely |
| A planted review, retrieved later | Change something?            | It reaches Maya's answer as though it were data            |

Four of these five, nobody mentioned before we drew the picture.

The fifth is where Lecture 2 begins — Module 9 called it review R-207.

## Decide What You're Going to Do

| Fix it                      | Remove it                                                                                            | Pass it on                                                                                | Accept it                                                  |
|-----------------------------|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|------------------------------------------------------------|
| Add a check, close the gap. | Don't collect the data, don't offer the feature. Often the cheapest answer, and the most overlooked. | Let a provider or an insurer carry it. You can hand off the work, not the responsibility. | Write it down, name who owns it, set a date to look again. |

All four are legitimate engineering decisions. Only silence isn't.

## Prioritizing

| How likely is it? How bad if it happens? Start in the corner where both are high. | Each decision becomes a real, assigned piece of         |
|-----------------------------------------------------------------------------------|---------------------------------------------------------|
|                                                                                   | work — or you had a nice afternoon and changed nothing. |

★

The output of a threat model is decisions, not observations.

## Did It Work?

## Write a test that would have failed before you fixed it.

| Before                             | After                                                        | Forever                                                     |
|------------------------------------|--------------------------------------------------------------|-------------------------------------------------------------|
| “We check that you own the order.” | a test named a_customer_cannot_read_ another_customers_order | your build pipeline re-checks that decision on every change |
| a claim in a document              | a property of your system                                    | including the one made by someone who wasn't in the room    |

Threat models go stale. You added the model service in Module 9 — a new outside service, so the drawing changed and the threat model went stale that day.

This is why security comes after testing and continuous integration in this course. Those are what make a security decision survive time.

## Threat-Model a Small System

A campus room-booking site. Students book rooms. Staff approve or reject. Anyone can look at a public calendar of what's free. People upload a flyer for their event. Confirmation emails go out through an outside email company.

## In pairs — 3 minutes

1 Draw it. How many dashed lines (edges) did you find?

2 Pick one piece.

Ask all six questions about it — not just your favourite one.

3 Pick your worst finding.

What would you fix first, and why that one?

Come back with one sentence: “The worst thing is \_\_\_\_\_\_, and I'd fix it first because \_\_\_\_\_\_.”

★ Anyone can list problems. Ranking them is the job. The “because” half is the professional skill.

## Where That Leaves You

1 A vulnerability is an assumption someone else gets to break. Finding your own assumptions is the skill.

2

Three questions at every edge. Who is this · what may they do · what exactly are they sending.

3

Threat modeling is four questions. And the fourth — did it work? — is what makes the other three real.

Using an AI assistant for this: it is good at breadth — give it your drawing and it will list things you missed. It does not know which of your data is sensitive, what your rules are, or what you promised anyone. It brings the checklist. You bring the judgment.

Next time: the same four questions, pointed at the part of Brightline that contains a language model — and why “send instructions and data separately” is the one fix that doesn't transfer.

## Where to Read More

## If you read one thing

Adam Shostack, *Threat Modeling: Designing for Security*. Chapter 1 is enough to change how you look at a design.

|                                                                                                                              | Before next session Simon Willison, “The lethal trifecta for AI agents.” Short, not academic, and it sets up Lecture 2. simonwillison.net |
|------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| Course text                                                                                                                  | Courses this module draws on                                                                                                              |
| Sommerville, Software Engineering, 10th ed. — security engineering chapters.                                                 | University of Washington — AI Programming Tools. courses.cs.washington.edu                                                                |
| Practical references, for when you're building                                                                               | University of Virginia — Software Engineering with LLMs. cs.virginia.edu                                                                  |
| OWASP Cheat Sheet Series — a widely used industry collection of short, practical security guides. cheatsheetseries.owasp.org | University of Maryland — AI-Assisted Programming. cs.umd.edu Carnegie Mellon — AI-Based Developer Tools.                                  |
| Django security documentation. docs.djangoproject.com                                                                        | ai-developer-tools.github.io                                                                                                              |