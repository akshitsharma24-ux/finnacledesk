# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after the comment that marks Module 3a).

**Why:** This is where all MCP tools live. Following the existing pattern keeps the server organized.

**Changes:**
- Import `csv` from Python standard library (for reading the CSV file)
- Import `Path` from `pathlib` (for constructing the path to the CSV)
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes no arguments except `ctx: Context`
  - Reads asker_id from metadata with `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises `ValueError` if asker_id is None
  - Logs the call to stderr
  - Reads `data/expense_claims.csv`
  - Filters rows where `employee_id` matches the asker
  - Sorts by `submitted_on` descending
  - Returns JSON string of the list

## Files NOT to Change

- `mcp_runtime.py` - Already passes asker_id in metadata correctly
- `tests/test_module3a.py` - Locked test file
- `data/expense_claims.csv` - Given data file
- `data/employees.csv` - Given data file
- `handler.py`, `main.py`, `gemini_client.py` - Not involved in this module
- Any other files

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** - All 7 tests in the locked test file must pass:
   - `test_the_tool_exists` - Tool is registered
   - `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
   - `test_claims_come_newest_first` - E012's claims are ordered by submission date
   - `test_each_claim_has_the_described_fields` - All 8 fields present
   - `test_the_tool_takes_no_inputs` - Input schema has no properties
   - `test_a_call_with_no_asker_is_refused` - Error when no asker_id
   - `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

2. **`uv run tools_check.py --as E017`** - Manual verification showing EXP-0033 only

3. **`uv run tools_check.py --as E012`** - Manual verification showing EXP-0031 and EXP-0027

4. **`uv run check.py`** - All existing checks must still pass

## What We Will NOT Do

- Not adding any agent logic (that's Module 3b)
- Not modifying the chat page UI
- Not changing how the MCP runtime passes metadata
- Not adding new data files or modifying existing CSV files
- Not installing new dependencies (csv and pathlib are in Python stdlib)
- Not creating a separate claims module (the tool is simple enough to live in server.py)
