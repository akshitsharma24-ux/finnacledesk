# Requirement Verification Questions - Module 1

## Question 1: Response handling when text is empty

The Gemini response might return an empty text field (empty string) if the model produces no content. How should `call_gemini()` handle this?

**Options:**
- A. Return `{"reply": ""}` (empty string) in the dict
- B. Return `{"reply": "(no response)"}` (placeholder message)
- C. Raise GeminiAPIError because an empty reply is considered a failure
- D. Other (please describe)

**Recommended:** A
**Reasoning:** An empty response is still a valid API response with token counts. The handler can decide what to show the user.

[Answer]:B


## Question 2: Retry behavior scope

Which exceptions should trigger a retry?

**Options:**
- A. All exceptions (any error from generate_content())
- B. Only network-related exceptions (connection errors, timeouts, 503 Service Unavailable)
- C. Only specific Google API exceptions that indicate transient failures
- D. Other (please describe)

**Recommended:** A
**Reasoning:** The tests use a generic RuntimeError("503 The model is overloaded"). Retrying all exceptions is simpler and handles transient failures broadly. The tenacity decorator will catch any exception during the call.

[Answer]:A


## Question 3: Duration measurement with retries

When retries happen, should `duration` include the wait time between attempts?

**Options:**
- A. Yes, include everything: failed attempts, waits, and the final successful call
- B. No, only measure the successful call's duration
- C. Sum only the actual API call times, excluding wait periods
- D. Other (please describe)

**Recommended:** A
**Reasoning:** From the user's perspective, duration is wall-clock time from when they send a message to when they get a reply. This includes all retries and waits.

[Answer]:A


## Question 4: GeminiAPIError message content

When all 3 attempts fail, what message should GeminiAPIError contain?

**Options:**
- A. "Gemini API failed after 3 attempts"
- B. Include the last exception's message: f"Gemini API failed: {last_error}"
- C. "Service temporarily unavailable"
- D. Other (please describe)

**Recommended:** A
**Reasoning:** The error type itself signals the failure mode. handler.py already provides a user-friendly message. Keep it simple and avoid leaking internal error details that might confuse debugging.

[Answer]:A


## Question 5: Token count field names in returned dict

The response's usage_metadata has `prompt_token_count`, `candidates_token_count`, `total_token_count`. What field names should the returned dict use?

**Options:**
- A. Keep Google's names: `{"usage_metadata": {"prompt_token_count": ..., "candidates_token_count": ..., "total_token_count": ...}}`
- B. Rename to match LangChain conventions: `{"usage_metadata": {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}}`
- C. Both: include the original names and also add the renamed versions
- D. Other (please describe)

**Recommended:** B
**Reasoning:** The docstring says "input_tokens, output_tokens, total_tokens". handler.py reads `tokens["input_tokens"]`. The test checks for these exact names. This provides a consistent interface independent of the AI provider.

[Answer]:B


## Assumptions

1. **Environment**: The GEMINI_API_KEY is already set in .env and is valid.
2. **Library versions**: The pinned versions in pyproject.toml (google-genai, tenacity, langsmith) are correct and compatible.
3. **Model availability**: MODEL_NAME ("gemini-3.5-flash-lite") exists and is accessible with the provided API key.
4. **Test fake**: The FakeClient in tests accurately simulates the real genai.Client interface (Client(api_key).models.generate_content() returning an object with .text and .usage_metadata).
5. **LangSmith tracing**: The @traceable decorator automatically reads "usage_metadata" from the returned dict and logs it without additional code in call_gemini().
6. **No conversation context**: This module handles single messages only. The history parameter exists but isn't sent to Gemini yet (noted for Module 3).
