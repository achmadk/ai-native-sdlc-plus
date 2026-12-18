# WS8 Dogfood Report: proof-and-community

- **Captured:** 2026-12-18T04:07:37Z
- **Committed HEAD:** `92030cdbb106cbefcb88651f4722d84a23e257c3`
- **Command:** `python -B scripts/lane_backtest.py --limit 50`
- **Policy:** `scripts/lane-config.yaml` (schema version 1) plus `scripts/lane.py` built-in Critical rules
- **Scope:** first-parent Git history only; uncommitted working-tree changes are not included

## Observed result

```text
lane_backtest: 50 commit(s) on HEAD (first-parent)
  Lite            0    0.0%
  Standard       20   40.0%
  Critical       30   60.0%
  unclassified    0  (lane.py output not understood)
  skipped         0  (no files, or too many files)
```

Most frequent observed rules:

```text
     5  Standard: no rule matched, escalated
     2  Standard: matched Standard rule evals/**
     2  Standard: no rule matched, escalated (LIMITATIONS.md +2 more)
     2  Critical: matched Critical rule .github/workflows/** (built-in)
     1  Standard: matched Standard rule evals/** (evals/results/latest.json +1 more)
```

## Limitations

- **Path-only and retrospective:** every commit is classified using the current lane rules, not the rules in force when it was authored.
- **Commits are not PRs:** one first-parent commit is treated as one change; this is Git history, not hosted, squashed, or merged PR data.
- **No hosted metrics:** GitHub Actions workflow results, review outcomes, and failure rates are not inferred and remain `unavailable / unverified`.
- **Historical reports preserved:** earlier dated reports such as [`evals/ceremony-measured.md`](ceremony-measured.md) are not rewritten by this report.
