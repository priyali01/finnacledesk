# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError).

**Why:** This is the one piece that talks to Gemini. Everything else (handler, server, CLI, UI, tests) is already working and waiting for this function.

**What stays the same:** Everything above the function (imports, MODEL_NAME, GeminiAPIError class, @traceable decorator) and everything below (nothing - this is the last function in the file).

## Implementation Order

### Step 1: Write the function body
- Add retry decorator using tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create a helper function that wraps the actual Gemini call (the decorator will retry this helper)
- Measure start time before calling the helper
- Inside the helper: create Gemini client, call generate_content, extract reply text and token counts
- Measure end time after the helper returns (or after all retries fail)
- Return dict with reply, usage_metadata, and duration
- If all retries fail, raise GeminiAPIError

### Step 2: Run the tests
- Run `uv run pytest tests/test_module1.py` to verify all test cases pass (the live test will be skipped)
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real Gemini API
- Run `uv run check.py` to verify the full setup

## Tests to Write
No new tests needed. The locked test file `tests/test_module1.py` already has all the test cases:
- Returns the answer text
- Returns real token counts from usage_metadata
- Sends the question and system instruction correctly
- Reports call duration
- Retries on failure
- Gives up after 3 attempts and raises GeminiAPIError

If I want to add extra tests (optional), I would create a new file like `tests/test_module1_extra.py`.

## What We Will NOT Do
- **Will NOT change** any other files (handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py)
- **Will NOT change** the imports, MODEL_NAME, GeminiAPIError, or @traceable decorator in gemini_client.py
- **Will NOT add** logging of API keys or message contents
- **Will NOT estimate** token counts - only read them from the response
- **Will NOT add** validation of the API key (if it's wrong, the call will fail and get retried, which is the right behavior)
- **Will NOT add** rate limiting or caching (out of scope for Module 1)
- **Will NOT add** support for images or conversation history (handler.py will add that in later modules)
