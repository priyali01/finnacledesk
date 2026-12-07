# Requirements Verification Questions — Module 5

Before writing the requirements, I need to verify a few details about the implementation:

---

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token be considered expired when `now == expires_at`, or only when `now > expires_at`?

**Options:**
- A. Expired when `now >= expires_at` (at or after the expiry time)
- B. Expired only when `now > expires_at` (strictly after the expiry time)
- C. Use a grace period (e.g., expired when `now > expires_at + 60`)
- D. Other (please describe)

**Recommended:** A — The docstring says "expired (now is at or after the expiry)" and the locked test confirms this with `assert check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A

---

## Question 2: Token validation order
When validating a token in `check_token()`, in what order should we check the conditions?

**Options:**
- A. Form → Signature → Expiry (reject malformed tokens before doing any cryptographic work)
- B. Signature → Form → Expiry (verify authenticity first)
- C. Expiry → Form → Signature (fastest rejection for old links)
- D. Other (please describe)

**Recommended:** A — Check form first (cheapest), then signature (cryptographic work), then expiry. This avoids wasting CPU on malformed input.

[Answer]: A

---

## Question 3: Claim ID validation pattern
Should `check_token()` validate that the claim_id strictly matches the pattern `EXP-\d+`, or accept any claim_id that appears in a well-formed token?

**Options:**
- A. Strictly validate `EXP-\d+` as stated in the docstring ("claim IDs look like EXP-0035")
- B. Accept any non-empty string as a claim_id
- C. Only check that it's not empty, but don't enforce the pattern
- D. Other (please describe)

**Recommended:** A — The docstring explicitly says "claim IDs look like EXP-0035" as part of wrong form detection. The TOKEN_PATTERN in `approvals.py` also enforces this: `r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})"`.

[Answer]: A

---

## Question 4: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only tokens?

**Options:**
- A. Return `("invalid", "", "")` immediately
- B. Try to parse them and let the form check catch them
- C. Strip whitespace first, then validate
- D. Other (please describe)

**Recommended:** A — The locked test includes `check_token("", KEY, NOW) == ("invalid", "", "")`, so empty strings should be caught early.

[Answer]: A

---

## Question 5: Database atomicity in record_decision
The docstring says "approvals.py runs this inside its own transaction" and tells us not to commit. Should `record_decision()` start its own nested transaction or just execute the UPDATE?

**Options:**
- A. Just execute the UPDATE; the caller manages the transaction
- B. Use a SAVEPOINT for nested transaction control
- C. Use BEGIN...COMMIT internally despite the docstring
- D. Other (please describe)

**Recommended:** A — The docstring is clear: don't commit, the caller owns the transaction. Looking at `approvals.py`'s `decide()` function, it sets `isolation_level = None` and manually manages BEGIN/COMMIT/ROLLBACK, so we just execute our UPDATE within that transaction.

[Answer]: A

---

## Assumptions

Based on the code review, I'm making these assumptions:

1. **HMAC encoding**: The payload to sign should be encoded as UTF-8 before hashing, as stated in the `sign()` docstring.

2. **Signature format**: The signature must be lowercase hexadecimal, as confirmed by the test `assert all(c in "0123456789abcdef" for c in sign("a", KEY))`.

3. **Token parts**: A token has exactly 4 parts separated by dots: `claim_id.decision.expires_at.signature`.

4. **Valid decisions**: Only "approve" and "reject" are valid decision values, as shown in the TOKEN_PATTERN and DECISIONS dict in `approvals.py`.

5. **Expiry format**: The expiry must be 1-12 digits (from TOKEN_PATTERN: `\d{1,12}`), representing seconds since Unix epoch.

6. **Signature length**: The signature must be exactly 64 hexadecimal characters (HMAC-SHA256 produces 32 bytes = 64 hex chars).

7. **Case sensitivity**: Decision values and hex digits should be lowercase to match the existing patterns.

8. **Decision recording**: The `decided_by` field should be set to 'manager' when a decision is recorded (as seen in `approvals.py`'s `decide()` function).

Please confirm these assumptions are correct, or let me know if any need adjustment.

---

**Instructions:** Please fill in your answer after each `[Answer]:` marker. For the assumptions section, let me know if all assumptions are correct or if any need changes.
