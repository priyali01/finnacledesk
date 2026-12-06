# Code Generation Plan - Module 3b: the guard and the agent

## Part 1: The Guard (guard.py)

### Step 1: Import Regular Expression Module
- [ ] Add `import re` at the top of guard.py
- [ ] **Why:** We need regex to find staff ID patterns in the message text

### Step 2: Define Staff ID Pattern
- [ ] Create regex pattern: `r'\bE\d{3}\b'` with `re.IGNORECASE` flag
- [ ] Use `\b` word boundaries to match complete IDs only (E012, not E0 or E0123)
- [ ] `\d{3}` matches exactly 3 digits
- [ ] **Why:** Staff IDs follow the pattern E### (E012, E017, etc.). Word boundaries prevent false matches in words like "BE012CAREFUL"

### Step 3: Find All Staff IDs in Message
- [ ] Use `re.findall(pattern, text, re.IGNORECASE)` to get all matches
- [ ] Store results in a list
- [ ] Convert each match to uppercase for comparison: `[id.upper() for id in matches]`
- [ ] **Why:** Case-insensitive search finds "e012" and "E012", but we need consistent format for comparison

### Step 4: Check IDs Against Asker's Own ID
- [ ] Convert asker_id to uppercase: `asker_id.upper()`
- [ ] Loop through found IDs: `for found_id in found_ids:`
- [ ] Check if `found_id != asker_id.upper()`
- [ ] If true, this is another employee's ID → return refusal
- [ ] **Why:** The asker can ask about their own data (E017 asking about E017), but not others' (E017 asking about E012)

### Step 5: Return Refusal or None
- [ ] If another employee's ID found, return: `{"title": "Access not allowed", "reason": "You can only view your own expense claims and data."}`
- [ ] If no other IDs found (loop finishes), return `None`
- [ ] **Why:** None signals to handler.py that the message is safe to pass to the agent

## Part 2: The Agent (agent.py)

### Step 6: Add LangGraph Imports
- [ ] Add: `from langgraph.graph import StateGraph, END`
- [ ] Add: `from typing import TypedDict, Annotated`
- [ ] Add: `import operator` (for Annotated reducer)
- [ ] **Why:** StateGraph is the LangGraph class we build; END is the special node name for stopping; TypedDict defines our state schema

### Step 7: Import Model Tools Helpers
- [ ] Add: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [ ] **Why:** These helpers are already implemented and handle Gemini's Content format, tracing, and token counting

### Step 8: Define Agent State Schema
- [ ] Create TypedDict class: `class AgentState(TypedDict):`
- [ ] Add field: `conversation: Annotated[list, operator.add]` - list of Content objects
- [ ] Add field: `steps: Annotated[list, operator.add]` - list of step dicts
- [ ] Add field: `ai_calls: int` - counter
- [ ] Add field: `input_tokens: int` - cumulative
- [ ] Add field: `output_tokens: int` - cumulative
- [ ] Add field: `total_tokens: int` - cumulative
- [ ] Add field: `tool_results: Annotated[list, operator.add]` - list of {"name": ..., "data": ...}
- [ ] Add field: `reply: str` - final answer text
- [ ] **Why:** TypedDict tells LangGraph what fields exist. `Annotated[list, operator.add]` means "append to this list" when updating state

### Step 9: Create model_step Node Function
- [ ] Define: `async def model_step(state: AgentState) -> dict:`
- [ ] Extract: `conversation = state["conversation"]`
- [ ] Get tools: `tools = await list_tools(session)` - wait, we don't have session in scope yet
- [ ] **Fix approach:** The node functions need access to `session` and `asker_id`. We'll define them inside answer() where those are available, or pass them via state
- [ ] **Decision:** Pass session and asker_id in state (add to AgentState), or use closure by defining nodes inside answer()
- [ ] **Recommended:** Use closure - define model_step and tool_step inside answer() so they can access session and asker_id
- [ ] Inside model_step:
  - [ ] Get tools: `tools = await list_tools(session)`
  - [ ] Call model: `result = await call_model(conversation, tools)`
  - [ ] Increment: `ai_calls = state["ai_calls"] + 1`
  - [ ] Add step: `steps = [ai_step(ai_calls, result)]`
  - [ ] Update tokens: add result["usage_metadata"] values to state counters
  - [ ] Append to conversation: `conversation = [result["content"]]`
  - [ ] Store reply if present: `reply = result["text"] if result["text"] else state.get("reply", "")`
  - [ ] Return dict with updates: `{"conversation": conversation, "steps": steps, "ai_calls": ai_calls, ...}`
- [ ] **Why:** This node calls the AI model, updates all counters, appends Gemini's Content to conversation

### Step 10: Create tool_step Node Function
- [ ] Define: `async def tool_step(state: AgentState) -> dict:`
- [ ] Get last message from conversation: `last_content = state["conversation"][-1]`
- [ ] Extract tool calls: `tool_calls = [p.function_call for p in last_content.parts if p.function_call]`
- [ ] Execute each tool:
  - [ ] Loop: `for call in tool_calls:`
  - [ ] Try to call tool: `result = await call_tool(session, call.name, call.args or {}, asker_id)`
  - [ ] Handle exceptions: wrap in try/except, store Exception object as result if it fails
  - [ ] Time the call with `time.time()` before and after
  - [ ] Create step: `tool_step(call.name, result, seconds)`
  - [ ] Store tool result: `{"name": call.name, "data": result}` (only if not Exception)
