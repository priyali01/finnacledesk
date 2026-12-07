# Requirements — Module 5: Signed Links and First Click Wins

## Goal

Fill in four functions in `links.py` to implement tamper-proof approval links with "first click wins" behavior. This lets managers approve or reject expense claims through secure links that cannot be forged, altered, or used more than once.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
**Function:** `sign(payload: str, key: bytes) -> str`

The function must create an HMAC-SHA256 signature of the payload using the provided key, returning exactly 64 lowercase hexadecimal characters.

**How tested:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` verifies:
- A known payload with a known key produces the expected 64-character hex string
- Different payloads produce different signatures
- Different keys produce different signatures
- All characters are in the range 0-9 and a-f

### FR2: Create signed tokens
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

The function must build a token in the exact format: `claim_id.decision.expires_at.signature`
where the signature covers the first three parts joined by dots.

**How tested:** The locked test `test_a_good_link_works()` verifies:
- The token starts with the claim_id and decision
- It has exactly 4 dot-separated parts
- When validated, it returns "ok" with the correct claim_id and decision

### FR3: Validate token format, signature, and expiry
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

The function must return `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token has wrong form, wrong signature, or any altered character
- `"expired"` if now is at or after the expiry time
- `"ok"` if the token is valid and not expired

For "invalid", claim_id and decision must be empty strings.

**Token form requirements:**
- Claim ID matches pattern `EXP-\d+`
- Decision is "approve" or "reject"
- Expiry is 1-12 digits
- Signature is exactly 64 lowercase hexadecimal characters
- Exactly 4 dot-separated parts

**How tested:**
- `test_a_changed_letter_is_refused()` verifies any altered character makes the token invalid
- `test_a_link_signed_with_another_key_is_refused()` verifies signature checking works
- `test_a_badly_formed_token_is_refused()` verifies form validation catches malformed input
- `test_an_expired_link_is_refused()` verifies expiry boundary: expired when `now >= expires_at`

### FR4: Record decision atomically with first-click-wins
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

The function must record the manager's decision only if the claim is still in `manager_review` status, returning True if this was the first click, False otherwise.

**Implementation constraint:** Use one UPDATE statement with a WHERE clause that includes both `claim_id = ?` AND `status = 'manager_review'`. The row count tells whether this click was first. Must not commit (the caller owns the transaction).

**How tested:**
- `test_the_first_click_records_the_decision()` verifies the first click sets status to the new_status and decided_by to 'manager', returning True
- `test_a_second_click_changes_nothing()` verifies a second click returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims not in manager_review status are never altered

## Guardrails

### G1: Timing-safe signature comparison
**What must never happen:** Signatures must never be compared using `==` or any comparison that leaks timing information about how many characters matched.

**How enforced:** Use `hmac.compare_digest()` for all signature comparisons. This function takes constant time regardless of where the difference occurs, preventing attackers from learning anything about the correct signature through timing measurements.

**Why it matters:** A timing-based attack could gradually reveal the correct signature by measuring how long rejection takes - faster rejections mean fewer matching characters.

### G2: Race-safe decision recording
**What must never happen:** Two simultaneous clicks must never both record decisions. Only the first click counts.

**How enforced:** Use a single UPDATE with WHERE clause `status = 'manager_review'`. When two clicks race, only one can find status still at 'manager_review'; the other finds it already changed and updates zero rows.

**Why it matters:** A read-then-write pattern would let both clicks pass the read check if they happen at the same moment, causing both to write.

### G3: Transaction boundary respect
**What must never happen:** `record_decision()` must never commit the transaction.

**How enforced:** No `conn.commit()` call in `record_decision()`. The function only executes its UPDATE; `approvals.py`'s `decide()` function owns the transaction and coordinates the commit with its own bookkeeping updates.

**Why it matters:** The caller needs to update `approval_requests` table in the same transaction. If we commit early, the claim status and the approval tracking table could become inconsistent.

### G4: Key confidentiality
**What must never happen:** The secret key must never be printed, logged, or committed to version control.

**How enforced:** The key only exists in `data/approval.key` (already in `.gitignore`), and `links.py` never prints or logs it - it only receives it as a function parameter and uses it immediately for HMAC operations.

**Why it matters:** If the key leaks, an attacker can forge valid approval links for any claim.

## Summary

This module delivers four functions that work together: `sign()` creates HMAC-SHA256 signatures, `make_token()` builds signed tokens, `check_token()` validates them with timing-safe comparison, and `record_decision()` enforces first-click-wins with an atomic database update. These functions are called by the existing `approvals.py` to provide the manager with tamper-proof approval links.
