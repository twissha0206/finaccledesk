# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function in `gemini_client.py` so FinnacleDesk can reliably ask Gemini for answers and accurately report what each answer costs in tokens. The function must handle temporary failures by retrying, and must never estimate token counts—it reads the real numbers that Gemini charges for.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, calls Gemini's API using the specified client and model configuration, and returns the answer text. An empty answer (empty string) is valid and returned as-is.

**Test:** `test_it_returns_the_answer` verifies the reply comes through correctly.

### FR2: Report real token usage from Gemini's response
The function reads three token counts from the response's `usage_metadata` field—input tokens (`prompt_token_count`), output tokens (`candidates_token_count`), and total tokens (`total_token_count`)—and returns them in the result dict. These numbers are never estimated or invented: LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts` verifies all three counts match what Gemini reported.

### FR3: Measure and report call duration
The function measures how long the call took, including any retry delays, and returns the duration in seconds. This tells the user how responsive the desk is.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR4: Send the correct model, message, and instruction
The function calls Gemini with `MODEL_NAME` (gemini-3.5-flash-lite), the message text as `contents`, and the system instruction wrapped in `GenerateContentConfig`.

**Test:** `test_it_sends_the_question_and_the_instruction` inspects what was sent to the API.

### FR5: Retry on failure, up to 3 attempts
If a call fails (any exception), the function waits and tries again. It makes at most 3 attempts total, with exponential backoff: 1 second before the second attempt, 2 seconds before the third. If all 3 fail, it raises `GeminiAPIError`.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR6: Raise GeminiAPIError after retries exhausted
When all retry attempts fail, the function raises `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts". The handler catches this and shows a friendly error to the user.

**Test:** `test_it_gives_up_after_three_attempts` checks the exception is raised.

## Guardrails

### G1: API key never leaves `.env`
The key is read from the environment variable `GEMINI_API_KEY` using `os.getenv()`. The key is never logged, printed, or written to any file. This keeps credentials secure.

**Enforcement:** Code only calls `os.getenv("GEMINI_API_KEY")` and passes it directly to `genai.Client()`. No logging or output of the key value.

**Test:** At Finish, the command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no key patterns in staged files.

### G2: Token counts are never made up
Token counts come only from `response.usage_metadata`. They are never estimated, calculated, or hardcoded. This guarantees accurate cost tracking in LangSmith.

**Enforcement:** Code reads the three fields from `usage_metadata` and returns them directly. No fallback to zero or estimated values.

**Test:** `test_it_returns_the_real_token_counts` verifies the exact counts Gemini provided are returned.

### G3: The `@traceable` decorator is preserved
The existing `@traceable` line above `call_gemini()` must stay unchanged. It sends call metadata to LangSmith for observability and cost tracking.

**Enforcement:** Do not modify or remove the `@traceable` line.

**Test:** Visual inspection that the line remains: `@traceable(run_type="llm", name="gemini_call", metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})`

## Summary

This module adds the one missing piece to FinnacleDesk: a reliable AI call that handles failures gracefully and tracks costs accurately. With retry logic, the desk stays responsive even when Gemini is briefly overloaded. With real token counts, every call's cost is visible in LangSmith, so the organization knows what it spends on AI.
