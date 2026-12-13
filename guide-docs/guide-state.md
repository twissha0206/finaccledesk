# G.U.I.D.E. State: Module 3a

**Current stage:** Finish
**Stages done:** Start, Requirements, Execution Plan, Code Generation Plan, Code and Test Run

## Module
Module 3a: get_my_expense_claims tool

## Notes
Module 3a implementation complete. The tool:
- Reads asker_id from ctx.request_context.meta using getattr()
- Has no inputs (empty Pydantic model)
- Returns only the asker's claims from expense_claims.csv
- Sorts by submitted_on newest first
- Returns all CSV fields with amount as number

All tests pass:
- pytest tests/test_module3a.py: 7 passed
- tools_check.py --as E017: EXP-0033 only
- tools_check.py --as E012: EXP-0031 and EXP-0027 in correct order
- check.py: 8/8 passed

Ready for Finish stage: key check and commit.
