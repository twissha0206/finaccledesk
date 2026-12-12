# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini()` function. The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are already in place and won't be changed.

**What will be added:**
- Create Gemini client with API key from environment
- Apply tenacity retry decorator to an internal helper function
- Call Gemini's `generate_content()` with the specified parameters
- Extract and return the reply text, token counts, and duration
- Measure total time including retries
- Raise `GeminiAPIError` when retries are exhausted

**Order:** This is the only code change in the module.

## Tests

### Existing tests (will verify our implementation)
Run `uv run pytest tests/test_module1.py` to verify:
- `test_it_returns_the_answer` - reply text comes through
- `test_it_returns_the_real_token_counts` - all three token counts are correct
- `test_it_reports_how_long_the_call_took` - duration is measured
- `test_it_sends_the_question_and_the_instruction` - correct parameters sent to API
- `test_a_failure_is_retried` - retry logic works
- `test_it_gives_up_after_three_attempts` - stops after 3 attempts
- `test_live_gemini_answers` - skipped (only runs when RUN_LIVE=1)

### Additional verification
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real Gemini API
- Run `uv run check.py` to verify all setup checks pass

### No new test files
The locked tests fully specify the behavior. No additional test file is needed.

## What Will Not Be Done

- **Will not modify** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py` - these are given and locked
- **Will not add** conversation history support (that's Module 3)
- **Will not add** image handling (that's Module 2)
- **Will not add** logging beyond what's already in the given files
- **Will not change** library versions in `pyproject.toml`
- **Will not add** input validation (the handler already checks for empty messages)

## Summary

This is a focused change: one function body in one file. The implementation will use tenacity for retries, measure time with Python's `time` module, extract token counts from the response object, and follow the exact API calling pattern specified in the task rules.
