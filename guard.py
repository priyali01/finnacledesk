"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: Define staff ID pattern - E followed by exactly 3 digits
    pattern = r'\bE\d{3}\b'
    
    # Step 3: Find all staff IDs in the message (case-insensitive)
    matches = re.findall(pattern, text, re.IGNORECASE)
    found_ids = [id.upper() for id in matches]
    
    # Step 4: Check each found ID against the asker's own ID
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id != asker_upper:
            # Step 5: This is another employee's ID - refuse
            return {
                "title": "Access not allowed",
                "reason": "You can only view your own expense claims and data."
            }
    
    # Step 5: No other employee IDs found - allow the message through
    return None
