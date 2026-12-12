"""Command line: review a diff from a file or the labelled cases, or run the eval."""

from __future__ import annotations

import sys
from pathlib import Path

import typer

from prbot.data import CASES
from prbot.diffparse import parse_diff
from prbot.evaluate import run_eval
from prbot.gate import check_gate
from prbot.rules import review

app = typer.Typer(add_completion=False, help="A keyless rule-based reviewer for unified diffs.")


@app.callback()
def main() -> None:
    """Scan a unified diff for common issues."""


@app.command()
def scan(path: str = "", case: str = "A") -> None:
    """Review a diff file (--path) or one of the built-in cases (--case A/B/C/D)."""
    text = Path(path).read_text(encoding="utf-8") if path else next(c.diff for c in CASES if c.name == case)
    findings = review(parse_diff(text))
    if not findings:
        typer.echo("no findings")
    for f in findings:
        where = f"{f.path}:{f.lineno}" if f.path else "(PR)"
        typer.echo(f"[{f.severity:<6}] {f.code:<16} {where}  {f.message}")


@app.command()
def eval(check: bool = False) -> None:
    """Score findings against gold across the labelled diffs."""
    report = run_eval()
    gate = check_gate(report)
    typer.echo(gate.reason)
    if report.missed:
        typer.echo("missed: " + "; ".join(f"{m.path}:{m.lineno}/{m.code}" for m in report.missed))
    if report.spurious:
        typer.echo("spurious: " + "; ".join(f"{s.path}:{s.lineno}/{s.code}" for s in report.spurious))
    if check:
        typer.echo(f"GATE: {'PASS' if gate.passed else 'FAIL'}")
        if not gate.passed:
            sys.exit(1)


if __name__ == "__main__":
    app()
