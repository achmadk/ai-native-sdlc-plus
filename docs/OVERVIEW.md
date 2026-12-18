# The suite at a glance

Ten skills, one gate. The skills tell people and agents what to do; the gate checks that the evidence exists.

The current product candidate is `0.3.0` (unreleased, as recorded in `scripts/version.py` and `CHANGELOG.md`). The repository also includes verification and release helpers that support the gate without changing its lane rules.

## The skills, by stage

| Stage | Skill | Main audience | What you get |
|---|---|---|---|
| All | `ai-sdlc` | everyone | Routes a change to its lane (Lite, Standard, Critical), says what evidence the lane owes, and installs and verifies the gate |
| Planning | `spec-first` | ICs | Intent, criteria and test expectations before code; `check_spec.py` |
| Planning | `context-pack` | ICs | A dated, sourced brief of what the agent cannot see; `check_brief.py` |
| Build | `learning-mode` | newer engineers | Guided pairing so AI-generated code is understood, not just shipped |
| Build | `autonomy-policy` | leaders | Trust tiers per lane, an action catalog, escalation, demotion |
| Verify | `verify-and-evals` | ICs | Red-to-green proof (`redgreen.py`), eval pre-registration, judge guidance |
| Review | `review-by-intent` | reviewers | Verdict per criterion, an AI failure checklist, review notes |
| Review | `decision-trace` | ICs | A reconstructible reasoning record as a PR by-product |
| Ship | `ship-and-observe` | ICs, on-call | Rollout plans, attributable changes, runbooks for unplanned loops |
| Measure | `ai-readiness-and-metrics` | leaders | A 0-3 readiness rubric and metrics beyond velocity, at team level |

## How a change flows

1. `lane.py` classifies paths plus Git mode/type facts. The highest risk decides the lane; a documentation directory does not make executable content Lite. Path-only planning remains advisory.
2. Lite: a short intent, tests, a trace. Standard: a spec file, one human approval before build, review notes. Critical: intent statement, spec, threat note, rollout plan, a second human reviewer.
3. The PR description carries the evidence under fixed headings (`## Intent`, `## Trace`, `## Review notes`, `## Threat note`, `## Rollout plan`). The templates in each skill's `assets/` use those headings.
4. After merge, `ship-and-observe` covers rollout and the loops that follow incidents, findings and failing builds. Every loop ends in a new intent and a regression case.

## Tooling around the gate

- `examples/run_proof_demo.py` runs temporary local Git fixtures through the real `scripts/evidence_check.py --ci` for Lite, Standard, Critical, and blocked Critical cases. It demonstrates mechanical outcomes only and does not claim human approval.
- `scripts/verify_all.py` runs fixed verification stages and emits a revision-bound receipt; `scripts/build_wheel.py` builds the local stdlib wheel from the explicit runtime allowlist; `scripts/release_preflight.py` validates retained candidate, receipt, native evidence, wheel, and optional tag-authorization inputs offline.
- `scripts/agent_profiles.py` generates the seven declared project profiles. `scripts/agent_reach.py` validates and replays separately retained native evidence; generated files, loader evidence, and reviewed behavior remain distinct levels, as detailed in [COMPATIBILITY.md](COMPATIBILITY.md).
- `scripts/lane_backtest.py` replays lane classification over Git history for calibration. The current WS8 dogfood observation is recorded in [evals/proof-and-community-dogfood.md](../evals/proof-and-community-dogfood.md).

## What is enforced, and what is advice

| Layer | Strength |
|---|---|
| The skills | Advice. They shape what an agent or person does but nothing stops a skip |
| `hooks/pre-push` | A reminder. Never blocks, and `--no-verify` skips it |
| The CI gate (`evidence_check.py`) | Blocks only once the check named `evidence` is required in branch protection. Checks that evidence exists and is structurally real, never that it is good |
| `doctor.py --check-branch-protection --require-enforcement` | Read-only inspection of the supported hosted profile; missing or unverified prerequisites fail. It is not proof of arbitrary workflow behavior or code correctness |

The gate reads its scripts and lane config from the base branch using isolated Python. The PR-controlled workflow still needs required owner review or a supported organization-controlled workflow. The protection profile requires exact `evidence` and `gitleaks` contexts from the expected application, owner/fresh-review and branch-freshness controls, and visible bypass settings. Installation does not configure these settings.

## Suggested adoption order for a team at "experimental"

1. **Install and verify the gate** (`ai-sdlc`, `references/init.md`). Resolve file conflicts, then separately authorize activation and inspect the supported profile with doctor.
2. **Specs and proof:** `spec-first` for Lite and Standard changes, and `verify-and-evals` red-to-green evidence in the PR trace.
3. **Review and trace:** `review-by-intent` and `decision-trace`. These are where reasoning is kept or lost.
4. **Context and shipping:** `context-pack` when history matters, `ship-and-observe` for Critical changes.
5. **Agents with boundaries:** `autonomy-policy` once agents act on their own. Start at Tier 1.
6. **Measure:** baseline for four weeks with `ai-readiness-and-metrics` before setting any target.
7. **`learning-mode`** is available from day one for anyone who wants it. It is opt-in and never an assessment.

## Honest status

Validation is revision-specific: run the unit/integration suite, mutation runner, proof demo, and ShellCheck workflow against the candidate. Historical results in `PATCH-NOTES.md` and `evals/` are not a current pass certificate; `lexical overlap` scores are not actual-agent evaluations. Native Windows and hosted scanner behavior need real platform/provider results, not skipped tests or API mocks. Compliance pages are mapping aids only: regulated use is unsupported today and human legal review is pending; they are not certification or a conformity assessment. Lane caps, freshness windows, and size limits remain starting points for calibration. Survey figures in the skills are self-reported perceptions, not measured outcomes.
