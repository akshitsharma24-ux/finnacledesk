# Code Generation Plan - Module 3b

## Implementation Steps

### Step 1: Implement guard.refusal_for() in guard.py
- [ ] Import `re` module for regex pattern matching
- [ ] Define regex pattern `\b[Ee]\d{3}\b` to match staff IDs (E or e followed by exactly 3 digits)
- [ ] Use `re.findall()` to find all staff IDs in the message text
- [ ] Convert found IDs and asker_id to uppercase for case-insensitive comparison
- [ ] Check if any found ID doesn't match the asker's ID
- [ ] Return `{"title": "Access denied", "reason": "You can only view your own expense claims."}` if another employee's ID is found
- [ ] Return `None` if no IDs found or all IDs match the asker's ID

### Step 2: Set up LangGraph state structure in agent.py
- [ ] Import required modules: `typing.TypedDict`, `langgraph.graph.StateGraph`, `langgraph.graph.END`
- [ ] Import from `google.genai`: `types`
- [ ] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [ ] Define `AgentState` TypedDict with fields: `conversation` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str), `session` (ClientSession), `asker_id` (str), `tools` (list)

### Step 3: Implement model_step node in agent.py
- [ ] Define async function `model_step(state: AgentState) -> AgentState`
- [ ] Get tools list if not already in state: `await list_tools(state["session"])` on first call
- [ ] Call the model: `result = await call_model(state["conversation"], state["tools"])`
- [ ] Append result["content"] to state["conversation"]
- [ ] Increment state["ai_calls"] by 1
- [ ] Add result["usage_metadata"] tokens to state's running totals
- [ ] Create AI step: `ai_step(state["ai_calls"], result)` and append to state["steps"]
- [ ] If result["text"] is not empty, store it in state["reply"]
- [ ] Store tool_calls in state for routing decision (temporary field)
- [ ] Return updated state

### Step 4: Implement tool_step node in agent.py
- [ ] Define async function `tool_step(state: AgentState) -> AgentState`
- [ ] Get the last model content's tool calls from state["conversation"]
- [ ] For each tool call: execute `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
- [ ] Track each result with try-except to catch errors
- [ ] Create tool step for each call: `tool_step(call.name, result, seconds)` and append to state["steps"]
- [ ] Store each result in state["tool_results"] as `{"name": call.name, "data": result}`
- [ ] Build tool reply message: `tool_reply(list of (call, result) tuples)`
- [ ] Append tool reply to state["conversation"]
- [ ] Return updated state

### Step 5: Implement routing logic in agent.py
- [ ] Define function `should_continue(state: AgentState) -> str`
- [ ] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return "END"
- [ ] Get last model content from conversation
- [ ] Check if it has any tool calls: if yes, return "tool_step", else return "END"
- [ ] This routing ensures we stop after 4 AI calls or when model provides final answer

### Step 6: Build and compile the StateGraph in agent.py
- [ ] Create StateGraph: `graph = StateGraph(AgentState)`
- [ ] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [ ] Set entry point: `graph.set_entry_point("model_step")`
- [ ] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", "END": END})`
- [ ] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [ ] Compile: `app = graph.compile()`

### Step 7: Initialize and invoke the graph in agent.answer()
- [ ] Get tools list once: `tools = await list_tools(session)`
- [ ] Create initial state with user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [ ] Set up initial state dict with conversation=[user_message], all counters at 0, empty lists, session and asker_id
- [ ] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [ ] Extract and return the required dict: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

### Step 8: Run tests and verify
- [ ] Run `uv run pytest tests/test_module3b.py` - all tests must pass
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` - verify it cites FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` - verify it mentions EXP-0033 only
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` - verify refusal with no AI/tool calls
- [ ] Run `uv run check.py` - verify all checks pass
