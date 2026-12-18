"""Offline contracts for the repository proof demo."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "examples" / "run_proof_demo.py"


class ProofDemoContract(unittest.TestCase):
    def run_demo(self):
        self.assertTrue(SCRIPT.is_file(), "examples/run_proof_demo.py is not implemented")
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["GITHUB_STEP_SUMMARY"] = ""
        env.pop("GITHUB_EVENT_PATH", None)
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--json"],
            cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=120, check=False)

    def test_demo_covers_lite_standard_critical_and_blocked_critical(self):
        result = self.run_demo()
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        data = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual(data["status"], "ok")
        cases = {case["name"]: case for case in data["cases"]}
        self.assertEqual(set(cases), {"lite", "standard", "critical", "blocked-critical"})
        self.assertEqual((cases["lite"]["lane"], cases["lite"]["exit_code"]), ("Lite", 0))
        self.assertEqual((cases["standard"]["lane"], cases["standard"]["exit_code"]), ("Standard", 0))
        self.assertEqual((cases["critical"]["lane"], cases["critical"]["exit_code"]), ("Critical", 0))
        self.assertEqual((cases["blocked-critical"]["lane"], cases["blocked-critical"]["exit_code"]),
                         ("Critical", 1))
        self.assertIn("FAIL: missing evidence for Critical", cases["blocked-critical"]["transcript"])
        for name in ("intent_link", "spec_link", "threat_note", "rollout_plan"):
            self.assertIn(name, cases["blocked-critical"]["transcript"])

    def test_demo_does_not_claim_human_approval_and_leaves_approver_blank(self):
        result = self.run_demo()
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        data = json.loads(result.stdout.decode("utf-8"))
        self.assertIs(data["human_approval_claimed"], False)
        self.assertIn("human approval not claimed", data["disclaimer"].lower())
        for case in data["cases"]:
            for line in case["pr_body"].splitlines():
                if re.match(r"^\s*Approved-by\s*:", line, re.I):
                    self.assertEqual(line.split(":", 1)[1].strip(), "",
                                     "fixture PR body must leave Approved-by blank")

    def test_demo_transcript_is_deterministic_after_path_normalization(self):
        first = self.run_demo()
        second = self.run_demo()
        self.assertEqual(first.returncode, 0, first.stderr.decode("utf-8", "replace"))
        self.assertEqual(second.returncode, 0, second.stderr.decode("utf-8", "replace"))
        self.assertEqual(first.stdout, second.stdout)

    def test_demo_script_is_stdlib_only_python_38_compatible(self):
        self.assertTrue(SCRIPT.is_file(), "examples/run_proof_demo.py is not implemented")
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("sys.dont_write_bytecode = True", text)
        self.assertNotRegex(text, r"(?m)^\s*import\s+(requests|urllib3|httpx)\b")
        self.assertNotIn("gcloud", text)


if __name__ == "__main__":
    unittest.main()
