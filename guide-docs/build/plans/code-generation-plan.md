# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### File: `gemini_client.py`

#### Step 1: Set up the retry decorator and time tracking
- [x] Remove the `NotImplementedError` line
- [x] Add a nested helper function `_make_call()` inside `call_gemini()` that will do the actual Gemini API call
- [x] Decorate the helper with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Record start time using `time.time()` before calling the helper

**Why this way:** Tenacity's @retry decorator needs to wrap a function, so we create a helper inside. We measure time outside the helper so we capture the total duration including retry waits.

#### Step 2: Implement the helper function that calls Gemini
- [x] Inside `_make_call()`: create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Store the response and return it

**Why this way:** This follows the exact API format specified in the rules. The helper returns the response object so we can process it after retries succeed.

#### Step 3: Extract the reply text
- [x] After the helper returns, get the reply text with `response.text`
- [x] Handle case where text might not exist: use `getattr(response, "text", "")` to default to empty string

**Why this way:** FR2 says if there's no text, return empty string (not an error). getattr with a default handles this cleanly.

#### Step 4: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` and store as `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` and store as `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` and store as `total_tokens`
- [x] Build the usage_metadata dict with keys: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why this way:** FR3 requires exact token counts from the response. The test verifies these exact field names in the returned dict.

#### Step 5: Calculate duration and return the result
- [x] Record end time using `time.time()`
- [x] Calculate duration as `end_time - start_time`
- [x] Return dict with three keys: `{"reply": ..., "usage_metadata": {...}, "duration": ...}`

**Why this way:** FR6 requires total duration including retries. By measuring outside the helper, we capture everything.

#### Step 6: Handle the case where all retries fail
- [x] Wrap the helper call in try/except
- [x] Catch any exception after retries are exhausted
- [x] Raise `GeminiAPIError("Failed after 3 attempts")`

**Why this way:** FR5 requires raising GeminiAPIError after 3 failures. Tenacity will try 3 times, then let the exception through. We catch it and convert to our custom error.

### Verification Steps

#### Step 7: Run the locked tests
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass (live test skipped)
- [x] Check that the output shows "passed" for all 6 tests

**Success criteria:** All non-live tests pass, confirming retry logic, token extraction, and error handling work correctly.

#### Step 8: Test with real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify it prints a reply (actual text from Gemini)
- [x] Verify the usage section shows real token counts (all > 0)

**Success criteria:** Real API call succeeds and reports actual token usage.

#### Step 9: Run the full setup check
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS (7 checks total)

**Success criteria:** All environment checks, endpoints, and the full integration work end-to-end.

## Notes on Implementation Approach

**Why a nested function with decorator:** Tenacity's @retry needs to decorate a function. We could put @retry on call_gemini itself, but then we couldn't measure the total duration including retry waits (the measurement would be outside the retried function). By using a nested helper, we control timing from the outer function while letting tenacity handle retries on the inner one.

**Why getattr for text:** The Gemini response might have no text in edge cases. Rather than risking an AttributeError, we safely extract with a default empty string, which matches FR2.

**Why we don't validate the API key:** If the key is missing or invalid, genai.Client will raise an exception, which triggers a retry, then ultimately raises GeminiAPIError. This is the correct behavior per FR4 and FR5 - no need for separate validation.
