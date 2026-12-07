# Module 4 Requirements Verification Questions

## Question 1: Date comparison for the 30-day deadline
When comparing the expense date against today to check if the claim is at most 30 days old, should:

**A. Include both the expense date and today in the count** (e.g., expense on Nov 9, today Dec 9 = 31 days counting both endpoints, so it fails)  
**B. Count only the days between** (e.g., expense on Nov 9, today Dec 9 = 30 days difference, so it passes) ⭐ **Recommended**  
C. Use a different calculation method  
D. Other (please describe)

**Why B:** The test shows `expense_date="2026-11-09"` with `TODAY = date(2026, 12, 9)` should pass, which is exactly 30 days difference. This matches how timelines are typically calculated in business rules.

[Answer]: B

---

## Question 2: Vendor normalization for duplicate detection
When comparing vendor names, should we:

**A. Strip leading/trailing spaces, collapse multiple spaces to one, and compare case-insensitively** ⭐ **Recommended**  
B. Only remove leading/trailing spaces and compare case-insensitively  
C. Apply additional normalization (remove punctuation, etc.)  
D. Other (please describe)

**Why A:** The test shows `"Cafe  Aroma "` (with extra spaces) should match `"CAFE AROMA"`. This requires collapsing internal spaces and case-insensitive comparison.

[Answer]: A

---

## Question 3: Order of rule checking when multiple rules fail
If a claim is both a duplicate and past the deadline, which rule's refusal should be reported?

**A. FIN-008 (duplicate) takes priority** ⭐ **Recommended**  
B. FIN-003 (deadline) takes priority  
C. Report both  
D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that when both rules fail, the decided_by should be "FIN-008".

[Answer]: A

---

## Question 4: Handling unknown or missing grade
When the employee's grade is empty, unknown, or not in the meal_limit rules, should we:

**A. Send to manager_review with an empty decided_by** ⭐ **Recommended**  
B. Refuse the claim  
C. Treat it as grade "1" (lowest limit)  
D. Other (please describe)

**Why A:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` and the rule "anything not clearly fine goes to manager_review, never to approval" make this clear. The check should still record what was attempted.

[Answer]: A

---

## Assumptions

1. **Date parsing:** The expense_date in the claim dict is already a string in "YYYY-MM-DD" format, which we'll parse to datetime.date for comparison.

2. **Earlier claims format:** The earlier_claims list contains dicts with at least "vendor" and "expense_date" keys, as shown in the test fixtures.

3. **Check structure:** Each check in the returned checks list must include rule_id, name, checked (a human-readable description of what was compared), and passed (boolean).

4. **Rule execution:** All three rules are always checked and recorded in the checks list, even if one fails. The decision logic determines which failure (if any) is reported in decided_by.

5. **Amount comparison:** The amount in the claim is already a number (float or int), not a string requiring parsing.
