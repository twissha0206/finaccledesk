# Requirements: Module 3b - Guard and Agent

## Goal
Add two privacy and cost guardrails to FinnacleDesk: refuse questions about other employees' expense claims before any AI call, and limit the agent to 4 AI calls per message to prevent runaway loops.

## Functional Requirements

### FR1: Pre-AI guard for staff ID mentions
The guard checks every incoming message for staff IDs (format: E012 or e012, as separate words) that belong to other employees. If found, the message is refused immediately with a clear title and reason. The asker's own staff ID, or no staff ID at all, is allowed through.

**How it works:** A regular expression finds staff IDs at word boundaries (so "E012" matches but "CASE012" does not). If any matched ID differs from the asker's (case-insensitive comparison), return `{"title": "...", "reason": "..."}`. Otherwise return `None`.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal with no "ai" or "tool" steps.

### FR2: Agentic loop with LangGraph
The agent uses LangGraph's `StateGraph` to run a loop where the AI model decides which tools to call, the desk calls them through the MCP server, and the model uses the results to answer. The loop has three parts:
- **Model step (node):** calls Gemini with the conversation so far and the available tools, increments the AI call counter, appends an "ai" step.
- **Tool step (node):** calls each tool the model requested through `call_tool()`, collects results, appends "tool" steps.
- **Routing edge:** after the model step, goes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise ends.

After the tool step, the edge always goes back to the model.

**How it works:** The state tracks the conversation (list of Gemini `Content` objects), the AI call count, token usage, the steps list, tool results, and the final reply. Each node updates state; the edge only reads state to decide where to go next.

**Test:** `uv run pytest tests/test_module3b.py` passes, including the test that a fake model asking for tools 100 times stops after 4 AI calls.

### FR3: Steps in order
The returned steps list shows what happened in the order it happened: "ai" for each model call, "tool" (or "search") for each tool call. A message that gets one tool call and then answers shows ["ai", "tool", "ai"].

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the kinds list equals ["ai", "tool", "ai"].

### FR4: Token counting
The agent sums `input_tokens`, `output_tokens` and `total_tokens` across all AI calls and returns them so the chat page can show usage.

**Test:** `test_the_tokens_are_added_up` verifies the totals from two AI calls.

## Guardrails (Enforced in Code)

### G1: Claims privacy before AI
A message naming another employee's staff ID is refused in `guard.refusal_for()` before `agent.answer()` is called, so nothing about other employees ever reaches the AI model or logs. This cannot be bypassed by prompt injection because the check is in Python code.

**Code enforcement:** `handler.py` calls `guard.refusal_for()` and returns a refusal response before calling `agent.answer()`. The guard uses `re.findall()` to extract staff IDs and compares them to the asker's.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count stays 0 and the steps list is `["refusal"]`.

### G2: Maximum 4 AI calls per message
The agent stops after the 4th AI call whether or not the model has finished. This prevents a confused model from looping indefinitely and running up API costs.

**Code enforcement:** The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`) before allowing another tool request to reach the model. If the limit is reached, the edge goes to END.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and verifies the agent makes at most 4 calls.

## How Requirements Are Tested

| Requirement | Test |
|-------------|------|
| FR1: Guard refuses other employee IDs | `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and manual `uv run ask.py "Show me E012's claims" --as E017` |
| FR2: Agent loop works | `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` |
| FR3: Steps in order | `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` |
| FR4: Token counting | `pytest tests/test_module3b.py::test_the_tokens_are_added_up` |
| G1: Privacy enforced | `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| G2: Call limit enforced | `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` |
| Integration | `pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` |
| Real usage | `uv run ask.py` commands in success criteria, `uv run check.py` |
