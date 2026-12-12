"""The eval is exact on the labelled diffs and the gate enforces it."""

from __future__ import annotations

from prbot.evaluate import EvalReport, run_eval
from prbot.gate import check_gate


def test_eval_is_exact() -> None:
    r = run_eval()
    assert r.tp == 9
    assert r.fp == 0
    assert r.fn == 0
    assert r.f1 == 1.0


def test_gate_passes_and_fails() -> None:
    assert check_gate(run_eval()).passed
    assert not check_gate(EvalReport(tp=8, fp=1, fn=1, missed=(), spurious=())).passed
