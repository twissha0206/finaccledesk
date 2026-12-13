# Module 4 audit trail

## Start, 2026-12-13T09:31:35Z
**Student said:**
```
Add the course date to your .env (once, from this module on). Open .env in a text editor (Mac: open -e .env; Windows: notepad .env), add this line at the end, save, and close the editor. If your .env already has an APP_NOW line, leave it as it is and don't add a second one.

APP_NOW=2026-12-09T14:45:00+05:30
Why: every date rule counts from this course date, never from your computer's clock, so everyone gets the same answers. It is a date, not a key.
```

**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code (claim_rules.py, claim_decision.py, receipt_flow.py, tests/test_module4.py, receipt_reader.py). The .env already has APP_NOW configured.
**Decision:** Starting Module 4 with the Requirements stage.

## Requirements, 2026-12-13T09:35:00Z
**Student said:** "done"
**Done:** Wrote requirement-verification-questions.md with 5 questions (all answered A), then wrote requirements.md covering the three rules, their order, the return structure, and the guardrails.
**Decision:** Waiting for approval of requirements.md.

## Requirements approved, 2026-12-13T09:36:08Z
**Student said:** "next"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan.

## Execution plan, 2026-12-13T09:36:08Z
**Student said:** (continuing)
**Done:** Wrote execution-plan.md with 7 implementation steps, the file to change (claim_rules.py only), tests to run, and what we won't do.
**Decision:** Waiting for approval of execution-plan.md.

## Execution plan approved, 2026-12-13T09:37:27Z
**Student said:** "next"
**Done:** Execution plan approved.
**Decision:** Moving to Code generation plan.

## Code generation plan, 2026-12-13T09:37:27Z
**Student said:** (continuing)
**Done:** Wrote code-generation-plan.md with 8 steps as checkboxes: parse data, build duplicate set with helper function, check each rule (FIN-001, FIN-003, FIN-008), build checks list, determine decision, return result.
**Decision:** Waiting for approval of code-generation-plan.md.

## Code generation plan approved, 2026-12-13T09:39:10Z
**Student said:** "next"
**Done:** Code generation plan approved.
**Decision:** Moving to Code and test run.

## Code and test run, 2026-12-13T09:42:59Z
**Student said:** "continue"
**Done:** Implemented decide_claim() with all 8 steps: normalize vendors, check FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates, determine decision with correct precedence, return structured result. All checkboxes ticked in code-generation-plan.md. Ran tests.
**Decision:** Waiting for student to review test results and run done checks.

## Finish, 2026-12-13T09:50:39Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Updated guide-state.md to Finish stage. Ready to stage files, check for keys, and commit.
**Decision:** Proceeding with key check and commit.
