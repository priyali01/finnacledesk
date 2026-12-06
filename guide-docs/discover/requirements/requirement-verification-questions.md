# Requirement Verification Questions - Module 3b

## Guard Function Questions

**[Q1]: When checking for staff IDs, should the guard match partial patterns like "E0" or require the full pattern "E" + 3 digits?**

Options:
- a. **Match only complete staff IDs** (E followed by exactly 3 digits) - Less likely to have false positives
- b. Match any "E" followed by numbers - More protective but may refuse innocent messages
- c. Other (please describe)

**Recommendation: a** - Staff IDs in the data follow the pattern E### exactly (E012, E017, etc.). Matching the full pattern avoids refusing messages that happen to contain "E" followed by numbers in other contexts.

[Answer]:

---

**[Q2]: When the message contains the asker's own ID (e.g., E017 asks "Show me E017's claims"), should the guard refuse it or allow it?**

Options:
- a. **Allow it** - The asker is asking about their own data, which is safe
- b. Refuse it - Be consistent: refuse any explicit ID mention
- c. Other (please describe)

**Recommendation: a** - The test `test_the_guard_lets_through_no_id_or_the_askers_own` explicitly checks that "Show me E017's claims" from E017 is NOT refused. The asker can access their own data.

[Answer]:

---

## Agent Loop Questions

**[Q3]: When the agent reaches MAX_AI_CALLS (4) without getting a text answer, what should the reply be?**

Options:
- a. **Empty string ""** - handler.py will replace it with FINANCE_TEAM_REPLY
- b. A specific message like "I couldn't complete the answer. Please contact Finance."
- c. The last thing the model said, even if it's just tool requests
- d. Other (please describe)

**Recommendation: a** - The test `test_the_agent_stops_after_four_ai_calls` doesn't check the reply content, and handler.py has logic to replace empty replies with FINANCE_TEAM_REPLY. Keeping it empty lets the handler decide.

[Answer]:

---

**[Q4]: Should the graph state track the conversation history (all Content objects), or rebuild it each time from the state?**

Options:
- a. **Store the conversation list in state** - Simpler, each step appends to it
- b. Rebuild from other state fields - More complex
- c. Other (please describe)

**Recommendation: a** - LangGraph state should contain the conversation as a list of Content objects that grows with each step. This is the standard pattern for multi-turn conversations.

[Answer]:

---

**[Q5]: When calling tools, if one tool call fails with an exception, should the agent:**

Options:
- a. **Pass the error to the model in tool_reply()** - Let the model see the failure and decide what to say
- b. Stop immediately with an error - Fail fast
- c. Skip the failed tool and only report successes
- d. Other (please describe)

**Recommendation: a** - `tool_reply()` already handles exceptions: it creates a function_response with an "error" field. The model can then explain the problem to the user or try something else.

[Answer]:

---

**[Q6]: In the routing edge function, when checking if MAX_AI_CALLS is reached, should it count before or after incrementing?**

Options:
- a. **Check if we've REACHED the limit** (ai_calls >= MAX_AI_CALLS) - Stop at exactly 4 calls
- b. Check if we've EXCEEDED the limit (ai_calls > MAX_AI_CALLS) - Would allow 5 calls
- c. Other (please describe)

**Recommendation: a** - The requirement is "at most 4 AI calls", meaning <= 4. After the 4th call, ai_calls becomes 4, so we check >= 4 to stop.

[Answer]:

---

## Assumptions

1. **Staff ID pattern:** E followed by exactly 3 digits (E012, E017, etc.), case-insensitive
2. **Guard runs before agent:** handler.py already calls guard.refusal_for() first, so a refused message never reaches agent.answer()
3. **State schema:** The graph state will include: conversation (list), steps (list), ai_calls (int), token counts (ints), tool_results (list), reply (str)
4. **Tool execution:** All tool calls from one AI response are executed together before looping back to the model
5. **LangGraph version:** 1.2.16 as pinned, using StateGraph, not MessageGraph or deprecated APIs
6. **No conversation history:** This module doesn't use the message history from earlier turns (Module 3 scope)

Do these assumptions and questions align with your understanding?
