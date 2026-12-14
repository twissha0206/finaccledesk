# Module 5: Requirement Verification Questions

## Question 1: Token structure validation
When validating a token's structure before checking its signature, what parts must be verified?

**Options:**
- A) Only check that the token has exactly three dots (four parts total)
- B) Check the claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is exactly 64 hex characters **(Recommended)**
- C) Only check that the signature is 64 characters long
- D) Check the parts but accept any decision word, not just approve/reject
- E) Other (please describe)

**Why B:** The docstring for `check_token()` lists the exact form: claim IDs like EXP-0035, decision is approve or reject, expiry is digits, signature is 64 hex. Validating each part before the expensive signature check catches malformed tokens early.

[Answer]: B

---

## Question 2: Handling expired links
When a link's expiry time equals the current time (`now == expiry`), should it be treated as expired or still valid?

**Options:**
- A) Still valid; only expire when `now > expiry`
- B) Expired; treat `now >= expiry` as expired **(Recommended)**
- C) Ask the user to try again
- D) Extend the expiry by one second
- E) Other (please describe)

**Why B:** The docstring says "now is at or after the expiry" means expired. Using `>=` prevents the edge case where a link used at exactly its expiry second might be accepted.

[Answer]: B

---

## Question 3: Signature comparison timing
The rules say to use `hmac.compare_digest()` instead of `==`. What security property does this provide?

**Options:**
- A) It makes the comparison faster
- B) It prevents timing attacks: comparing byte-by-byte with `==` can leak how much of a forged signature matched through the time taken **(Recommended)**
- C) It automatically converts between string and bytes
- D) It logs failed comparisons for security audits
- E) Other (please describe)

**Why B:** A timing attack measures how long a comparison takes. Standard `==` can exit early when it finds the first wrong character, so an attacker trying different signatures can tell which got more characters right. `hmac.compare_digest()` takes constant time regardless of where the difference is.

[Answer]: B

---

## Question 4: Database "first click wins" strategy
How should `record_decision()` ensure only the first click records a decision, even if two requests arrive at the exact same moment?

**Options:**
- A) Read the current status, check if it's `manager_review`, then update it
- B) Use one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'` and check if the row count is 1 **(Recommended)**
- C) Lock the entire claims table, read, then write
- D) Use a transaction with SERIALIZABLE isolation
- E) Other (please describe)

**Why B:** The rules say "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`". SQLite's row-level locking means only one UPDATE can change a row from `manager_review` to something else; the second one finds no matching row (status already changed) and returns row count 0. Reading first creates a race: both reads could see `manager_review` before either writes.

[Answer]: B

---

## Assumptions

1. **The token format is fixed:** `claim_id.decision.expiry.signature`, exactly four parts separated by dots. The signature is always lowercase hex.

2. **Only valid decisions are "approve" and "reject":** The docstring and tests show these two values; `check_token()` rejects anything else.

3. **Expiry is in seconds since 1970 (Unix time, UTC):** The docstring comment and `approvals.py` use `int(...timestamp())`.

4. **Invalid tokens return empty strings for claim_id and decision:** The docstring says 'For "invalid", return "" for claim_id and decision'. For "expired", we return the actual claim_id and decision (the signature was valid, just too old).

5. **The key is raw bytes, the payload is UTF-8:** `sign()` says "payload (as UTF-8) with key" and the key type is `bytes`.

6. **`record_decision()` sets `decided_by` to 'manager':** The docstring says "set status to new_status and decided_by to 'manager'", matching what `approvals.py` expects.
