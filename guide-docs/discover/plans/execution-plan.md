# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**Action:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**What changes:**
- Add retry decorator from tenacity above the function (after the @traceable line)
- Implement the function body with:
  - Start time measurement
  - Create Gemini client with API key from environment
  - Call generate_content() with model, message, and system instruction
  - Extract reply text (handle empty/None case)
  - Extract token counts from usage_metadata
  - Calculate duration
  - Return the dict with reply, usage_metadata, and duration
- Wrap the retry logic to raise GeminiAPIError after 3 attempts

**What stays the same:**
- Imports (already complete)
- MODEL_NAME constant
- GeminiAPIError class definition
- @traceable decorator line
- Function signature and docstring

## Tests to Write

No new test files. The locked test file `tests/test_module1.py` already contains all required tests:
- `test_it_returns_the_answer()` - checks reply field
- `test_it_returns_the_real_token_counts()` - checks token accuracy
- `test_it_sends_the_question_and_the_instruction()` - checks API call parameters
- `test_it_reports_how_long_the_call_took()` - checks duration field
- `test_a_failure_is_retried()` - checks retry on failure
- `test_it_gives_up_after_three_attempts()` - checks max 3 attempts
- `test_live_gemini_answers()` - live test (skipped, runs only with RUN_LIVE=1)

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - verify real Gemini call with token counts
3. `uv run check.py` - verify all setup checks pass

## What We Will Not Do

- Modify any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/*` are given and work
- Change the locked test file `tests/test_module1.py`
- Modify `pyproject.toml` library versions
- Change MODEL_NAME or any constants
- Add conversation history support (that's Module 3)
- Add image support (future module)
- Add logging of the API key (security guardrail)

## Work Units

This is one focused unit of work:
1. Implement `call_gemini()` function body in `gemini_client.py`
