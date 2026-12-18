# SBOM (suite v0.3.0)

No third-party runtime dependencies. Scripts are stdlib-only Python; hooks and CI variants are POSIX shell / PowerShell / GitHub Actions pinned workflow files. GitHub Actions references are pinned to immutable commit SHAs in the workflow files; reviewed scanner actions are recorded in [`scripts/scanner-profiles.json`](../scripts/scanner-profiles.json).

| Component | Version | Source |
|---|---|---|
| `scripts/sdlc.py` | 0.3.0 | this repo, stdlib only |
| `scripts/lane.py` and `scripts/lane-config.yaml` | 0.3.0 | this repo, stdlib only |
| `scripts/evidence_check.py` | 0.3.0 | this repo, stdlib only |
| `scripts/doctor.py` and `scripts/scanner-profiles.json` | 0.3.0 | this repo, stdlib only |
| `scripts/verify_all.py`, `scripts/build_wheel.py`, `scripts/release_preflight.py` | 0.3.0 | this repo, stdlib only |
| `scripts/agent_profiles.py`, `scripts/agent_reach.py` | 0.3.0 | this repo, stdlib only |
| `hooks/pre-push`, `hooks/pre-push.sh`, `hooks/pre-push.ps1` | 0.3.0 | this repo, POSIX shell / PowerShell |
| `.github/workflows/sdlc-gate.yml`, `.github/workflows/ci.yml`, `.github/workflows/gitleaks.yml`, `.github/workflows/extras-tests.yml` | 0.3.0 | this repo; actions pinned to full SHAs |

Python floor: 3.8+. Default script behavior is offline and uses no network; explicit hosted inspection helpers (`doctor.py --check-branch-protection`, `doctor_online.py`, and `evidence_check.py` when invoked with hosted review checks) use authenticated `gh` reads only when requested. See [`THREAT-MODEL.md`](THREAT-MODEL.md) and [`LIMITATIONS.md`](../LIMITATIONS.md).
