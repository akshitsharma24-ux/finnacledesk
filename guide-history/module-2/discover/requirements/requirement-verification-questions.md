# Requirement Verification Questions - Module 2

## Question 1: Parsing rules from the handbook

The handbook has 12 rules (FIN-001 through AUTO-001), each starting with a heading like "### **FIN-001 Meals**". Each rule's text should run from the end of its heading to the start of the next rule's heading.

**What should happen if the handbook text between two headings contains multiple paragraphs or lists?**

A) Include only the first paragraph as the rule's text  
B) Include all content (paragraphs, lists, nested items) until the next heading ✓ **Recommended**  
C) Include content up to the first blank line  
D) Other (please describe)

**Why I recommend B:** The test expects "2,500" to appear in FIN-001's text, which is in a nested list. Including all content ensures the rule's full meaning is captured for embedding.

[Answer]:B

---

## Question 2: Scoring search results

Chroma returns cosine distance (0 = identical, 1 = opposite, 2 = orthogonal). The score shown to users should be a similarity measure where higher is better.

**How should we convert cosine distance to a user-facing score?**

A) Score = 1 - distance, clamped to [0, 1] ✓ **Recommended**  
B) Score = 1 / (1 + distance)  
C) Score = max(0, 1 - distance) without an upper clamp  
D) Other (please describe)

**Why I recommend A:** The task explicitly says "1 minus the cosine distance, kept between 0 and 1". This maps identical vectors (distance 0) to score 1.0, and ensures the score never goes negative or above 1.

[Answer]:A
---

## Question 3: Filtering made-up rule IDs

Gemini might name rule IDs that don't exist (like FIN-099) or that exist but weren't in the search results. Only IDs from passages the search found should appear as citations.

**When extracting rule IDs from the reply, what pattern should we match?**

A) Any text matching the pattern [A-Z]+-\d{3}, filtered to those in passages ✓ **Recommended**  
B) Only IDs explicitly introduced with "Per" or "See"  
C) IDs in the first sentence only  
D) Other (please describe)

**Why I recommend A:** The test shows "Per FIN-099 and FIN-001, meals are covered (FIN-001)." We need to find all IDs mentioned anywhere in the reply, then keep only those the search found. The module provides `RULE_ID` regex for this pattern.

[Answer]:A

---

## Question 4: Order of citations

When multiple rule IDs from the search appear in the reply, in what order should they be listed as citations?

A) The order the search ranked them (best score first)  
B) The order the reply first mentions them ✓ **Recommended**  
C) Alphabetically by rule ID  
D) Other (please describe)

**Why I recommend B:** The task says "in the order the reply first names them." This preserves the narrative flow Gemini chose.

[Answer]:B

---

## Question 5: Confidence level

The handler already computes confidence as "verified" (top score ≥ 0.7), "partial" (top score < 0.7), or "unsure" (no citations found). 

**Should split_into_rules() or search() compute confidence, or leave it to handler.py?**

A) Leave it to handler.py as already implemented ✓ **Recommended**  
B) Move confidence logic into search()  
C) Add a separate confidence function in handbook_search.py  
D) Other (please describe)

**Why I recommend A:** handler.py already has working confidence logic. The task says to only change build_index.py and handbook_search.py for the three functions; confidence is handler's concern.

[Answer]:A

---

## Question 6: Empty search results

If the index is empty or Chroma returns no matches, what should search() return?

A) An empty list [] ✓ **Recommended**  
B) Raise an exception  
C) A list with a single dummy passage  
D) Other (please describe)

**Why I recommend A:** handler.py already checks `if passages:` and handles both cases. Returning an empty list is the simplest contract.

[Answer]:A

---

## Assumptions

Based on the task description and existing code, I'm assuming:

1. **The handbook format is stable**: All rules follow "### **RULE-ID Title**" with the given RULE_ID_PATTERN matching [A-Z]+-\d{3}.

2. **TOP_K is sufficient**: The constant TOP_K = 5 in handbook_search.py is appropriate for returning passages; I won't change it.

3. **Embedding model is fixed**: The given `embed_question()` and `embed_passages()` use "gemini-embedding-2" with RETRIEVAL_QUERY and RETRIEVAL_DOCUMENT task types respectively; I won't change these.

4. **Chroma distance metric is cosine**: The given build_index.py creates the collection with `{"hnsw:space": "cosine"}`, so distances are cosine distances.

5. **No duplicate rule IDs**: Each rule ID appears exactly once in the handbook.

6. **Full content is ID + title + text**: The test expects `full_content` to start with "FIN-001 Meals", suggesting the format `f"{rule_id} {title}\n\n{text}"`.

7. **Handler's integration is complete**: handler.py already calls `search()` and `found_rule_ids()`, builds context, and decides citations. I only fill the three functions.

Please confirm these assumptions are correct, or let me know what I should change.
