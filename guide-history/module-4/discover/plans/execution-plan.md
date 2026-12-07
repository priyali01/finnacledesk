# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three rule checks and decision logic. This is the only application file that changes.

**Changes:**
- Parse the expense_date string to a date object
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age in days and compare against max_age_days (30)
- Check FIN-008: build a set of normalized (vendor, date) pairs from earlier_claims, then check if the current claim is in that set
- Build the checks list with all three rule results
- Determine the decision: "refused" if duplicate or late, "manager_review" if over limit or unknown grade, "approved" only if all three pass
- Return the result dict with decision, decided_by, and checks

## Tests to Run

### 1. Module 4 unit tests
Run `uv run pytest tests/test_module4.py` to verify all eleven tests pass. These are locked tests that cover:
- Claims that pass all three rules
- Meal limits by grade (at limit, over limit, different grades, unknown grade)
- Deadline (30 days passes, 31 days fails)
- Duplicates (same vendor and date, same vendor different date)
- Rule priority (duplicate wins over deadline)
- Check structure (each check has what was compared)

### 2. Full test suite
Run `uv run pytest` to confirm the change doesn't break earlier modules.

### 3. End-to-end test
Run the receipt flow with RC-14.png:
- `uv run ask.py --receipt receipts/RC-14.png --as E012` (reads and shows the receipt)
- `uv run ask.py "Yes, file it" --as E012` (files the claim, should show "Approved automatically (AUTO-001)")

### 4. Code quality check
Run `uv run check.py` to verify formatting, type hints, and docstrings.

## What We Will NOT Do

- **No changes to other files:** The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) and the locked test file (`tests/test_module4.py`) remain unchanged.
- **No new features:** Only implement the three rules as specified. No additional validation, no new rule types, no configuration options.
- **No external dependencies:** Use only Python standard library (datetime module). No new packages.
- **No AI or database access inside decide_claim():** The function stays pure, taking all inputs as arguments.

## Work Breakdown

This is one unit of work: implementing `decide_claim()` with the three rules. The function is about 60-80 lines including comments and the checks list construction.
