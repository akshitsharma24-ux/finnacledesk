# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag claims for manager review using three financial rules. The decision must be made in pure Python with no AI calls, file access, or database queries, so the logic cannot be manipulated by text on a receipt.

## Functional Requirements

### FR-1: Meal limit check (FIN-001)
Check if the claim amount is at or under the meal limit for the employee's grade.
- Read the limit from `rules["meal_limit"][grade]`
- If the amount is at or under the limit, the check passes
- If the amount is over the limit, the check fails and the claim goes to manager review
- If the grade has no defined limit, the check fails and the claim goes to manager review
- Record what was compared: the amount, the limit, and the grade

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-2: Deadline check (FIN-003)
Check if the expense is at most `max_age_days` old (30 days).
- Parse the expense_date string "YYYY-MM-DD" into a datetime.date object
- Calculate age as `(today - expense_date).days`
- If age <= 30, the check passes
- If age > 30, the check fails and the claim is refused with decided_by "FIN-003"
- Record what was compared: the expense date, today's date, and the age in days

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-3: Duplicate check (FIN-008)
Refuse claims that duplicate an earlier claim (same vendor and expense date).
- Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start
- Normalize vendors by converting to lowercase and collapsing multiple spaces to single spaces, with leading/trailing spaces removed
- If the current claim's normalized vendor and date exist in the set, the check fails and the claim is refused with decided_by "FIN-008"
- Otherwise the check passes
- Record what was compared: the vendor name and date

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-4: Decision logic
Apply the three rules in order and return the appropriate decision:
- If the duplicate check fails, refuse with decided_by "FIN-008" (takes precedence over other failures)
- If the deadline check fails, refuse with decided_by "FIN-003"
- If the meal limit check fails or the grade has no limit, return "manager_review" with decided_by ""
- Only if all three checks pass, return "approved" with decided_by "AUTO-001"
- Return a list of checks in order: FIN-001, FIN-003, FIN-008

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR-5: Audit trail
Each check must record:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: A human-readable name for the rule
- `checked`: What was compared, in plain English (e.g., "₹2,600 against limit of ₹2,500 for grade 3")
- `passed`: True or False

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

### G-1: Pure function
`decide_claim()` must be a pure function: no AI calls, no file reads, no database queries, no access to the system clock. Everything it needs arrives as arguments. This prevents the decision logic from being manipulated by external input or prompt injection attacks.

**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. All tests run without any external dependencies.

### G-2: Conservative approval
Anything not clearly approved goes to "manager_review", never to "approved". This includes claims over the limit, claims with unknown grades, or any unexpected data.

**Enforcement:** The decision logic explicitly checks for passing conditions. If any rule fails or data is missing, the result is "manager_review" or "refused", never "approved".

### G-3: Duplicate detection performance
Duplicate checking must be efficient: build the set of earlier claims once, then each check is a single lookup. This ensures the function scales well even with thousands of claims.

**Enforcement:** Use a set (or dict) of `(vendor, date)` pairs built once from `earlier_claims` before the check.

## Testing Strategy
- Unit tests in `tests/test_module4.py` verify each rule individually and in combination
- Integration test via `ask.py` verifies the full flow from receipt to approval
- All earlier module tests must still pass to ensure no regression
- `check.py` verifies code style and quality
