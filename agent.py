"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    session: ClientSession
    asker_id: str
    tools: list[dict]


async def model_node(state: AgentState) -> AgentState:
    """Call the model with the current conversation and tools."""
    # Call the model
    result = await call_model(state["conversation"], state["tools"])
    
    # Append model's response to conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add tokens to running totals
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add AI step to steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # If model returned text, store it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_node(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the last model response (which contains tool calls)
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Execute each tool call
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Add tool step (using the helper function from model_tools)
        state["steps"].append(tool_step(call.name, result, seconds))
        
        # Store tool result
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    # Build tool reply message and append to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tools or end."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "END"
    
    # Get the last model response
    last_content = state["conversation"][-1]
    
    # Check if it has tool calls
    has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
    
    if has_tool_calls:
        return "tools"
    else:
        return "END"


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
    # Get the available tools
    tools = await list_tools(session)
    
    # Create initial state
    initial_message = types.Content(role="user", parts=[types.Part(text=text)])
    initial_state: AgentState = {
        "conversation": [initial_message],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "END": END
        }
    )
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract and return the results
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
