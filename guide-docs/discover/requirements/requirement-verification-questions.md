# Requirements Verification Questions - Module 1

These questions clarify what the `call_gemini()` function should do. Please fill in your answers below each question.

---

## Question 1: Empty response handling
When Gemini returns a response but with no text content (empty string), should we:

**A)** Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string
**B)** Retry the call, treating it as a failure
**C)** Raise a GeminiAPIError
**D)** Other (please describe)

**Recommended: A** - Return the empty string as-is. The handler can decide how to present it, and it's a valid (though unusual) response with real token usage.

[Answer]: A

---

## Question 2: What exceptions should trigger a retry?
When a call to Gemini fails, which exceptions should we catch and retry?

**A)** Only network errors (connection timeout, 503 service unavailable)
**B)** Any exception from the `generate_content()` call
**C)** Specific Google API errors (resource exhausted, unavailable, internal)
**D)** Other (please describe)

**Recommended: B** - Catch any exception, since the tests simulate generic `RuntimeError`. Real-world Gemini can fail in various ways, and retrying is safe.

[Answer]: B

---

## Question 3: Retry wait pattern
The task specifies `wait_exponential(multiplier=1, min=1, max=4)`. This means:

- First retry: wait 1 second
- Second retry: wait 2 seconds
- Third attempt would wait 4 seconds (but we stop after 3 attempts total)

Is this the wait pattern you want?

**A)** Yes, use those exact tenacity parameters
**B)** Use a different exponential pattern (please describe)
**C)** Use fixed wait times
**D)** Other (please describe)

**Recommended: A** - Follow the task specification exactly.

[Answer]: A

---

## Question 4: GeminiAPIError message after all retries fail
When all 3 attempts fail, what message should the `GeminiAPIError` contain?

**A)** A generic message like "Gemini API unavailable after 3 attempts"
**B)** The last exception's message
**C)** A combined message with all error details
**D)** Other (please describe)

**Recommended: A** - A short, generic message. The handler will turn it into a user-friendly reply, and detailed logging happens at the call site.

[Answer]: A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **The `@traceable` decorator stays exactly as written** - it's already set up to read token counts from the dict we return.

2. **We don't need to validate the API key** - `genai.Client()` will raise an exception if the key is missing or invalid, which is fine.

3. **Response structure is as the tests expect** - The response object has `.text` for the reply and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`.

4. **Duration measurement includes all retry time** - If the first call fails and the second succeeds after a 1-second wait, the total duration includes that wait.

5. **The locked tests define correct behavior** - Since `tests/test_module1.py` can't be changed, its assertions are the specification.

Please review these assumptions and let me know if any need to change.
