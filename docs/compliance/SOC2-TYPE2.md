# SOC 2 Mapping Aid

**Mapping aid only.** Regulated use is unsupported today, as stated in [`skills/autonomy-policy/SKILL.md`](../../skills/autonomy-policy/SKILL.md). Human legal review pending. This suite does not issue a SOC 2 report, provide an audit opinion, or establish that an organization meets AICPA Trust Services Criteria. Retrieved: 2026-12-18.

SOC 2 examinations are performed by CPA firms under AICPA professional standards. This page lists repository artifacts that could support a compliance owner's evidence-gathering discussion; it does not assert any control is designed or operating effectively.

Primary sources:
- [AICPA and CIMA: System and Organization Controls (SOC) Suite of Services](https://www.aicpa-cima.com/resources/landing/system-and-organization-controls-soc-suite-of-services)

## Illustrative mapping

| Trust Services area | Possible repository artifact | Limit |
|---|---|---|
| Logical access and least privilege | `skills/autonomy-policy/` trust tiers and action catalog; CI workflow permissions | Trust tiers describe intended boundaries. Hosted access controls and branch protection must be configured and reviewed separately. |
| Credential and secret protection | Local secret scan patterns in `skills/context-pack/scripts/check_brief.py`, `skills/spec-first/scripts/check_spec.py`, and `scripts/redgreen.py` | Regex scanners can miss secrets and do not replace secret management or key rotation. |
| Change authorization | `skills/spec-first/` approval guidance and PR body evidence | The suite does not sign approvals or prove reviewer identity by itself. Hosted branch protection and platform review records remain the approval system of record. |
| Pre-change testing | `skills/verify-and-evals/` red-to-green proof; lane `test_changes` evidence | Proves a local test-failure-then-pass record; does not prove test quality or complete coverage. |
| Peer review | `skills/review-by-intent/` reviewer checklist and review notes | Reviewer guidance only. Whether a bot can approve or which reviewers are required depends on hosted platform settings, not on this repository. |
| Rollout and rollback | Critical lane `## Rollout plan` evidence | Structural presence check only; does not execute or verify a rollback. |
| Traceability | `skills/decision-trace/` trace blocks and commit trailers | Author-supplied records; not tamper-evident proof of reasoning. |

## Compliance owner next steps

Engage qualified auditors, map criteria against the current AICPA Trust Services Criteria, and obtain human legal and compliance review before making any control or audit claims.
