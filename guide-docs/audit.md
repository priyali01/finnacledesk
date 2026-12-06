# Module 4 Audit Trail

## Start, 2026-12-06T15:40:48Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything extra at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code, tests, and workflow rules. Created guide-state.md and audit.md to track this module's progress.
**Decision:** Starting Module 4 requirements stage.


## Requirements, 2026-12-06T15:58:48Z
**Student said:** "now"
**Done:** Received answers (B, A, A, A - all recommended options). Wrote requirements.md covering the three rules (meal limit by grade, 30-day deadline, duplicate detection), the decision logic, and the four guardrails (pure function, conservative approval, date objects, vendor normalization).
**Decision:** Requirements ready for approval.


## Requirements Approval, 2026-12-06T16:00:04Z
**Student said:** "ohkay go ahead"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.


## Execution Plan, 2026-12-06T16:00:38Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md listing the one file to change (claim_rules.py), the four test commands to run, what we won't do (no changes to given files, no new features), and the work breakdown (one unit of 60-80 lines).
**Decision:** Execution plan ready for approval.


## Execution Plan Approval, 2026-12-06T16:10:32Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan, 2026-12-06T16:11:03Z
**Student said:** (continuing from approval)
**Done:** Wrote code-generation-plan.md with 9 steps: parse date, normalize vendor, build duplicate set, check the three rules, determine decision, return result dict. Each step has a checkbox to tick as it's completed.
**Decision:** Code generation plan ready for approval.


## Code Generation Plan Approval, 2026-12-06T16:12:04Z
**Student said:** "next"
**Done:** Code generation plan approved.
**Decision:** Moving to Code and Test Run stage.


## Code and Test Run, 2026-12-06T16:15:00Z
**Student said:** (continuing from approval)
**Done:** Wrote decide_claim() in claim_rules.py (118 lines). Ran all four test commands. All pass: 11/11 module tests, 43/43 full suite, RC-14 approved with AUTO-001, 8/8 quality checks. Wrote test-report.md with real output quotes.
**Decision:** Code and tests complete, ready for student's done checks and approval.


## Finish, 2026-12-06T16:27:38Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Updated guide-state.md to Finish stage. All success criteria met: 11/11 module tests passed, 43/43 full suite passed, RC-14 approved via ask.py with AUTO-001, 8/8 code quality checks passed. The decide_claim() function implements the three financial rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) in pure Python with no AI, files, or database access, making decisions that cannot be manipulated by printed instructions on receipts.
**Decision:** Ready to stage files, check for keys, and commit.
