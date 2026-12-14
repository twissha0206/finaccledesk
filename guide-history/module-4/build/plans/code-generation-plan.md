# Module 4: Code generation plan

## File: claim_rules.py

### Step 1: Parse claim data and extract values
- [x] Parse `claim["expense_date"]` to a `date` object using `date.fromisoformat()`
- [x] Extract `grade`, `amount`, and `vendor` from the claim dict
- [x] Store expense_date as a date object for comparison

### Step 2: Build the duplicate detection set
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses whitespace
- [x] Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] Use set comprehension for efficiency: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`

### Step 3: Check FIN-001 (Meal limit)
- [x] Look up the limit: `limit = rules["meal_limit"].get(grade)`
- [x] Determine if the check passes: `passed = limit is not None and amount <= limit`
- [x] Build the "checked" string showing the amount, limit (or "no limit for grade"), and grade
- [x] Create the check dict: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": bool}`

### Step 4: Check FIN-003 (30-day deadline)
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Determine if the check passes: `passed = age_days <= rules["max_age_days"]`
- [x] Build the "checked" string showing the expense date, age in days, and the limit
- [x] Create the check dict: `{"rule_id": "FIN-003", "name": "Deadline", "checked": "...", "passed": bool}`

### Step 5: Check FIN-008 (Duplicate detection)
- [x] Normalize the claim's vendor using the helper function
- [x] Check if `(normalized_vendor, expense_date)` is in the duplicate set
- [x] Determine if the check passes: `passed = pair not in duplicate_set`
- [x] Build the "checked" string showing the vendor and date
- [x] Create the check dict: `{"rule_id": "FIN-008", "name": "Duplicate check", "checked": "...", "passed": bool}`

### Step 6: Build the checks list
- [x] Create a list containing the three check dicts in order: `[fin001_check, fin003_check, fin008_check]`

### Step 7: Determine the decision and decided_by
- [x] Check if FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (late): `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Otherwise (FIN-001 failed or unclear): `decision = "manager_review"`, `decided_by = ""`

### Step 8: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`
