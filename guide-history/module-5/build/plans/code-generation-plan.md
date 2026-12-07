# Code Generation Plan — Module 5

## Implementation steps for `links.py`

### Step 1: Add required imports
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py
- [x] Place imports after the docstring, before the existing `import sqlite3`

### Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError()` line
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest in lowercase: `.hexdigest()`
- [x] Verify output is exactly 64 characters long (SHA256 = 32 bytes = 64 hex chars)

### Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError()` line
- [x] Build the payload by joining the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [x] Verify format is `claim_id.decision.expires_at.signature` with exactly 4 parts

### Step 4: Implement `check_token()` function
- [x] Remove the `raise NotImplementedError()` line
- [x] Handle empty or None tokens: return `("invalid", "", "")` immediately
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check there are exactly 4 parts: if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using regex or manual check
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and convert to int (catch ValueError)
- [x] Validate signature is exactly 64 hexadecimal characters (all in '0123456789abcdef')
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Compute the expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)` (NOT `==`)
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expiry_int`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError()` line
- [x] Execute a single UPDATE statement with parameterized query
- [x] SQL: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Store the cursor result: `cursor = conn.execute(sql, params)`
- [x] Check row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
- [x] Do NOT call `conn.commit()` - the caller owns the transaction

### Step 6: Run Module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass, particularly:
  - `test_the_signature_is_hmac_sha256_in_hex`
  - `test_a_good_link_works`
  - `test_a_changed_letter_is_refused`
  - `test_a_link_signed_with_another_key_is_refused`
  - `test_a_badly_formed_token_is_refused`
  - `test_an_expired_link_is_refused`
  - `test_the_first_click_records_the_decision`
  - `test_a_second_click_changes_nothing`
  - `test_a_claim_that_is_not_waiting_is_never_changed`
- [x] If any test fails, debug and fix before proceeding

### Step 7: Run all tests
- [x] Execute `uv run pytest` to run all module tests
- [x] Verify no regressions in earlier modules
- [x] Quote the summary line showing all tests passed

### Step 8: Manual testing with approvals.py
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify output is "Decision recorded: approved"
- [x] Run the same command again and verify output is "Decision already recorded"

### Step 9: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Quote the output showing PASS for each line

## Critical implementation notes

**Timing-safe comparison:** Step 4 must use `hmac.compare_digest()` for signature comparison. Using `==` would leak timing information about how many characters match, enabling timing attacks.

**Atomic update:** Step 5 must use a single UPDATE with the WHERE clause including both conditions. A separate read-then-write pattern would create a race condition where two simultaneous clicks could both see the status as 'manager_review' and both write.

**No commit:** Step 5 must NOT call `conn.commit()`. The caller (`approvals.py`'s `decide()` function) manages the transaction and needs to coordinate the commit with its own updates to the `approval_requests` table.

**Validation order:** Step 4 validates in this order: form → signature → expiry. This avoids wasting CPU on cryptographic operations for obviously invalid input.
