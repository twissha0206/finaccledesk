# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook, a rule's text runs from the end of its heading line to the start of the next rule's heading. Should the text include the blank lines around it, or should they be trimmed?

**Options:**
A. Keep all blank lines exactly as they appear  
B. Trim leading and trailing whitespace from the text (recommended)  
C. Remove all blank lines completely  
D. Other (please describe)

**Recommended:** B - Trim spaces so each rule holds its paragraph cleanly without extra blank lines at the start or end.

[Answer]: B

---

## Question 2: Score calculation from Chroma distance
Chroma returns a cosine distance (0 means identical direction, 2 means opposite). The score you want is similarity (1 = best match, 0 = no match). Should the score be clamped if the distance is negative or greater than 2 (which shouldn't happen, but could from floating-point rounding)?

**Options:**
A. No clamping, trust Chroma's distance is always 0 to 2  
B. Clamp to 0..1: `max(0, min(1, 1 - distance))` (recommended)  
C. Raise an error if distance is outside 0 to 2  
D. Other (please describe)

**Recommended:** B - Clamp to keep the score between 0 and 1, handling any edge case gracefully.

[Answer]: B

---

## Question 3: Order of rule IDs in citations
The reply might name the same rule ID multiple times, for example "Per FIN-001, meals are covered (FIN-001)." Should `found_rule_ids()` return the ID once or twice?

**Options:**
A. Return each ID only once, in the order it first appears (recommended)  
B. Return each ID every time it appears (duplicates allowed)  
C. Return IDs sorted alphabetically  
D. Other (please describe)

**Recommended:** A - Each ID once, first mention wins, so the citations list is clean and matches the reply's flow.

[Answer]: A

---

## Question 4: Case sensitivity in rule ID matching
Rule IDs in the handbook are uppercase (FIN-001). If the reply writes "fin-001" in lowercase, should it be recognized as the same rule?

**Options:**
A. Case-insensitive matching: fin-001, FIN-001, Fin-001 all match (recommended)  
B. Case-sensitive: only uppercase FIN-001 matches  
C. Normalize reply text to uppercase before matching  
D. Other (please describe)

**Recommended:** A - Case-insensitive matching, so a lowercase mention is still recognized as a citation.

[Answer]: A

---

## Assumptions

1. **The handbook pattern is fixed:** Every rule heading matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`, and the given `RULE_ID_PATTERN` in `build_index.py` is correct.

2. **Chroma returns passages in distance order:** The collection's `query()` method returns results sorted by distance (best match first), so I only need to convert distance to score and add it to each passage.

3. **All 12 rules are well-formed:** The saved handbook in `handbook/finance-policy.md` has 12 rules, each with a heading and text, and no rule is missing or malformed.

4. **The given helpers are trusted:** `open_collection()`, `embed_question()`, and the embedding/storing logic in `build_index.py` are correct and don't need changes.

5. **No Unicode or encoding edge cases:** The handbook text is UTF-8 and doesn't have unusual characters that would break the regex or text processing.