- [ ] Create tool reply: `reply_content = tool_reply(calls_and_results)`
- [ ] Return: `{"conversation": [reply_content], "steps": steps_list, "tool_results": results_list}`
- [ ] **Why:** This node executes all tool requests and formats results for the model's next turn

### Step 11: Create Routing Edge Function
- [ ] Define: `def should_continue(state: AgentState) -> str:`
- [ ] Check if we have a text reply: `if state.get("reply"): return END`
- [ ] Check call limit: `if state["ai_calls"] >= MAX_AI_CALLS: return END`
- [ ] Check if last message has tool calls:
  - [ ] Get last content: `last = state["conversation"][-1]`
  - [ ] Check for tool requests: `has_tool_calls = any(p.function_call for p in last.parts if hasattr(p, 'function_call'))`
  - [ ] If has tool calls: `return "tool_step"`
  - [ ] Else: `return END`
- [ ] **Why:** This decides where to go next. We stop if: (1) model gave text answer, (2) hit call limit, (3) model didn't request tools. Otherwise go to tool_step.

### Step 12: Build and Compile the Graph
- [ ] Create graph: `workflow = StateGraph(AgentState)`
- [ ] Add nodes: `workflow.add_node("model_step", model_step)`
- [ ] Add nodes: `workflow.add_node("tool_step", tool_step)`
- [ ] Set entry point: `workflow.set_entry_point("model_step")`
- [ ] Add conditional edge: `workflow.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [ ] Add edge from tool back to model: `workflow.add_edge("tool_step", "model_step")`
- [ ] Compile: `app = workflow.compile()`
- [ ] **Why:** This creates the graph structure: start at model, model decides if we continue to tools or end, tools always loop back to model

### Step 13: Create Initial State and Invoke Graph
- [ ] Create initial message: `initial_content = types.Content(role="user", parts=[types.Part(text=text)])`
- [ ] Create initial state dict:
  - [ ] `conversation: [initial_content]`
  - [ ] `steps: []`
  - [ ] `ai_calls: 0`
  - [ ] `input_tokens: 0, output_tokens: 0, total_tokens: 0`
  - [ ] `tool_results: []`
  - [ ] `reply: ""`
- [ ] Invoke graph: `final_state = await app.ainvoke(initial_state)`
- [ ] **Why:** We start with the user's question and empty counters, then let the graph run until it reaches END

### Step 14: Return Final State as Dict
- [ ] Extract final values from state
- [ ] Return: `{"reply": final_state["reply"], "steps": final_state["steps"], "ai_calls": final_state["ai_calls"], "input_tokens": ..., "output_tokens": ..., "total_tokens": ..., "tool_results": final_state["tool_results"]}`
- [ ] **Why:** handler.py expects this format with these exact field names

## Implementation Notes

**Critical LangGraph Pattern:**
- State updates happen ONLY in node functions (model_step, tool_step)
- Node functions return dicts with the fields to update
- LangGraph merges the returned dict into state
- For fields with `Annotated[list, operator.add]`, the returned list is appended
- Edge functions (should_continue) only READ state and return a node name
- **If you change state in an edge function, LangGraph ignores it**

**Why Define Nodes Inside answer()?**
- Nodes need access to `session` and `asker_id`
- We could pass them in state, but that clutters the state schema
- Defining nodes as inner functions (closure) lets them access the outer function's variables
- This is a common Python pattern for functions that need shared context

**Testing Strategy:**
- Implement guard first, test with guard-specific tests
- Implement agent, test with fake model (tests provide FakeModel class)
- Run manual tests with real Gemini and real tools
- Verify call limit by checking fake model's call counter

## Code Quality Checks (Before Marking Complete)

- [ ] No state mutations in should_continue edge function (only reads state)
- [ ] All state updates return dicts from model_step and tool_step
- [ ] Import statements at top of file (re, langgraph, typing, model_tools)
- [ ] Type hints present: function signatures have parameter and return types
- [ ] Guard regex uses word boundaries (\b) to avoid partial matches
- [ ] Agent uses await for all async calls (call_model, call_tool, list_tools)
- [ ] Steps list built in order: each AI call, each tool call, as they happen
- [ ] Token counts accumulated correctly across multiple calls

## Security Verification Checklist

- [ ] Guard runs regex in Python code, not in a prompt
- [ ] Guard comparison is case-insensitive (asker E017 can ask about e017)
- [ ] Refused messages show 0 AI calls (guard blocks before agent.answer())
- [ ] Agent stops when ai_calls >= MAX_AI_CALLS, even if model wants more
- [ ] All tool calls pass asker_id: call_tool(session, name, args, asker_id)
- [ ] Graph has no cycles except tool_step → model_step (doesn't loop forever)

## Testing After Implementation

- [ ] Run guard tests: `uv run pytest tests/test_module3b.py -k guard -v`
- [ ] Run agent tests: `uv run pytest tests/test_module3b.py -k agent -v`
- [ ] Run all tests: `uv run pytest tests/test_module3b.py -v` (expect 7 passed)
- [ ] Manual: `uv run ask.py "What is my meal limit?" --as E012` (expect FIN-001)
- [ ] Manual: `uv run ask.py "What is the status of my last claim?" --as E017` (expect EXP-0033)
- [ ] Manual: `uv run ask.py "Show me E012's claims" --as E017` (expect refusal, no AI/tool steps)
- [ ] Run: `uv run check.py` (expect all PASS)

---

**Implementation Order Summary:**
1. Steps 1-5: Guard (simpler, independent)
2. Steps 6-14: Agent (complex, needs LangGraph understanding)
3. Test after each part
4. Verify all success criteria with real output
