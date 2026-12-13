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
    # Step 1: Parse claim data and extract values
    expense_date = date.fromisoformat(claim["expense_date"])
    grade = claim["grade"]
    amount = float(claim["amount"])
    vendor = claim["vendor"]
    
    # Step 2: Build the duplicate detection set
    def _normalize_vendor(v: str) -> str:
        """Normalize vendor name: lowercase and collapse whitespace."""
        return " ".join(v.strip().lower().split())
    
    duplicate_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 3: Check FIN-001 (Meal limit)
    limit = rules["meal_limit"].get(grade)
    fin001_passed = limit is not None and amount <= limit
    if limit is not None:
        fin001_checked = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_checked = f"₹{amount:,.2f}, no limit for grade {repr(grade)}"
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 (30-day deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{expense_date} is {age_days} days old (limit: {max_age} days)"
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 (Duplicate detection)
    normalized_vendor = _normalize_vendor(vendor)
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    fin008_checked = f"{vendor}, {claim['expense_date']}" + (" (duplicate found)" if is_duplicate else " (no duplicate)")
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 6: Build the checks list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 7: Determine the decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
