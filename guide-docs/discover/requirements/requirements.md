# Module 2: RAG over the handbook - Requirements

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions using the company handbook instead of Gemini's general knowledge. The desk must cite only rules that were actually found in the search, never showing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into separate rule passages
`split_into_rules(text)` in `build_index.py` splits the cleaned handbook markdown into 12 individual rules, each with:
- `rule_id`: the identifier (e.g., "FIN-001")
- `title`: the rule name (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the start of the next `###` heading, with leading/trailing whitespace stripped
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` (this is what gets embedded)

The function uses the given `RULE_ID_PATTERN` to find headings like `### **FIN-001 Meals**`. If no rules are found, it raises `ValueError` with a clear message.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", contains "2,500", and doesn't include "FIN-003" (proving rules don't swallow each other).

### FR2: Search for relevant passages by semantic similarity
`search(question)` in `handbook_search.py` finds the TOP_K (5) most relevant handbook passages for a question:
1. Convert the question to a vector using `embed_question()`
2. Query the Chroma collection using `open_collection()` to get the closest passages
3. Return passages best-match-first, each with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (0 to 1)
4. The score is `max(0, 1 - distance)` where distance is the cosine distance Chroma returns

**Test:** `test_the_closest_rule_comes_first()` with a fake index checks that FIN-003 ranks first with score > 0.99 when the fake embedder points there. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, scores in [0, 1], and all required fields present.

### FR3: Filter citations to only found rule IDs  
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply that actually appear in the search results:
1. Find all rule IDs in the reply using the `RULE_ID` regex pattern (e.g., "FIN-001", "AUTO-001")
2. Keep only IDs that match a `rule_id` in the passages list
3. Return them in the order they first appear in the reply text, with no duplicates

This prevents hallucinated rule IDs from appearing as sources.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that if the reply mentions FIN-099 and FIN-001, but only FIN-001 was in passages, the result is `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source()` tests the full flow: when Gemini cites FIN-099 (not found) and FIN-001 (found), only FIN-001 appears in citations.

## Guardrails

### G1: No made-up rule IDs as sources
**What must never happen:** A rule ID that the search didn't find (e.g., FIN-099) must never appear in the desk's citations list, even if Gemini mentions it in the reply.

**How code enforces it:** `found_rule_ids()` filters the reply's rule IDs against the actual passages from the search. `handler.py` builds citations using only `found_rule_ids()` output, so made-up IDs are blocked before reaching the user.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` - when reply mentions FIN-099 and search didn't find it, citations contain only found rules.

### G2: Search quality is measurable
**What must never happen:** The desk must not return passages with unknown relevance, making it impossible to assess answer quality.

**How code enforces it:** Every passage includes a `score` field (0 to 1) showing semantic similarity. `handler.py` uses this to set confidence levels: "verified" (≥0.7), "partial" (<0.7), or "unsure" (no rules cited).

**Test:** `test_passages_are_best_first_with_all_their_fields()` checks every passage has a score field in [0, 1] range.

### G3: Rules remain separate and complete
**What must never happen:** One rule's text must not include the next rule's content, or be cut off mid-sentence.

**How code enforces it:** `split_into_rules()` uses `###` heading boundaries to delimit rules, ensuring each rule gets exactly the text between its heading and the next heading.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 doesn't contain "FIN-003" (the next rule).

### G4: Malformed handbook is detected early
**What must never happen:** Building an empty or incomplete index that would cause the desk to fail silently.

**How code enforces it:** If `split_into_rules()` finds zero rules, it raises `ValueError` before any embedding or indexing happens. The error message indicates whether the handbook is empty, the pattern didn't match, or the cleaning failed.

**Test:** Manual verification during build: `uv run build_index.py` must end with "Rules indexed: 12", confirming 12 rules were found and indexed.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all tests pass (the live test is skipped by default)
2. **Build verification:** `uv run build_index.py` ends with "Rules indexed: 12"
3. **Citation test:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 and no made-up IDs
4. **Hallucination test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **Full system check:** `uv run check.py` passes all lines
