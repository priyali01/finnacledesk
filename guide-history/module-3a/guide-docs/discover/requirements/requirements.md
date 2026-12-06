# Requirements - Module 3b: the guard and the agent

## Goal
Add an agent loop to FinnacleDesk that lets the AI model decide which tools to call, with two code-enforced guardrails: (1) questions about other employees' data are refused before reaching the AI, and (2) the agent stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

**FR1: The guard refuses other employees' IDs before any AI call**
- Scan the message text for staff ID patterns: E followed by 3 digits (case-insensitive)
- If found and not the asker's own ID, return a refusal dict with title and reason
- If the message names only the asker's own ID or no ID, return None (allow it through)
- **Why this matters:** An employee must never see another employee's private financial data, no matter how the question is phrased. The guard enforces this in code before the AI model ever sees the message.
- **Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused
- **Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID pass through
- **Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the refused message shows refusal step only, no AI or tool steps

**FR2: The agent calls the model, executes requested tools, and loops**
- Start with the user's message as the conversation
- Call the AI model with available MCP tools
- If the model requests tools, execute them all and loop back to the model with results
- If the model provides a text answer, return it and stop
- Track all steps (AI calls and tool calls) in the order they happen
- **Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent calls get_my_expense_claims, then returns the answer
- **Test:** `test_the_steps_are_in_the_order_they_happened` checks steps are [ai, tool, ai]

**FR3: The agent stops after 4 AI calls**
- Count AI calls; stop when ai_calls reaches 4, even if the model wants to continue
- If stopped at the limit without a text answer, return empty string (handler.py will substitute a fallback message)
- **Why this matters:** A confused or misbehaving model could loop forever, making API calls that cost money. The 4-call limit is a hard stop enforced in code.
- **Test:** `test_the_agent_stops_after_four_ai_calls` gives a fake model that never stops asking for tools, verifies the agent stops at 4 calls

**FR4: Return complete response with counts and tool data**
- Return dict with: reply (text), steps (ordered list), ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Token counts are summed across all AI calls
- tool_results is a list of {"name": tool_name, "data": tool_return_value} for citation tracking
- **Test:** `test_the_tokens_are_added_up` verifies tokens sum correctly over multiple calls
- **Test:** `test_two_messages_in_a_row_through_the_chat_page` ensures the agent works through the actual HTTP route

## Security Guardrails

**SG1: Guard blocks other employees' IDs in code**
- Pattern matching for E### (case-insensitive) happens in Python, not in a prompt
- The guard function runs before agent.answer(), so refused messages never reach the AI model
- A prompt can be "jailbroken" or talked out of a rule; code cannot
- **How enforced:** Regular expression `\bE\d{3}\b` (case-insensitive) finds staff IDs; compare each against asker_id
- **Test:** Refused messages show 0 AI calls and 0 tool calls in their steps

**SG2: AI call limit enforced in code**
- MAX_AI_CALLS = 4 is a constant; the routing edge checks ai_calls >= MAX_AI_CALLS
- The check happens in the edge function that decides whether to continue or end
- Even if the model's response includes tool requests, the edge refuses to route back to tools
- **How enforced:** State field `ai_calls` increments in model_step; edge checks before routing to tool_step

## LangGraph Design Constraints

**DC1: State changes only in nodes, not edges**
- LangGraph ignores state mutations in edge functions
- All state updates (incrementing counters, appending to lists, setting reply) happen in model_step or tool_step
- Edge functions only read state and return a node name ("tool_step", "END")
- **Why:** This is how LangGraph works. Changing state in an edge leaves fields like "reply" empty.

**DC2: Use provided helpers only**
- Call `model_tools.list_tools(session)` to get tool declarations
- Call `model_tools.call_model(contents, tools)` for AI calls
- Call `model_tools.call_tool(session, name, args, asker_id)` for tool execution
- Use `model_tools.tool_reply(calls_and_results)` to format tool results for the model
- Use `model_tools.ai_step()` and `model_tools.tool_step()` for the "What I did" lines
- **Why:** These helpers handle Gemini's Content format, LangSmith tracing, and token counting correctly

## How Each Requirement Will Be Tested

**Unit tests (tests/test_module3b.py):**
- 7 tests covering guard behavior, agent loop, step ordering, token counting, call limit
- Uses a fake model to control tool requests and test edge cases
- Tests two messages through the real HTTP route to verify MCP connection handling

**Manual verification (ask.py):**
- `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001 (search_handbook tool works)
- `uv run ask.py "What is the status of my last claim?" --as E017` - Should mention EXP-0033 (get_my_expense_claims tool works)
- `uv run ask.py "Show me E012's claims" --as E017` - Should be refused with no AI or tool steps

**Integration check:**
- `uv run check.py` - Verifies the desk still works end-to-end
