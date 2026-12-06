# Code Generation Plan - Module 3a: get_my_expense_claims Tool

**File to modify:** `finnacle_mcp_server/server.py`

## Implementation Steps

### Step 1: Add the Input Validation Model
- [x] Create `GetMyExpenseClaimsInput` Pydantic model class below `SearchHandbookInput`
- [x] Model inherits from `BaseModel`
- [x] Model body contains only `pass` (no fields)
- [x] Add docstring: "The checked input of get_my_expense_claims (empty: no inputs allowed)."
- [x] **Why:** This enforces that the tool accepts zero arguments from the AI model, preventing it from specifying an employee ID

### Step 2: Create the Tool Function Signature and Docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No input parameters beyond `ctx` - the tool takes no arguments
- [x] Write comprehensive docstring for the AI model that includes:
  - [x] What it returns: "the authenticated employee's expense claims"
  - [x] JSON array format
  - [x] All 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
  - [x] Date format: YYYY-MM-DD
  - [x] Amount currency: rupees
  - [x] Ordering: newest first (by expense_date)
  - [x] Explicit statement: "Takes no input"
- [x] **Why:** The docstring is what the AI model sees, so it must clearly describe the tool's behavior and output format

### Step 3: Implement Security Check for Asker Identity
- [x] Call `asker_id = asker_id_from(ctx)` to read who is asking from meta
- [x] Check `if asker_id is None:`
- [x] Raise `ValueError("No asker identity provided")` if None
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] **Why:** We must fail fast if there's no authenticated user, before accessing any data. The error message must contain "asker" to pass the test.

### Step 4: Load and Filter Expense Claims Data
- [x] Import `csv` module at top of file (if not already imported)
- [x] Open `data/expense_claims.csv` with `open()` and `with` context manager
- [x] Use `csv.DictReader(file)` to read as dictionaries
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect filtered claims into a list: `claims = [row for row in reader if row["employee_id"] == asker_id]`
- [x] **Why:** We read from CSV (not a database yet) and immediately filter to only the authenticated employee's claims. This is the core security guarantee.

### Step 5: Sort Claims Newest First
- [x] Sort the claims list by `expense_date` descending, then `submitted_on` descending
- [x] Use: `claims.sort(key=lambda c: (c["expense_date"], c["submitted_on"]), reverse=True)`
- [x] **Why:** The requirement is "newest first" - most recent expense_date should appear first. The submitted_on provides a tiebreaker for same-day expenses.

### Step 6: Transform and Format Claims for JSON Output
- [x] Iterate through sorted claims and transform each one:
  - [x] Keep all 8 fields as-is from CSV (they already have correct names)
  - [x] Convert empty string `decided_by` to `None`: `if claim["decided_by"] == "": claim["decided_by"] = None`
  - [x] Convert `amount` to integer: `claim["amount"] = int(claim["amount"])`
- [x] Alternative: Create new dict for each claim instead of mutating
- [x] **Why:** JSON convention is to use `null` (Python `None`) for missing values, not empty strings. Amount should be numeric, not string.

### Step 7: Return JSON String
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] Return the JSON string
- [x] **Why:** `ensure_ascii=False` allows proper Unicode characters (like rupee symbol if present in vendor names). The tool must return a string because MCP tools communicate via JSON strings.

## Code Quality Checks (Before marking complete)
- [ ] No `print()` statements (only `logger.info()` for stderr logging)
- [ ] Import statements at top of file
- [ ] Consistent indentation (4 spaces)
- [ ] Type hints present: `ctx: Context` and `-> str`
- [ ] No hardcoded values (file paths relative, no magic numbers)
- [ ] Function added after `search_handbook` tool where comment indicates

## Security Verification Checklist
- [ ] Tool has no parameters beyond `ctx: Context`
- [ ] `GetMyExpenseClaimsInput` model has no fields (empty)
- [ ] asker_id read with `getattr(ctx.request_context.meta, "asker_id", None)` (using helper function)
- [ ] ValueError raised if asker_id is None
- [ ] Only claims matching asker's employee_id are returned
- [ ] No way for model to inject an employee_id via arguments

## Testing After Implementation
- [x] Run `uv run pytest tests/test_module3a.py` - expect 7 tests to pass
- [x] Run `uv run tools_check.py --as E017` - expect 1 claim (EXP-0033)
- [x] Run `uv run tools_check.py --as E012` - expect 2 claims in order
- [x] Run `uv run check.py` - expect all PASS

---

**Implementation Notes:**

The order of steps is deliberate:
1. **Input model first** - Establishes the security boundary (no inputs)
2. **Function signature and docs** - Interface contract
3. **Security check immediately** - Fail fast before data access
4. **Load and filter** - Only after authentication
5. **Sort and transform** - Business logic
6. **Return** - Final output

This ensures security checks happen before any data operations.
