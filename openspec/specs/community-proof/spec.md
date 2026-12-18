# community-proof Specification

## Purpose
Defines verifiable community-facing proof, documentation navigation, dogfood reporting, and conservative compliance mapping behavior for the toolkit.

## Requirements

### Requirement: Reproducible local gate proof demo
The repository SHALL provide an offline demo script that builds temporary fixture changes for Lite, Standard, Critical, and an intentionally incomplete Critical case, runs the real evidence gate, and prints deterministic normalized transcripts of the outcomes.

#### Scenario: Mechanical gate demonstration
- **WHEN** a contributor runs the documented two-command demo from a prepared toolkit checkout
- **THEN** the four fixture cases produce a Lite pass, a Standard pass, a Critical pass, and one blocked Critical case with the expected missing evidence, using only local Git and Python.

#### Scenario: No fabricated human approval
- **WHEN** a transcript reports a Standard or Critical mechanical pass
- **THEN** it leaves `Approved-by` blank and states that human approval is not claimed.

#### Scenario: Demo regression in CI
- **WHEN** CI runs on a pull request or push
- **THEN** the demo and its assertions run and fail if a fixture outcome or missing-evidence report changes unexpectedly.

### Requirement: Documentation and contribution entry points
The repository SHALL provide a plain-Markdown docs index, a concise "why not just X" decision page, and a contributor guide covering test, mutation, lane, skill, and adapter workflows without a documentation build step.

#### Scenario: New contributor navigation
- **WHEN** a contributor opens the repository README or docs index
- **THEN** they can find how to reproduce the demo, run tests and mutation checks, classify a change, and add a skill or adapter.

### Requirement: Revision-scoped dogfood reporting
The repository SHALL record dogfood statistics produced from `scripts/lane_backtest.py` with the command, revision range, policy rules, and explicit path-only and commit-versus-PR limitations. Older measured reports SHALL be preserved rather than rewritten.

#### Scenario: Current history replay
- **WHEN** a maintainer replays lane classification over the repository's own history
- **THEN** the report shows the observed lane counts, skipped or unclassified counts, and states that commit history is not hosted PR data.

### Requirement: Compliance mappings remain conservative
The repository SHALL treat `skills/autonomy-policy/SKILL.md` as controlling: regulated use is unsupported today. Compliance pages SHALL be mapping aids with primary-source citations, retrieval dates, "pending human legal review" status, and no claim that the suite satisfies a regulation or enforces hosted approvals.

#### Scenario: Unsupported compliance phrasing
- **WHEN** compliance documentation is checked
- **THEN** forbidden claims such as "satisfies" a regulation, signed approvals, or bot-cannot-approve assertions are rejected by offline tests.
