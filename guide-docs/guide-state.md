# G.U.I.D.E. State

**Current stage:** Complete
**Current phase:** Deploy

## Completed stages
- Start
- Requirements
- Execution Plan
- Code Generation Plan
- Code and Test Run
- Finish

## Module 4 Summary
Implemented `decide_claim()` in `claim_rules.py` with three financial rules enforced in pure Python:
- FIN-001: Meal limit by grade (grade 3 allows ₹2,500)
- FIN-003: 30-day deadline (30 days passes, 31 fails)
- FIN-008: Duplicate detection with normalized vendor names

The function is pure (no AI, no files, no database), applies conservative approval logic (anything unclear goes to manager review), and uses O(1) duplicate checking via a set built once from earlier claims.

All tests pass: 11 module tests, 43 total tests, 8 quality checks, and integration test shows automatic approval (AUTO-001).
