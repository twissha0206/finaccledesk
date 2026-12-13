"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class StateDict(TypedDict):
    """LangGraph state tracking the conversation and accumulated results."""
    conversation: list  # list of types.Content objects
    session: ClientSession
    asker_id: str
    ai_calls: int  # incremented in model_node
    steps: list  # appended in model_node and tools_node
    input_tokens: int  # incremented in model_node
    output_tokens: int  # incremented in model_node
    total_tokens: int  # incremented in model_node
    tool_results: list  # appended in tools_node
    reply: str  # set in model_node when model returns text
    tool_calls: list  # set in model_node, read by route_after_model and tools_node


async def model_node(state: StateDict) -> dict:
    """Call the AI model with available tools and update state."""
    tools = await model_tools.list_tools(state["session"])
    result = await model_tools.call_model(state["conversation"], tools)
    
    # Build updates dict (LangGraph merges this into state)
    updates = {
        "conversation": state["conversation"] + [result["content"]],
        "ai_calls": state["ai_calls"] + 1,
        "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
        "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
        "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
        "steps": state["steps"] + [model_tools.ai_step(state["ai_calls"] + 1, result)],
        "tool_calls": result["tool_calls"],
    }
    
    # If the model returned text (final answer), save it
    if result["text"]:
        updates["reply"] = result["text"]
    
    return updates


async def tools_node(state: StateDict) -> dict:
    """Execute the tools the model requested and update state."""
    tool_calls = state.get("tool_calls", [])
    calls_and_results = []
    new_steps = []
    new_tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await model_tools.call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        calls_and_results.append((call, result))
        new_steps.append(model_tools.tool_step(call.name, result, seconds))
        new_tool_results.append({
            "name": call.name,
            "data": result if not isinstance(result, Exception) else None
        })
    
    # Create the tool reply message for Gemini
    reply_msg = model_tools.tool_reply(calls_and_results)
    
    return {
        "conversation": state["conversation"] + [reply_msg],
        "steps": state["steps"] + new_steps,
        "tool_results": state["tool_results"] + new_tool_results,
    }


def route_after_model(state: StateDict) -> str:
    """Decide where to go after a model call: to tools or end."""
    tool_calls = state.get("tool_calls", [])
    
    # Go to tools if the model asked for them AND we haven't hit the limit
    # This is WHERE the 4-call limit is enforced
    if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    
    # Otherwise stop (either model gave final answer or we hit the limit)
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(StateDict)
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("tools", "model")
    compiled = graph.compile()
    
    # Initialize state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result in the shape handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
