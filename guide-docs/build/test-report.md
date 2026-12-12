# Test Report: Module 2 - RAG over the Finance Handbook

## Summary
All tests passed successfully. The three functions (`split_into_rules()`, `search()`, `found_rule_ids()`) were implemented and verified against unit tests, integration tests, and the validation suite.

## Test Results

### 1. Unit Tests (pytest)
**Command:** `uv run pytest tests/test_module2.py -v`

**Output:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\dell\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.17s =========================
```

**Result:** ✓ PASS - All 6 tests passed (1 live test skipped as expected)

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Parsing yields 12 unique rules
- `test_each_rule_has_its_id_title_and_text` - FIN-001 has correct content and boundaries
- `test_the_closest_rule_comes_first` - Best match (FIN-003) scores > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Scores descending, all in [0, 1]
- `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered, FIN-001 kept
- `test_a_made_up_rule_is_never_shown_as_a_source` - End-to-end citation filtering works

---

### 2. Index Building
**Command:** `uv run build_index.py`

**Final output lines:**
```
2026-12-12 16:20:47,460 - __main__ - INFO - ============================================================
2026-12-12 16:20:47,460 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:20:47,461 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:20:47,461 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:20:47,461 - __main__ - INFO -   - Rules indexed: 12
2026-12-12 16:20:47,461 - __main__ - INFO - ============================================================
```

**Result:** ✓ PASS - Ends with "Rules indexed: 12"

---

### 3. Integration Test: Meal Limit Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Key response fields:**
```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal\n\nThese limits apply to the whole bill for a meal during business travel or a working day spent on client work for FinWorks staff only (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** ✓ PASS - FIN-001 cited, no made-up IDs

---

### 4. Integration Test: Non-Existent Rule
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Key response fields:**
```json
{
  "reply": "Based on the FinWorks handbook passages provided, there is no mention of rule FIN-099. If you have questions regarding this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✓ PASS - No citations for FIN-099 (note: `citations` key is absent, correctly indicating no rules cited)

---

### 5. Validation Suite
**Command:** `uv run check.py`

**Final output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**All checks passed:**
1. ✓ All .env settings have values
2. ✓ GET / returns the chat page
3. ✓ GET /api/employees returns staff list
4. ✓ POST /api/chat returns reply, steps, usage
5. ✓ Gemini answers test question
6. ✓ LangSmith tracing is configured
7. ✓ handle() returns a reply
8. ✓ Handbook index exists

**Result:** ✓ PASS - All 8 checks passed

---

## Implementation Notes

### split_into_rules()
- Used `RULE_ID_PATTERN.finditer()` to find all 12 rule headings
- Sliced text between consecutive headings to extract each rule's content
- Built `full_content` as `f"{rule_id} {title}\n\n{text}"` for embedding
- Returns list of dicts with rule_id, title, text, full_content

### search()
- Calls `embed_question()` to convert question to vector
- Queries Chroma collection with `query_embeddings=[question_vector], n_results=TOP_K`
- Converts cosine distance to similarity score: `max(0.0, min(1.0, 1.0 - distance))`
- Returns passages with metadata and scores, already sorted best-first by Chroma

### found_rule_ids()
- Creates set of rule IDs from passages (whitelist)
- Uses `RULE_ID.findall()` to extract all IDs from reply
- Filters to keep only IDs in the whitelist
- Uses `dict.fromkeys()` to deduplicate while preserving first-mention order

---

## Issues Found and Resolved

**None.** All three functions worked correctly on first implementation. The design was straightforward:
- Regex matching for parsing
- Direct Chroma API calls for search
- Set intersection for filtering

The tests guided the implementation effectively, and all edge cases (made-up IDs, text boundaries, score clamping) were handled by the requirements.

---

## Conclusion

Module 2 is complete. The desk now answers questions using the finance handbook instead of Gemini's general knowledge, and only shows real rule IDs as sources. All success criteria met:

1. ✓ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ Meal limit question cites FIN-001 only
4. ✓ FIN-099 question shows no citation for FIN-099
5. ✓ `uv run check.py` passes all 8 checks
