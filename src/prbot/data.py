"""Labelled diffs: unified-diff text paired with the findings a reviewer should raise.

The "secret" lines use obvious placeholder values on purpose — the rule flags the
*anti-pattern* (a credential-named variable assigned a string literal), not the value,
and placeholders keep the repo's own secret scan clean.
"""

from __future__ import annotations

from dataclasses import dataclass

from prbot.model import Finding


@dataclass(frozen=True)
class Case:
    name: str
    diff: str
    gold: tuple[Finding, ...]


def _f(path: str, lineno: int, code: str) -> Finding:
    return Finding(path, lineno, code, "", "")


# A: multiple issues in one code file, and no test added.
_A = """diff --git a/src/app/service.py b/src/app/service.py
--- a/src/app/service.py
+++ b/src/app/service.py
@@ -10,2 +10,6 @@ def handle(req):
     result = compute(req)
+    print("debug", result)
+    api_key = "changeme-dev-123"
+    try:
+        save(result)
+    except:
+        pass
     return result
"""

# B: a clean feature change that also adds a test -> nothing to flag.
_B = """diff --git a/src/app/calc.py b/src/app/calc.py
--- a/src/app/calc.py
+++ b/src/app/calc.py
@@ -1,2 +1,4 @@
 def add(a, b):
     return a + b
+def mul(a, b):
+    return a * b
diff --git a/tests/test_calc.py b/tests/test_calc.py
--- /dev/null
+++ b/tests/test_calc.py
@@ -0,0 +1,3 @@
+from app.calc import mul
+def test_mul():
+    assert mul(2, 3) == 6
"""

# C: TODO + debugger in code; a print inside a TEST file must NOT be flagged.
_C = """diff --git a/src/cli.py b/src/cli.py
--- a/src/cli.py
+++ b/src/cli.py
@@ -5,2 +5,4 @@ def main():
 def main():
     run()
+    # TODO: handle the error case
+    breakpoint()
diff --git a/tests/test_cli.py b/tests/test_cli.py
--- a/tests/test_cli.py
+++ b/tests/test_cli.py
@@ -1,1 +1,2 @@
 import cli
+    print("in a test, this is fine")
"""

# D: JS debug log + placeholder secret, no test added.
_D = """diff --git a/web/app.js b/web/app.js
--- a/web/app.js
+++ b/web/app.js
@@ -1,1 +1,3 @@
 const x = 1;
+console.log("debugging", x);
+const token = "placeholder-value";
"""

CASES: tuple[Case, ...] = (
    Case(
        "A",
        _A,
        (
            _f("src/app/service.py", 11, "debug_print"),
            _f("src/app/service.py", 12, "hardcoded_secret"),
            _f("src/app/service.py", 15, "bare_except"),
            _f("", 0, "no_tests"),
        ),
    ),
    Case("B", _B, ()),
    Case(
        "C",
        _C,
        (
            _f("src/cli.py", 7, "leftover_todo"),
            _f("src/cli.py", 8, "debugger"),
        ),
    ),
    Case(
        "D",
        _D,
        (
            _f("web/app.js", 2, "debug_print"),
            _f("web/app.js", 3, "hardcoded_secret"),
            _f("", 0, "no_tests"),
        ),
    ),
)
