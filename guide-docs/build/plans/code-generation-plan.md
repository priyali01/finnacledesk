# Module 4 Code Generation Plan

## Implementation Steps for `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Parse the expense_date string to a datetime.date object for date arithmetic
  - Import datetime at the top if not already present
  - Parse claim["expense_date"] using `datetime.strptime()` or `date.fromisoformat()`

- [x] **Step 2:** Normalize the claim's vendor name for comparison
  - Strip leading/trailing spaces
  - Collapse multiple internal spaces to single spaces using split/join or regex
  - Convert to uppercase for case-insensitive comparison

- [x] **Step 3:** Build the duplicate detection set from earlier_claims
  - Create a set of (normalized_vendor, date) tuples
  - For each earlier claim: normalize its vendor, parse its date, add the tuple to the set
  - This happens once before checking, making each duplicate check O(1)

- [x] **Step 4:** Check FIN-001 (meal limit by grade)
  - Look up the employee's grade in rules["meal_limit"]
  - If grade not found or empty, the check fails (goes to manager review)
  - Compare claim["amount"] <= limit
  - Create check dict: rule_id "FIN-001", name, checked string showing the comparison, passed boolean

- [x] **Step 5:** Check FIN-003 (30-day deadline)
  - Calculate age: (today - expense_date).days
  - Check if age <= rules["max_age_days"]
  - Create check dict: rule_id "FIN-003", name, checked string showing dates and age, passed boolean

- [x] **Step 6:** Check FIN-008 (duplicate detection)
  - Build the tuple (normalized_vendor, expense_date)
  - Check if it exists in the earlier_claims set
  - If found, it's a duplicate and the check fails
  - Create check dict: rule_id "FIN-008", name, checked string, passed boolean

- [x] **Step 7:** Determine the decision based on all three checks
  - If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
  - Else if FIN-003 failed (deadline): decision = "refused", decided_by = "FIN-003"
  - Else if FIN-001 failed (over limit or unknown grade): decision = "manager_review", decided_by = ""
  - Else all three passed: decision = "approved", decided_by = "AUTO-001"

- [x] **Step 8:** Return the result dictionary
  - Return {"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}
  - The checks list contains all three checks in order: FIN-001, FIN-003, FIN-008

- [x] **Step 9:** Remove the NotImplementedError line
  - Delete the `raise NotImplementedError(...)` placeholder

## Notes

- **Date parsing:** Use `date.fromisoformat(claim["expense_date"])` since the format is guaranteed to be "YYYY-MM-DD"
- **Vendor normalization:** `" ".join(vendor.split()).upper()` collapses spaces and uppercases in one line
- **Check messages:** Make the "checked" strings helpful for debugging, e.g., "₹2,501 against limit ₹2,500 for grade 3" or "Expense from 2026-11-08 is 31 days old (limit: 30)"
- **Conservative logic:** When in doubt (empty grade, missing limit), fail toward manager review, not approval
