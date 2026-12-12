"""Diff parsing, each rule, and the test-file / clean-diff negatives."""

from __future__ import annotations

from prbot.data import CASES
from prbot.diffparse import parse_diff
from prbot.rules import _AKIA, review


def _case(name: str) -> str:
    return next(c.diff for c in CASES if c.name == name)


def _codes(name: str) -> set[tuple[str, int, str]]:
    return {f.key() for f in review(parse_diff(_case(name)))}


def test_diff_line_numbers_are_tracked() -> None:
    fd = next(f for f in parse_diff(_case("A")).files if f.path.endswith("service.py"))
    added = {al.lineno: al.text.strip() for al in fd.added}
    assert added[11].startswith("print(")
    assert added[12].startswith("api_key")
    assert added[15] == "except:"


def test_rules_fire_on_case_a() -> None:
    codes = _codes("A")
    assert ("src/app/service.py", 11, "debug_print") in codes
    assert ("src/app/service.py", 12, "hardcoded_secret") in codes
    assert ("src/app/service.py", 15, "bare_except") in codes
    assert ("", 0, "no_tests") in codes


def test_clean_diff_with_tests_has_no_findings() -> None:
    assert _codes("B") == set()


def test_print_in_test_file_is_not_flagged() -> None:
    codes = _codes("C")
    # the only findings are in cli.py; nothing from tests/test_cli.py
    assert all(path != "tests/test_cli.py" for (path, _, _) in codes)
    assert ("src/cli.py", 8, "debugger") in codes


def test_akia_pattern_matches_runtime_built_key() -> None:
    fake = "AKIA" + "A" * 16  # built at runtime so no literal key is stored in the repo
    assert _AKIA.search(f'const k = "{fake}";')
    assert not _AKIA.search("const k = normal_value;")
