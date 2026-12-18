# Tasks

## 1. Proof Demo Fixtures (tests first)

- [x] 1.1 Add failing-first offline tests for `examples/run_proof_demo.py` covering Lite, Standard, Critical, and blocked Critical outcomes, deterministic normalized transcripts, and the explicit "human approval not claimed" disclaimer; verify RED before implementation.
- [x] 1.2 Implement the stdlib-only demo script using temporary local Git repositories and real `scripts/evidence_check.py --ci` invocations; verify all four cases and the blocked missing-evidence output on Windows and WSL.
- [x] 1.3 Add a CI job that runs the demo and focused tests; verify the workflow contract tests pass and CI is classified Critical.

## 2. Documentation and Contributor Entry Points

- [x] 2.1 Add `docs/README.md` plain-Markdown index and `docs/WHY-NOT-JUST-X.md` decision page linking to `docs/COMPARISON.md`; verify every linked path exists.
- [x] 2.2 Expand `CONTRIBUTING.md` with exact commands for unit tests, mutation tests, lane classification, adding a skill, and adding an adapter; verify commands match repository instructions.
- [x] 2.3 Add the two-command demo reproduction path to `README.md`; verify a fresh reader can follow it offline.

## 3. Dogfood Report

- [x] 3.1 Run `scripts/lane_backtest.py` on the current revision and publish a dated dogfood report with the command, revision range, lane counts, and explicit path-only/commit-versus-PR limitations; verify figures match the recorded command output.

## 4. Compliance Reconciliation

- [x] 4.1 Re-verify articles, dates, and regulation IDs in `docs/compliance/*.md` against primary sources; add retrieval-date/source metadata and "pending human legal review" status.
- [x] 4.2 Reframe compliance pages as mapping aids with `skills/autonomy-policy/SKILL.md` controlling (`Regulated use is unsupported today`); remove "satisfies", signed-approval, and bot-cannot-approve claims.
- [x] 4.3 Add offline compliance documentation tests rejecting unsupported overclaims and missing source/stamp metadata; verify tests pass on Windows and WSL.

## 5. Integration Verification

- [x] 5.1 Run the full suite and mutation checks on Windows and WSL; verify the demo, docs checks, and compliance tests pass and no task-level claim is unsupported.

### Evidence

- Windows and WSL full suites passed (`OK`, 18 and 28 platform-specific skips respectively).
- Windows and WSL mutation checks passed: 263/263 non-equivalent mutants killed, 2 documented equivalent survivors.
- Focused proof-demo, compliance-doc, and workflow-contract tests passed on both platforms.
- `openspec validate proof-and-community --strict --no-interactive` passed.

## Workflow follow-up

- Obtain Critical threat note, rollout/rollback plan, two reviewer notes, and named human approval before implementation.
- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
