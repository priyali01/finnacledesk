# Module 4 Requirements: Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. This function applies three financial rules in plain Python — no AI, no files, no database — so the decision cannot be manipulated by text printed on a receipt.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500. If the grade is unknown or has no limit in the rules, send to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most 30 days before today. Calculate age as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check for duplicate claims (FIN-008)
Refuse if an earlier claim has the same vendor and expense date. Normalize vendor names by collapsing multiple spaces to one and comparing case-insensitively. Build a set of `(normalized_vendor, date)` pairs once from earlier_claims for fast lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision with rule checks
Return a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list of all three rule checks). Each check records the rule_id, name, what was checked (human-readable), and whether it passed.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

### FR5: Rule priority
Check all three rules in order and record each result. If multiple rules fail, the decision priority is: duplicate (FIN-008) first, then deadline (FIN-003). Anything not clearly approved goes to manager review, never to automatic approval.

**Test:** `test_a_duplicate_wins_over_the_deadline`

## Guardrails

**G1: Pure function design.** `decide_claim()` has no side effects: no AI calls, no file reads, no database queries, no system clock access. Everything it needs arrives as arguments. This makes the function impossible to fool and easy to test.

**G2: Conservative approval.** Only claims that clearly pass all three rules are approved with decided_by "AUTO-001". Any uncertainty (unknown grade, over limit, edge case) goes to "manager_review" with an empty decided_by, never to approval.

**G3: Date comparison uses date objects.** The expense_date string is parsed to `datetime.date` and compared using date arithmetic, never as text. This prevents errors from different date formats or string sorting.

**G4: Vendor normalization is consistent.** Normalize vendor names by stripping spaces, collapsing internal runs of spaces to single spaces, and converting to uppercase. The same normalization applies to the claim's vendor and all earlier vendors, so "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match.

## How Each Requirement Will Be Tested

1. **Unit tests in `tests/test_module4.py`:** Eleven tests cover all three rules, edge cases (at limit, one over limit, unknown grade, 30 vs 31 days, same vendor different date), rule priority, and check structure. Run with `uv run pytest tests/test_module4.py`.

2. **Full test suite:** `uv run pytest` confirms the new code doesn't break earlier modules.

3. **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it. The result must show "Approved automatically (AUTO-001)".

4. **Code quality:** `uv run check.py` verifies formatting, type hints, and docstrings.
