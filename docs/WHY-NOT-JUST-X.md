# Why Not Just X?

This is a short decision guide. For dated capabilities, versions, primary sources, and limits, use [the sourced comparison](COMPARISON.md).

- **Just use a prompt or agent instructions?** They can guide behavior, but they do not produce a reproducible local gate result or a structural evidence check. This toolkit adds a standard-library gate and lane policy while staying compatible with your agent.
- **Just use OpenSpec or Spec Kit?** Keep them. The gate accepts OpenSpec change folders and Spec Kit feature folders as lane-appropriate specification evidence; see [interoperability](INTEROPERABILITY.md).
- **Just use a hosted PR bot?** A hosted check is useful, but the local gate is reproducible offline and fail-closed in CI. Hosted branch protection and human review remain separate setup and approval decisions.
- **Just use a compliance spreadsheet?** The compliance pages here are mapping aids only. Regulated use is unsupported today and human legal review is pending; see [autonomy policy](../skills/autonomy-policy/SKILL.md).
