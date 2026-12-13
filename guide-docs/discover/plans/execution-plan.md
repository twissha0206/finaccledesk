# Module 4: Execution plan

## File to change

**`claim_rules.py`** — Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

## Implementation steps

1. **Parse and normalize the claim data**
   - Parse `claim["expense_date"]` as a `date` object using `date.fromisoformat()`
   - Extract `claim["grade"]`, `claim["amount"]`, and `claim["vendor"]`

2. **Build the duplicate detection set**
   - Create a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims`
   - Normalize each vendor: convert to lowercase and collapse whitespace with `" ".join(vendor.strip().lower().split())`

3. **Check FIN-001: Meal limit by grade**
   - Look up `rules["meal_limit"].get(grade)`
   - If the grade has no limit, or amount exceeds the limit, mark the check as failed
   - Record what was compared: the amount, the limit (or "no limit"), and the grade

4. **Check FIN-003: 30-day deadline**
   - Calculate `age_days = (today - expense_date).days`
   - If `age_days > rules["max_age_days"]`, mark the check as failed
   - Record what was compared: the expense date, today's date, and the age in days

5. **Check FIN-008: Duplicate detection**
   - Normalize the claim's vendor the same way
   - Check if `(normalized_vendor, expense_date)` exists in the duplicate set
   - Record what was compared: the vendor, the date, and whether a match was found

6. **Determine the decision**
   - If FIN-008 failed (duplicate): return "refused" with `decided_by = "FIN-008"`
   - Else if FIN-003 failed (late): return "refused" with `decided_by = "FIN-003"`
   - Else if all three passed: return "approved" with `decided_by = "AUTO-001"`
   - Otherwise (FIN-001 failed): return "manager_review" with `decided_by = ""`

7. **Return the structured result**
   - Build the checks list with all three rules in order
   - Return `{"decision": ..., "decided_by": ..., "checks": [...]}`

## Tests to run

After implementation:
1. `uv run pytest tests/test_module4.py` — the 11 locked tests for `decide_claim()`
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test for automatic approval
4. `uv run check.py` — code quality and secret detection

## What we will not do

- We will not add type hints (they are already in the function signature)
- We will not add extra validation for malformed inputs (the given code guarantees the shape)
- We will not add logging (this is a pure function)
- We will not add any extra test files unless tests fail and we need to debug
- We will not change any other files besides `claim_rules.py`
