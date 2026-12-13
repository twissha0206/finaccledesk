# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Fill the function that splits the handbook markdown into 12 rule passages.

**How:** Use `RULE_ID_PATTERN` (already defined) to find all headings with `re.finditer()`. For each match, extract the rule_id (group 1) and title (group 2). Slice the text from the end of this heading to the start of the next heading (or end of file for the last rule). Trim whitespace. Build `full_content` as `f"{rule_id} {title}\n\n{text}"`. Return a list of dicts.

**Why:** The index needs one passage per rule, with clean boundaries so no rule swallows another.

### 2. `handbook_search.py` - `search()` function
**What:** Fill the function that finds the TOP_K (5) closest handbook passages for a question.

**How:** Call `embed_question(question)` to get the question vector. Call `open_collection()` to get the Chroma collection. Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get the closest passages. Chroma returns lists: `ids`, `distances`, `metadatas`. Zip them together, calculate score as `max(0, min(1, 1 - distance))` for each, and build a list of dicts with rule_id, title, text, source (from metadata) and score. Return sorted by score descending (best first).

**Why:** The handler needs scored passages to build Gemini's context and calculate confidence.

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Fill the function that filters a reply's rule IDs to only those the search found.

**How:** Build a set of rule IDs from `passages` for fast lookup. Use `RULE_ID.finditer(reply)` (the regex is already defined) to find all rule IDs in the reply, case-insensitive. For each match, normalize to uppercase and check if it's in the found set. Keep only the first occurrence of each ID (use a seen set to track). Return the list in order.

**Why:** This prevents hallucinated rule IDs from appearing as sources in the UI.

## Tests to Write

No new test files needed. The locked test file `tests/test_module2.py` already covers all three functions with unit tests and integration checks.

## What Will Not Be Done

- No changes to `handler.py`, `main.py`, `ui/`, or the given helpers in `build_index.py` and `handbook_search.py`
- No changes to the locked test file `tests/test_module2.py`
- No new API endpoints or UI changes
- No optimization of embeddings or search (cosine similarity is sufficient for this module)

## Estimated Scope

One unit of work: three small functions, all data transformation with no new dependencies or infrastructure.
