# Module 1 Audit Trail

## Start, 2026-12-05T12:42:07Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how an application talks to an AI model, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`, which asks Gemini through `call_gemini()` in `gemini_client.py` and shows the reply with its token counts.

Everything works except the one piece that talks to Gemini: `call_gemini()` is empty. A real service desk must answer reliably and know what each answer costs, so the call has to retry when Gemini is busy and report the real token counts that Gemini charges for.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `gemini_client.py`: the imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` line above `call_gemini()`, which sends each call to LangSmith with its tokens and cost. Only the body of `call_gemini()` is yours.

- `handler.py`, `main.py`, `ask.py`, `check.py` and `ui/`: the desk, the chat page's server, the terminal command and the setup check. `handler.py` turns a `GeminiAPIError` into a friendly reply.

- `tests/test_module1.py`: the tests your work must pass. They use a fake Gemini, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`, as its docstring describes.

</task>

<rules>

- Call Gemini with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

- Read the token counts from the response's `usage_metadata` `prompt_token_count`, `candidates_token_count`, `total_token_count`). Never estimate or invent them: LangSmith's cost comes from these numbers.

- Try at most 3 times in all, waiting a little longer each time (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`), then raise `GeminiAPIError` with a short message.

- The key stays in `.env`. Never print it, log it, or write it into any file.

- Keep the `@traceable` line and the library versions in `pyproject.toml` as they are. If you think a version is wrong, check PyPI rather than your memory.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module1.py` passes (the live test is skipped).

2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply, and its usage shows real token counts above zero.

3. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `call_gemini()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code (gemini_client.py, handler.py, tests, checklist, workflow). Created guide-state.md and audit.md.

**Decision:** Starting Requirements stage. Moving to questions file next.


## Requirements, 2026-12-05T13:13:52Z
**Student said:** "approved"

**Done:** Requirements document written with 6 functional requirements (call Gemini, return reply, return real token counts, retry up to 3 times, raise error after failures, measure duration) and 3 guardrails (API key security, keep given code unchanged, accurate token tracking).

**Decision:** Requirements approved. Moving to Execution Plan.


## Execution Plan, 2026-12-05T13:20:48Z
**Student said:** "approved"

**Done:** Execution plan written showing only gemini_client.py changes (fill call_gemini function body), 2-step implementation (write function with retry, run tests), and 8 explicit "will not do" items.

**Decision:** Execution plan approved. Moving to Code Generation Plan (Build phase).


## Code Generation Plan, 2026-12-05T13:24:19Z
**Student said:** "yeah approved"

**Done:** Code generation plan written with 9 steps (6 implementation, 3 verification), including explanations of design choices (nested function for timing, getattr for safe text extraction, no key validation).

**Decision:** Code generation plan approved. Starting implementation.


## Code and Test Run, 2026-12-05T13:41:12Z
**Student said:** "FinnacleDesk

Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 1: the Gemini call"."

**Done:** Implemented call_gemini() function with retry logic, token extraction, and duration measurement. All tests passed: pytest (6 passed, 1 skipped), real API test (reply with tokens: 44 input, 41 output, 85 total), check.py (7/7 passed). Test report written to guide-docs/build/test-report.md.

**Decision:** Code and test run complete. Moving to Finish stage for key check and commit.
