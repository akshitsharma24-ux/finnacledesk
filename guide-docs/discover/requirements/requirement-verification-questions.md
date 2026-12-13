# Requirements Verification Questions

## Question 1: Date comparison for the deadline check (FIN-003)
The claim's expense_date arrives as a string "YYYY-MM-DD", but the rule requires date comparison. Should decide_claim() parse this string into a datetime.date for comparison?

**Options:**
- A. Yes, parse the string to datetime.date inside decide_claim() ✓ [Recommended]
- B. Assume the string is already a datetime.date object
- C. Compare the strings as-is (violates the rules requirement)
- D. Other (please describe)

**Why A:** The docstring shows expense_date as a string in the claim dict, but the rules require date comparison as datetime.date objects. Parsing inside decide_claim() keeps it self-contained and testable.

[Answer]:A

---

## Question 2: What to compare in the "checked" field for FIN-001
The test `test_each_check_says_what_was_compared` verifies that each check has a meaningful "checked" field. For the meal limit rule (FIN-001), what should this field contain?

**Options:**
- A. The amount and the limit for that grade (e.g., "₹2,600 against limit of ₹2,500 for grade 3") ✓ [Recommended]
- B. Just the amount (e.g., "₹2,600")
- C. Just the grade (e.g., "grade 3")
- D. Other (please describe)

**Why A:** Shows both what was checked (the amount) and what it was checked against (the limit), making the check transparent and auditable.

[Answer]:A

---

## Question 3: The "checked" field when no limit exists for a grade
If an employee has an unknown grade or a grade not in the rules (e.g., grade ""), what should the FIN-001 check record in its "checked" field?

**Options:**
- A. Something like "grade '' has no meal limit defined" ✓ [Recommended]
- B. Skip creating a FIN-001 check entirely
- C. Show the amount only (e.g., "₹1,200")
- D. Other (please describe)

**Why A:** The check should still be recorded to show why the claim went to manager_review. Transparency in the audit trail is important for financial systems.

[Answer]:A

---

## Question 4: Order of precedence when multiple rules fail
The docstring says duplicates (FIN-008) are refused with FIN-008, and deadline failures (FIN-003) are refused with FIN-003. If a claim fails multiple rules, which decided_by value should be returned?

**Options:**
- A. The first failing rule in check order: FIN-001, then FIN-003, then FIN-008
- B. Duplicates (FIN-008) first, then deadline (FIN-003), then meal limit (FIN-001) ✓ [Recommended]
- C. Whichever rule fails first during execution
- D. Other (please describe)

**Why B:** The docstring explicitly says "refused if a duplicate" and "refused if past the deadline", and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes precedence over FIN-003. This prevents the same expense being filed twice, which is the most critical check.

[Answer]:B

---

## Question 5: Vendor normalization for duplicate detection
The rule says vendors match "ignoring capitals and extra spaces". What normalization should be applied?

**Options:**
- A. Convert to lowercase and collapse multiple spaces to single spaces, then strip leading/trailing spaces ✓ [Recommended]
- B. Convert to lowercase only
- C. Remove all spaces entirely
- D. Other (please describe)

**Why A:** The example in the docstring shows "Cafe  Aroma " (with extra spaces) matching "CAFE AROMA". This suggests lowercasing, removing extra internal spaces, and trimming edges.

[Answer]:A

---

## Question 6: Check structure and ordering
Each check in the returned checks list must have rule_id, name, checked, and passed. Should the checks be in the same order as the rules are evaluated?

**Options:**
- A. Yes, maintain the order: FIN-001, FIN-003, FIN-008 ✓ [Recommended]
- B. No specific order required
- C. Failed checks first, then passed checks
- D. Other (please describe)

**Why A:** The test `test_a_claim_that_passes_all_three_rules_is_approved` explicitly checks that the rule_ids appear in order: ["FIN-001", "FIN-003", "FIN-008"]. Consistent ordering makes the audit trail easier to read.

[Answer]:A

---

## Assumptions

1. **Date parsing:** The expense_date string in the claim dict is always in valid "YYYY-MM-DD" format when decide_claim() is called (validation happens upstream).

2. **Numeric amounts:** The amount in the claim is already a number (int or float), not a string requiring parsing.

3. **Grade in rules:** If a grade is not found in rules["meal_limit"], the claim goes to manager_review with an empty decided_by.

4. **Earlier claims format:** Each item in earlier_claims has at least "vendor" and "expense_date" keys, with expense_date as a string in "YYYY-MM-DD" format.

5. **Age calculation:** "30 days old" means (today - expense_date).days <= 30, so day 30 passes and day 31 fails.

6. **Check names:** The test doesn't verify specific text in the "name" field, so we have flexibility to write clear, human-readable names like "Meal limit for grade", "Claim age within deadline", "No duplicate claim".
