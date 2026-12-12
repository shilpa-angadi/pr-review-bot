"""Parse a unified diff into added lines per file, tracking new-file line numbers."""

from __future__ import annotations

import re

from prbot.model import AddedLine, Diff, FileDiff

_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def parse_diff(text: str) -> Diff:
    diff = Diff()
    path: str | None = None
    added: list[AddedLine] = []
    new_lineno = 0

    def flush() -> None:
        nonlocal added
        if path is not None:
            diff.files.append(FileDiff(path=path, added=tuple(added)))
        added = []

    for line in text.splitlines():
        if line.startswith("+++ "):
            flush()
            target = line[4:].strip()
            path = None if target == "/dev/null" else target.removeprefix("b/")
        elif line.startswith("--- ") or line.startswith("diff ") or line.startswith("index "):
            continue
        elif (m := _HUNK.match(line)) is not None:
            new_lineno = int(m.group(1))
        elif line.startswith("+"):
            added.append(AddedLine(lineno=new_lineno, text=line[1:]))
            new_lineno += 1
        elif line.startswith("-"):
            continue  # deletion: new-file line number does not advance
        else:
            new_lineno += 1  # context line
    flush()
    return diff
