"""Offline, deterministic Lite/Standard/Critical gate proof demo.

Uses only temporary local Git repositories and the repository's real
scripts/evidence_check.py --ci command. It never calls GitHub, reads
credentials, or claims human approval.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "scripts", "evidence_check.py")
CONFIG = os.path.join(ROOT, "scripts", "lane-config.yaml")
DISCLAIMER = "Mechanical gate result only; human approval not claimed."

BASE_FILES = {
    "docs/spec.md": "# Spec\n\nAccepted fixture behavior for the local proof demo.\n",
    "docs/intent.md": "# Intent\n\nAccepted fixture intent for the local proof demo.\n",
    "docs/guide.md": "# Guide\n\nBase guide text.\n",
    "src/app.py": "def value():\n    return 1\n",
    "auth/login.py": "def login():\n    return True\n",
}

CASES = [
    {
        "name": "lite",
        "changes": {
            "docs/guide.md": "# Guide\n\nFixed a typo in the guide.\n",
        },
        "pr_body": (
            "## Intent\n"
            "Fix a typo in the local guide so the example command is readable.\n\n"
            "## Trace\n"
            "Reader found the typo and made a minimal documentation edit.\n\n"
            "Tests: none - documentation only change with no behavior impact\n"
            "Approved-by:\n"
        ),
    },
    {
        "name": "standard",
        "changes": {
            "src/app.py": "def value():\n    return 2\n",
            "tests/test_app.py": "from src.app import value\n\nassert value() == 2\n",
        },
        "pr_body": (
            "## Intent\n"
            "Change the fixture value so the standard lane demo can prove a normal feature change.\n\n"
            "Spec: docs/spec.md\n\n"
            "## Trace\n"
            "Reader updated the implementation and added a focused assertion.\n\n"
            "## Review notes\n"
            "The change is small and directly covered by the added test.\n"
            "Approved-by:\n"
        ),
    },
    {
        "name": "critical",
        "changes": {
            "auth/login.py": "def login():\n    return not False\n",
            "tests/test_login.py": "from auth.login import login\n\nassert login() is True\n",
        },
        "pr_body": (
            "## Intent\n"
            "Harden the fixture login path while preserving the documented behavior.\n\n"
            "Spec: docs/spec.md\n\n"
            "Intent link: docs/intent.md\n\n"
            "## Trace\n"
            "Reader updated the critical auth fixture and added a regression test.\n\n"
            "## Threat note\n"
            "The auth path is security-sensitive; the fixture keeps behavior unchanged and covers it with a test.\n\n"
            "## Review notes\n"
            "Mechanical evidence is complete for the demo; a human reviewer is still required in real use.\n\n"
            "## Rollout plan\n"
            "Apply to the fixture only, observe the test result, and revert the demo commit if it fails.\n"
            "Approved-by:\n"
        ),
    },
    {
        "name": "blocked-critical",
        "changes": {
            "auth/login.py": "def login():\n    return False\n",
            "tests/test_login.py": "from auth.login import login\n\nassert login() is False\n",
        },
        "pr_body": (
            "## Intent\n"
            "Show that a security-sensitive change without complete evidence is blocked.\n\n"
            "## Trace\n"
            "Reader intentionally omitted required Critical sections for the blocked demo.\n\n"
            "## Review notes\n"
            "The gate must list the missing required evidence.\n\n"
        ),
    },
]


def _git(repo, *args):
    proc = subprocess.run(
        ["git", "-C", repo, *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        env=dict(os.environ, GIT_AUTHOR_NAME="Proof Demo", GIT_AUTHOR_EMAIL="demo@example.invalid",
                 GIT_COMMITTER_NAME="Proof Demo", GIT_COMMITTER_EMAIL="demo@example.invalid"))
    if proc.returncode:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), proc.stderr.decode("utf-8", "replace")))
    return proc.stdout.decode("utf-8", "replace")


def _write(repo, relative, content):
    path = os.path.join(repo, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def _normalize(text, temp_root):
    variants = {temp_root, os.path.realpath(temp_root)}
    for value in variants:
        for candidate in (value, value.replace("\\", "/"), value.replace("/", "\\")):
            text = text.replace(candidate, "<tmp>")
    text = re.sub(r"(?i)((?:verified tracked[^\n]*|resolved to [^\n]*commit)\s+at\s+)[0-9a-f]{12}:",
                  r"\1<commit>:", text)
    return text.replace("\r\n", "\n").replace("\r", "\n")


def run_case(case, temp_root):
    repo = os.path.join(temp_root, case["name"])
    os.makedirs(repo)
    for relative, content in BASE_FILES.items():
        _write(repo, relative, content)
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "core.autocrlf", "false")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD").strip()
    for relative, content in case["changes"].items():
        _write(repo, relative, content)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", case["name"])
    head = _git(repo, "rev-parse", "HEAD").strip()
    body_path = os.path.join(temp_root, case["name"] + "-body.md")
    with open(body_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(case["pr_body"])
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["GITHUB_STEP_SUMMARY"] = ""
    env.pop("GITHUB_EVENT_PATH", None)
    proc = subprocess.run(
        [sys.executable, "-B", EVIDENCE, "--ci", "--config", CONFIG,
         "--repo-root", repo, "--base", base, "--head", head, "--pr-body-file", body_path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, check=False, timeout=120)
    stdout = _normalize(proc.stdout.decode("utf-8", "replace"), temp_root)
    stderr = _normalize(proc.stderr.decode("utf-8", "replace"), temp_root)
    return {
        "name": case["name"],
        "lane": "Lite" if case["name"] == "lite" else ("Standard" if case["name"] == "standard" else "Critical"),
        "exit_code": proc.returncode,
        "transcript": (stdout + stderr).strip(),
        "pr_body": case["pr_body"],
    }


def build_report():
    temp_root = tempfile.mkdtemp(prefix="sdlc-proof-demo-")
    try:
        cases = [run_case(case, temp_root) for case in CASES]
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)
    return {
        "status": "ok",
        "human_approval_claimed": False,
        "disclaimer": DISCLAIMER,
        "cases": cases,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the offline SDLC gate proof demo")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args(argv)
    try:
        report = build_report()
    except Exception as exc:
        sys.stderr.write("proof demo failed: %s\n" % exc)
        return 1
    if args.json:
        print(json.dumps(report, sort_keys=True, indent=2))
        return 0
    print(DISCLAIMER)
    for case in report["cases"]:
        print("\n## %s (%s, exit %d)" % (case["name"], case["lane"], case["exit_code"]))
        print(case["transcript"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
