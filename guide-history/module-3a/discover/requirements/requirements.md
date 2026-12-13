# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their claims, never another's, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool returns claims for the requesting employee only
The `get_my_expense_claims` tool reads expense claims from `data/expense_claims.csv` and returns only those where `employee_id` matches the asker's ID. The asker's ID comes from `ctx.request_context.meta.asker_id`, which the desk's runtime provides, never from the AI model's arguments.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012 sees only their two claims.

### FR2: Claims are sorted newest first by submission date
Results are sorted by `submitted_on` date descending (most recent submission first).

**Test:** `test_claims_come_newest_first` checks E012's claims come back as EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21).

### FR3: Each claim includes all CSV fields
Each claim returned as a JSON object with these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are in rupees (as strings from the CSV).

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields exist and that `expense_date` is formatted as "2026-12-07".

### FR4: Tool accepts no input parameters
The tool is declared with an empty Pydantic model so the AI model has no way to specify an employee ID or any other filter. This enforces that the tool can only return the asker's own data.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

### FR5: Unknown or empty results return an empty list
If the asker has no claims, or the asker_id is unknown, the tool returns `[]` (empty JSON array), not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

## Guardrails

### G1: Asker ID must come from system metadata, never from model arguments
The tool reads the asker's ID with `getattr(ctx.request_context.meta, "asker_id", None)`. The MCP runtime puts it there based on the authenticated session. The AI model writes the tool's arguments, so giving it an `employee_id` parameter would let it request anyone's claims. The empty input model enforces this.

**Enforcement:** An empty Pydantic input model and reading from `ctx.request_context.meta` only.
**Test:** `test_the_tool_takes_no_inputs` confirms the schema has no input fields.

### G2: Calls without an asker must fail
If `asker_id` is missing from the request metadata, the tool raises a `ValueError` with the message "Missing asker_id in request metadata". This catches configuration errors and prevents unauthenticated access.

**Enforcement:** Check `asker_id` at the start of the tool and raise an error if `None`.
**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting `meta` and verifies it returns an error containing "asker".

### G3: No output to stdout
The MCP protocol uses stdout for the JSON-RPC communication. Any print statement breaks the connection. All logging goes to stderr via the existing `logger`.

**Enforcement:** Use `logger.info()` for logging, never `print()`.
**Test:** Manual verification that the server starts and tools work (covered by all other tests running successfully).

## Success Criteria
1. `uv run pytest tests/test_module3a.py` - all tests pass
2. `uv run tools_check.py --as E017` - shows EXP-0033 only
3. `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027 only
4. `uv run check.py` - all checks pass
