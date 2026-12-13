# Execution Plan: Module 2 - RAG over the Finance Handbook

## Overview
Fill three functions across two files to enable handbook-based answers. The given infrastructure (download, embedding, Chroma setup, handler integration) stays unchanged.

## Files to Modify

### 1. `build_index.py` - Parse handbook into rules
**Function:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Use `RULE_ID_PATTERN` to find all rule headings in the text
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings to get each rule's content
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this file:** The function is called by `build_index.py`'s `main()` after cleaning the markdown. It's the only custom parsing logic needed.

---

### 2. `handbook_search.py` - Search and filter citations
**Functions:** `search(question: str) -> List[dict]` and `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Changes for `search()`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the question vector, requesting TOP_K results
- Convert each result: extract metadata, compute score = `max(0, min(1, 1 - distance))`, build passage dict
- Return passages sorted by score (best first)

**Changes for `found_rule_ids()`:**
- Create a set of rule IDs from the passages parameter
- Use the `RULE_ID` regex to find all rule ID matches in the reply
- Filter matches to only those in the passages set
- Preserve first-mention order from the reply (deduplicate while keeping order)

**Why this file:** These are the search interface functions that `handler.py` already calls. They live in a separate module so the MCP server (Module 3) can import them.

---

## Files NOT Modified

The task specifies these are given and must not change:

- `build_index.py`: download, embedding, and Chroma storage logic
- `handbook_search.py`: `open_collection()`, `embed_question()`, constants
- `handler.py`: search integration, context building, citation display
- `main.py`: FastAPI routes
- `ui/`: chat interface
- `tests/test_module2.py`: locked tests
- `gemini_client.py`, `check.py`, `ask.py`: Module 1 files

---

## Tests to Write

**No new test files needed.** The locked `tests/test_module2.py` already covers all requirements:
- Parsing: 2 tests
- Searching: 2 tests  
- Citation filtering: 2 tests

If I want to add extra tests (e.g., edge cases like empty text, single rule, or malformed headings), I'll create `tests/test_module2_extra.py` to avoid modifying the locked file.

---

## Work Order

1. **Fill `split_into_rules()` in `build_index.py`**
   - Find all matches of RULE_ID_PATTERN
   - Build rule dicts from matches and text slices
   - Verify: `uv run build_index.py` ends with "Rules indexed: 12"

2. **Fill `search()` in `handbook_search.py`**
   - Embed question, query Chroma, build passage dicts with scores
   - Verify: `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass

3. **Fill `found_rule_ids()` in `handbook_search.py`**
   - Extract IDs from reply, filter to passages, preserve order
   - Verify: `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass

4. **Run full test suite**
   - `uv run pytest tests/test_module2.py`: all tests pass (live test skipped)
   - `uv run ask.py "What is my meal limit?" --as E012`: cites FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012`: no citation for FIN-099
   - `uv run check.py`: all 8 checks pass

---

## What I Will NOT Do

- Change Gemini embedding model or task types (given as working)
- Change Chroma distance metric or collection settings (given as cosine)
- Modify TOP_K constant (5 passages is sufficient per design)
- Add a UI for browsing rules (out of scope, suggest at Finish if useful)
- Change handler's confidence logic (already works, FR3 only filters IDs)
- Build a cache for embeddings (premature optimization)
- Add pagination to search results (TOP_K = 5 is small enough)

---

## Estimated Deliverable

Three short functions (total ~40 lines of Python):
1. `split_into_rules()`: ~15 lines (regex finditer, list comprehension)
2. `search()`: ~15 lines (call helpers, build dicts, sort)
3. `found_rule_ids()`: ~10 lines (set intersection preserving order)

All functions use standard library plus the given helpers, no new dependencies.
