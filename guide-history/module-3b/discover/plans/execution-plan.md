# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py` (modify)
Fill in `refusal_for(text, asker_id)`:
- Use `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)` to extract staff IDs at word boundaries
- Compare each found ID (case-insensitive) against `asker_id`
- If any ID differs from the asker's, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- Otherwise return `None`

This runs before any AI call, enforcing the privacy guardrail in code.

### 2. `agent.py` (modify)
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import typing for state: `from typing import TypedDict`
- Define state schema with `conversation` (list), `ai_calls` (int), `steps` (list), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list), and `reply` (str)
- Create model step (async node):
  - Call `await model_tools.list_tools(session)` to get available tools
  - Call `await model_tools.call_model(state["conversation"], tools)`
  - Append the returned `content` to conversation
  - Increment `ai_calls`, add token counts, append `ai_step()` to steps
  - If the model returned text (final answer), save it to `reply`
- Create tool step (async node):
  - For each tool call in the last model response:
    - Call `await model_tools.call_tool(session, name, args, asker_id)` with timing
    - Collect results and append `tool_step()` to steps
  - Create tool reply message with `model_tools.tool_reply()` and append to conversation
- Create routing edge function:
  - After model step: if tool_calls exist AND `ai_calls < MAX_AI_CALLS`, go to tool step; else END
  - After tool step: always go back to model step
- Build the graph:
  ```python
  graph = StateGraph(StateDict)
  graph.add_node("model", model_step)
  graph.add_node("tools", tool_step)
  graph.set_entry_point("model")
  graph.add_conditional_edges("model", route_after_model)
  graph.add_edge("tools", "model")
  compiled = graph.compile()
  ```
- Initialize state with the user's message as first Content
- Run `await compiled.ainvoke(initial_state)`
- Return dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

The graph structure ensures state changes only in nodes, the routing enforces the 4-call limit, and steps are appended in order.

## Tests to Write

No new test files. The locked `tests/test_module3b.py` covers all requirements:
- Guard refuses other employee IDs, allows asker's own or none
- Agent calls tools then answers
- Steps in correct order
- Tokens summed correctly
- Agent stops after 4 AI calls
- Refused messages make no AI or tool calls
- Two messages in a row through chat route

## What We Will NOT Do

- **Conversation memory across messages:** Each `answer()` call is independent, no conversation history carried over
- **Questions back to the user:** The agent answers from tools or says it can't, no clarification requests
- **YAML allow-list:** No configuration file for which tools to allow; all MCP tools are available
- **Custom error messages per tool failure:** Tool errors are shown via `tool_step()` detail field as-is
- **Retry logic for failed tool calls:** If a tool fails, the model sees the error and can try something else or give up
- **Streaming responses:** The agent returns the complete answer after the loop finishes

These features are in the full production build but are not part of this module's scope.
