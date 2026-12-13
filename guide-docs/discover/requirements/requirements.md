# Requirements - Module 3b: Guard and Agent

## Goal

Add an AI agent to FinnacleDesk that uses LangGraph to orchestrate a loop between the Gemini model and MCP tools. The agent lets the model decide which tools to call, executes them, and returns the model's answer. Two code-enforced guardrails protect against misuse and runaway costs.

## Functional Requirements

### FR1: Guard blocks access to other employees' data
Before any AI call, the guard checks whether the message names a staff ID (E followed by 3 digits, case-insensitive) that is not the asker's own ID. If so, it refuses immediately with a title and reason. If the message contains no staff ID or only the asker's ID, it passes through.

**Test:** Send "Show me E012's claims" as employee E017. The response is a refusal with title and reason. The steps show only a refusal step, no AI call and no tool call.

### FR2: Agent orchestrates model and tool calls
The agent builds a LangGraph StateGraph with two nodes (model step and tool step) and routing logic. It starts with the user's message, calls the model with available tools, executes any requested tools, feeds results back to the model, and repeats until the model answers in text or the limit is reached.

**Test:** Send "What is the status of my last claim?" as E017. The agent calls the model, the model requests `get_my_expense_claims`, the agent calls the tool, then calls the model again with the results. The model answers "Your last claim, EXP-0033, is pending." The steps show: AI call, tool call, AI call.

### FR3: Agent stops after 4 AI calls maximum
A counter tracks AI calls. After the 4th call, the routing logic ends the loop even if the model requested more tools. This prevents a confused or stuck model from looping and spending money.

**Test:** Use a fake model that always requests tools. After 4 AI calls, the agent stops and returns its current state (which may have an empty reply if the model never gave text).

### FR4: Agent returns structured results
The agent returns a dict with: `reply` (the model's final text or empty string), `steps` (list of AI and tool steps in the order they happened), `ai_calls` (count), `input_tokens`, `output_tokens`, `total_tokens` (summed across all calls), and `tool_results` (list of dicts with tool name and data).

**Test:** After an agent run, check that all keys exist and the step order matches the actual execution order. Verify that total_tokens equals input_tokens plus output_tokens.

## Guardrails

### GR1: No staff ID detection bypasses (enforced in code)
The guard uses a regex pattern `\b[Ee]\d{3}\b` to find staff IDs. Any match except the asker's ID triggers refusal. The guard runs in `handler.py` before `agent.answer()` is called, so a refused message never reaches the agent or model.

**How code enforces it:** `handler.py` calls `guard.refusal_for(text, asker_id)` and returns immediately if it's not None. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies model.calls == 0.

### GR2: No infinite loops (enforced in code)
A state variable `ai_calls` increments in the model step. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (where MAX_AI_CALLS = 4) and ends the graph if true, regardless of whether the model requested tools.

**How code enforces it:** The conditional edge function returns "END" when ai_calls >= 4. LangGraph guarantees the graph stops. The test `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools and verifies the agent makes at most 4 calls.

## How Requirements are Tested

- **Unit tests:** `tests/test_module3b.py` covers guard behavior (refusing other IDs, allowing own ID or no ID), agent loop (tool → answer flow, step ordering, token counting, 4-call limit), and integration through the chat route.
- **CLI tests:** `ask.py` runs real questions through the agent to verify handbook search (citing FIN-001), expense claim lookup (mentioning EXP-0033 only), and guard refusal (no AI or tool calls).
- **Validation:** `check.py` confirms the full system (env settings, endpoints, Gemini, LangSmith, handler, index) still works after the changes.

All three levels (unit, CLI, validation) must pass for the module to be complete.
