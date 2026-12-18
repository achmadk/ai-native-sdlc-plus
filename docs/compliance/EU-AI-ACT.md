# EU AI Act Mapping Aid

**Mapping aid only.** Regulated use is unsupported today, as stated in [`skills/autonomy-policy/SKILL.md`](../../skills/autonomy-policy/SKILL.md). Human legal review pending. This page does not claim compliance with Regulation (EU) 2024/1689 or any other regulation. Retrieved: 2026-12-18.

This is an illustrative mapping from the European Commission's summary of the EU AI Act to artifacts in this repository. A compliance owner must confirm the risk classification and obligations for any real system.

Primary sources:
- [European Commission: AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)
- [European Commission: AI Omnibus enters into force](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force)
- [AI Act legal text, Regulation (EU) 2024/1689](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689)

## Timelines described by the Commission

- **AI Act entered into force:** 1 August 2024.
- **Prohibited practices and AI literacy:** apply from 2 February 2025.
- **Governance and GPAI model obligations:** apply from 2 August 2025.
- **Transparency obligations:** apply from 2 August 2026 (the Commission also records an extended timeline for high-risk systems).
- **High-risk Annex III use cases:** apply from 2 December 2027 after the AI Omnibus (in force 27 July 2026).
- **High-risk systems embedded in regulated products (Annex I):** apply from 2 August 2028.

## Illustrative mapping

| Commission-described theme | Possible repository artifact | Limit |
|---|---|---|
| AI literacy (Article 4) | `skills/learning-mode/` and `skills/review-by-intent/` | Skills are guidance; they do not train staff or establish organizational competence. |
| Risk management (Article 9) | Critical lane `## Threat note` requirement | Checks structure only; does not identify or mitigate risk. |
| Data governance (Article 10) | `skills/context-pack/assets/brief-template.md` with dated sources | Guidance and local freshness checks; not a data-governance program. |
| Technical documentation (Article 11 and Annex IV) | `skills/spec-first/` templates and `scripts/check_spec.py` | Structural spec checks; not market-placement technical documentation. |
| Logging and traceability (Article 12) | `skills/decision-trace/` and the Critical lane `## Trace` check | Records what authors report; does not verify truthfulness or completeness. |
| Human oversight (Article 14) | `skills/autonomy-policy/` trust tiers and escalation guidance | Describes intended boundaries; hosted approvals and merge enforcement must be configured and verified separately. |
| Accuracy, robustness, and cybersecurity (Article 15) | `skills/verify-and-evals/` red-to-green workflow | Local test evidence; not an accuracy, robustness, or cybersecurity assessment. |
| Transparency and marking (Article 50) | Commit trailers and trace blocks | Author-supplied metadata; not a content-marking system. |

## Compliance owner next steps

Determine the applicable risk class, map obligations to real organizational controls, and obtain human legal review before relying on this page.
