# Changelog

2026-12-12 | initial build | keyless rule-based PR diff reviewer: unified-diff parser (tracks new-file line numbers) + rules for hardcoded_secret, debugger, debug_print (skips test files), bare_except, leftover_todo, and PR-level no_tests. 4 labelled diffs: precision/recall/F1 1.000 over 9 findings, incl. negatives (clean+test diff, print-in-test). Secret fixtures are placeholders (gitleaks: no leaks). CI: lint / test (3.12+3.13) / eval / attribution / secrets.
