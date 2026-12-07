# Execution Plan — Module 5

## Files to change

### 1. `links.py` — Fill in four functions
**What changes:** Replace the four `raise NotImplementedError()` lines with working implementations.

**Functions to implement:**
- `sign()`: Use `hmac.new()` with SHA256 to create signature, return as hex
- `make_token()`: Join claim_id, decision, expires_at with dots, append signature
- `check_token()`: Parse token, validate form, verify signature with `hmac.compare_digest()`, check expiry
- `record_decision()`: Execute one UPDATE with WHERE clause for claim_id and status='manager_review'

**Imports needed:** Add `import hmac` and `import hashlib` at the top of the file.

## Tests to write

No new tests required. The module uses the locked test file `tests/test_module5.py` which already covers:
- Signature generation correctness
- Token creation and format
- Validation of good tokens
- Rejection of tampered tokens
- Rejection of wrong keys
- Rejection of malformed tokens
- Expiry boundary conditions
- First-click-wins behavior
- Second-click rejection
- Protection of non-waiting claims

## What we will not do

- **Not changing** any given files: `approvals.py`, `approval_pages.py`, `tests/test_module5.py`
- **Not adding** web routes or UI changes (the pages already exist)
- **Not creating** or managing the secret key (handled by `approvals.py`)
- **Not adding** logging or debugging output for the key
- **Not implementing** link expiry storage (handled by `approvals.py`)
- **Not building** the email or notification system for sending links to managers
- **Not adding** retry logic or error messages beyond the three outcomes (ok/invalid/expired)

## Work units

**Unit 1: Implement the four functions in `links.py`**
1. Add imports for `hmac` and `hashlib`
2. Implement `sign()` - HMAC-SHA256 with hex output
3. Implement `make_token()` - format and sign the token
4. Implement `check_token()` - validate form, signature, and expiry
5. Implement `record_decision()` - atomic UPDATE with row count check
6. Run `uv run pytest tests/test_module5.py` to verify all tests pass
7. Run `uv run pytest` to ensure earlier modules still pass
8. Test manually with `uv run approvals.py list` and `uv run approvals.py decide`
9. Run `uv run check.py` to verify code quality

This is one focused unit of work: four related functions that work together to provide secure approval links.
