"""Diff model and finding types."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AddedLine:
    lineno: int  # line number in the new file
    text: str  # the added line, without the leading '+'


@dataclass(frozen=True)
class FileDiff:
    path: str
    added: tuple[AddedLine, ...]

    @property
    def is_test(self) -> bool:
        p = self.path.lower()
        return "test" in p or p.endswith(("_test.py", ".test.js", ".test.ts"))

    @property
    def is_code(self) -> bool:
        return self.path.endswith((".py", ".js", ".ts", ".tsx", ".go", ".rb", ".java"))


@dataclass(frozen=True)
class Finding:
    path: str
    lineno: int  # 0 for a PR-level finding
    code: str
    severity: str  # high | medium | low
    message: str

    def key(self) -> tuple[str, int, str]:
        return (self.path, self.lineno, self.code)


@dataclass
class Diff:
    files: list[FileDiff] = field(default_factory=list)
