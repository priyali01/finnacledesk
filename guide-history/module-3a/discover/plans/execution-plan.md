# Execution Plan - Module 3a: get_my_expense_claims Tool

**Date:** 2026-12-06

## Overview
Add one secure tool to the FinnacleDesk MCP server that returns an employee's own expense claims. The system—never the AI model—controls whose data is returned, preventing any possibility of accessing another employee's private financial information.

## Files to Modify

### 1. `finnacle_mcp_server/server.py` (ONLY file to change)
**Changes:**
- Add `GetMyExpenseClaimsInput` Pydantic model (empty, no fields) below existing models
- Add `get_my_expense_claims()` function with `@mcp.tool()` decorator
- Use existing `asker_id_from(ctx)` helper to read who is asking
- Load `data/expense_claims.csv` using csv.DictReader
- Filter claims by employee_id matching asker_id
- Sort by expense_date descending (newest first), then submitted_on descending
- Transform empty decided_by strings to None
- Return JSON array via `json.dumps(..., ensure_ascii=False)`

**Location in file:** Add after the `search_handbook` tool (after line 48, where the comment indicates)

## Files NOT Modified (Given files that already work)
- ✗ `mcp_runtime.py` - Already correctly passes asker_id in meta
- ✗ `data/expense_claims.csv` - Given data, read-only
- ✗ `data/employees.csv` - Given data, read-only  
- ✗ `tests/test_module3a.py` - Locked test file
- ✗ `pyproject.toml` - Library versions already pinned correctly
- ✗ `handler.py` - Module 3b will add agent logic later

## Tests to Run (In Order)

### 1. Unit Tests
```bash
uv run pytest tests/test_module3a.py
```
**Expected output:** All 7 tests pass
- test_the_tool_exists
- test_an_employee_sees_only_their_own_claims
- test_claims_come_newest_first
- test_each_claim_has_the_described_fields
- test_the_tool_takes_no_inputs
- test_a_call_with_no_asker_is_refused
- test_an_unknown_employee_gets_no_claims

### 2. Manual Verification - E017 (1 claim)
```bash
uv run tools_check.py --as E017
```
**Expected:** Shows exactly 1 claim: EXP-0033 for E017, no other employee's claims

### 3. Manual Verification - E012 (2 claims, order matters)
```bash
uv run tools_check.py --as E012
```
**Expected:** Shows exactly 2 claims for E012 in order: EXP-0031 (2026-12-02), then EXP-0027 (2026-11-20)

### 4. Code Quality Check
```bash
uv run check.py
```
**Expected:** Every line shows PASS

## What Will NOT Be Done

This module has one deliverable: the tool itself. We will NOT build:
- Web UI changes (chat page not ready for this tool yet - Module 3b)
- Agent decision logic in handler.py (Module 3b will add that)
- New data files or database schema
- Authentication system changes (asker_id flow already works)
- Additional tools beyond get_my_expense_claims
- Integration tests with the chat endpoint (not usable until Module 3b)

## Security Implementation Checklist

Before considering the module complete, verify:
- [ ] Tool has zero input parameters (empty Pydantic model enforces this)
- [ ] asker_id read from `ctx.request_context.meta` using `getattr()`, never from function parameters
- [ ] Call without asker_id raises ValueError with "asker" in message
- [ ] Employee sees only their own claims by employee_id filter
- [ ] All logging uses `logger.info()` to stderr, never `print()` to stdout
- [ ] No hardcoded employee IDs in code
- [ ] CSV file path is relative, not absolute
- [ ] mcp library remains at version 1.30.0

## Success Criteria

The module is complete when ALL of these show real, quoted output:

1. ✓ `uv run pytest tests/test_module3a.py` - all pass (quote summary line)
2. ✓ `uv run tools_check.py --as E017` - lists EXP-0033 only
3. ✓ `uv run tools_check.py --as E012` - lists only E012's claims in newest-first order
4. ✓ `uv run check.py` - every line PASS
5. ✓ Key check on staged files finds nothing: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

## Implementation Approach

**Security-first order:**
1. Create empty input model (enforces zero arguments)
2. Read and validate asker_id (fail fast if missing)
3. Load CSV data
4. Filter by employee_id
5. Sort newest first
6. Format and return JSON

**Why this order:** Security checks happen before any data access. The model cannot control whose claims are returned because it has no input parameters, and the identity comes from system context only.
