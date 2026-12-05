# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When Gemini returns a response but with no text (empty answer), should we:

A. Treat it as success and return an empty reply string ✓ **Recommended**  
B. Treat it as an error and retry  
C. Raise GeminiAPIError immediately  
D. Other (please describe)

**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, which suggests returning empty string is valid. This keeps retries for real failures (network, rate limit) rather than content issues.

[Answer]:A

---

## Question 2: Retry behavior specifics
Which exceptions should trigger a retry?

A. Any exception from the generate_content call ✓ **Recommended**  
B. Only specific network/rate-limit exceptions  
C. Only RuntimeError as shown in the test  
D. Other (please describe)

**Reason:** The test uses RuntimeError("503 The model is overloaded"). Real Gemini could raise various exceptions (network timeout, rate limit, server error). Being generous with retries helps reliability.

[Answer]:A

---

## Question 3: Duration measurement
Should the duration include:

A. Only the final successful call's time  
B. The total time including all retry waits ✓ **Recommended - CONFIRMED**  
C. Sum of all attempt durations without wait times  
D. Other (please describe)

**Reason:** "the seconds the call took, including any retries" suggests total wall-clock time from start to finish, which is what matters for user experience and cost tracking.

[Answer]: B

---

## Question 4: GeminiAPIError message content
When all retries fail, the error message should say:

A. "Failed after 3 attempts" (simple, no exception details) ✓ **Recommended**  
B. "Failed after 3 attempts: [original error message]"  
C. Just the original exception message  
D. Other (please describe)

**Reason:** handler.py catches GeminiAPIError and shows a generic friendly message, so the error text mainly helps debugging logs. Simple is enough.

[Answer]:A

---

## Assumptions

1. **Library versions are correct**: The pyproject.toml has `google-genai`, `langsmith`, and `tenacity` without version pins. I'll use them as installed, since the rules say to check PyPI only if I think a version is wrong.

2. **Response structure**: The Gemini response object will have a `.text` attribute for the reply and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` as integers.

3. **API key presence**: The .env file already has GEMINI_API_KEY set (since check.py verifies it). I won't validate the key inside call_gemini(); if it's missing or wrong, the genai.Client call will fail and get retried then raised.

4. **System instruction format**: Passing `system_instruction` as a string to `GenerateContentConfig` is the correct format for the google-genai library.

5. **Timing precision**: Using `time.time()` or similar at function start and end is sufficient for duration measurement; microsecond precision isn't needed.

6. **No logging of sensitive data**: I'll keep the existing logger but won't add any logging that could leak the API key or message contents beyond what's already there.
