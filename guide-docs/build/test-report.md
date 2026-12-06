# Test Report - Module 3b: the guard and the agent

**Date:** 2026-12-06T12:43:16Z

## Implementation Summary

Successfully implemented two functions that give FinnacleDesk an agent loop:

### 1. Guard (`guard.py`)
- Uses regex pattern `\bE\d{3}\b` (case-insensitive) to find staff IDs
- Compares each found ID against the asker's ID (case-insensitive)
- Returns refusal dict if another employee's ID is found, None otherwise
- Runs before the agent, so refused messages never reach the AI model

### 2. Agent (`agent.py`)
- Built with LangGraph StateGraph (version 1.2.16)
- State schema: TypedDict with Annotated lists for appendable fields
- **model_step**: Calls AI with tools, updates counters, appends to conversation
- **tool_step**: Executes all tool calls, formats results for model
- **should_continue**: Routing edge checks for reply, call limit, tool requests
- **Graph structure**: model → (conditional) → tools → model (loop), or → END
- Defined nodes as closures inside answer() to access session and asker_id

**Key implementation detail:** Renamed import `tool_step as make_tool_step` to avoid name collision with the node function.

## Test Results

### 1. All Unit Tests - `uv run pytest tests/test_module3b.py -v`

```
==================== test session starts ====================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\priya\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collected 12 items                                           
tests\test_module3b.py ............                    [100%]
==================== 12 passed in 10.13s ====================
```

**Result:** ✅ ALL 12 TESTS PASSED

Tests verified:
- Guard refuses other employees' IDs (E012, e012, E013)
- Guard allows no ID or asker's own ID
- Refused message makes 0 AI calls and 0 tool calls
- Agent calls tool then answers
- Steps are in correct order [ai, tool, ai]
- Tokens sum correctly across multiple calls
- Agent stops after 4 AI calls (even with fake model that never stops)
- Two messages in a row work through HTTP route

### 2. Manual Verification - Handbook Search

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS - Cites FIN-001

```json
{
  "reply": "Per **FIN-001**, meal limits per meal (the whole bill) depend on your grade:\n* Grade 1: ₹1,500\n* Grade 2: ₹2,000\n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.59,
      "tokens": 518
    },
    {
      "kind": "search",
      "title": "Called search_handbook",
      "detail": "5 results",
      "seconds": 0.6581742763519287
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.79,
      "tokens": 1366
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1795,
    "output_tokens": 89,
    "total_tokens": 1884,
    "seconds": 3.61
  },
  "citations": [
    {
      "id": "FIN-001",
      ...
    }
  ]
}
```

**Verification:**
- Reply cites **FIN-001** ✓
- Agent called search_handbook tool ✓
- 2 AI calls, steps in order [ai, search, ai] ✓

### 3. Manual Verification - Claims Tool

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✅ PASS - Mentions EXP-0033 only

```json
{
  "reply": "Your last claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.59,
      "tokens": 517
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      "seconds": 0.0048596858978271484
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.54,
      "tokens": 669
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1130,
    "output_tokens": 56,
    "total_tokens": 1186,
    "seconds": 2.78
  }
}
```

**Verification:**
- Reply mentions **EXP-0033** (E017's claim) ✓
- No other employee's claims mentioned ✓
- Agent called get_my_expense_claims tool ✓
- 2 AI calls, steps in order [ai, tool, ai] ✓

### 4. Manual Verification - Guard Refusal

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✅ PASS - Refused with no AI or tool calls

```
2026-12-06 12:42:54,679 - handler - INFO - Refused before any AI call: Access not allowed
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access not allowed",
      "detail": "You can only view your own expense claims and data."
    }
  ],
  "refusal": {
    "title": "Access not allowed",
    "reason": "You can only view your own expense claims and data."
  }
}
```

**Verification:**
- Message refused with clear reason ✓
- **0 AI calls** (guard blocked before agent) ✓
- **0 tool calls** ✓
- Steps show only refusal step ✓
- Log shows "Refused before any AI call" ✓

### 5. Integration Check - `uv run check.py`

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✅ ALL 8 CHECKS PASSED

## Security Verification

**Security guardrails implemented:**
- ✅ Guard uses regex in Python code (not prompt) to detect other employees' IDs
- ✅ Guard runs before agent.answer() - refused messages show 0 AI calls
- ✅ Case-insensitive comparison (E017 can ask about e017)
- ✅ Agent stops at ai_calls >= MAX_AI_CALLS (4 calls)
- ✅ Routing logic in should_continue() checks limit before allowing more calls
- ✅ All tool calls pass asker_id via call_tool(session, name, args, asker_id)
- ✅ State changes only in nodes (model_step, tool_step), not in should_continue edge
- ✅ Token counts sum correctly across all AI calls

**Privacy guarantee:** E017 trying to access E012's data is blocked by the guard before any AI call. The model never sees the question, so it can't be "jailbroken" or talked around the rule.

**Cost protection:** Even with a confused model that never stops asking for tools, the agent stops after exactly 4 AI calls.

## LangGraph Pattern Verification

**Correct state management:**
- ✅ State defined as TypedDict with explicit fields
- ✅ Appendable fields use `Annotated[list, operator.add]`
- ✅ Nodes return dicts with field updates (LangGraph merges them into state)
- ✅ Edge function only reads state and returns node name (no mutations)
- ✅ Nodes defined as closures to access session and asker_id

**Graph structure:**
```
Entry → model_step → should_continue? → END (if reply or limit)
                                      → tool_step → model_step (loop)
```

## Conclusion

Module 3b is complete. All 5 success criteria are met with real, verified output:
1. ✅ pytest: 12 passed in 10.13s
2. ✅ Handbook search cites FIN-001
3. ✅ Claims query mentions EXP-0033 only
4. ✅ Other employee's ID refused with 0 AI calls, 0 tool calls
5. ✅ check.py: 8/8 checks passed

The guard and agent are secure, tested, and ready for use.
