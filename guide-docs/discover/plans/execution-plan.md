# Module 2: Execution Plan

## Files to Change (in order)

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text)`

**What it does:** Parse the cleaned handbook markdown into a list of rule dictionaries. Each rule has `rule_id`, `title`, `text`, and `full_content`.

**How it works:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all headings like `### **FIN-001 Meals**`
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract the text from the end of this heading to the start of the next `###` heading (or end of file)
- Strip leading/trailing whitespace from the text
- Build `full_content = f"{rule_id} {title}\n\n{text}"`
- If no rules are found, raise `ValueError("No rules found in handbook")`

**Why this order:** We need to split rules before we can embed and index them. This is the first step in the build pipeline.

---

### 2. `handbook_search.py`
**Functions to implement:** `search(question)` and `found_rule_ids(reply, passages)`

#### `search(question)`
**What it does:** Find the TOP_K (5) most semantically similar handbook passages to the question.

**How it works:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from the query response (Chroma returns: `ids`, `distances`, `metadatas`)
- For each result, build a dict with metadata fields plus `score = max(0, 1 - distance)`
- Return the list of passage dicts (already sorted best-first by Chroma)

#### `found_rule_ids(reply, passages)`
**What it does:** Extract rule IDs from the reply that actually exist in the search results.

**How it works:**
- Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in Gemini's response
- Build a set of `rule_id` values from the passages list for fast lookup
- Keep only IDs that are in both lists, preserving first-appearance order
- Remove duplicates while maintaining order (track seen IDs)
- Return the filtered list

**Why this order:** These functions work together - `search()` provides the passages that `found_rule_ids()` uses to filter. Both are needed before testing the full flow.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module2.py` already covers all requirements:
- `test_the_handbook_splits_into_its_12_rules()` - tests `split_into_rules()` returns 12 rules
- `test_each_rule_has_its_id_title_and_text()` - tests rule structure and boundaries
- `test_the_closest_rule_comes_first()` - tests `search()` ranking
- `test_passages_are_best_first_with_all_their_fields()` - tests `search()` output format
- `test_only_rule_ids_the_search_found_are_kept()` - tests `found_rule_ids()` filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - tests full integration

---

## What We Will NOT Do

1. **No changes to given functions:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()` in `build_index.py` are already complete
2. **No changes to handler.py:** The search integration and citation logic is already implemented
3. **No changes to main.py or ui/:** The web interface already displays citations
4. **No changes to test file:** `tests/test_module2.py` is locked
5. **No new dependencies:** All required packages (`chromadb==1.5.9`, `google-genai`, etc.) are already in `pyproject.toml`
6. **No .env changes:** API keys are already configured from Module 1

---

## Implementation Summary

This is a focused module with **one deliverable:** three functions that work together to implement RAG.

**Parsing** (`split_into_rules`) breaks the handbook into searchable chunks → **Searching** (`search`) finds relevant chunks by meaning → **Filtering** (`found_rule_ids`) ensures we only cite what we found.

The existing test suite verifies each piece individually and the full flow end-to-end.
