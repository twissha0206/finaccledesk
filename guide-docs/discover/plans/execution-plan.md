# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (following the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server file where tools are registered. The existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Create a Pydantic input model `GetMyExpenseClaimsInput` with no fields (empty class body)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Accepts a `ctx: Context` parameter only (no other inputs)
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises an error if `asker_id` is None or empty
  - Reads `data/expense_claims.csv`
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts by `submitted_on` descending (newest first)
  - Returns JSON string of the claims array
- Include a comprehensive docstring for the AI model describing the tool, the returned fields, their formats, and that it takes no input

## Tests to Run

After implementing the tool, run these tests in order:

1. **`uv run pytest tests/test_module3a.py`** — Run the locked test suite to verify all requirements
2. **`uv run tools_check.py --as E017`** — Verify E017 sees only their claim (EXP-0033)
3. **`uv run tools_check.py --as E012`** — Verify E012 sees only their claims in correct order (EXP-0031, EXP-0027)
4. **`uv run check.py`** — Run the project's quality checks

## What Will Not Be Done

- **No changes to test files:** `tests/test_module3a.py` is locked and stays as-is
- **No changes to given files:** `mcp_runtime.py`, data files, and `tools_check.py` remain unchanged
- **No new data files:** Use the existing `data/expense_claims.csv` as-is
- **No authentication or authorization beyond asker matching:** The tool trusts the `asker_id` from the system; it doesn't verify the employee exists in `employees.csv` before filtering claims
- **No pagination or limiting:** Return all claims for the asker (the test data shows 1-2 claims per employee)
- **No data transformation beyond sorting:** Return CSV fields as-is, except converting to JSON structure
