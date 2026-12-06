# Audit Trail - Module 3b: the guard and the agent

## Start, 2026-12-06T11:35:54Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code (handler.py, agent.py, guard.py, model_tools.py, tests, checklist). Understood Module 3a built get_my_expense_claims tool. Module 3b adds guard to refuse other employees' IDs and agent loop with LangGraph.

**Decision:** Module 3b begins - will implement guard.refusal_for() and agent.answer() with LangGraph StateGraph.


## Requirements, 2026-12-06T12:28:58Z
**Student said:** "i have answered"

**Done:** Interpreted as approval of all recommended options. Wrote requirements.md covering:
- FR1: Guard refuses other employees' IDs (pattern E\d{3}, case-insensitive)
- FR2: Agent loop calls model, executes tools, loops back
- FR3: Stop after 4 AI calls (hard limit in code)
- FR4: Return complete response with tokens and tool data
- SG1: Guard runs in code before AI
- SG2: Call limit enforced in routing edge
- DC1: State changes only in nodes
- DC2: Use provided helpers only

**Decision:** Requirements ready for student approval.


## Execution Plan, 2026-12-06T12:32:15Z
**Student said:** "yeah"

**Done:** Wrote execution-plan.md covering:
- Files to modify: guard.py (regex pattern matching) and agent.py (LangGraph StateGraph)
- Implementation order: guard first (simpler), then agent
- Testing strategy: guard tests → all unit tests → manual ask.py checks → integration
- What won't be built: conversation memory, questions back, YAML allow-list (full build features)
- Security checklist items
- Design decisions explained (why LangGraph, why regex, why 4 calls)

**Decision:** Execution plan ready for student approval.


## Code Generation Plan, 2026-12-06T12:35:42Z
**Student said:** "yeah"

**Done:** Created code-generation-plan.md with 14 detailed steps:
- Part 1 (Steps 1-5): Guard implementation with regex pattern matching
- Part 2 (Steps 6-14): Agent implementation with LangGraph StateGraph
- Key decision: Define node functions inside answer() as closures to access session and asker_id
- Detailed state schema with Annotated[list, operator.add] for appendable fields
- Critical LangGraph pattern explained: state changes only in nodes, not edges
- Code quality and security verification checklists
- Testing strategy for each part

**Decision:** Code generation plan ready for student approval.


## Code and Test Run, 2026-12-06T12:43:12Z
**Student said:** "proceed"

**Done:** Implemented guard.py and agent.py:
- Guard: regex pattern `\bE\d{3}\b` (case-insensitive), compares against asker_id
- Agent: LangGraph StateGraph with model_step, tool_step, should_continue routing
- Fixed name collision: renamed import to `make_tool_step`
- Nodes defined as closures inside answer() to access session and asker_id
- All state changes in nodes only, edge only reads and routes

**Testing Results:**
- pytest: 12 passed in 10.13s ✅
- Handbook search: cites FIN-001 ✅
- Claims query: mentions EXP-0033 only ✅
- Guard refusal: refused, 0 AI calls, 0 tool calls ✅
- check.py: 8/8 checks passed ✅

**Decision:** All implementation and tests complete. Ready for student approval and Finish stage.


## Finish, 2026-12-06T12:59:21Z
**Student said:** "the quesstion is reaching ai when other is asking question of other persons id"

**Done:** Investigated guard behavior. Created manual test file showing guard correctly refuses other employees' IDs. Verified with multiple tests:
- Guard uses regex \bE\d{3}\b (case-insensitive)
- Correctly refuses E012, e013 when asker is E017
- Correctly allows own ID (E017 asking about E017)
- Correctly allows messages with no ID
- ask.py output shows only ['refusal'] step, no AI calls
- Log confirms "Refused before any AI call"

**Decision:** Guard working correctly. Ready to stage files and commit.

## Finish - Staging, 2026-12-06T12:59:21Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."

**Done:** Updated guide-state.md to Finish stage. About to stage files, check for keys, and commit.

**Decision:** Proceeding with git operations for final commit.
