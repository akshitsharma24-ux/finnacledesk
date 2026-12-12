# Requirements: Module 2 - RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for rules relevant to the question, gives those passages to Gemini as context, and shows only real rule IDs (from the search results) as sources. This lets the finance team verify every answer against the handbook.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**Requirement:** The handbook splits into 12 distinct rules, each with its rule ID, title, text content, and a combined full_content field for embedding.

**Details:**
- Each rule starts with a heading matching the pattern `### **[A-Z]+-\d{3} Title**` (e.g., `### **FIN-001 Meals**`)
- A rule's text includes all content from the end of its heading to the start of the next rule's heading (or end of document)
- The `full_content` field combines the ID, title, and text as: `f"{rule_id} {title}\n\n{text}"`

**How tested:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are found, each with a unique valid ID. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500", has title "Meals", and stops before FIN-003.

---

### FR2: Search the handbook by semantic similarity
**Requirement:** Given a question, return the TOP_K (5) closest handbook passages, ranked best-match-first, each with a similarity score from 0 to 1.

**Details:**
- Convert the question to a vector using `embed_question()` (Gemini embeddings with task type RETRIEVAL_QUERY)
- Query the Chroma collection using `open_collection()` and the question vector
- Convert Chroma's cosine distance to a similarity score: `score = max(0, min(1, 1 - distance))`
- Return passages in descending score order, each containing: rule_id, title, text, source, and score

**How tested:** `test_the_closest_rule_comes_first()` checks that the best match appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies descending score order, scores in [0, 1], and all required fields present.

---

### FR3: Filter citations to only real rule IDs
**Requirement:** Extract all rule IDs that Gemini mentions in its reply, but return only those that actually appear in the search results, in the order the reply first mentions them.

**Details:**
- Find all matches of the pattern `[A-Z]+-\d{3}` in the reply text using the provided `RULE_ID` regex
- Keep only IDs present in the `passages` list (check each passage's `rule_id` field)
- Preserve the order IDs first appear in the reply (not search ranking or alphabetical)
- If the reply mentions FIN-099 but the search only found FIN-001 and FIN-003, return only FIN-001 and FIN-003

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is filtered out but FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies end-to-end that citations exclude made-up IDs.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find must never appear as a citation, even if Gemini mentions it.

**How enforced:** `found_rule_ids()` uses a whitelist approach: it creates a set of rule IDs from the passages parameter, finds all IDs in the reply, and returns only the intersection. No external lookup or AI call can introduce IDs the search didn't return.

**Verification:** `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that FIN-099 (mentioned in reply but not in search results) doesn't appear in citations.

---

### G2: Rule text boundaries are correct
**What must never happen:** One rule's text must not include the next rule's heading or content.

**How enforced:** `split_into_rules()` uses regex to find all heading positions, then slices text between consecutive headings. Each rule's text is `text[end_of_heading:start_of_next_heading].strip()`.

**Verification:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule's ID).

---

### G3: Score range is bounded
**What must never happen:** Similarity scores must stay in [0, 1]. Negative scores or scores above 1 would confuse users and break confidence logic.

**How enforced:** `search()` applies `max(0, min(1, 1 - distance))` to every distance from Chroma before creating passage dicts.

**Verification:** `test_passages_are_best_first_with_all_their_fields()` checks `all(0.0 <= s <= 1.0 for s in scores)`.

---

### G4: Index dependencies are isolated
**What must never happen:** Building the index or searching must not expose API keys or modify files outside the project.

**How enforced:** 
- API keys are read from `.env` only, never printed or logged
- Chroma data directory is `chroma_data/` inside the project folder
- The handbook download saves to `handbook/finance-policy.md` as a fallback, never overwrites user files

**Verification:** Manual check with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit (empty output = pass).

---

## Testing Summary

| Test | Requirement | Pass Criteria |
|------|-------------|---------------|
| `test_the_handbook_splits_into_its_12_rules()` | FR1 | 12 rules, unique IDs matching [A-Z]+-\d{3} |
| `test_each_rule_has_its_id_title_and_text()` | FR1, G2 | FIN-001 has title "Meals", contains "2,500", doesn't contain "FIN-003" |
| `test_the_closest_rule_comes_first()` | FR2 | Closest rule is first, score > 0.99 |
| `test_passages_are_best_first_with_all_their_fields()` | FR2, G3 | Descending scores in [0, 1], all fields present |
| `test_only_rule_ids_the_search_found_are_kept()` | FR3, G1 | FIN-099 filtered, FIN-001 kept |
| `test_a_made_up_rule_is_never_shown_as_a_source()` | FR3, G1 | End-to-end: FIN-099 in reply but not in citations |
| `uv run build_index.py` | FR1 | Ends with "Rules indexed: 12" |
| `uv run ask.py "What is my meal limit?" --as E012` | FR2, FR3 | Cites FIN-001, no made-up IDs |
| `uv run check.py` | All | All 8 checks pass |

All tests use the saved handbook copy and a fake embedder, so they run without an API key. The live test (`test_live_the_meal_question_finds_fin_001`) is skipped unless `RUN_LIVE=1`.
