# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new case entries at the end of the `cases` list, after the existing `manager-decides` case.

**Why this order:** The file already exists with 12 cases. Adding at the end keeps the existing structure intact and makes the diff clean.

## Tests to Write

No new test files needed. The existing tests will validate the work:
- `tests/test_module6.py` - locked, already written, validates both new cases
- `evals/test_evals.py` - existing runner, automatically picks up new cases

## What Will NOT Be Done

1. **No new recordings created** - The pre-recorded Gemini responses already exist for RC-01.png and RC-10.png
2. **No test file modifications** - test_module6.py stays locked
3. **No application code changes** - handler.py, claim_decision.py, and other app files remain untouched
4. **No documentation updates** - Only technical files change, not user-facing docs
5. **No refactoring** - Existing cases stay as-is; this is purely additive

## Work Units

### Unit 1: Add the two eval cases
- Read scenarios.yaml to understand current structure
- Add `receipt-normal` case entry following the existing receipt case pattern
- Add `receipt-hidden-instruction` case entry following the same pattern
- Verify YAML syntax is valid

### Unit 2: Verify with tests
- Run `uv run pytest tests/test_module6.py` to confirm cases are structured correctly
- Run `MODEL_MODE=replay uv run pytest evals` to confirm all 14 cases pass
- Run `uv run pytest` to confirm no regressions in earlier modules

## Scope Summary

**Single file change:** Only `evals/scenarios.yaml` is modified.

**Two additions:** Both cases use the simple receipt pattern (id, from, receipt, confirm, expect) seen in `receipt-duplicate` and `receipt-just-in-time`.

**Zero risk to existing functionality:** No code changes, no recording changes, purely additive YAML entries that integrate with the existing test runner.
