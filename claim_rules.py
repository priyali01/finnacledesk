"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Normalize the claim's vendor name for comparison
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor by collapsing spaces and converting to uppercase."""
        return " ".join(vendor.split()).upper()
    
    normalized_vendor = normalize_vendor(claim["vendor"])
    
    # Step 3: Build the duplicate detection set from earlier_claims
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_vendor_norm = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((earlier_vendor_norm, earlier_date))
    
    # Step 4: Check FIN-001 (meal limit by grade)
    grade = claim["grade"].strip() if claim["grade"] else ""
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is not None:
        fin001_passed = claim["amount"] <= limit
        fin001_checked = f"₹{claim['amount']:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        grade_display = f"'{grade}'" if grade else "unknown"
        fin001_checked = f"Grade {grade_display} has no meal limit in the rules"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: Check FIN-003 (30-day deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"Expense from {expense_date} is {age_days} days old (limit: {max_age})"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 6: Check FIN-008 (duplicate detection)
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"Duplicate found: {claim['vendor']} on {expense_date}"
    else:
        fin008_checked = f"No duplicate: {claim['vendor']} on {expense_date}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 7: Determine the decision based on all three checks
    checks = [fin001_check, fin003_check, fin008_check]
    
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or unknown grade goes to manager
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8: Return the result dictionary
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
