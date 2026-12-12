# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (each match has rule_id in group 1, title in group 2)
- [x] Store match positions (start, end) and extract rule_id and title from each match
- [x] For each rule, slice text from end of its heading to start of next heading (or end of text for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Test: Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get question vector
- [x] Call `open_collection()` to get Chroma collection
- [x] Query collection with `.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract results: ids, distances, metadatas from query response
- [x] For each result, compute score = `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict: rule_id, title, text, source from metadata, plus score
- [x] Return list of passage dicts (already sorted by Chroma, best first)
- [x] Test: Run `pytest tests/test_module2.py::test_the_closest_rule_comes_first` and verify it passes
- [x] Test: Run `pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` and verify it passes

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Create set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Filter to keep only IDs in the passages set, preserving first-mention order
- [x] Use dict.fromkeys() trick to deduplicate while preserving order: `list(dict.fromkeys(filtered_ids))`
- [x] Return the filtered, ordered list of rule IDs
- [x] Test: Run `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and verify it passes
- [x] Test: Run `pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` and verify it passes

## Step 4: Run full test suite
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all non-live tests pass
- [x] Check the output for the summary line showing all tests passed

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py` and capture the full output
- [x] Verify the last line says "Rules indexed: 12"
- [x] Confirm the chroma_data/ directory was created

## Step 6: Test with ask.py (meal limit question)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response includes citations
- [x] Check that FIN-001 appears in the citations list
- [x] Verify no made-up rule IDs (like FIN-099) appear in citations

## Step 7: Test with ask.py (non-existent rule question)
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify the response has no citations, or citations don't include FIN-099
- [x] The reply should indicate the rule doesn't exist or isn't in the handbook

## Step 8: Run check.py validation
- [x] Run `uv run check.py` and capture all output
- [x] Verify all 8 checks show PASS
- [x] Confirm the final line says "All checks passed"

## Step 9: Write test report
- [x] Document test results with quoted output from each step
- [x] Include the pytest summary line, build_index final line, ask.py JSON output, and check.py results
- [x] Note any issues found and how they were resolved
