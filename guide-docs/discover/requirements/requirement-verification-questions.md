# Module 4: Requirements verification questions

## Question 1: When a grade has no limit on the rule card, should decide_claim send it to manager review or refuse it?

**Options:**
- A. Send to manager_review (recommended)
- B. Refuse with FIN-001
- C. Approve it anyway
- D. Other (please describe)

**Why A is recommended:** Anything "not clearly fine" should go to a person who can investigate, rather than refuse a legitimate expense from an employee whose grade wasn't configured.

**[Answer]:** A

---

## Question 2: When checking for duplicates, should the comparison be case-sensitive for the vendor name?

**Options:**
- A. No, compare ignoring capitals and extra spaces (recommended)
- B. Yes, "Cafe Aroma" and "CAFE AROMA" should be different
- C. Normalize only spaces, keep case sensitivity
- D. Other (please describe)

**Why A is recommended:** The task explicitly says "comparing vendors without regard to capitals or extra spaces" and the test file shows `earlier = [{"vendor": "CAFE AROMA", ...}]` matching `claim(vendor="Cafe  Aroma ")`.

**[Answer]:** A

---

## Question 3: For FIN-003 deadline, if the expense is exactly 30 days old, does it pass or fail?

**Options:**
- A. Pass (30 days passes, 31 fails) (recommended)
- B. Fail (29 days passes, 30 fails)
- C. Pass if 30 or fewer days
- D. Other (please describe)

**Why A is recommended:** The docstring says "max_age_days old passes (30 days passes, 31 fails)" and the test shows `test_thirty_days_old_passes()` and `test_thirty_one_days_old_is_refused_by_fin_003()`.

**[Answer]:** A

---

## Question 4: If multiple rules fail, which decided_by should be returned?

**Options:**
- A. FIN-008 if duplicate, else FIN-003 if late, else "" for manager_review (recommended)
- B. The first rule that failed
- C. All failed rule IDs concatenated
- D. Other (please describe)

**Why A is recommended:** The test `test_a_duplicate_wins_over_the_deadline()` shows a claim that is both duplicate and late returns `decided_by == "FIN-008"`, meaning duplicates take precedence.

**[Answer]:** A

---

## Question 5: Should the checks list include all three rules, or only the ones that were evaluated before a decision?

**Options:**
- A. All three rules, showing which passed and which failed (recommended)
- B. Only the failing rule when refused
- C. Only rules up to the first failure
- D. Other (please describe)

**Why A is recommended:** The test `test_a_claim_that_passes_all_three_rules_is_approved()` checks `assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, meaning all three checks are always present.

**[Answer]:** A

---

## Assumptions

1. **Date comparison:** We'll parse expense_date as a date object using `date.fromisoformat()` and compare it to `today` using date arithmetic.

2. **Vendor normalization:** We'll normalize vendors by converting to lowercase and collapsing whitespace: `" ".join(vendor.strip().lower().split())`.

3. **Check structure:** Each check will have exactly these keys: `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.

4. **Rule order matters:** We evaluate all three rules but respect precedence when multiple fail (duplicate > deadline > over limit).

5. **Amount is always a number:** The claim amount comes as a float or int from the given code, so we don't need to handle string amounts.
