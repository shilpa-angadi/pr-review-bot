"""The gate: on the labelled diffs the reviewer must be exactly right.

This is a functional-correctness gate (the rules are deterministic over known
diffs), so the floor is full precision and recall."""

from __future__ import annotations

from dataclasses import dataclass

from prbot.evaluate import EvalReport

MIN_F1 = 1.0


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reason: str


def check_gate(report: EvalReport, *, min_f1: float = MIN_F1) -> GateResult:
    passed = report.f1 >= min_f1
    reason = (
        f"f1 {report.f1:.3f} (P {report.precision:.3f}, R {report.recall:.3f}); "
        f"tp={report.tp} fp={report.fp} fn={report.fn}"
    )
    return GateResult(passed=passed, reason=reason)
