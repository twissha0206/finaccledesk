# Module 5: Requirements

## Goal
Fill in four functions in `links.py` to create signed approval links for the manager and enforce "first click wins" when recording decisions. A link carries an HMAC-SHA256 signature that prevents forgery, and the database prevents double-decisions even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (as UTF-8 bytes) using the key, written as 64 lowercase hexadecimal characters.

**How tested:** `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` checks the signature matches a known HMAC-SHA256 value and that different payloads and keys produce different signatures.

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` returns `claim_id.decision.expires_at.signature`, where the signature is the result of signing the first three parts joined by dots.

**How tested:** `test_a_good_link_works` checks the token has the right structure and that `check_token()` accepts it.

### FR3: Validate a token
`check_token(token, key, now)` validates the token and returns `(outcome, claim_id, decision)`:
- **outcome = "invalid"** if the token's form is wrong (not four dot-separated parts; claim ID doesn't match `EXP-\d+`; decision isn't "approve" or "reject"; expiry isn't 1-12 digits; signature isn't 64 hex characters) or the signature doesn't match. Return `("invalid", "", "")`.
- **outcome = "expired"** if `now >= expires_at` (at or after the expiry). Return `("expired", claim_id, decision)`.
- **outcome = "ok"** otherwise. Return `("ok", claim_id, decision)`.

**How tested:** `test_a_changed_letter_is_refused` checks that changing any part makes the token invalid; `test_a_badly_formed_token_is_refused` checks structure validation; `test_an_expired_link_is_refused` checks expiry logic including the `now == expiry` edge case.

### FR4: Record the manager's decision once
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'`, but only if the claim is still `'manager_review'`. Return `True` if this click was first (one row changed), `False` if someone already decided (zero rows changed).

**How tested:** `test_the_first_click_records_the_decision` checks the first click returns `True` and updates the row; `test_a_second_click_changes_nothing` checks the second click returns `False` and leaves the status unchanged; `test_a_claim_that_is_not_waiting_is_never_changed` checks a claim with another status is never touched.

## Guardrails

### GR1: Links cannot be forged or altered
**What must never happen:** An attacker changes the claim ID, decision, or expiry in a link, or creates a valid link without the secret key.

**How code enforces it:** The signature is HMAC-SHA256 over the first three parts (`claim_id.decision.expires_at`), made with a secret key in `data/approval.key` that only the desk holds. Changing any character in those three parts breaks the signature. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()` (never `==`), so the time taken doesn't reveal how much of a forged signature matched. A forged or altered token returns `("invalid", "", "")`.

**How tested:** `test_a_changed_letter_is_refused` changes one character in each part and verifies the token is invalid; `test_a_link_signed_with_another_key_is_refused` checks a token signed with a different key is refused.

### GR2: Only the first decision counts
**What must never happen:** Two clicks (Approve then Reject, or Reject twice, or both at the same moment) both record a decision, leaving the claim's status uncertain.

**How code enforces it:** `record_decision()` uses one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks the status is still `'manager_review'`, so only one UPDATE can change it; the second finds zero matching rows. The function checks the row count (`cursor.rowcount`) and returns `True` if 1, `False` if 0. There is no separate read first, which would create a gap where two clicks could both read "waiting" before either writes.

**How tested:** `test_a_second_click_changes_nothing` calls `record_decision()` twice with different statuses; the first returns `True` and the row changes, the second returns `False` and the row stays as the first left it.

### GR3: The secret key stays secret
**What must never happen:** The key is printed to the terminal, written to a log file, or committed to version control.

**How code enforces it:** The key lives in `data/approval.key`, which is already in `.gitignore`. `approvals.py` creates it (once) and loads it; `links.py` only receives the key as a function argument and never prints, logs, or returns it. `record_decision()` doesn't commit, so a test calling it alone can't accidentally write the key to disk. `approvals.py` owns the transaction and commits after recording the decision in its own table (`approval_requests`).

**How tested:** Manual check at Finish runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (finds API keys) and `git check-ignore data/approval.key` (confirms it's ignored). The module's tests never print the key; they use a test key `b"k" * 32`.
