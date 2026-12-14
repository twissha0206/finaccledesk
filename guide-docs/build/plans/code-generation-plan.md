# Module 5: Code Generation Plan

## Step 1: Import required modules at the top of links.py
- [x] Add `import hmac` and `import hashlib` after the existing `import sqlite3`

## Step 2: Implement sign() function
- [x] Convert payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get digest as hex: `.hexdigest()`
- [x] Return the 64-character lowercase hex string

## Step 3: Implement make_token() function
- [x] Build payload from first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token() function - structure validation
- [x] Strip whitespace and split token on dots: `token.strip().split(".")`
- [x] Check exactly 4 parts, return `("invalid", "", "")` if not
- [x] Unpack into `claim_id, decision, expiry_str, signature`
- [x] Validate claim_id matches pattern `EXP-\d+` using regex or manual check
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 hex characters (all in `0123456789abcdef`)
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() function - signature verification
- [x] Build expected payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected_sig)` (never `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() function - expiry check
- [x] Convert expiry_str to int: `expiry = int(expiry_str)`
- [x] Check if `now >= expiry` (at or after expiry time)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 7: Implement record_decision() function
- [x] Execute UPDATE with WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` if 0
- [x] Don't call `conn.commit()` (approvals.py owns the transaction)

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module5.py` - all tests pass
- [x] Run `uv run pytest` - all earlier tests still pass
- [x] Run `uv run check.py` - all checks pass

## Step 9: Manual verification
- [x] Run `uv run approvals.py list` - shows waiting claim with Approve and Reject links
- [x] Run `uv run approvals.py decide "<approve link>"` - prints "Decision recorded: approved"
- [x] Run same command again - prints "Decision already recorded"
