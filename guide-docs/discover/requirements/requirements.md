# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini API and return the answer with accurate token counts. The function must handle transient failures with retry logic and measure call duration for observability.

## Functional Requirements

### FR1: Call Gemini API
Call Google's Gemini API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** Verify the fake client in `test_it_sends_the_question_and_the_instruction()` receives the correct model, message text, and system instruction.

### FR2: Extract and return accurate token counts
Read token counts from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and return them as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}` in the `usage_metadata` field of the returned dict. Never estimate or invent token values.

**Test:** `test_it_returns_the_real_token_counts()` checks the returned dict has the exact values from the fake response (12, 5, 17).

### FR3: Return reply text
Extract the response's `.text` attribute and return it in the `reply` field. If the text is empty or None, return `"(no response)"` as the reply.

**Test:** `test_it_returns_the_answer()` checks the reply field contains "Hello from Gemini."

### FR4: Retry on failure
If the API call raises any exception, retry using tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, then 4s between attempts

After 3 failed attempts, raise `GeminiAPIError` with the message "Gemini API failed after 3 attempts".

**Test:** `test_a_failure_is_retried()` checks that one failure followed by success results in 2 calls. `test_it_gives_up_after_three_attempts()` checks that 3 failures raise GeminiAPIError and make exactly 3 calls.

### FR5: Measure call duration
Measure the total wall-clock time from when the function starts to when it returns, including all retry attempts and wait periods. Return this as a float in the `duration` field (seconds).

**Test:** `test_it_reports_how_long_the_call_took()` checks the duration field is a number >= 0.

## Guardrails

### G1: API key security
The GEMINI_API_KEY must be read only from the environment (via `os.getenv()`, loaded by `load_dotenv()` at module import). The key must never be printed to console, logged, or written to any file.

**Enforcement:** Code reads the key once per call in `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and passes it directly to the client. No logging statements access the key. The final verification runs the key check command on staged files before commit.

### G2: Preserve tracing setup
The existing `@traceable` decorator line above `call_gemini()` must remain unchanged. This decorator sends each call to LangSmith with its tokens and cost by reading the `usage_metadata` field from the returned dict.

**Enforcement:** Visual inspection that the decorator line is unmodified. `check.py` verifies LangSmith tracing is configured.

### G3: Accurate token reporting
Token counts must be read from the API response's `usage_metadata`, never estimated, calculated, or invented. This ensures LangSmith cost tracking matches what Google charges.

**Enforcement:** The test `test_it_returns_the_real_token_counts()` verifies the exact token counts (12, 5, 17) are returned from the fake response.

## Return Value Structure

```python
{
    "reply": str,  # The model's response text, or "(no response)" if empty
    "usage_metadata": {
        "input_tokens": int,   # from prompt_token_count
        "output_tokens": int,  # from candidates_token_count
        "total_tokens": int    # from total_token_count
    },
    "duration": float  # seconds, including retries
}
```

## Success Criteria

The implementation is complete when:
1. All tests in `tests/test_module1.py` pass (except the skipped live test)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with token counts > 0
3. `uv run check.py` passes all checks
4. The key check finds no API keys in staged files
