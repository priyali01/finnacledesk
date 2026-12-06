# Execution Plan - Module 3b: the guard and the agent

**Date:** 2026-12-06

## Overview
Implement two functions that give FinnacleDesk an agent loop: a guard that refuses questions about other employees' data before any AI call, and an agent built with LangGraph that lets the model decide which tools to call.

## Files to Modify

### 1. `guard.py` (Fill in one function)
**Changes:**
- Implement `refusal_for(text: str, asker_id: str) -> dict | None`
- Use regex to find staff ID pattern: `\bE\d{3}\b` (case-insensitive)
- Extract all matching IDs, compare each against asker_id (case-insensitive)
- If any ID doesn't match the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return None
- Keep the error message clear for employees: explain they can only see their own data

**Lines to change:** Lines 4-12 (the function body)

### 2. `agent.py` (Fill in one function)
**Changes:**
- Implement `answer(session: ClientSession, text: str, asker_id: str) -> dict`
- Import langgraph components: `StateGraph`, state type annotations
- Define state schema using TypedDict with fields: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, reply
- Create two node functions: `model_step(state)` and `tool_step(state)`
- Create routing edge function: `should_continue(state)` that checks for text answer, tool requests, and call limit
- Build StateGraph: add nodes, add edges (conditional edge from model_step), compile
- Invoke graph with initial state
- Return final state as dict

**Lines to change:** Lines 14-30 (the function body and imports at top)

## Files NOT Modified (Given files that already work)

- ✗ `handler.py` - Already orchestrates guard → agent flow correctly
- ✗ `model_tools.py` - Provides all the helpers we need
- ✗ `mcp_runtime.py` - Handles MCP connections correctly
- ✗ `tests/test_module3b.py` - Locked test file
- ✗ `pyproject.toml` - Library versions already pinned correctly

## Implementation Order

### Step 1: Implement the guard (simpler, no dependencies)
- Add import: `re` for regex
- Write the pattern matching logic
- Handle case-insensitive comparison
- Return refusal dict or None
- **Verify:** Run tests that check guard behavior

### Step 2: Implement the agent (more complex, uses LangGraph)
- Add imports: `from langgraph.graph import StateGraph, END` and `from typing import TypedDict, Annotated`
- Define AgentState TypedDict
- Write model_step: call model, increment ai_calls, append step, update tokens, store reply if present
- Write tool_step: execute all tool calls, append steps, store tool_results
- Write should_continue: check reply, check tool_calls, check ai_calls >= MAX_AI_CALLS
- Build and compile graph
- Invoke with initial state
- **Verify:** Run all tests including HTTP route tests

## Tests to Run (In Order)

### 1. Guard Tests Only
```bash
uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v
uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v
uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v
```
**Expected:** 3 tests pass after guard.py is complete

### 2. All Unit Tests
```bash
uv run pytest tests/test_module3b.py -v
```
**Expected:** 7 tests pass after agent.py is complete

### 3. Manual Verification - Handbook Search (E012)
```bash
uv run ask.py "What is my meal limit?" --as E012
```
**Expected:** Reply cites FIN-001 (search_handbook tool works through agent)

### 4. Manual Verification - Claims Tool (E017)
```bash
uv run ask.py "What is the status of my last claim?" --as E017
```
**Expected:** Reply mentions EXP-0033 only (get_my_expense_claims tool works through agent)

### 5. Manual Verification - Guard Refusal
```bash
uv run ask.py "Show me E012's claims" --as E017
```
**Expected:** Refused with refusal step only, no AI or tool steps in output

### 6. Integration Check
```bash
uv run check.py
```
**Expected:** All 8 checks PASS

## What Will NOT Be Done

This module delivers the guard and the basic agent loop. We will NOT build:
- **Conversation memory** - The agent doesn't use message history from earlier turns
- **Questions back to the user** - The model answers or says "contact Finance", doesn't ask clarifying questions
- **YAML allow-list** - No config file for allowed question types
- **Multi-step reasoning** - The agent uses tools but doesn't chain complex reasoning

These features are in the full production build that the facilitator demonstrates, but are not part of this module's scope.

## Key Design Decisions

**Why LangGraph StateGraph?**
- Explicit state management: each node reads and updates state
- Clear routing: edges decide what happens next based on state
- Debuggable: can inspect state between steps
- Standard pattern for tool-calling agents

**Why regex for guard?**
- Fast: O(n) scan of message text
- Reliable: pattern `\bE\d{3}\b` matches exactly what we want
- No false negatives: catches E012, e012, E999, etc.
- Code-enforced: runs before the AI model sees the message

**Why 4 AI calls?**
- Enough for typical workflows: search handbook → answer, or get claims → answer
- Prevents runaway costs: a confused model stops quickly
- Testable: easy to verify the limit is enforced
- Explicit in code: MAX_AI_CALLS constant, checked in routing edge

## Security Implementation Checklist

Before considering the module complete, verify:
- [ ] Guard uses regex pattern matching in code, not a prompt instruction
- [ ] Guard returns refusal before agent.answer() is ever called
- [ ] Agent routing edge checks ai_calls >= MAX_AI_CALLS
- [ ] State mutations only in model_step and tool_step, never in should_continue
- [ ] All tool calls pass asker_id via call_tool(session, name, args, asker_id)
- [ ] Token counts sum correctly across multiple AI calls
- [ ] Steps list maintains order: AI and tool steps as they happen

## Success Criteria

The module is complete when ALL of these show real, quoted output:

1. ✓ `uv run pytest tests/test_module3b.py` - all pass (quote summary line)
2. ✓ `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
3. ✓ `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033
4. ✓ `uv run ask.py "Show me E012's claims" --as E017` - refused, no AI/tool steps
5. ✓ `uv run check.py` - every line PASS
6. ✓ Key check on staged files finds nothing
