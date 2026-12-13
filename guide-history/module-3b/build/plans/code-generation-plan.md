# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module at the top
- [x] Extract staff IDs from text using `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)`
- [x] Loop through found IDs, compare each (case-insensitive) to `asker_id`
- [x] If any ID differs, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no different IDs found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Add imports: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`
- [x] Import model_tools module: `import model_tools` (use as `model_tools.call_model()` etc. to avoid name collision)

## Step 3: Define the state TypedDict in agent.py
- [x] Create `StateDict` class inheriting from `TypedDict` with fields:
  - `conversation`: list (of types.Content objects)
  - `session`: ClientSession
  - `asker_id`: str
  - `ai_calls`: int (incremented in model_node)
  - `steps`: list (appended in model_node and tools_node)
  - `input_tokens`: int (incremented in model_node)
  - `output_tokens`: int (incremented in model_node)
  - `total_tokens`: int (incremented in model_node)
  - `tool_results`: list (appended in tools_node)
  - `reply`: str (set in model_node when model returns text)
  - `tool_calls`: list (set in model_node, read by route_after_model and tools_node)

## Step 4: Implement model_node() in agent.py
- [x] Define `async def model_node(state: StateDict) -> dict`
- [x] Get tools list: `tools = await model_tools.list_tools(state["session"])`
- [x] Call model: `result = await model_tools.call_model(state["conversation"], tools)`
- [x] Create updates dict (this is what changes state): `updates = {}`
- [x] Append result's content to conversation: `updates["conversation"] = state["conversation"] + [result["content"]]`
- [x] Increment AI call counter: `updates["ai_calls"] = state["ai_calls"] + 1`
- [x] Add token counts: `updates["input_tokens"] = state["input_tokens"] + result["usage_metadata"]["input_tokens"]` (same for output and total)
- [x] Append AI step: `updates["steps"] = state["steps"] + [model_tools.ai_step(state["ai_calls"] + 1, result)]`
- [x] Store tool_calls for routing: `updates["tool_calls"] = result["tool_calls"]`
- [x] If `result["text"]` is not empty, set reply: `updates["reply"] = result["text"]`
- [x] Return updates dict (LangGraph merges it into state)

## Step 5: Implement tools_node() in agent.py
- [x] Define `async def tools_node(state: StateDict) -> dict`
- [x] Get tool_calls from state (set by model_node): `tool_calls = state.get("tool_calls", [])`
- [x] Initialize lists for collecting results: `calls_and_results = []`, `new_steps = []`, `new_tool_results = []`
- [x] For each tool call:
  - Start timer: `start = time.time()`
  - Try to call tool: `result = await model_tools.call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - Catch exceptions: `except Exception as e: result = e`
  - Measure time: `seconds = round(time.time() - start, 2)`
  - Append to calls_and_results: `calls_and_results.append((call, result))`
  - Append step: `new_steps.append(model_tools.tool_step(call.name, result, seconds))`
  - Append tool result: `new_tool_results.append({"name": call.name, "data": result if not isinstance(result, Exception) else None})`
- [x] Create tool reply message: `reply_msg = model_tools.tool_reply(calls_and_results)`
- [x] Return updates dict: `{"conversation": state["conversation"] + [reply_msg], "steps": state["steps"] + new_steps, "tool_results": state["tool_results"] + new_tool_results}`

## Step 6: Implement route_after_model() edge function in agent.py
- [x] Define `def route_after_model(state: StateDict) -> str`
- [x] Check if tool_calls exist and are non-empty: `tool_calls = state.get("tool_calls", [])`
- [x] Check if under the limit: `state["ai_calls"] < MAX_AI_CALLS` (this is WHERE the 4-call limit is enforced)
- [x] If `tool_calls` is non-empty AND `ai_calls < MAX_AI_CALLS`, return `"tools"` (go to tools node)
- [x] Otherwise return `END` (stop the graph - this stops after 4 AI calls OR when model gives final answer)

## Step 7: Build and compile the graph in answer() function
- [x] Create `graph = StateGraph(StateDict)`
- [x] Add nodes: `graph.add_node("model", model_node)` and `graph.add_node("tools", tools_node)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model)` (this sends to "tools" or END)
- [x] Add direct edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `compiled = graph.compile()`

## Step 8: Initialize state and run the graph in answer()
- [x] Create initial state dict with:
  - `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `session` = session parameter
  - `asker_id` = asker_id parameter
  - `ai_calls` = 0
  - `steps` = []
  - `input_tokens`, `output_tokens`, `total_tokens` = 0
  - `tool_results` = []
  - `reply` = ""
- [x] Run graph: `final_state = await compiled.ainvoke(initial_state)`
- [x] Return dict with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 9: Run tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool calls
- [x] Run `uv run check.py` and verify all checks pass
