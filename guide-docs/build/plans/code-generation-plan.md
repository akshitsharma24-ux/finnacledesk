# Code Generation Plan - Module 3a

## Step 1: Add imports to server.py
- [x] Import `csv` from Python standard library
- [x] Import `Path` from `pathlib`

**Why:** We need `csv.DictReader` to parse the CSV file and `Path` to construct the file path relative to the project root.

## Step 2: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class that extends `BaseModel` with no fields

**Why:** This Pydantic model validates that the tool receives no arguments, preventing the AI model from specifying an employee ID.

## Step 3: Define the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str` function
- [x] Add docstring describing what the tool returns, field formats, and that it takes no input

**Why:** The decorator registers the tool with FastMCP. The docstring becomes the tool's description that the AI model sees.

## Step 4: Extract and validate the asker
- [x] Read `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Raise `ValueError("Missing asker_id in request metadata")` if `asker_id` is `None`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces that every call has an authenticated asker and provides an audit trail.

## Step 5: Read the CSV file
- [x] Construct the path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file and create a `csv.DictReader`
- [x] Read all rows into a list of dictionaries

**Why:** `Path(__file__).parent.parent` gives us the project root (server.py is in finnacle_mcp_server/), then we navigate to data/expense_claims.csv.

## Step 6: Filter claims by employee
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`

**Why:** This implements the core security requirement: only return the asker's claims.

## Step 7: Sort claims by submission date
- [x] Sort the filtered claims by `row["submitted_on"]` in descending order (newest first)

**Why:** The requirement states "newest first" and we confirmed this means by submission date.

## Step 8: Return JSON
- [x] Convert the sorted list to JSON string with `json.dumps(claims, ensure_ascii=False)`
- [x] Return the JSON string

**Why:** Following the pattern from `search_handbook`, tools return JSON strings. `ensure_ascii=False` preserves Unicode characters if any appear in vendor names.

## Step 9: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows EXP-0033 only
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These verify the tool works correctly and hasn't broken existing functionality.
