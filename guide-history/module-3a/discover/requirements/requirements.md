# Requirements: Module 3a — Get My Expense Claims Tool

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's expense claims as JSON. The tool protects privacy by learning who is asking from the system (the request's `_meta`), never from the AI model's arguments.

## Functional Requirements

### FR1: Return only the asker's claims
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr()`, filters `data/expense_claims.csv` to claims where `employee_id` matches, and returns them as a JSON array, sorted by `submitted_on` date with newest first.

**Test:** `uv run tools_check.py --as E017` returns only claim EXP-0033. `uv run tools_check.py --as E012` returns EXP-0031 and EXP-0027 in that order.

### FR2: Accept no inputs
The tool's input schema is a Pydantic model with no fields, so the AI model has no way to specify an employee ID in the arguments.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms the tool's `inputSchema` has no properties.

### FR3: Return all claim fields
Each returned claim includes all eight CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings, amounts are numbers in rupees.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` checks all fields are present and date format is correct.

### FR4: Handle missing or unknown asker
If the request has no `asker_id` in `_meta`, the tool raises an error with a message that includes the word "asker". If the asker_id is not in the CSV, the tool returns an empty array.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` checks the error case. `test_an_unknown_employee_gets_no_claims` checks that "E999" gets an empty array.

## Guardrails

**G1: Cross-employee data leak prevention**  
The tool must never return claims where `employee_id` does not exactly match the `asker_id` from the request's `_meta`. The AI model writes the tool's arguments, so the tool accepts zero arguments to prevent the model from naming an employee.

**How enforced:** The tool's Pydantic input model has no fields. The asker_id is read with `getattr(ctx.request_context.meta, "asker_id", None)`, which the model cannot see or change. The CSV filter uses exact string match on `employee_id`.

**G2: MCP protocol integrity**  
The tool must log only to standard error. Any output to standard output breaks the MCP server's JSON-RPC communication with the desk.

**How enforced:** Use the existing `logger` (configured for stderr) for any logging. No `print()` statements. The tool returns JSON via FastMCP's return value, not by printing.

## Success Criteria

The module is complete when:

1. `uv run pytest tests/test_module3a.py` — all tests pass
2. `uv run tools_check.py --as E017` — lists EXP-0033 only
3. `uv run tools_check.py --as E012` — lists EXP-0031 and EXP-0027 in that order
4. `uv run check.py` — every line passes
