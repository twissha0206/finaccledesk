# Module 5: Execution Plan

## Files to Change

### links.py
Fill in the four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib`
   - Convert payload to UTF-8 bytes
   - Create HMAC-SHA256 signature using the key
   - Return as 64 lowercase hex characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Sign that payload using `sign()`
   - Return `payload.signature`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Validate structure: split on dots, check exactly 4 parts
   - Validate each part: claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is 64 hex characters
   - If invalid structure, return `("invalid", "", "")`
   - Recompute signature on first three parts and compare with `hmac.compare_digest()` (never `==`)
   - If signature mismatch, return `("invalid", "", "")`
   - Parse expiry as int and check if `now >= expiry`
   - If expired, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check `cursor.rowcount`: return `True` if 1 (first click), `False` if 0 (already decided)
   - Don't commit (approvals.py owns the transaction)

## Tests to Run

### Module 5 tests (locked)
Run `uv run pytest tests/test_module5.py` to verify:
- Signature is HMAC-SHA256 in hex
- Good links work
- Changed letters are refused
- Links signed with another key are refused
- Badly formed tokens are refused
- Expired links are refused
- First click records the decision
- Second click changes nothing
- Claims not waiting are never changed

### All tests
Run `uv run pytest` to ensure earlier modules still pass.

### Manual tests
- `uv run approvals.py list` - show waiting claims with links
- `uv run approvals.py decide "<link>"` - record decision
- `uv run check.py` - all checks pass

## What Will Not Be Done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- No new web routes or pages (the manager pages already exist)
- No changes to how the secret key is created or stored (approvals.py handles this)
- No logging or printing of the secret key
- No extra test file needed (the locked tests cover all requirements completely)
