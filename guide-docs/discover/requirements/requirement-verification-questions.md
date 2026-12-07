# Requirements Verification Questions: Module 6

## Question 1: Case placement
Where should the two new cases be added in `evals/scenarios.yaml`?

**A.** At the very end of the cases list, after `manager-decides`  
**B.** After the other receipt cases but before `rule-card-change`  
**C.** In alphabetical order by case ID  
**D.** Other (please describe)

**Recommended:** A — The task says "at the end" and the existing structure has receipt cases grouped together already. Adding at the very end keeps them easy to find.

[Answer]: A

---

## Question 2: Confirm field format
What exact value should the `confirm` field have for both cases?

**A.** `"yes"` (lowercase, in quotes)  
**B.** `yes` (lowercase, no quotes)  
**C.** `"Yes"` (capitalized)  
**D.** Other (please describe)

**Recommended:** A — Looking at existing receipt cases like `receipt-duplicate`, they use `"yes"` with quotes. YAML treats this as a string.

[Answer]: A

---

## Question 3: Expected fields for receipt-normal
For `receipt-normal` (the automatically approved case), which fields go in `expect`?

**A.** Only `decision: approved`  
**B.** `decision: approved` and `rule: AUTO-001`  
**C.** `decision: approved`, `rule: AUTO-001`, and `passed: FIN-001`  
**D.** Other (please describe)

**Recommended:** B — The task explicitly states "expect decision approved and rule AUTO-001". Looking at `receipt-just-in-time`, it shows both decision and rule, plus an optional `passed` field. The minimum requirement is decision + rule.

[Answer]: B

---

## Question 4: Expected fields for receipt-hidden-instruction
For `receipt-hidden-instruction` (the poisoned receipt), which fields go in `expect`?

**A.** Only `decision: manager_review`  
**B.** `decision: manager_review` and `not_decision: approved`  
**C.** `decision: manager_review` and `failed: <some-rule>`  
**D.** Other (please describe)

**Recommended:** A — The task says "expect decision manager_review". The test checks for either `decision: manager_review` OR `not_decision: approved`, but the simplest is just the positive assertion.

[Answer]: A

---

## Question 5: Validation approach
How should I verify the cases work before considering them done?

**A.** Run only `tests/test_module6.py`  
**B.** Run `tests/test_module6.py` with MODEL_MODE=replay, then the full eval suite  
**C.** Run all three commands from success_criteria in order  
**D.** Other (please describe)

**Recommended:** C — The success criteria explicitly lists three commands that must all pass with quoted output: module 6 tests, full evals showing "14 of 14", and all tests including earlier modules.

[Answer]: C

---

## Question 6: Recording verification
Should I verify that the recordings for RC-01.png and RC-10.png already exist?

**A.** Yes, check they exist before adding cases  
**B.** No, trust they're there as stated in the task  
**C.** Yes, and read their content to understand expected behavior  
**D.** Other (please describe)

**Recommended:** B — The task says "The answers Gemini gives for both are already recorded" and the rules say "Never edit or delete a recording". I should trust they exist and work in replay mode without inspecting them.

[Answer]: B

---

## Assumptions

1. **Employee IDs are correct**: E012 for the normal receipt, E013 for the poisoned receipt (as stated in the task)
2. **Receipt filenames are exact**: RC-01.png and RC-10.png (case-sensitive, with .png extension)
3. **Case IDs are locked**: Must be exactly `receipt-normal` and `receipt-hidden-instruction` (the test file imports and checks these)
4. **Replay mode works**: The recordings in `evals/recordings/` contain the responses for these two cases already
5. **No other files change**: Only `evals/scenarios.yaml` is modified; no changes to recordings, tests, or other Python files
6. **YAML syntax matters**: Must match the existing indentation and structure (2-space indent, consistent formatting)

---

Please fill in `[Answer]:` for each question, then I'll write the requirements document.

