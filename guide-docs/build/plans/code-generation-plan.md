# Code Generation Plan - Module 1: The Gemini Call

This plan describes how to implement `call_gemini()` in `gemini_client.py`. Each step has a checkbox that will be ticked when complete.

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define an internal function `_call_with_retry()` that takes the same parameters as `call_gemini()`
- [x] Apply the `@retry` decorator from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] This function will contain the actual Gemini API call logic

**Why a helper:** The `@retry` decorator needs to wrap the API call itself, but we also need to measure total time outside the retry logic. Using a helper function keeps the timing measurement separate.

### Step 2: Implement the API call in the helper
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Extract the reply text: `reply = response.text` (use empty string if no text)
- [x] Extract token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Return a dict with the reply and token counts (not duration yet—that's measured in the outer function)

**Exception handling:** The tenacity decorator will catch any exception and retry up to 3 times. After 3 failures, the exception propagates up.

### Step 3: Implement the main call_gemini() function
- [x] Record the start time: `start_time = time.time()`
- [x] Try to call `_call_with_retry(message_text, system_instruction)` and catch tenacity's `RetryError`
- [x] If successful, get the result dict from the helper
- [x] If `RetryError` is raised, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Add duration to the result dict: `result["duration"] = duration`
- [x] Return the complete result dict with keys: `reply`, `usage_metadata`, `duration`

**Why this structure:** Timing wraps the entire retry process, so the duration includes all wait times. The exception handling converts tenacity's `RetryError` into our custom `GeminiAPIError`.

### Step 4: Verify the implementation
- [x] Run `uv run pytest tests/test_module1.py` and confirm all tests pass (live test skipped)
- [x] Check the test output shows all 6 non-live tests passed

**What passes means:** The fake Gemini client in the tests verifies we're calling the API correctly, returning the right structure, and handling retries properly.

## Technical Notes

**Token count mapping:** The response object uses different names than our return dict:
- `response.usage_metadata.prompt_token_count` → `usage_metadata["input_tokens"]`
- `response.usage_metadata.candidates_token_count` → `usage_metadata["output_tokens"]`
- `response.usage_metadata.total_token_count` → `usage_metadata["total_tokens"]`

**Empty response handling:** If `response.text` raises an AttributeError or is None, return an empty string `""` as the reply. This is a valid response with real token usage.

**The @traceable decorator:** We don't modify or interact with it—it's already in place and will automatically read the `usage_metadata` dict we return to send costs to LangSmith.
