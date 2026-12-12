# pr-review-bot

A **keyless** pull-request reviewer. It parses a unified diff and flags common issues on the **added**
lines — no model, no API, deterministic — and is measured on **labelled diffs** so its accuracy is a
number, not a claim.

## What it flags

| code | severity | fires on |
|------|----------|----------|
| `hardcoded_secret` | high | a credential-named variable assigned a string literal, or an AWS key pattern |
| `debugger` | high | left-in `breakpoint()`, `pdb.set_trace()`, `debugger;` |
| `debug_print` | medium | `print(` / `console.log(` added to non-test code |
| `bare_except` | medium | a bare `except:` that swallows everything |
| `leftover_todo` | low | a `TODO` / `FIXME` / `XXX` added in the change |
| `no_tests` | low | code changed but no test file was added or updated (PR-level) |

Each line-level finding carries the file and the **new-file line number** (the diff parser tracks hunk
offsets), so a finding points at a real location in the PR.

## Results

Labelled diffs covering issues, a clean change, and negatives, measured with `uv run prbot eval`:

| metric | value |
|--------|-------|
| findings | 9 |
| **precision** | **1.000** (0 false positives) |
| **recall** | **1.000** (0 missed) |
| F1 | 1.000 |

Precision matters as much as recall here, so the set includes cases the bot must **stay quiet** on:

- a **clean feature change that also adds a test** → no findings at all;
- a **`print` inside a test file** → not flagged (prints in tests are fine);
- the `no_tests` rule fires only when code changed *and* no test did.

The secret fixtures use obvious placeholder values on purpose: the rule flags the *anti-pattern*, and
placeholders keep the repo's own secret scan clean (verified — gitleaks finds nothing).

## Run it

```bash
uv sync
uv run prbot scan --case A        # review a built-in labelled diff
uv run prbot scan --path my.diff  # review your own `git diff > my.diff`
uv run prbot eval --check         # the CI gate (precision & recall must be 1.0)
```

## Scope and honesty

- **Rules, not semantics.** It matches textual anti-patterns on added lines; it does not understand the
  code. A `print` used intentionally for CLI output would be flagged (a false positive the rules can't
  tell apart) — the eval set uses the cases the rules *are* meant to handle.
- **1.0 means correct on this set**, not that every real diff is easy. Real diffs have renames, moved
  code, and context the simple parser does not model.
- **Deterministic and offline** — plugging into a real PR (GitHub API) is the obvious extension and is
  out of scope here.
