# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add retry decorator to call_gemini()
- [x] Import the retry decorator (already imported: `from tenacity import retry, stop_after_attempt, wait_exponential`)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator line after the existing `@traceable` decorator and before the function definition
- [x] This will automatically retry the function on any exception, waiting 1s, 2s, then 4s between attempts

### Step 2: Implement the main API call logic
- [x] Record start time using `time.time()`
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Extract reply text from `response.text`, handling empty/None case: use `"(no response)"` if text is falsy

### Step 3: Extract token counts
- [x] Read token counts from `response.usage_metadata`:
  - `prompt_token_count` → rename to `input_tokens`
  - `candidates_token_count` → rename to `output_tokens`
  - `total_token_count` → rename to `total_tokens`
- [x] Build the usage_metadata dict with the renamed fields

### Step 4: Calculate duration and return result
- [x] Calculate duration: `time.time() - start_time`
- [x] Return the dict with three keys: `reply`, `usage_metadata`, `duration`

### Step 5: Handle retry exhaustion
- [x] Wrap the entire implementation in a try-except block to catch tenacity's RetryError
- [x] When RetryError is caught (all 3 attempts failed), raise `GeminiAPIError("Gemini API failed after 3 attempts")`
- [x] Note: Individual attempt exceptions are handled by the @retry decorator, not in our code

### Step 6: Verify implementation
- [x] Run `uv run pytest tests/test_module1.py` and check all tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify reply with token counts
- [x] Run `uv run check.py` and verify all checks pass

## Technical Details

**Retry mechanism:** The `@retry` decorator from tenacity automatically:
- Catches any exception raised during the function
- Waits the specified exponential backoff time
- Calls the function again (up to 3 times total)
- If all attempts fail, raises `tenacity.RetryError` which wraps the last exception

**Why wrap in try-except:** The retry decorator will raise `tenacity.RetryError` after exhausting attempts. We need to catch this and raise our custom `GeminiAPIError` instead, so `handler.py` can recognize the failure and show a friendly message.

**Empty response handling:** Gemini might return an empty string or None for text. We check if text is falsy (`if not response.text`) and substitute `"(no response)"` to give the user a clear indication.

**Token field renaming:** Google's API uses `prompt_token_count` and `candidates_token_count`, but our interface uses standard names (`input_tokens`, `output_tokens`) to stay provider-independent. The `@traceable` decorator reads these renamed fields to send to LangSmith.
