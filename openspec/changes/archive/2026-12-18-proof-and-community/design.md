# Design

## Context

See `proposal.md` for motivation. The repository already has a real evidence gate (`scripts/evidence_check.py`), lane classifier (`scripts/lane.py`), comparison docs, `lane_backtest.py`, and measured reports. What is missing is a runnable proof fixture, discoverable contributor guidance, current dogfood output, and conservative compliance framing.

A passing fixture must be the mechanical gate result only. The repository cannot supply human approvals, so Standard and Critical demos must leave `Approved-by` blank and state that human approval is not claimed.

## Goals / Non-Goals

**Goals:**
- Reproduce Lite, Standard, Critical, and blocked Critical outcomes with real local gate invocations.
- Keep demo output deterministic and network-free.
- Make docs and contribution workflows discoverable in plain Markdown.
- Record current dogfood history and preserve older reports.
- Keep compliance pages aligned with `autonomy-policy` and primary-source dates.

**Non-Goals:**
- Hosted PR creation, GitHub API calls, branch-protection changes, credentials, or package publication.
- Legal or certification claims, or filling in reviewer identities.
- Weakening gate rules, changing lane policy, or rewriting historical evidence.

## Decisions

- **Offline fixture demo:** Use a stdlib-only script under `examples/` that creates temporary Git repositories, commits fixture changes, invokes `scripts/evidence_check.py --ci`, and normalizes machine-specific paths. This proves real gate behavior without hosted services.
- **Explicit pass semantics:** Show mechanical PASS/FAIL and the exact blocked evidence list. Add a visible disclaimer that Standard/Critical passes do not mean a human approved or reviewed the change.
- **CI regression:** Add a CI job running the demo and focused tests. Because CI files are Critical, implementation requires the normal Critical review and approval gate.
- **Docs structure:** Add a plain Markdown index and a short decision page that links to `docs/COMPARISON.md` rather than duplicating dated comparison rows.
- **Dogfood method:** Reuse `scripts/lane_backtest.py` and publish a new dated report with the exact revision/range. Keep path-only and commit-versus-PR limitations explicit; do not infer hosted PR failures.
- **Compliance framing:** `skills/autonomy-policy/SKILL.md` remains controlling. Each compliance page gets source links, retrieval dates, and "pending human legal review." Offline tests enforce conservative phrases and metadata.

## Risks / Trade-offs

- Temporary Git fixture noise or path normalization drift could make transcripts unstable → normalize paths and test repeatability.
- A reader could misread a mechanical Critical pass as review approval → place the disclaimer in the transcript and README.
- Dogfood statistics can go stale → date and revision-scope the report and avoid current-claim markers unless a receipt validates them.
- Compliance research can rot or overclaim → record retrieval dates and keep human legal review explicitly pending.
- CI example execution adds runtime → keep fixtures small and offline.

## Rollback

Remove the example script, CI job, docs/index/contribution edits, new dogfood report, and compliance metadata tests. Restore prior compliance wording only with human review; do not silently undo safety caveats.
