"""Score findings against gold across the labelled diffs: precision, recall, F1."""

from __future__ import annotations

from dataclasses import dataclass

from prbot.data import CASES
from prbot.diffparse import parse_diff
from prbot.model import Finding
from prbot.rules import review


@dataclass(frozen=True)
class EvalReport:
    tp: int
    fp: int
    fn: int
    missed: tuple[Finding, ...]
    spurious: tuple[Finding, ...]

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 1.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 1.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) else 0.0


def run_eval() -> EvalReport:
    tp = fp = fn = 0
    missed: list[Finding] = []
    spurious: list[Finding] = []
    for case in CASES:
        gold = {g.key(): g for g in case.gold}
        pred = {p.key(): p for p in review(parse_diff(case.diff))}
        for key, g in gold.items():
            if key in pred:
                tp += 1
            else:
                fn += 1
                missed.append(g)
        for key, p in pred.items():
            if key not in gold:
                fp += 1
                spurious.append(p)
    return EvalReport(tp, fp, fn, tuple(missed), tuple(spurious))
