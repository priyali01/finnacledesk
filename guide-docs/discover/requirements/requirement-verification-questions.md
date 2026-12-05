# Module 2: Requirement Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook, should a rule's text include everything from the end of its heading up to (but not including) the next heading that starts with `###`?

**A.** Yes, stop at any `###` heading (recommended)  
**B.** Stop only at the next rule ID heading (skip non-rule headings)  
**C.** Include subsections with `####` or more  
**D.** Other (please describe)

**Why I recommend A:** The handbook shows each rule runs from its `### **FIN-XXX Title**` heading to the next `###` heading. For example, FIN-001 ends where FIN-003 begins. This keeps rules separate and prevents one rule from swallowing the next.

[Answer]:A

---

## Question 2: Score calculation from cosine distance
Chroma's `query()` returns distances. Should the score be exactly `1 - distance`, or should we clamp negative results to 0?

**A.** `score = 1 - distance` (may go negative if distance > 1)  
**B.** `score = max(0, 1 - distance)` (clamp to 0 minimum) (recommended)  
**C.** `score = max(0, min(1, 1 - distance))` (clamp to [0, 1] range)  
**D.** Other (please describe)

**Why I recommend B:** Cosine distance is typically in [0, 2], so `1 - distance` gives us [-1, 1]. Negative scores don't make sense for "how relevant is this passage", so clamping to 0 is clearer. The upper bound of 1 is already guaranteed when distance ≥ 0.

[Answer]:B

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply, should we preserve the order they first appear in the reply text, or sort them some other way?

**A.** Order of first appearance in reply text (recommended)  
**B.** Alphabetical order (FIN-001, FIN-003, FIN-007...)  
**C.** Order from the search results (highest score first)  
**D.** Other (please describe)

**Why I recommend A:** The docstring says "in the order the reply first names them", and this respects how Gemini structured its answer. If Gemini mentions FIN-003 before FIN-001, that order likely reflects the logic of the response.

[Answer]:A

---

## Question 4: Whitespace in rule text
When extracting a rule's text, should we strip leading/trailing whitespace and normalize internal whitespace?

**A.** Strip leading/trailing only (recommended)  
**B.** Strip and normalize all whitespace to single spaces  
**C.** Keep original whitespace exactly as-is  
**D.** Other (please describe)

**Why I recommend A:** The docstring says "with spaces trimmed", which typically means leading/trailing. We preserve the internal structure (line breaks, bullets) so Gemini sees the rule formatted as written.

[Answer]:A

---

## Question 5: Error handling for malformed handbook
If `split_into_rules()` finds 0 rules (handbook is empty or malformed), should it raise an error?

**A.** Yes, raise ValueError with a clear message (recommended)  
**B.** No, return an empty list and let the caller handle it  
**C.** Log a warning but return empty list  
**D.** Other (please describe)

**Why I recommend A:** If we can't find any rules, something is seriously wrong with the handbook or the cleaning process. Raising an error immediately prevents building an empty index, which would make the whole module fail silently. The error message helps diagnose whether it's a download issue, cleaning problem, or pattern mismatch.

[Answer]:A A

---

## Question 6: Handling malformed rule IDs in replies
If Gemini writes "fin-001" (lowercase) or "FIN-1" (wrong digit count), should we try to match it to FIN-001?

**A.** No, only exact matches like "FIN-001" (recommended)  
**B.** Yes, case-insensitive matching  
**C.** Yes, normalize to 3 digits  
**D.** Other (please describe)

**Why I recommend A:** The pattern `\b[A-Z]+-\d{3}\b` is strict (uppercase letters, hyphen, exactly 3 digits). Using the same regex for extraction ensures we only recognize properly formatted IDs. If Gemini makes a typo, we don't want to give it credit for citing that rule.

[Answer]:A A

---

## Assumptions I'm making

1. **The RULE_ID_PATTERN is complete:** I'll use the given `RULE_ID_PATTERN` in `build_index.py` for splitting, and the `RULE_ID` pattern in `handbook_search.py` for extraction (they're the same regex).

2. **Chroma query parameters:** I'll call `collection.query(query_embeddings=[...], n_results=TOP_K)` to get the top 5 results, using cosine distance (already set in the collection metadata).

3. **Rules with no body text:** If a rule heading is immediately followed by another rule heading (no text in between), I'll create a passage with empty `text` but keep the `rule_id`, `title`, and `full_content = f"{rule_id} {title}\n\n"` for consistency.

4. **Duplicate rule IDs in reply:** If Gemini mentions "FIN-001" three times, it appears only once in the returned list (in the position of its first mention).

5. **No special handling for section headers:** Headers like "## Expense rules" or "## Automatic approval" are not rules themselves; they're just organization. Rules are only the `### **ID Title**` entries.

6. **Testing scope:** I won't add extra tests since the locked tests are comprehensive, and the prompt says "if you want an extra test" (optional).
