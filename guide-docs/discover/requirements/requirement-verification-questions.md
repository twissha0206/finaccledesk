# Requirements Verification Questions: Module 3a

## Question 1: Sorting order for returned claims
When multiple claims exist for one employee, should they be sorted newest first by `submitted_on` date or by `expense_date`?

A. Sort by `submitted_on` (the date the claim was submitted to the system), newest first  
B. Sort by `expense_date` (the date the expense occurred), newest first  
C. Sort by claim_id in reverse order (since they appear sequential in the data)  
**D. Sort by `submitted_on` newest first (recommended)** — This is the typical business behavior: employees want to see what they filed most recently.

[Answer]:  D

## Question 2: What to return when an employee has no claims
How should the tool respond when an employee ID exists in employees.csv but has no claims?

A. Return an error message explaining no claims found  
B. Return an empty JSON array `[]`  
C. Return `null`  
**D. Return an empty JSON array `[]` (recommended)** — Simplest for the AI model to handle, and "no claims" is a valid state, not an error.

[Answer]: D

## Question 3: What to return for an unknown employee ID
If the asker_id is not in employees.csv (for example "E999"), what should happen?

A. Raise an error saying "Unknown employee"  
**B. Return an empty JSON array `[]` (recommended)** — The employee might exist in a system not reflected in this CSV, and "no claims" is safe.  
C. Log a warning and return empty array  
D. Other (please describe)

[Answer]: B

## Question 4: Which fields to include in the returned JSON
The CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should all be returned?

**A. Return all fields (recommended)** — The AI model can answer more kinds of questions (Who approved it? What vendor? What category?).  
B. Return only claim_id, expense_date, amount, status (the most common fields)  
C. Other (please describe)

[Answer]: A

## Question 5: Error handling for missing data files
What should happen if `data/expense_claims.csv` is missing or cannot be read?

A. Return an empty array silently  
**B. Raise an error that propagates to the caller (recommended)** — A missing file is a system problem, not a "no claims" state.  
C. Log an error to stderr and return empty array  
D. Other (please describe)

[Answer]: B

## Question 6: Should the tool validate the asker_id format
Should the tool check that asker_id looks like "E" followed by digits (e.g., E012)?

A. Yes, raise an error if the format is wrong  
**B. No, just use whatever asker_id is given (recommended)** — The desk controls this value, and format validation adds complexity for no security gain (the tool already filters by exact match).  
C. Other (please describe)

[Answer]: B

---

## Assumptions

1. **CSV structure is stable**: The column names and order in `expense_claims.csv` match what is shown in the given file.

2. **Date formats in CSV**: The dates in the CSV (`expense_date` and `submitted_on`) are already in YYYY-MM-DD format and don't need parsing or conversion.

3. **Amounts are in rupees**: The `amount` column values are numeric (or will be parsed as such) and represent rupees.

4. **The tool is read-only**: This tool only reads claims; it does not create, update, or delete them.

5. **Standard error for logging is configured**: The MCP server's logging is already set up to write to stderr (as shown by the existing `logger` in server.py).

6. **No pagination needed**: All of an employee's claims fit in one response. The test data shows employees with 1-2 claims each.
