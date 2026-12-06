# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure tool to the FinnacleDesk MCP server that allows employees to retrieve their own expense claims without any possibility of accessing another employee's private financial data.

## Functional Requirements

**FR1: Return authenticated employee's claims only**
- The tool returns all expense claims for the employee identified by the system (in `ctx.request_context.meta.asker_id`)
- Claims are ordered newest first (by `expense_date` descending, then `submitted_on` descending as tiebreaker)
- Returns empty list `[]` if the employee has no claims or the asker_id doesn't exist
- **Test**: `tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033

**FR2: Return complete claim data in JSON format**
- Each claim includes 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- Dates formatted as YYYY-MM-DD
- Amounts are in rupees (integer values)
- Empty `decided_by` field becomes `null` in JSON
- **Test**: `tests/test_module3a.py::test_each_claim_has_the_described_fields` verifies all fields present with correct format

**FR3: Order claims newest first**
- Primary sort: `expense_date` descending
- Secondary sort: `submitted_on` descending (for same-day claims)
- **Test**: `tests/test_module3a.py::test_claims_come_newest_first` verifies E012's claims return as [EXP-0031, EXP-0027]

## Security Guardrails

**SG1: Zero model-controlled inputs**
- The tool accepts no input parameters at all
- Enforced by a Pydantic model with no fields (empty class)
- This prevents the AI model from specifying any employee ID in arguments
- **How enforced**: `GetMyExpenseClaimsInput` Pydantic model with only `pass` statement
- **Test**: `tests/test_module3a.py::test_the_tool_takes_no_inputs` verifies input schema has no properties

**SG2: System-controlled identity only**
- Employee identity comes exclusively from `ctx.request_context.meta.asker_id`
- Read using `getattr(ctx.request_context.meta, "asker_id", None)` (meta is an object, not dict)
- The model never sees or controls this value
- **How enforced**: Tool implementation reads from context, not from function parameters

**SG3: Fail safely when identity missing**
- If `asker_id` is None (no meta provided), immediately raise a descriptive error
- Error message must contain the word "asker" for test validation
- No data access occurs before this check
- **How enforced**: Check `asker_id is None` and raise ValueError before reading CSV
- **Test**: `tests/test_module3a.py::test_a_call_with_no_asker_is_refused` verifies error raised with "asker" in message

**SG4: MCP protocol integrity**
- All logging goes to stderr only (using Python's `logging` module)
- No stdout prints (would break MCP server communication)
- **How enforced**: Use `logger.info()` for all logging, never `print()`
- **Test**: Manual verification that server starts and responds correctly

## How Each Requirement Will Be Tested

1. **Unit tests in `tests/test_module3a.py`** (locked, don't modify):
   - Tool exists in MCP server tool list
   - E017 sees only their claim (EXP-0033)
   - E012 sees their claims in correct order (newest first)
   - Each claim has all 8 required fields
   - Input schema is empty (no properties)
   - Call without asker fails with appropriate error
   - Unknown employee gets empty list

2. **Manual verification via `tools_check.py`**:
   - `uv run tools_check.py --as E017` shows 1 claim (EXP-0033)
   - `uv run tools_check.py --as E012` shows 2 claims in order
   - Output is valid JSON with correct structure

3. **Code quality check**:
   - `uv run check.py` passes all checks

4. **Security audit**:
   - No API keys or secrets in staged files
   - Only `finnacle_mcp_server/server.py` modified
   - Library versions unchanged (mcp 1.30.0)
