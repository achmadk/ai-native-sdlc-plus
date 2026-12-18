# Threat model (short STRIDE)

Scope: lane classifier, evidence gate, doctor, trace blocks, install.

- Spoofing: fake lane label in PR body. Mitigation: CI recomputes lane from paths, ignores self-declared labels.
- Tampering: edited lane-config to downgrade Critical. Mitigation: config versioned and reviewed; evidence check cites rule version.
- Repudiation: unclear who approved. Mitigation: review notes name approver and base commit.
- Information disclosure: secrets in trace/session excerpts. Mitigation: redaction rules, secret fixtures in tests, never print matched values in scanners.
- Denial of service: default scripts are local and offline with bounded timeouts and no network calls. Explicit hosted inspection helpers (`doctor.py --check-branch-protection`, `doctor_online.py`, and hosted review checks in `evidence_check.py`) call authenticated `gh` reads on request; timeouts and unavailable APIs fail closed or remain unverified. Scripts are not a general untrusted-code sandbox.
- Elevation: admin edits branch protection to bypass gate. Mitigation: documented plainly; gate is not unbypassable by owners.

Out of scope: regulated compliance, specialist secret scanning (use Gitleaks alongside), runtime sandboxing.
