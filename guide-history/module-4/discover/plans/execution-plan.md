# Execution Plan: Module 4

## Overview
Implement the `decide_claim()` function in `claim_rules.py` with three financial rules. This is a single unit of work: one function in one file.

## Files to Change

### 1. `claim_rules.py`
**Current state:** Contains the function signature and docstring, raises NotImplementedError.

**Changes:**
- Replace the NotImplementedError with the implementation
- Add a helper function `_normalize_vendor(vendor: str) -> str` to normalize vendor names (lowercase, collapse spaces)
- Implement `decide_claim()` with:
  - Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for O(1) duplicate lookup
  - Check FIN-001: meal limit for the employee's grade
  - Check FIN-003: deadline (30 days old passes, 31 fails)
  - Check FIN-008: duplicate vendor and date
  - Return the decision based on precedence: FIN-008 refuses first, then FIN-003, then manager_review for meal limit failures, then approved if all pass
  - Return checks list in order: FIN-001, FIN-003, FIN-008

**Lines of code:** Approximately 60-70 lines including the helper function.

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module4.py` - All 11 locked tests must pass
- `uv run pytest` - All tests from earlier modules must still pass

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - Upload RC-14 receipt
- `uv run ask.py "Yes, file it" --as E012` - Confirm filing, expect "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - All quality checks must pass

## What We Will Not Do
- Change any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Modify the locked test file `tests/test_module4.py`
- Add extra validations beyond the three rules (the given files handle validation upstream)
- Add logging, caching, or other features (keep it simple and focused on the three rules)
- Optimize beyond the required set-based duplicate detection (premature optimization)

## Implementation Order
1. Write the `_normalize_vendor()` helper function
2. Implement the duplicate set building from earlier_claims
3. Implement FIN-001 meal limit check
4. Implement FIN-003 deadline check
5. Implement FIN-008 duplicate check
6. Implement the decision logic with correct precedence
7. Build and return the result dict with decision, decided_by, and checks
8. Run tests and verify

## Risk Assessment
**Low risk:** This is a single pure function with no external dependencies. All inputs are controlled by the test suite. The locked tests define the expected behavior precisely, so we can verify correctness immediately.
