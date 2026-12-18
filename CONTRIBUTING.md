# CONTRIBUTING

## Local checks

Run the test suite with Python 3.8+ and Git available. Do not add external runtime dependencies or network calls.

```bash
python -B -m unittest discover -s tests -v
python -B tests/mutate.py
```

Classify the paths you plan to touch before coding:

```bash
python -B scripts/lane.py --paths <files...>
```

Use the proof demo to see the gate outcomes locally:

```bash
python -B -m unittest tests.test_proof_demo -v
python -B examples/run_proof_demo.py
```

The demo uses temporary Git repositories, runs `scripts/evidence_check.py --ci`, leaves `Approved-by` blank, and never claims human approval.

## Adding a skill

1. Add `skills/<name>/SKILL.md` with a concise description and trigger guidance; keep it under 250 lines and move details into `references/` or `assets/`.
2. Add any stdlib-only scripts under `skills/<name>/scripts/` and tests under `tests/`.
3. Add task and trigger evals with preregistered pass criteria and published negatives.
4. Run the test suite, mutation check, and the relevant docs/claim checks.

## Adding an adapter

1. Add the adapter under `adapters/` and keep it read-only where possible.
2. Add a focused test under `tests/` that exercises the adapter contract offline.
3. Classify the changed paths and include the required lane evidence.

## Skill-quality checklist (all must hold)

- SKILL.md under 250 lines; detail in references/, templates in assets/.
- States what it does and when to use it with concrete trigger phrases.
- Produces a usable artifact today (spec, brief, review note, trace, policy, score).
- Adds no ceremony without evidence: lane-appropriate by default.
- Claims tagged [report-stated] / [measured here] / [extrapolated].
- Task evals + trigger evals run with negatives published; pass criteria pre-registered.
- Stdlib-only scripts, no network, no vendored binaries; tests for every script.
