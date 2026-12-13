# Requirements - Module 2: RAG over the Finance Handbook

## Goal

FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's general knowledge. The desk searches the handbook for the most relevant rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This keeps answers grounded in company policy and lets the Finance team audit every citation.

## Functional Requirements

### FR1: Split the handbook into indexed passages
The handbook is split into one passage per rule. Each rule has a heading that matches the pattern `### **[RULE-ID] Title**` (for example `### **FIN-001 Meals**`). Each passage holds the rule's ID, title, text (from the end of the heading to the start of the next heading, trimmed), and full_content (ID, title and text together, which is what gets embedded).

**Test:** `split_into_rules()` returns 12 passages from the saved handbook, each with `rule_id`, `title`, `text` and `full_content`. FIN-001's text includes "2,500" but not "FIN-003", proving the text stops at the next heading.

### FR2: Search returns the closest passages with similarity scores
Given a question, the search embeds it, queries the Chroma index, and returns the TOP_K (5) closest passages, best match first. Each passage includes the rule's metadata (rule_id, title, text, source) and a score from 0 to 1, where 1 is a perfect match and 0 is unrelated. The score is `1 - distance`, clamped to [0, 1].

**Test:** A fake embedder points the question at FIN-003. The search returns FIN-003 first with a score above 0.99, and all passages have scores between 0 and 1 in descending order.

### FR3: Only rule IDs the search found are shown as sources
The reply might name rule IDs. Only IDs that appear in the search's passages are returned, in the order the reply first mentions them. A made-up ID like FIN-099 is never returned, so it never appears as a source on the chat page.

**Test:** The search finds FIN-001 and FIN-011. The reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)." `found_rule_ids()` returns `["FIN-001"]` only, with no duplicates.

## Guardrails

**No hallucinated sources:** A rule ID that the search didn't find is never shown as a source, even if Gemini names it. This is enforced by `found_rule_ids()`, which filters the reply's IDs against the passages' IDs. Plain Python logic does this check; no AI call is involved, so the filtering is deterministic.

**No swallowed rules:** When splitting, a rule's text must stop at the next heading, not run past it. The regex finds all headings, and the text is sliced from one heading's end to the next heading's start. This ensures every rule is indexed separately.

**Score accuracy:** The similarity score must stay between 0 and 1, even if Chroma returns an unusual distance. The formula `max(0, min(1, 1 - distance))` clamps the result, preventing negative or above-1 scores that would confuse the confidence calculation in `handler.py`.

**Missing index handling:** If the handbook index hasn't been built, `search()` lets `open_collection()` raise `FileNotFoundError` with a helpful message. The handler catches this exception and continues without handbook context, falling back to Gemini's general knowledge. This keeps the error handling at the right layer: search functions expect the index to exist; the caller decides how to handle its absence.

## How Requirements Are Tested

- **Unit tests** (`tests/test_module2.py`): 
  - `test_the_handbook_splits_into_its_12_rules`: 12 passages, all with valid rule IDs
  - `test_each_rule_has_its_id_title_and_text`: FIN-001's text has "2,500" and doesn't have "FIN-003"
  - `test_the_closest_rule_comes_first`: fake embedder, FIN-003 is first with score > 0.99
  - `test_passages_are_best_first_with_all_their_fields`: scores descend, all 0..1, all fields present
  - `test_only_rule_ids_the_search_found_are_kept`: reply names FIN-099 and FIN-001; only FIN-001 returned
  - `test_a_made_up_rule_is_never_shown_as_a_source`: handler returns citations with FIN-001 only, not FIN-099

- **Integration test** (`uv run build_index.py`): ends with "Rules indexed: 12"

- **End-to-end tests** (`uv run ask.py`):
  - "What is my meal limit?" cites FIN-001
  - "What does rule FIN-099 say?" shows no citation for FIN-099

- **Linting** (`uv run check.py`): all lines PASS
