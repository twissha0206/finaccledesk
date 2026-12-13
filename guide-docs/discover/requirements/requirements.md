# Module 4: Requirements for decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` that decides whether a confirmed expense claim should be approved, refused, or sent to a manager for review. The decision is made in pure Python code with no AI calls, so it cannot be fooled by instructions printed on receipts.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim at or under the limit passes. A claim over the limit, or when the grade has no known limit, goes to manager review (not approval).

**Test:** Compare the claim amount to `rules["meal_limit"][grade]`. If the grade is not in the dictionary or the amount exceeds the limit, the check fails.

### FR2: Check 30-day deadline (FIN-003)
The function checks that the expense date is at most `max_age_days` old (30 days). An expense exactly 30 days old passes; 31 days or older is refused by FIN-003.

**Test:** Calculate `(today - expense_date).days`. If the result is greater than `rules["max_age_days"]`, the check fails and the claim is refused with `decided_by = "FIN-003"`.

### FR3: Detect duplicate claims (FIN-008)
The function refuses a claim if an earlier claim from the same employee has the same vendor and expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA".

**Test:** Build a set of normalized `(vendor, date)` pairs from `earlier_claims` once at the start. For each claim, normalize its vendor and check if the pair exists in the set. If found, refuse with `decided_by = "FIN-008"`.

### FR4: Return structured decision
The function returns a dictionary with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" for approved, "FIN-003" or "FIN-008" for refused, "" for manager review
- `checks`: a list of three check dictionaries in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean)

**Test:** Verify the return dictionary structure matches what `claim_decision.decide()` expects and what the locked tests assert.

## Guardrails

### GR1: Pure function, no side effects
The function makes no AI calls, reads no files, accesses no database, and reads no system clock. All inputs arrive as arguments, making it easy to test and impossible to trick with printed text.

**Enforced by:** Function signature requires all data as parameters. No imports of `genai`, file I/O, `claims_store`, or datetime's `now()`.

### GR2: Fail-safe to manager review
When a decision is unclear (grade not on the rule card, amount over the limit), the function sends the claim to `manager_review`, never to approval. Only claims that clearly pass all three rules are approved.

**Enforced by:** Decision logic checks all three rules; approval requires all three to pass. Any failing check for FIN-001 results in `manager_review`, not `approved`.

### GR3: Precedence when multiple rules fail
If both FIN-008 (duplicate) and FIN-003 (deadline) fail, the duplicate takes precedence: return `decided_by = "FIN-008"`. If only FIN-001 (meal limit) fails, return `manager_review` with empty `decided_by`.

**Enforced by:** Decision logic checks duplicate first, then deadline, then determines approval only if all pass.

## How Requirements Are Tested

- **Unit tests** (`tests/test_module4.py`): 11 locked tests covering approval, refusal, boundary cases, precedence, and check structure.
- **Integration test**: Filing RC-14.png as employee E012 results in automatic approval (AUTO-001).
- **Code review** (`uv run check.py`): Verifies no hardcoded secrets, correct formatting, and type hints.

All tests run against the pure Python function with no database or AI calls, confirming the logic works as specified.
