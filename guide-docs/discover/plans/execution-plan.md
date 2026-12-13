# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Staff ID guard function
**What:** Fill `refusal_for(text, asker_id)` to detect and refuse messages naming other employees' staff IDs.

**How:** Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the text (case-insensitive E followed by 3 digits). Compare each found ID (uppercased) against the asker's ID (uppercased). If any found ID doesn't match the asker's, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`. If no IDs are found or all match the asker's, return None.

**Why first:** The guard must block unauthorized messages before the agent runs. It's simpler than the agent and has no dependencies.

### 2. `agent.py` - LangGraph agent loop
**What:** Fill `answer(session, text, asker_id)` with a LangGraph StateGraph that orchestrates model and tool calls.

**How:**
- Define state with TypedDict: `conversation` (list of Content), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list), `reply` (str)
- Create StateGraph with two nodes: `model_step` and `tool_step`
- **model_step:** Call `list_tools(session)` on first call. Call `call_model(state["conversation"], tools)`. Append the returned content to conversation. Increment `ai_calls`. Add tokens to running totals. Create AI step and append to steps. If the model returned text, store it in `reply`.
- **tool_step:** For each tool call in the last model response, call `call_tool(session, name, args, asker_id)`, track the result, create a tool step, and append to steps. Build tool_reply and append to conversation.
- **routing:** From START → model_step. From model_step → END if `ai_calls >= 4` or no tool_calls in the response, else → tool_step. From tool_step → model_step.
- Compile and invoke the graph with initial state.

**Why second:** The agent depends on the guard being done conceptually (guard runs first in handler.py), and it's the main deliverable.

## Tests to Write

No new test files needed. The module's tests are in the locked file `tests/test_module3b.py`. It covers:
- Guard: refusing other IDs, allowing own ID or no ID, verifying no AI call when refused
- Agent: tool → answer flow, step ordering, token counting, 4-call limit
- Integration: two messages in a row through the chat route

I'll verify the implementation with:
- `uv run pytest tests/test_module3b.py` - all tests pass
- `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033
- `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool calls
- `uv run check.py` - all checks pass

## What I Will NOT Do

Following the module's scope and rules:

- **No conversation memory across messages:** Each message is independent. The full build adds this; it's not in this module.
- **No questions back to the user:** The agent answers from tools or says to contact Finance. No clarification requests.
- **No YAML allow-list:** No configuration file for which employees can access what. The guard blocks all cross-employee queries.
- **No new MCP tools:** Use only `get_my_expense_claims` and `search_handbook` that already exist.
- **No changes to given files:** `model_tools.py`, `mcp_runtime.py`, `handler.py`, and `tests/test_module3b.py` stay exactly as they are.
- **No changes to other modules:** The UI, main.py endpoints, and existing functionality remain untouched.

This module has one deliverable: the guard and the agent. Any additional features (like conversation memory or user questions) belong in a future iteration.
