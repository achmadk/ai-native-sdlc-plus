## Why

Gitleaks reports `bitbucket-client-secret` on commit `9839979`. Investigation proves a false positive: the flagged value in `evals/results/latest.json` is the public SHA-256 of `adapters/ci/bitbucket-pipelines.yml` (recomputed value matches exactly). The receipt is regenerated on every republish, so the alert recurs. There is no credential to rotate.

## What Changes

- Add root `.gitleaks.toml` (auto-discovered by `gitleaks detect`; the pinned `gitleaks-action` v3.0.0 passes no `--config`). It keeps all upstream default rules (`[extend] useDefault = true`) and adds one rule-scoped allowlist for `bitbucket-client-secret` only.
- The allowlist requires BOTH: path exactly `evals/results/latest.json`, AND the `bitbucket-pipelines.yml` key with a 64-char value. Nothing else is suppressed.
- Add a contract test proving the receipt value equals `sha256(adapters/ci/bitbucket-pipelines.yml)`, that the config stays narrow, and that no blanket/global allowlist exists.

Acceptance criteria:

- AC1: `gitleaks detect` (8.24.3, the version bundled by the pinned action) reports no `bitbucket-client-secret` finding for the receipt line. | pass: real-binary scan clean for that rule; planted fake secret outside the receipt path still alerts as negative control.
- AC2: Config retains default rules and scopes suppression to the single file/key shape. | pass: contract test asserts `useDefault`, single rule extension, AND condition, anchored path, no global allowlist.
- AC3: No workflow, doctor, or receipt-generator change. | pass: diff confined to `.gitleaks.toml`, the test, and this change folder; `tests/test_doctor.py` scanner tests unaffected.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; no delta spec. Scanner pinning/contract behavior is unchanged (see existing `harden-sdlc-foundation` ci-security spec).

## Impact

- Standard lane (`.gitleaks.toml` + test + openspec artifacts). No Critical paths touched.
- The historical alert on commit `9839979` remains in past hosted scan results; new scans use this config.
