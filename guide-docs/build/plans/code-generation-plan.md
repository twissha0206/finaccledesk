# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Calculate text start position: `match.end()` (end of the heading line)
- [x] Calculate text end position: start of next heading, or end of string for last rule
- [x] Slice text from start to end, then `.strip()` to remove whitespace
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `ids[0]`, `distances[0]`, `metadatas[0]` from the result (Chroma wraps in lists)
- [x] Zip them together and iterate to build passages
- [x] For each passage, calculate `score = max(0, min(1, 1 - distance))`
- [x] Build dict with `rule_id` (from metadata), `title`, `text`, `source`, and `score`
- [x] Return the list (already sorted best-first by Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs from passages: `{p["rule_id"].upper() for p in passages}`
- [x] Use `RULE_ID.finditer(reply)` to find all rule ID matches in the reply
- [x] Create empty result list and seen set for deduplication
- [x] For each match, normalize to uppercase: `match.group().upper()`
- [x] If the ID is in the found set and not in seen, add to result and mark as seen
- [x] Return the result list

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all pass (live test skipped)
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and verify all lines PASS

## Step 5: Write test report
- [x] Quote the pytest summary line showing tests passed
- [x] Quote the "Rules indexed: 12" line from build_index.py
- [x] Quote the citations from the meal limit question
- [x] Quote the lack of FIN-099 citation from the FIN-099 question
- [x] Quote the check.py output showing all PASS
