# Results — diff review on labelled diffs

**Reviewer:** `prbot.rules.review` (regex rules over added lines + one PR-level rule), keyless.
**Data:** 4 labelled unified diffs (`prbot.data.CASES`): issues, a clean change with a test, and
negatives. **Scored on** (file, new-file line, code) tuples. Deterministic.

| metric | value |
|--------|-------|
| findings | 9 |
| precision | 1.000 (0 false positives) |
| recall | 1.000 (0 missed) |
| F1 | 1.000 |

## Negatives the reviewer must stay quiet on

- clean feature change + added test → 0 findings;
- `print(...)` inside `tests/test_cli.py` → not flagged;
- `no_tests` fires only when code changed and no test did (cases A and D), not when a test is added
  (case B) or in a test-only change.

The secret fixtures use placeholder values; a working-tree `gitleaks detect` reports **no leaks**, so
the repo's own secret scan stays clean while still exercising the `hardcoded_secret` rule.

## How to read this

Functional-correctness gate (deterministic rules on known diffs), so precision and recall are both 1.0.
That means the rules are correct on the cases they target, not that every real diff is easy — the rules
match text, not semantics (an intentional `print` would be a false positive they can't distinguish).

## Gate

`prbot eval --check` requires F1 == 1.0. Current: PASS.
