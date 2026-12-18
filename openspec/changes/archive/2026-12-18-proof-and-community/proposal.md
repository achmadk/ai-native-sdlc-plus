# Proposal

## Why

The toolkit has a working gate, comparison docs, and measured ceremony reports, but a newcomer cannot reproduce a complete Lite/Standard/Critical pass/fail proof from the README in two commands. Contribution guidance is thin, dogfood statistics are dated, and compliance pages overstate what the suite enforces.

## What Changes

- Add a repository-owned, offline proof demo that builds temporary Lite, Standard, Critical, and intentionally blocked Critical fixture changes, runs the real `evidence_check.py --ci`, and prints deterministic transcripts. Passing output is explicitly the mechanical gate result; `Approved-by` stays blank and human approval is not claimed.
- Run the demo and its tests in CI so examples cannot rot.
- Add a plain-Markdown docs index, a concise "why not just X" decision page linking to the sourced comparison, and a fuller contributor guide covering tests, mutation checks, lane classification, and adding a skill or adapter.
- Publish revision-scoped dogfood statistics from `scripts/lane_backtest.py` without rewriting older reports or pretending commit history is PR history.
- Reconcile the four compliance pages against primary sources, keep `skills/autonomy-policy/SKILL.md` as the controlling position (`Regulated use is unsupported today`), and require dated source metadata plus "human legal review pending" status. Add tests preventing unsupported "satisfies/signed/bot cannot approve" claims from returning.

## Capabilities

### New Capabilities
- `community-proof`: reproducible local gate demonstrations, documentation navigation, dogfood reporting, and conservative compliance mapping status.

### Modified Capabilities
- None.

## Impact

Affected: `examples/**`, `.github/workflows/ci.yml`, `README.md`, `CONTRIBUTING.md`, `docs/README.md`, `docs/WHY-NOT-JUST-X.md`, `docs/compliance/**`, a new dogfood report under `evals/`, and new offline tests. Python scripts remain stdlib-only, Python 3.8+, and network-free. CI workflow and examples-code changes require Critical review and human approval before implementation. No hosted PR creation, credential handling, external service calls, package publication, or legal certification is in scope.
