# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each heading match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Find the end position of this heading in the text
- [x] Find the start position of the next `###` heading (or use end of text if this is the last rule)
- [x] Extract the text slice between these positions and strip whitespace
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] After processing all matches, check if list is empty and raise `ValueError("No rules found in handbook")` if so
- [x] Return the list of rule dicts

**Why:** This parses the handbook into individual searchable passages. Each passage needs all four fields for embedding and retrieval.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `ids`, `distances`, and `metadatas` from query result (all are lists)
- [x] Build result list by iterating with `zip(ids[0], distances[0], metadatas[0])`
- [x] For each item, create dict with metadata fields (`rule_id`, `title`, `text`, `source`) plus `score = max(0, 1 - distance)`
- [x] Return the list (already sorted best-first by Chroma)

**Why:** This finds semantically similar passages using embeddings and cosine distance. The score helps the desk assess confidence.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty result list and empty seen set
- [x] Iterate through found IDs in order
- [x] For each ID, check if it's in the passages set AND not in seen set
- [x] If both conditions pass, append to result and add to seen set
- [x] Return the result list

**Why:** This filters out hallucinated rule IDs while preserving the order Gemini mentioned them. The seen set prevents duplicates.

---

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass (live test skipped)
- [x] Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and confirm all checks pass

**Why:** These tests verify each function individually and the full RAG flow end-to-end.
