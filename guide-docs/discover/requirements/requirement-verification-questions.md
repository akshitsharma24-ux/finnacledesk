# Requirement Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no expense claims (or an unknown employee ID is passed), what should the tool return?

**Options:**
A. An empty list `[]`
B. An error message saying "No claims found"
C. `null`
D. Other (please describe)

**Recommended:** A
**Why:** The tests expect an empty list for E999 (unknown employee), and an empty list is standard JSON for "no results" in collection queries.

[Answer]:A

---

## Question 2: Sorting order
The requirement says "newest first". Should this be based on `expense_date` (when the expense occurred) or `submitted_on` (when the claim was filed)?

**Options:**
A. Sort by `expense_date`, newest first
B. Sort by `submitted_on`, newest first
C. Sort by `claim_id` descending (assuming higher IDs = newer)
D. Other (please describe)

**Recommended:** B
**Why:** In finance systems, the submission date is usually more relevant for tracking recent claims. The test shows EXP-0031 before EXP-0027 for E012, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

[Answer]:B

---

## Question 3: CSV field mapping
Should all fields from the CSV be returned exactly as-is, or should any be transformed?

**Options:**
A. Return all fields exactly as they appear in the CSV
B. Convert numeric fields (amount) from string to number
C. Parse dates into a different format
D. Other (please describe)

**Recommended:** A
**Why:** The test checks that `expense_date` equals "2026-12-07" (string), suggesting fields come through as strings. JSON serialization will handle types naturally.

[Answer]:A

---

## Question 4: Error message format
When a call comes with no asker_id in _meta, what exact error message should be raised?

**Options:**
A. "Missing asker_id in request metadata"
B. "asker_id is required"
C. "No asker provided"
D. Other (please describe)

**Recommended:** A
**Why:** Clear and specific. The test checks that "asker" appears in the error message (case-insensitive), so any of these work, but being explicit about where it's missing helps debugging.

[Answer]:A

---

## Assumptions

1. **CSV location**: The expense claims CSV is at `data/expense_claims.csv` relative to the project root, matching how `data/employees.csv` is structured.

2. **CSV format**: The CSV has a header row with these exact column names: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Tool registration**: Following the `search_handbook` pattern, the tool will be declared with `@mcp.tool()` and will accept a `Context` parameter to access the request metadata.

4. **Input validation**: An empty Pydantic model (with no fields) will validate that the tool receives no arguments from the AI model.

5. **Logging**: The tool will log to stderr using the existing `logger` instance in `server.py`, similar to how `search_handbook` logs who called it.

6. **Return format**: The tool returns a JSON string (via `json.dumps()`) of a list of dictionaries, matching the pattern used by `search_handbook`.
