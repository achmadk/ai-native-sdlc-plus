## 1. Test (red first)

- [x] Add `test_gitleaks_config_scopes_receipt_hash_false_positive` to `tests/test_ci_security.py`; confirm it fails on the missing `.gitleaks.toml`.

## 2. Fix

- [x] Add root `.gitleaks.toml` extending default rules with one AND-scoped allowlist for the receipt hash shape (8.24.3-compatible syntax).

## 3. Verify (green)

- [x] Focused test passes.
- [ ] Full test suite passes (requires the receipt republish that follows this commit).
- [x] Real gitleaks 8.24.3 binary scan: receipt finding gone; planted fake secret outside receipt path still alerts.
- [x] `git diff --check` clean; lane re-run; `evidence_check.py --lane Standard` passes.
