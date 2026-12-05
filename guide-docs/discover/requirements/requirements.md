# Requirements: Module 1 - The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can reliably ask Gemini questions and accurately report what each answer costs in tokens.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
The function must create a Gemini client using the API key from the environment and call `generate_content` with the MODEL_NAME, the message text, and a configuration that includes the system instruction.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message content, and system instruction are passed correctly.

### FR2: Return the reply text
The function must extract the reply text from the response's `.text` attribute. If the response has no text, return an empty string (not an error).

**Test:** `test_it_returns_the_answer` checks that the reply field contains the text from Gemini's response.

### FR3: Return real token counts from the response
The function must read the token counts from the response's `usage_metadata` and return them in a dict with keys `input_tokens`, `output_tokens`, and `total_tokens` (mapped from `prompt_token_count`, `candidates_token_count`, and `total_token_count`). Never estimate or invent these numbers.

**Test:** `test_it_returns_the_real_token_counts` asserts the exact token values match what Gemini reported.

### FR4: Retry failed calls up to 3 attempts
If the generate_content call raises any exception, retry with exponential backoff (wait a little longer each time: 1s, 2s, 4s max). Allow at most 3 attempts in all. Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR5: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with a simple message like "Failed after 3 attempts". handler.py catches this and shows a friendly error to the user.

**Test:** `test_it_gives_up_after_three_attempts` expects GeminiAPIError to be raised after 3 failed attempts.

### FR6: Report total duration including retries
The function must measure wall-clock time from the start of the first attempt to the end of the successful attempt (or final failure), including all retry wait times. Return this as `duration` in seconds (float or int).

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key must be read from `.env` only (via `os.getenv("GEMINI_API_KEY")`). It must never be printed to logs, written to any file, or included in error messages.

**How enforced:** Use `os.getenv()` to read the key and pass it directly to `genai.Client()`. No logging or string formatting that includes the key.

**Test:** Manual inspection at Finish stage with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to ensure no key is in staged files.

### G2: Keep given code unchanged
The existing `@traceable` decorator, imports, MODEL_NAME, GeminiAPIError class, and all other given files must remain exactly as they are. Only the body of `call_gemini()` changes.

**How enforced:** Touch only the function body between the docstring and the NotImplementedError line.

**Test:** Execution plan checklist confirms only `gemini_client.py` changes (plus any optional extra test file).

### G3: LangSmith cost tracking depends on accurate tokens
LangSmith reads the `usage_metadata` dict from the return value to calculate cost. Invented or estimated token counts would corrupt cost tracking.

**How enforced:** Read tokens directly from the response object's usage_metadata attributes. No calculations or estimates.

**Test:** `test_it_returns_the_real_token_counts` asserts exact values, with a message reminding never to make them up.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes every line
