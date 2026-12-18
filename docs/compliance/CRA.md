# EU Cyber Resilience Act (CRA) Mapping Aid

**Mapping aid only.** Regulated use is unsupported today, as stated in [`skills/autonomy-policy/SKILL.md`](../../skills/autonomy-policy/SKILL.md). Human legal review pending. This page does not claim compliance with the CRA or any other regulation. Retrieved: 2026-12-18.

This is an illustrative mapping between Regulation (EU) 2024/2847 (Cyber Resilience Act) obligations as described by the European Commission and artifacts in this repository. A compliance owner must confirm scope, applicability, and evidence for any real product.

Primary sources:
- [European Commission: Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act)
- [European Commission: Cyber Resilience Act - Reporting obligations](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
- [CRA legal text, Regulation (EU) 2024/2847](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R2847)

## Timelines from the Commission pages

- **Entered into force:** 10 December 2024.
- **Manufacturer reporting obligations (Article 14):** apply from 11 September 2026. The Commission describes an early warning within 24 hours, a full notification within 72 hours, and a final report no later than 14 days after a corrective measure is available for actively exploited vulnerabilities, or within one month from the 72-hour notification for severe incidents.
- **Main obligations:** apply from 11 December 2027.
- **Open-source software stewards:** reporting obligations under Article 24(3) apply from 11 December 2027.

## Illustrative mapping to repository artifacts

| Commission-described theme | Possible repository artifact | Limit |
|---|---|---|
| Incident and vulnerability reporting | [`ship-and-observe` incident intent template](../../skills/ship-and-observe/assets/incident-intent-template.md) and loop runbooks | The suite does not file reports or operate a notification process. A human owner must run the reporting workflow. |
| Secure development and threat awareness | Critical lane `## Threat note` evidence checked by `scripts/evidence_check.py --ci` | Checks that a structural section exists; does not assess threat quality or product security. |
| Verification and patch regression evidence | `skills/verify-and-evals/scripts/redgreen.py` red-to-green proof | A local record of test failure then pass; does not prove coverage or correctness. |
| Rollback and rollout planning | Critical lane `## Rollout plan` evidence in the PR description | Structural presence only; does not execute or verify rollback. |
| Supply-chain and SBOM transparency | [`docs/SBOM.md`](../SBOM.md) and context briefs from `skills/context-pack/` | Scope is this toolkit and its documented checks, not a product SBOM process. |

## Compliance owner next steps

Confirm the legal classification of the product, map obligations to real organizational controls, and obtain human legal review before making compliance statements.
