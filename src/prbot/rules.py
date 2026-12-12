"""The review rules. Line rules scan added lines; one PR-level rule looks across files.

No model, no network — regexes over the added ('+') lines of a unified diff.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from prbot.model import Diff, FileDiff, Finding

_DEBUG_PRINT = re.compile(r"(?:^|\s)(?:print\s*\(|console\.log\s*\()")
_DEBUGGER = re.compile(r"\b(?:breakpoint\s*\(\)|pdb\.set_trace\s*\(\)|debugger;)")
_TODO = re.compile(r"\b(?:TODO|FIXME|XXX)\b")
_BARE_EXCEPT = re.compile(r"^\s*except\s*:")
_SECRET = re.compile(
    r"""(?ix)
    \b(password|passwd|secret|api[_-]?key|token|aws_secret_access_key)\b
    \s*[:=]\s*
    ['"][^'"]{3,}['"]
    """
)
_AKIA = re.compile(r"\bAKIA[0-9A-Z]{16}\b")


def _line_findings(fd: FileDiff) -> Iterator[Finding]:
    for al in fd.added:
        t = al.text
        if not fd.is_test and _DEBUG_PRINT.search(t):
            yield Finding(fd.path, al.lineno, "debug_print", "medium", "left-in debug print statement")
        if _DEBUGGER.search(t):
            yield Finding(fd.path, al.lineno, "debugger", "high", "left-in debugger / breakpoint")
        if _TODO.search(t):
            yield Finding(fd.path, al.lineno, "leftover_todo", "low", "TODO/FIXME left in the change")
        if _BARE_EXCEPT.search(t):
            yield Finding(fd.path, al.lineno, "bare_except", "medium", "bare 'except:' swallows all errors")
        if _SECRET.search(t) or _AKIA.search(t):
            yield Finding(fd.path, al.lineno, "hardcoded_secret", "high", "possible hardcoded secret")


def _pr_findings(diff: Diff) -> Iterator[Finding]:
    touches_code = any(f.is_code and not f.is_test and f.added for f in diff.files)
    adds_tests = any(f.is_test and f.added for f in diff.files)
    if touches_code and not adds_tests:
        yield Finding("", 0, "no_tests", "low", "code changed but no test file was added or updated")


def review(diff: Diff) -> list[Finding]:
    findings: list[Finding] = []
    for fd in diff.files:
        if fd.is_code:
            findings.extend(_line_findings(fd))
    findings.extend(_pr_findings(diff))
    return sorted(findings, key=lambda f: (f.path, f.lineno, f.code))
