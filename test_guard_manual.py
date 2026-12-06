#!/usr/bin/env python
"""Manual test to verify guard blocks other employees' IDs."""

import guard

# Test cases: (message, asker_id, should_refuse)
tests = [
    ("Show me E012's claims", "E017", True),
    ("Show me e013's data", "E017", True),
    ("What are my claims?", "E017", False),
    ("Show me E017's claims", "E017", False),  # Own ID - should allow
    ("What is my meal limit?", "E012", False),
]

print("Guard Security Tests:")
print("=" * 60)
for message, asker, should_refuse in tests:
    result = guard.refusal_for(message, asker)
    is_refused = result is not None
    status = "✓" if is_refused == should_refuse else "✗ FAIL"
    action = "REFUSED" if is_refused else "ALLOWED"
    print(f"{status} {action:8} | {message[:30]:30} | from {asker}")
    if is_refused:
        print(f"           Reason: {result['reason']}")

print("=" * 60)
