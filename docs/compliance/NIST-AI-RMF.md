# NIST AI RMF Mapping Aid

**Mapping aid only.** Regulated use is unsupported today, as stated in [`skills/autonomy-policy/SKILL.md`](../../skills/autonomy-policy/SKILL.md). Human legal review pending. Retrieved: 2026-12-18.

This is a coarse, illustrative mapping from the NIST AI Risk Management Framework (AI RMF 1.0) functions to artifacts in this repository. NIST's page also highlights a draft "SI RMF 2.0" update, so confirm the current framework text and subcategory IDs before relying on any specific mapping.

Primary sources:
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## Core functions

```text
GOVERN -> MAP -> MEASURE -> MANAGE
   ^                          |
   +------ feedback ----------+
```

## Illustrative mapping at function level

| NIST AI RMF function | Possible repository artifact | Limit |
|---|---|---|
| **GOVERN** | `skills/autonomy-policy/` trust tiers and action catalog; `scripts/lane-config.yaml` | Guidance and a path-based lane classifier. Human owners remain accountable; the suite does not establish governance structures. |
| **MAP** | `skills/spec-first/` intent and spec templates; `skills/context-pack/` dated briefs | Helps record intended purpose and context; does not perform impact assessment. |
| **MEASURE** | `skills/verify-and-evals/` red-to-green workflow and eval templates; `scripts/evidence_check.py --ci` | Local test and evidence checks; does not validate model performance, fairness, or trustworthiness. |
| **MANAGE** | `skills/ship-and-observe/` rollout-plan and incident-intent templates; `skills/decision-trace/` trace blocks | Templates and structural checks; does not operate incident response or risk mitigation. |

Subcategory mappings beyond these function-level labels were not independently re-verified for this page. A compliance owner should map to the current published AI RMF text and record any subcategory references they rely on.
