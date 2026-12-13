# Requirements Verification Questions: Module 3b

## Q1: Staff ID pattern matching
When checking for other employees' staff IDs in a message, should the guard match only complete staff IDs (like "E012" as a separate word), or also partial matches within other text?

**Options:**
- **A) Match only word boundaries** (recommended) - "E012" and "e012" as separate words, not "CASE012" or "file012.txt"
- B) Match anywhere in text - even if part of another word
- C) Match only uppercase format (E012), not lowercase (e012)
- D) Other (please describe)

**Recommendation:** A, because staff IDs in normal conversation appear as separate words. This avoids false positives from filenames or codes.

[Answer]: A

---

## Q2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims and E013's claims"), should the guard:

**Options:**
- **A) Refuse if ANY staff ID is not the asker's** (recommended) - refuse the whole message
- B) Allow if the asker's own ID is also mentioned
- C) Allow as long as it's a comparison or aggregate request
- D) Other (please describe)

**Recommendation:** A, because the guardrail is that claims from other employees must never reach the model, regardless of context.

[Answer]: A

---

## Q3: Agent loop termination
When the agent reaches the 4 AI call limit without getting a final answer, should it:

**Options:**
- **A) Return an empty reply** (recommended) - reply is "" as the tests suggest, let handler.py add the fallback message
- B) Return a specific "I couldn't complete this request" message
- C) Return the last tool result as text
- D) Other (please describe)

**Recommendation:** A, because handler.py already has `FINANCE_TEAM_REPLY` for empty replies, and this keeps the agent simple.

[Answer]: "Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

---

## Q4: Tool call ordering in steps
When the model asks for multiple tools in one AI call, should the steps show:

**Options:**
- **A) One AI step, then one tool step per tool called** (recommended) - matches the test expectation "ai, tool, ai" for single tool
- B) One AI step, then one combined tool step for all tools
- C) Interleave: AI step, tool step, AI step, tool step if multiple tools
- D) Other (please describe)

**Recommendation:** A, because the test checks for ["ai", "tool", "ai"] pattern and each tool call is a separate operation worth showing.

[Answer]: A

---

## Q5: State dictionary structure
The LangGraph state should track:

**Options:**
- **A) conversation (list of Content), steps (list), usage counters, tool_results, final reply** (recommended)
- B) Only conversation and reply, calculate rest at the end
- C) Add session and asker_id to state for access in nodes
- D) Other (please describe)

**Recommendation:** A, because we need to accumulate steps as they happen, track usage across calls, and collect tool results for handler.py's citation logic.

[Answer]: A

---

## Q6: Edge routing logic
After a model call, the routing edge should go to the tool step if:

**Options:**
- **A) The model asked for tools AND ai_calls < MAX_AI_CALLS** (recommended)
- B) The model asked for tools, regardless of call count (stop only in model step)
- C) The model asked for tools AND ai_calls <= MAX_AI_CALLS (allowing 5th call)
- D) Other (please describe)

**Recommendation:** A, because the guardrail is "at most 4 AI calls", and we must refuse the tool request if it would lead to a 5th call.

[Answer]: A

---

## Assumptions

1. The existing `model_tools.py` functions are correct and complete; I will use them as-is.
2. Staff IDs follow the format: letter E (case-insensitive) followed by exactly 3 digits.
3. The MCP server is running and the tools `search_handbook` and `get_my_expense_claims` work correctly.
4. `handler.py` will handle empty replies by showing the FINANCE_TEAM_REPLY message, so the agent doesn't need its own fallback text.
5. LangGraph version 1.2.16 is compatible with the approach (StateGraph with nodes and conditional edges).
6. The agent should not maintain conversation memory across messages (each call to answer() is independent).
