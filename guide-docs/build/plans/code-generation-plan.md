# Code Generation Plan: Module 4

## File: claim_rules.py

### Step 1: Write the vendor normalization helper function
- [x] Add `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Convert vendor to lowercase with `.lower()`
- [x] Split by whitespace and rejoin with single spaces to collapse multiple spaces
- [x] This handles the example: "Cafe  Aroma " becomes "cafe aroma"

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set for duplicate detection
- [x] Loop through `earlier_claims`
- [x] For each claim, normalize the vendor and pair it with the expense_date string
- [x] Add `(normalized_vendor, expense_date)` tuple to the set
- [x] This gives O(1) lookup for duplicate checking

### Step 3: Parse the claim's expense date
- [x] Import `datetime` at the top if not already imported (it's already there)
- [x] Parse `claim["expense_date"]` string to `datetime.date` using `date.fromisoformat()`
- [x] Store as `expense_date` variable for the checks

### Step 4: Implement FIN-001 meal limit check
- [x] Extract the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade has no limit (None), create a check with `passed=False` and `checked` message saying no limit defined
- [x] If the grade has a limit, compare `claim["amount"]` to the limit
- [x] Create the check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: formatted string showing amount vs limit for the grade
  - `passed`: True if amount <= limit and limit exists, False otherwise
- [x] Store the check and the passed status

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if age <= `rules["max_age_days"]` (30)
- [x] Create the check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Claim age within deadline"
  - `checked`: formatted string showing the expense date, today, and age in days
  - `passed`: True if age <= 30, False otherwise
- [x] Store the check and the passed status

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Create the tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if this tuple exists in the duplicate set built in Step 2
- [x] Create the check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "No duplicate claim"
  - `checked`: formatted string showing the vendor and date
  - `passed`: False if duplicate found, True otherwise
- [x] Store the check and the passed status

### Step 7: Determine the decision based on precedence
- [x] Start with the assumption that the claim will be approved
- [x] Check FIN-008 first: if duplicate (FIN-008 check failed), set decision to "refused" and decided_by to "FIN-008"
- [x] If not a duplicate, check FIN-003: if past deadline (FIN-003 check failed), set decision to "refused" and decided_by to "FIN-003"
- [x] If not refused, check FIN-001: if over limit or no limit (FIN-001 check failed), set decision to "manager_review" and decided_by to ""
- [x] If all three checks passed, set decision to "approved" and decided_by to "AUTO-001"

### Step 8: Build and return the result
- [x] Create the result dict with keys: "decision", "decided_by", "checks"
- [x] The checks list contains the three checks in order: FIN-001, FIN-003, FIN-008
- [x] Return the result dict

### Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify all quality checks pass

### Step 10: Integration test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to upload the receipt
- [x] Run `uv run ask.py "Yes, file it" --as E012` to file the claim
- [x] Verify the response includes "Approved automatically (AUTO-001)"

## Verification
After completing all steps, the implementation should:
- Handle all test cases in test_module4.py correctly
- Refuse duplicates with FIN-008
- Refuse late claims with FIN-003
- Send over-limit or unknown-grade claims to manager review
- Approve claims that pass all three rules with AUTO-001
- Provide a clear audit trail in the checks list
