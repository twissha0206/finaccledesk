# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Create the Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields) to enforce that the tool accepts no arguments from the AI model.

- [x] **Step 2:** Write the tool function `get_my_expense_claims` with the `@mcp.tool()` decorator, accepting only `ctx: Context` as a parameter.

- [x] **Step 3:** Write the docstring for the tool that describes for the AI model:
  - What the tool returns (the asker's expense claims as JSON)
  - That it takes no input
  - Each field in the returned JSON and its format (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees, status, decided_by, submitted_on as YYYY-MM-DD)
  - The sort order (newest first by submission date)

- [x] **Step 4:** Inside the function, read the asker_id using `getattr(ctx.request_context.meta, "asker_id", None)` and raise a RuntimeError with a message containing "asker" if it's None or empty.

- [x] **Step 5:** Read the CSV file at `data/expense_claims.csv` using Python's `csv.DictReader` to get claims as dictionaries.

- [x] **Step 6:** Filter the claims to include only those where `employee_id` matches the `asker_id` exactly (string comparison).

- [x] **Step 7:** Sort the filtered claims by `submitted_on` in descending order (newest first) using `sorted()` with a key function.

- [x] **Step 8:** Convert numeric `amount` field from string to number for each claim.

- [x] **Step 9:** Return the claims list as a JSON string using `json.dumps()` with `ensure_ascii=False` (following the pattern from `search_handbook`).

- [x] **Step 10:** Add a log statement using `logger.info()` to log when the tool is called and by whom (similar to `search_handbook`).

- [x] **Step 11:** Run `uv run pytest tests/test_module3a.py` to verify all tests pass.

- [x] **Step 12:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 13:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 14:** Run `uv run check.py` and verify every line passes.
