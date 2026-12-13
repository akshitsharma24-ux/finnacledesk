# Requirement Verification Questions - Module 3b

## Questions

### Q1: Staff ID pattern matching
When detecting staff IDs in messages, should the guard match:
- A) Only the exact pattern E followed by 3 digits (E012, e012) ✓ **Recommended**
- B) E followed by any number of digits (E1, E12, E012, E0012)
- C) Include partial matches like "employee 012"
- D) Other (please describe)

**Reason:** The test cases show E012/e012 and E013, suggesting a fixed 3-digit format. This keeps the pattern simple and matches your existing employee data format.

[Answer]:A

### Q2: Case sensitivity for staff IDs
Should the guard recognize both uppercase and lowercase versions?
- A) Yes, treat E012 and e012 as the same ID ✓ **Recommended**
- B) No, only uppercase (E012) counts
- C) No, only lowercase (e012) counts
- D) Other (please describe)

**Reason:** The test file explicitly tests both "E012" and "e012", so both cases must be handled.

[Answer]:A

### Q3: Multiple staff IDs in one message
If a message contains multiple staff IDs, what should happen?
- A) Refuse if ANY of them is not the asker's ID ✓ **Recommended**
- B) Refuse only if ALL of them are not the asker's ID
- C) Refuse only if more than one is not the asker's ID
- D) Other (please describe)

**Reason:** The security goal is "prevent access to any other employee's data," so any mention of another employee should be refused.

[Answer]:A

### Q4: LangGraph state structure
What should the agent's state dictionary contain?
- A) conversation (messages list), steps, ai_calls, tokens, tool_results, reply ✓ **Recommended**
- B) Just messages and reply
- C) Everything in option A plus raw model responses
- D) Other (please describe)

**Reason:** The return dict in `agent.answer()` requires reply, steps, ai_calls, tokens, and tool_results, so the state needs to track all of these throughout the graph.

[Answer]:A

### Q5: When to stop the agent loop
The agent should end when:
- A) The model returns text (no tool calls) OR 4 AI calls are reached ✓ **Recommended**
- B) Only when the model returns text
- C) Only when 4 AI calls are reached
- D) Other (please describe)

**Reason:** The module says "or ends it after the answer or after 4 AI calls" - both conditions can trigger the end.

[Answer]:A

### Q6: Tool call error handling
If a tool call fails, should the agent:
- A) Pass the error to the model and let it respond ✓ **Recommended**
- B) Stop immediately with an error message
- C) Retry the tool call once
- D) Other (please describe)

**Reason:** `model_tools.py` already has `tool_reply()` handling errors by passing `{"error": str(result)}` to the model, so the agent should continue and let the model decide how to respond.

[Answer]:A

## Assumptions

1. **Staff ID format:** Based on the test file and existing data, staff IDs follow the pattern: letter E (case-insensitive) followed by exactly 3 digits.

2. **Refusal message format:** The guard's refusal dict needs `{"title": str, "reason": str}` as shown in `handler.py`'s `_refusal()` function.

3. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml. The StateGraph API in this version uses `.add_node()`, `.add_edge()`, `.add_conditional_edges()`, and `.compile()`.

4. **Tool listing:** The agent will call `list_tools(session)` once at the start to get available tools for the model.

5. **Conversation initialization:** The conversation starts with one user message containing the question text, as shown in the docstring: `[types.Content(role="user", parts=[types.Part(text=text)])]`.

6. **Token counting:** Total tokens = input_tokens + output_tokens, summed across all AI calls in the conversation.

7. **Step ordering:** Steps are appended to a list in the order they occur: AI call → tool calls → AI call → tool calls → AI call (final answer).

8. **MCP session handling:** The session is passed into `agent.answer()` and used for all tool operations; we don't create or close it.
